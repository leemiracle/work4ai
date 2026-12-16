# Page: Overview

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

# Page: Project History and Versions

# Project History and Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [stdeb.cfg](stdeb.cfg)

</details>



## Purpose and Scope

This document traces the evolution of the pyhwp project from its initial beta releases through its current development state. It covers version history, major architectural changes, dependency migrations, security updates, and Python version support evolution. For information about the current project architecture and components, see [Overview](#1). For installation instructions and platform-specific requirements, see [Installation](#2.1).

## Version Timeline

The pyhwp project has progressed through sixteen beta releases (0.1b2 through 0.1b16), with each release introducing significant improvements, security fixes, and feature additions. The project maintains a detailed changelog in `CHANGES` and tracks the current version in `VERSION.txt`.

```mermaid
timeline
    title "pyhwp Release Timeline"
    section 2013
        0.1b2 : PyPy support added
        0.1b3 : Binary/XML model improvements : IdMappings fixes
        0.1b4 : FODT support : styles/content separation
        0.1b5 : XHTML generation : NCName fixes
    section 2014
        0.1b6 : TableCell dimension fixes
        0.1b7 : Distribution docs support
        0.1b8 : hwp5view experimental viewer : olefile migration : GShapeObjectCaption
    section 2016
        0.1b9 : hwp5html improvements : horizontal layouts
    section 2019
        0.1b10 : Drop Python 2.5/2.6 : olefile preferred
        0.1b11 : Remove PyCrypto : Add cryptography
        0.1b12 : Python 3.x support : Remove hypua2jamo
    section 2020
        0.1b13 : Replace docopt with argparse : BinData decompression workaround
        0.1b14 : Python 3.8 compatibility
        0.1b15 : Numbering.Kind value 6 support
    section 2023+
        0.1b16 : CVE-2023-0286 : CVE-2022-2309 fixes
```

Sources: [CHANGES:1-125](), [VERSION.txt:1-2]()

## Release History

### Beta Release Series (0.1b2 - 0.1b16)

The project has maintained beta status throughout its development, reflecting its experimental nature and evolving feature set. Each release has focused on specific areas of improvement.

| Version | Release Date | Major Changes | Breaking Changes |
|---------|--------------|---------------|------------------|
| **0.1b2** | 2013-06-08 | PyPy support | No |
| **0.1b3** | 2013-06-18 | IdMappings fixes, FlagsType as xsd:hexBinary | Binary/XML model changes |
| **0.1b4** | 2013-07-03 | `--document` option for FODT, `--styles`/`--content` options | ODT XSL restructured |
| **0.1b5** | 2013-10-29 | XHTML generation, NCName fixes, no-xml-decl option | Output format change (.xhtml) |
| **0.1b6** | 2014-01-20 | TableCell signed integer dimensions | Type changes |
| **0.1b7** | 2014-01-31 | Distribution docs support (Changwoo Ryu's algorithm) | No |
| **0.1b8** | 2014-11-03 | `hwp5view` viewer, GShapeObjectCaption, Gsf implementation | CLI format changes |
| **0.1b9** | 2016-02-26 | hwp5html horizontal layouts, single page layout | No |
| **0.1b10** | 2019-03-21 | Drop Python 2.5/2.6, prefer olefile | Python version requirement |
| **0.1b11** | 2019-03-21 | Remove PyCrypto, add cryptography | Dependency change |
| **0.1b12** | 2019-04-08 | Python 3.x support, remove hypua2jamo | Dependency change |
| **0.1b13** | 2020-05-17 | Replace docopt with argparse | CLI library change |
| **0.1b14** | 2020-05-17 | Python 3.8 xmldump_flat fix | No |
| **0.1b15** | 2020-05-30 | Numbering.Kind value 6 | No |
| **0.1b16** | Unreleased | CVE-2023-0286, CVE-2022-2309 fixes | Minimum version requirements |

Sources: [CHANGES:1-125]()

## Python Version Support Evolution

The project's Python version support has evolved significantly, reflecting both the Python ecosystem's evolution and the project's maturation.

```mermaid
graph LR
    subgraph "Early Period (2013-2016)"
        PY25["Python 2.5"]
        PY26["Python 2.6"]
        PY27_EARLY["Python 2.7"]
        PYPY_EARLY["PyPy"]
    end
    
    subgraph "Transition Period (2019)"
        PY27_MID["Python 2.7"]
        PYPY_MID["PyPy"]
        PY3X["Python 3.x"]
    end
    
    subgraph "Modern Period (2020+)"
        PY27_LATE["Python 2.7"]
        PY35["Python 3.5"]
        PY36["Python 3.6"]
        PY37["Python 3.7"]
        PY38["Python 3.8"]
        PYPY_LATE["PyPy"]
        JY27["Jython 2.7"]
    end
    
    PY25 -->|"Dropped 0.1b10"| X1[X]
    PY26 -->|"Dropped 0.1b10"| X2[X]
    PY27_EARLY -->|"Continued"| PY27_MID
    PYPY_EARLY -->|"Continued"| PYPY_MID
    
    PY27_MID -->|"Python 3 added 0.1b12"| PY27_LATE
    PYPY_MID -->|"Maintained"| PYPY_LATE
    
    PY3X -->|"Expanded"| PY35
    PY35 --> PY36
    PY36 --> PY37
    PY37 --> PY38
```

**Key Version Support Milestones:**

- **0.1b2 (2013-06-08)**: Added PyPy support, expanding beyond CPython
- **0.1b10 (2019-03-21)**: Dropped Python 2.5 and 2.6 support, focusing on maintained versions
- **0.1b12 (2019-04-08)**: Added Python 3.x support, marking the transition to modern Python
- **Current (tox.ini)**: Supports Python 2.7, 3.5-3.8, PyPy, and Jython 2.7

Sources: [CHANGES:34-57]()

## Dependency Migration History

The project has undergone several major dependency migrations, primarily driven by security concerns and ecosystem evolution.

```mermaid
graph TD
    subgraph "Cryptography Stack"
        PYCRYPTO["PyCrypto<br/>(legacy)"]
        CRYPTO_LIB["cryptography>=40.0.1<br/>(current)"]
        CVE2013["CVE-2013-7458"]
        CVE2018["CVE-2018-6594"]
        CVE2023["CVE-2023-0286"]
    end
    
    subgraph "OLE File Handling"
        OLEFILEIO["OleFileIO_PL<br/>(legacy)"]
        OLEFILE["olefile>=0.46<br/>(current)"]
    end
    
    subgraph "XML Processing"
        LXML_OLD["lxml<br/>(legacy)"]
        LXML_NEW["lxml>=4.9.2<br/>(current)"]
        CVE2022["CVE-2022-2309"]
    end
    
    subgraph "CLI Parsing"
        DOCOPT["docopt<br/>(legacy)"]
        ARGPARSE["argparse<br/>(current)"]
    end
    
    subgraph "Font Conversion"
        HYPUA2JAMO["hypua2jamo<br/>(legacy)"]
        REMOVED["Removed<br/>(no replacement)"]
    end
    
    PYCRYPTO -->|"0.1b11"| CRYPTO_LIB
    CVE2013 -->|"Addressed"| CRYPTO_LIB
    CVE2018 -->|"Addressed"| CRYPTO_LIB
    CVE2023 -->|"0.1b16"| CRYPTO_LIB
    
    OLEFILEIO -->|"0.1b10"| OLEFILE
    
    LXML_OLD -->|"0.1b16"| LXML_NEW
    CVE2022 -->|"Addressed"| LXML_NEW
    
    DOCOPT -->|"0.1b13"| ARGPARSE
    
    HYPUA2JAMO -->|"0.1b12"| REMOVED
```

### Critical Dependency Changes

#### Cryptography Migration (0.1b11, 0.1b16)

**Problem**: PyCrypto had known security vulnerabilities:
- CVE-2013-7458: Weak random number generation
- CVE-2018-6594: Heap-based buffer overflow

**Solution**: Migrated to the `cryptography` library
- Version 0.1b11: Initial migration from PyCrypto to cryptography
- Version 0.1b16: Updated to cryptography >= 40.0.1 to address CVE-2023-0286

**Impact**: 
- Modern, actively maintained cryptography library
- Better security guarantees
- Breaking change requiring users to install new dependency

Sources: [CHANGES:7-8](), [CHANGES:43-45]()

#### XML Processing Security (0.1b16)

**Problem**: CVE-2022-2309 affected lxml versions

**Solution**: Updated minimum version to lxml >= 4.9.2

**Impact**: Security hardening for XML parsing operations

Sources: [CHANGES:8]()

#### OLE Storage Evolution (0.1b10, 0.1b8)

**Evolution**:
1. Originally used `OleFileIO_PL` package
2. Version 0.1b8: Added support for new `olefile` package as alternative
3. Version 0.1b10: Made `olefile` the preferred implementation

**Rationale**: The `olefile` package is the maintained successor to `OleFileIO_PL`

Sources: [CHANGES:52](), [CHANGES:80]()

#### CLI Framework Migration (0.1b13)

**Change**: Replaced `docopt` with Python's built-in `argparse`

**Rationale**: 
- Reduce external dependencies
- Use standard library solution
- Better maintenance and compatibility

Sources: [CHANGES:27]()

#### Font Conversion Removal (0.1b12)

**Change**: Removed dependency on `hypua2jamo`

**Impact**: No automatic conversion of Hanyang PUA to Hangul Jamo

**Rationale**: Simplify dependency tree, reduce maintenance burden

Sources: [CHANGES:36-37]()

## Feature Evolution by Release

### Command-Line Tools Enhancement

The `hwp5proc` and converter tools have continuously evolved with new capabilities:

```mermaid
graph TD
    subgraph "hwp5proc Evolution"
        B8_XML["0.1b8: xml --formats"]
        B8_MODELS["0.1b8: models --events"]
        B8_FIND["0.1b8: find --from-stdin"]
        B5_XML_DECL["0.1b5: --no-xml-decl"]
        B4_RECORDS["0.1b4: records --raw-header"]
        B3_RECORDS["0.1b3: records --raw-payload"]
    end
    
    subgraph "hwp5odt Evolution"
        B4_DOCUMENT["0.1b4: --document (FODT)"]
        B4_STYLES["0.1b4: --styles"]
        B4_CONTENT["0.1b4: --content"]
        B5_NCNAME["0.1b5: NCName fixes"]
    end
    
    subgraph "hwp5html Evolution"
        B5_XHTML["0.1b5: XHTML generation"]
        B9_LAYOUTS["0.1b9: horizontal layouts"]
        B9_SINGLE["0.1b9: single page layout"]
        B9_POSITIONING["0.1b9: enhanced positioning"]
    end
    
    subgraph "hwp5view Introduction"
        B8_VIEW["0.1b8: Experimental viewer"]
        B8_WEBKIT["WebKitGTK+ based"]
    end
```

Sources: [CHANGES:59-125]()

### Binary Model Enhancements

The binary model system has been enhanced to support more HWP structures:

| Version | Model Changes |
|---------|---------------|
| 0.1b3 | IdMappings fixes, FlagsType representation |
| 0.1b4 | TableCell dimensions changed to signed integer |
| 0.1b5 | IdMappings.memoshape versioning (> 5.0.1.6) |
| 0.1b8 | GShapeObjectCaption support |
| 0.1b15 | Numbering.Kind value 6 support |

Sources: [CHANGES:14-15](), [CHANGES:78](), [CHANGES:91](), [CHANGES:103](), [CHANGES:116-119]()

### Document Conversion Features

The conversion pipeline has evolved to support multiple output formats and options:

| Feature | Version | Description |
|---------|---------|-------------|
| FODT (Flat ODT) | 0.1b4 | Single XML file ODT output via `--document` |
| Separate Styles/Content | 0.1b4 | Extract styles.xml and content.xml separately |
| XHTML Output | 0.1b5 | Changed from .html to .xhtml generation |
| Horizontal Layouts | 0.1b9 | Support for horizontal page arrangements |
| Single Page Layout | 0.1b9 | Display all content in single page view |
| Enhanced Positioning | 0.1b9 | Better TableControl and GShapeObject placement |

Sources: [CHANGES:59-111]()

## Special Features

### Distribution Documents Support (0.1b7)

Version 0.1b7 added support for distribution documents based on Changwoo Ryu's algorithm. This feature enables handling of HWP documents with specific distribution characteristics.

Sources: [CHANGES:83-86]()

### Storage Layer Abstraction (0.1b8)

Version 0.1b8 introduced a Gsf (GNOME Storage File) implementation through python-gi, providing an alternative OLE storage backend. This demonstrates the project's abstraction layer that allows multiple storage implementations.

Sources: [CHANGES:79]()

## Current Development Status

The current development version is tracked in `VERSION.txt` as `0.1b16.dev0`, indicating ongoing development towards the 0.1b16 release.

**Key characteristics of 0.1b16**:
- Status: Unreleased
- Focus: Security updates
- Primary changes: CVE mitigations for cryptography and lxml dependencies
- Minimum dependency versions:
  - `cryptography >= 40.0.1`
  - `lxml >= 4.9.2`

Sources: [VERSION.txt:1-2](), [CHANGES:4-9]()

## Version Numbering Scheme

The project uses a version numbering scheme defined in `stdeb.cfg` that maps to Debian package versioning:

- Format: `0.1~bX` (where X is the beta number)
- Example: 0.1b2 maps to `0.1~b2` for Debian packages
- Current series: 0.1 (beta)
- Beta releases numbered sequentially: b2, b3, ..., b16

Sources: [stdeb.cfg:1-3]()

## Version Control Integration

The project uses git attributes to manage version information:

```
pyhwp/hwp5/_version.py export-subst
```

This configuration enables automatic version string substitution during git archive operations, ensuring exported archives contain proper version information in [pyhwp/hwp5/_version.py]().

Sources: [.gitattributes:1-2]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README](README)
- [classifiers.txt](classifiers.txt)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [ez_setup.py](ez_setup.py)
- [requirements.in](requirements.in)
- [setup.py](setup.py)

</details>



This page provides an introduction to using pyhwp for the first time. It covers the system requirements, what tools are available, and how to begin working with HWP v5 files. For detailed installation procedures, see [Installation](#2.1). For hands-on usage examples, see [Quick Start Guide](#2.2).

## Purpose and Scope

This guide helps new users understand what pyhwp provides and how to get started using it. It covers:

- System requirements and prerequisites
- Overview of available command-line tools
- The typical workflow for first-time users
- Where to find more detailed information

For architectural details about how pyhwp works internally, see [Core Library Architecture](#3). For information about developing or extending pyhwp, see [Development Guide](#7).

## What pyhwp Provides

pyhwp is a Python library and command-line toolkit for working with HWP Document Format v5 files. The package provides two primary ways to interact with HWP files:

1. **Command-line tools** for inspecting, analyzing, and converting HWP files
2. **Python library** (the `hwp5` package) for programmatic access to HWP file structures

### Command-Line Tools Overview

```mermaid
graph TB
    User["User with .hwp file"]
    
    subgraph "Analysis Tools"
        hwp5proc["hwp5proc<br/>Document inspection<br/>& analysis"]
        hwp5spec["hwp5spec<br/>Binary specification<br/>reference"]
    end
    
    subgraph "Conversion Tools"
        hwp5odt["hwp5odt<br/>Convert to<br/>OpenDocument"]
        hwp5html["hwp5html<br/>Convert to<br/>HTML/XHTML"]
        hwp5txt["hwp5txt<br/>Extract to<br/>plain text"]
    end
    
    subgraph "Viewing Tools"
        hwp5view["hwp5view<br/>Visual document<br/>viewer"]
    end
    
    User --> hwp5proc
    User --> hwp5spec
    User --> hwp5odt
    User --> hwp5html
    User --> hwp5txt
    User --> hwp5view
    
    hwp5proc --> Metadata["File metadata<br/>Stream contents<br/>Record structure"]
    hwp5odt --> ODT[".odt / .fodt files"]
    hwp5html --> HTML[".html / .xhtml files"]
    hwp5txt --> TXT[".txt files"]
    hwp5view --> Display["Visual display<br/>in GTK window"]
```

**Tool Purpose Mapping**

The package installs six main command-line tools, defined in [setup.py:181-188]():

| Tool | Purpose | Typical Use Case |
|------|---------|------------------|
| `hwp5proc` | Inspect and analyze HWP files | View file structure, extract streams, examine records |
| `hwp5odt` | Convert to OpenDocument format | Create `.odt` files for LibreOffice/OpenOffice |
| `hwp5html` | Convert to HTML | Create web-viewable documents |
| `hwp5txt` | Extract plain text | Get text content without formatting |
| `hwp5view` | View documents visually | Preview HWP files in a GUI (experimental) |
| `hwp5spec` | Display binary specifications | Reference for HWP format structures |

Sources: [setup.py:181-188](), [README:6-10]()

## System Requirements

### Python Version

pyhwp supports multiple Python implementations as specified in [README:27]() and [classifiers.txt:6-13]():

- **CPython**: 2.7, 3.5, 3.6, 3.7, 3.8
- **PyPy**: 2.0.2 or later
- **Jython**: 2.7 (with limitations on some dependencies)

### Required Dependencies

Three core dependencies are required, defined in [requirements.in:1-3]():

```mermaid
graph LR
    pyhwp["pyhwp package"]
    
    subgraph "Core Dependencies"
        crypt["cryptography >= 40.0.1<br/>Cryptographic operations<br/>Distribution document support"]
        lxml["lxml >= 4.9.2<br/>XML processing<br/>XSLT transformations"]
        olefile["olefile >= 0.43<br/>OLE compound file parsing<br/>Storage layer access"]
    end
    
    pyhwp --> crypt
    pyhwp --> lxml
    pyhwp --> olefile
    
    crypt -.Note: Not available for Jython.-> PlatformNote
    lxml -.Note: Not available for Jython.-> PlatformNote
    olefile -.Note: Not available for Jython.-> PlatformNote
```

**Dependency Purposes:**

- **cryptography**: Used for decrypting distribution documents and handling encrypted content. Note the specific minimum version (40.0.1) addresses security vulnerability CVE-2023-0286.
- **lxml**: Performs XML parsing, generation, and XSLT transformations for document conversion workflows.
- **olefile**: Provides the OLE2 compound file parser necessary to access the internal structure of HWP v5 files.

**Platform Notes**: The Jython implementation has limitations because the native dependencies (cryptography, lxml, olefile) are not available. See [requirements.in:1-3]() for the platform conditionals.

Sources: [requirements.in:1-3](), [README:27-30]()

### Optional Dependencies

Additional dependencies are needed for specific features:

- **For XSLT processing without lxml**: System installation of `xsltproc` and `xmllint` from libxml2-utils package
- **For visual document viewing**: WebKitGTK+ libraries for `hwp5view`
- **For LibreOffice integration**: unokit for UNO bridge functionality

See the [Conversion Tools](#4.2) documentation for details on XSLT processor requirements.

## Package Structure After Installation

When installed, pyhwp provides the following structure as defined in [setup.py:147-156]():

```mermaid
graph TB
    subgraph "Installed Package Structure"
        hwp5["hwp5<br/>(main package)"]
        
        binmodel["hwp5.binmodel<br/>Binary model parsing"]
        binmodel_controls["hwp5.binmodel.controls<br/>Control structures"]
        
        plat["hwp5.plat<br/>Platform abstractions"]
        plat_uno["hwp5.plat._uno<br/>UNO integration"]
        
        proc["hwp5.proc<br/>Processing commands"]
        
        storage["hwp5.storage<br/>Storage layer"]
        
        transforms["hwp5.transforms<br/>XSLT stylesheets"]
    end
    
    hwp5 --> binmodel
    binmodel --> binmodel_controls
    hwp5 --> plat
    plat --> plat_uno
    hwp5 --> proc
    hwp5 --> storage
    hwp5 --> transforms
    
    proc --> hwp5proc_cmd["hwp5proc command"]
    transforms --> conversion_cmds["hwp5odt, hwp5html,<br/>hwp5txt commands"]
```

**Package Components:**

- **hwp5**: Core library with file format handling
- **hwp5.binmodel**: Binary structure parsing and model definitions
- **hwp5.proc**: Implementation of `hwp5proc` subcommands
- **hwp5.storage**: OLE compound file storage abstraction
- **hwp5.transforms**: XSLT stylesheets for document conversion
- **hwp5.plat**: Platform-specific integrations

Sources: [setup.py:147-156]()

## Typical First-Time Workflow

```mermaid
graph TD
    Start["User has .hwp file"]
    
    Install["Install pyhwp<br/>(see Installation page)"]
    
    Verify["Verify installation:<br/>hwp5proc --version"]
    
    Inspect["Inspect file:<br/>hwp5proc version file.hwp<br/>hwp5proc header file.hwp"]
    
    Decision{"What do you<br/>want to do?"}
    
    Analyze["Analyze structure:<br/>hwp5proc ls<br/>hwp5proc records<br/>hwp5proc models"]
    
    Convert["Convert document:<br/>hwp5odt<br/>hwp5html<br/>hwp5txt"]
    
    Extract["Extract content:<br/>hwp5proc cat<br/>hwp5proc unpack"]
    
    Program["Use Python API:<br/>import hwp5<br/>(see API Reference)"]
    
    Start --> Install
    Install --> Verify
    Verify --> Inspect
    Inspect --> Decision
    
    Decision --> Analyze
    Decision --> Convert
    Decision --> Extract
    Decision --> Program
    
    Analyze --> More["See hwp5proc<br/>documentation"]
    Convert --> More2["See Converters<br/>documentation"]
    Extract --> More
    Program --> More3["See API Reference<br/>documentation"]
```

**Step-by-Step Overview:**

1. **Install**: Install pyhwp using pip into a virtual environment or user directory (see [Installation](#2.1))
2. **Verify**: Confirm the tools are available by checking version information
3. **Inspect**: Use basic `hwp5proc` commands to view file metadata
4. **Choose path**: Decide whether to analyze, convert, extract, or use the Python API

Sources: [README:15-22]()

## Getting Help

Each command-line tool provides built-in help:

```bash
# General help
hwp5proc --help

# Help for specific subcommands
hwp5proc version --help
hwp5proc records --help

# Conversion tool help
hwp5odt --help
hwp5html --help
hwp5txt --help
```

The `hwp5proc` tool has multiple subcommands (version, header, summaryinfo, ls, cat, unpack, records, models, find, xml, rawunz, diststream), each with its own help output. See [hwp5proc Documentation](#4.1) for comprehensive command reference.

Sources: [setup.py:181-188](), [docs/hwp5proc.rst:1-253]()

## Next Steps

After understanding what pyhwp provides, proceed to:

1. **[Installation](#2.1)**: Detailed instructions for installing pyhwp with pip, including virtual environment setup and troubleshooting
2. **[Quick Start Guide](#2.2)**: Hands-on examples of common tasks like viewing file information, extracting content, and converting documents

For deeper understanding:
- **[HWP File Format](#3.1)**: Learn about the internal structure of HWP v5 files
- **[Command-Line Tools](#4)**: Comprehensive reference for all command-line utilities
- **[API Reference](#8)**: Use pyhwp as a Python library in your own programs

## Installation Methods Summary

pyhwp is distributed via PyPI. Two primary installation methods are supported, as shown in [README:15-22]():

**Method 1: Virtual Environment Installation**
```bash
virtualenv pyhwp
pyhwp/bin/pip install --pre pyhwp
```

**Method 2: User Directory Installation**
```bash
pip install --user --pre pyhwp
```

The `--pre` flag is necessary because pyhwp versions are currently in pre-release status. See [Installation](#2.1) for platform-specific instructions and troubleshooting.

## Package Metadata

```mermaid
graph LR
    subgraph "Package Identity"
        name["name: pyhwp"]
        version["version: from VERSION.txt"]
        desc["description:<br/>hwp file format parser"]
    end
    
    subgraph "Author Information"
        author["author: mete0r"]
        email["email: 137794+mete0r@<br/>users.noreply.github.com"]
    end
    
    subgraph "Distribution"
        license["license: AGPLv3+"]
        url["url: github.com/<br/>mete0r/pyhwp"]
        pypi["PyPI: pypi.org/<br/>project/pyhwp"]
    end
    
    subgraph "Build Configuration"
        setup_requires["setup_requires:<br/>babel"]
        install_requires["install_requires:<br/>from requirements.in"]
        zip_safe["zip_safe: False"]
    end
    
    name -.setup_info.-> Setup
    version -.setup_info.-> Setup
    author -.setup_info.-> Setup
    license -.setup_info.-> Setup
    setup_requires -.setup_info.-> Setup
    install_requires -.setup_info.-> Setup
```

The package configuration is defined in [setup.py:119-192](), with version information read from [VERSION.txt]() at build time, and classifiers defined in [classifiers.txt:1-17]().

**Key Configuration Details:**

- **zip_safe**: Set to `False` in [setup.py:178]() because the package includes data files (XSLT stylesheets, RelaxNG schemas, translation catalogs)
- **entry_points**: Console scripts are registered in [setup.py:180-189]() to create executable commands
- **package_data**: Includes XSLT stylesheets, RelaxNG schemas, and compiled message catalogs as specified in [setup.py:162-172]()
- **build system**: Custom build command in [setup.py:90-116]() compiles message catalogs for internationalization before standard build

Sources: [setup.py:119-192](), [setup.py:90-116](), [classifiers.txt:1-17]()

## Documentation Resources

The project maintains comprehensive documentation:

- **Online Documentation**: https://pyhwp.readthedocs.io (English)
- **Korean Documentation**: https://pyhwp.readthedocs.io/ko/latest (한국/조선어)
- **PyPI Distribution**: https://pypi.org/project/pyhwp/
- **Source Repository**: https://github.com/mete0r/pyhwp
- **Issue Tracker**: https://github.com/mete0r/pyhwp/issues

Documentation is available in both English and Korean, with translation support built into the documentation system using Sphinx and Babel. See [Internationalization](#7.8) for details on the translation infrastructure.

Sources: [README:35-38](), [docs/translated/ko/LC_MESSAGES/intro.po:1-200](), [docs/translated/en/LC_MESSAGES/intro.po:1-188]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [classifiers.txt](classifiers.txt)
- [ez_setup.py](ez_setup.py)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document provides detailed instructions for installing pyhwp on your system. It covers standard user installation via pip, development installation from source, system requirements, and platform-specific considerations. For information about building the LibreOffice extension, see [Building and Installing the Extension](#6.2). For setting up a complete development environment with testing tools, see [Development Environment Setup](#7.1).

## Overview

The pyhwp package provides both a Python library and command-line tools for working with HWP v5 documents. Installation can be accomplished through multiple methods depending on your use case:

- **Standard Installation**: Via `pip` from PyPI for end users
- **Development Installation**: From source with full development dependencies
- **Platform-Specific**: Specialized instructions for Jython, PyPy, and other implementations

## System Requirements

### Supported Python Versions

pyhwp supports multiple Python implementations and versions as defined in [classifiers.txt:6-13]():

| Implementation | Supported Versions |
|----------------|-------------------|
| CPython | 2.7, 3.5, 3.6, 3.7, 3.8 |
| PyPy | PyPy, PyPy3 |
| Jython | 2.7 |

**Sources:** [classifiers.txt:6-13]()

### System Dependencies

For full functionality, particularly for document conversion features, the following system packages are required:

```
libxml2-utils   # Provides xmllint for XML validation
xsltproc        # XSLT 1.0 processor for document transformations
```

These are automatically installed on Travis CI via [.travis.yml:38-39]() and are essential for the XSLT-based conversion pipeline documented in [XSLT Conversion System](#5).

**Sources:** [.travis.yml:38-39]()

## Dependency Architecture

### Runtime Dependencies

The core runtime dependencies are specified in [requirements.in:1-3]() and managed through `pip-tools`:

```mermaid
graph TD
    pyhwp["pyhwp Package"]
    crypto["cryptography >= 40.0.1"]
    lxml["lxml >= 4.9.2"]
    olefile["olefile >= 0.46"]
    cffi["cffi"]
    pycparser["pycparser"]
    
    pyhwp --> crypto
    pyhwp --> lxml
    pyhwp --> olefile
    
    crypto --> cffi
    cffi --> pycparser
    
    note1["Excluded for Jython:<br/>platform_python_implementation != 'Jython'"]
    
    crypto -.-> note1
    lxml -.-> note1
    olefile -.-> note1
    
    classDef excluded stroke-dasharray: 5 5
    class note1 excluded
```

**Dependency Purposes:**

| Package | Minimum Version | Purpose | Code References |
|---------|----------------|---------|-----------------|
| `cryptography` | 40.0.1 | Handles encrypted HWP documents; CVE-2023-0286 fix | [requirements.in:1]() |
| `lxml` | 4.9.2 | XML parsing and XSLT processing; CVE-2022-2309 fix | [requirements.in:2]() |
| `olefile` | 0.46 | OLE2 compound file format parsing for HWP storage layer | [requirements.in:3]() |

The specific version constraints address security vulnerabilities as documented in [Security and CVE History](#9.2).

**Sources:** [requirements.in:1-3](), [requirements.txt:1-17](), [requirements/dev.txt:67-70](), [requirements/dev.txt:180-183](), [requirements/dev.txt:223-224]()

### Build-Time Dependencies

Build-time dependencies include internationalization support defined in [setup.py:143-145]():

```python
setup_requires=[
    'babel',
]
```

The `babel` package is required during installation to compile message catalogs for the five translation domains: `hwp5proc`, `hwp5html`, `hwp5odt`, `hwp5txt`, `hwp5view` as implemented in [setup.py:96-111]().

**Sources:** [setup.py:143-145](), [setup.py:96-111]()

### Jython Exclusions

For Jython compatibility, native extension dependencies (`cryptography`, `lxml`, `olefile`) are conditionally excluded using platform markers:

```
platform_python_implementation != "Jython"
```

This is specified consistently across [requirements.in:1-3](), [requirements.txt:9-16](), and [requirements/test.txt:11-16]().

**Sources:** [requirements.in:1-3](), [requirements.txt:9-16](), [requirements/test.txt:11-16]()

## Installation Methods

### Standard Installation (End Users)

For standard usage, install from PyPI using pip:

```bash
pip install pyhwp
```

This installs the package and registers six command-line entry points defined in [setup.py:181-188]():

```python
entry_points={
    'console_scripts': [
        'hwp5spec=hwp5.binspec:main',
        'hwp5proc=hwp5.hwp5proc:main',
        'hwp5odt=hwp5.hwp5odt:main',
        'hwp5txt=hwp5.hwp5txt:main',
        'hwp5html=hwp5.hwp5html:main',
        'hwp5view=hwp5.hwp5view:main',
    ]
}
```

**Sources:** [setup.py:181-189]()

### Development Installation

#### Installation Workflow

```mermaid
graph LR
    subgraph "Bootstrap Phase"
        A["make bootstrap"]
        B["virtualenv -p python2.7"]
        C["pip install -U<br/>setuptools pip wheel<br/>pip-tools"]
    end
    
    subgraph "Dependency Compilation"
        D["pip-compile<br/>requirements.in<br/>→ requirements.txt"]
        E["pip-compile<br/>dev.in test.in<br/>docs.in lint.in<br/>→ dev.txt"]
    end
    
    subgraph "Dependency Installation"
        F["pip-sync<br/>requirements/dev.txt"]
    end
    
    subgraph "Build Environment"
        G["buildout"]
        H["Environment Ready"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
    F --> G
    G --> H
```

The development installation process is orchestrated by the [Makefile:59-64]() `bootstrap` target:

**Step 1: Create Virtual Environment**

```bash
make bootstrap
```

This executes [Makefile:61]():
```make
[ -e bin/activate ] || virtualenv -p python2.7 .
```

Creates a Python 2.7 virtual environment in the current directory.

**Step 2: Install Core Tools**

[Makefile:62]():
```make
$(VENV) pip install -U setuptools pip wheel pip-tools
```

Installs the foundational build tools:
- `setuptools`: Package building
- `pip`: Package installation
- `wheel`: Binary package format
- `pip-tools`: Dependency management via `pip-compile` and `pip-sync`

**Step 3: Compile Requirements**

[Makefile:63]():
```make
make update-requirements
```

This triggers the `update-requirements` target [Makefile:66-68]() which:

1. Compiles abstract dependencies from `.in` files to concrete `.txt` files:
   - [Makefile:70-71](): `requirements.in` → `requirements.txt`
   - [Makefile:73-74](): `requirements.in + test.in` → `requirements/test.txt`
   - [Makefile:76-77](): `lint.in` → `requirements/lint.txt`
   - [Makefile:79-80](): `docs.in` → `requirements/docs.txt`
   - [Makefile:82-83](): All `.in` files → `requirements/dev.txt`

2. Synchronizes the virtual environment using [Makefile:68]():
   ```make
   $(VENV) pip-sync $(FIND_LINKS) $(PIP_NO_INDEX) requirements/dev.txt
   ```

**Step 4: Run Buildout**

[Makefile:64]():
```make
$(VENV) buildout
```

Executes the buildout system to set up the complete development environment.

**Sources:** [Makefile:59-64](), [Makefile:66-83]()

#### Development Dependencies

The complete development environment includes [requirements/dev.in:1-15]():

```
argcomplete          # Shell completion
babel >= 2.12.1      # i18n message compilation
colorlog             # Colored logging
jip >= 0.9.16        # Java package management (for Jython)
jupyter              # Interactive notebooks
lxml                 # XML/XSLT processing
notebook >= 6.5.4    # Jupyter notebook interface
pip-tools >= 6.13.0  # Dependency management
requests >= 2.28.2   # HTTP library
restview             # ReStructuredText viewer
tox >= 4.4.11        # Multi-environment testing
urllib3 >= 1.26.15   # HTTP client
wheel >= 0.40.0      # Binary package building
zc.buildout >= 3.0.1 # Build environment
zest.releaser        # Release automation
```

These are compiled into a comprehensive dependency file [requirements/dev.txt:1-456]() containing 100+ packages with precise version pins.

**Sources:** [requirements/dev.in:1-15](), [requirements/dev.txt:1-456]()

### Platform-Specific Installation

#### Jython Installation

For Jython 2.7, the interpreter must be installed separately. The [Makefile:139-145]() provides automation:

```bash
make install-jython
```

This target [Makefile:139-145]():
1. Removes existing installation: `rm -rf parts/jython2.7`
2. Downloads Jython installer via `jip`: `jip install org.python:jython-installer:2.7.1`
3. Installs to `parts/jython2.7`: `java -jar ... -s -d $(PWD)/parts/jython2.7`

The Jython basepython is then configured in [tox.ini:24]():
```ini
basepython = {toxinidir}/parts/jython2.7/bin/jython
```

**Sources:** [Makefile:139-145](), [tox.ini:24]()

#### PyPy Installation

PyPy environments are handled through standard tox configuration [tox.ini:19-21]() with the same dependency set as CPython:

```ini
[testenv:pypy]
deps =
    -r{toxinidir}/requirements/test.txt
```

**Sources:** [tox.ini:19-21]()

## Multi-Environment Testing with Tox

The tox configuration [tox.ini:1-45]() defines test environments for all supported platforms:

```mermaid
graph TB
    subgraph "Tox Environments"
        tox["tox<br/>min_version: 4.4.11"]
        
        subgraph "Python 2"
            py27["py27<br/>CPython 2.7"]
            jy27["jy27<br/>Jython 2.7"]
            pypy["pypy<br/>PyPy 2.x"]
        end
        
        subgraph "Python 3"
            py35["py35<br/>CPython 3.5"]
            py36["py36<br/>CPython 3.6"]
            py37["py37<br/>CPython 3.7"]
            py38["py38<br/>CPython 3.8"]
            pypy3["pypy3<br/>PyPy 3.x"]
        end
        
        subgraph "Quality"
            docs["docs<br/>Sphinx Documentation"]
            lint["lint<br/>Code Quality"]
        end
    end
    
    subgraph "Test Commands"
        unittest["unittest discover"]
        clitest["clitest CLI Tests"]
        coverage["coverage --parallel"]
    end
    
    subgraph "Lint Commands"
        checkman["check-manifest"]
        pyroma["pyroma"]
        flake8["flake8"]
    end
    
    tox --> py27
    tox --> py35
    tox --> py36
    tox --> py37
    tox --> py38
    tox --> jy27
    tox --> pypy
    tox --> pypy3
    tox --> docs
    tox --> lint
    
    py27 --> unittest
    py27 --> clitest
    py27 --> coverage
    
    lint --> checkman
    lint --> pyroma
    lint --> flake8
```

Each test environment [tox.ini:5-17]() executes:

1. **Unit tests**: [tox.ini:12]()
   ```bash
   coverage run --rcfile={toxinidir}/.coveragerc --parallel -m unittest discover {toxinidir}/tests
   ```

2. **CLI tests**: [tox.ini:14]()
   ```bash
   env LANG=C {toxinidir}/bin/clitest --prefix 3 {toxinidir}/tests/cli_tests/...
   ```

The lint environment [tox.ini:37-44]() runs code quality checks:
- `check-manifest`: Validates MANIFEST.in completeness
- `pyroma`: Checks package metadata quality
- `flake8 pyhwp`: Python code style checking

**Sources:** [tox.ini:1-45](), [tox.ini:5-17](), [tox.ini:37-44]()

## Dependency Management with pip-tools

The project uses `pip-tools` for reproducible dependency management, maintaining separate input (`.in`) and output (`.txt`) files:

### Dependency File Structure

| Input File | Output File | Purpose |
|------------|-------------|---------|
| [requirements.in]() | [requirements.txt]() | Runtime dependencies only |
| [requirements/test.in]() | [requirements/test.txt]() | Runtime + test dependencies |
| [requirements/lint.in]() | [requirements/lint.txt]() | Linting tools |
| [requirements/docs.in]() | [requirements/docs.txt]() | Documentation building |
| [requirements/dev.in]() | [requirements/dev.txt]() | All development dependencies |

### Compilation Process

The [Makefile:70-83]() defines compilation rules using `pip-compile`:

```make
requirements.txt: $(REQUIREMENTS_IN)
    $(VENV) pip-compile $(FIND_LINKS) $(PIP_NO_INDEX) $(pip-compile-options) -o $@ $^
```

Each `.txt` file is generated by:
1. Reading the corresponding `.in` file(s)
2. Resolving all transitive dependencies
3. Pinning exact versions
4. Writing the result with a header documenting the command used

For example, [requirements/dev.txt:1-6]() shows:
```
# This file is autogenerated by pip-compile with Python 3.9
# by the following command:
#
#    pip-compile --output-file=requirements/dev.txt requirements.in requirements/dev.in requirements/docs.in requirements/lint.in requirements/test.in
```

**Sources:** [Makefile:70-83](), [requirements/dev.txt:1-6]()

### Offline Installation

The Makefile supports offline installation for environments without internet access [Makefile:46-50]():

```make
offline?=0
ifeq (1,$(offline))
PIP_NO_INDEX:=--no-index
endif
```

Usage:
```bash
make offline=1 update-requirements FIND_LINKS="file:///path/to/packages"
```

**Sources:** [Makefile:46-52]()

## Installation Verification

After installation, verify the setup by checking available commands:

### Command-Line Tools

All six entry points should be available:

```bash
hwp5spec --help      # Binary specification tool
hwp5proc --help      # Main processing tool
hwp5odt --help       # OpenDocument converter
hwp5html --help      # HTML converter
hwp5txt --help       # Text extractor
hwp5view --help      # Document viewer (requires WebKitGTK+)
```

These map to Python modules as defined in [setup.py:181-188]():

| Command | Module Entry Point |
|---------|-------------------|
| `hwp5spec` | `hwp5.binspec:main` |
| `hwp5proc` | `hwp5.hwp5proc:main` |
| `hwp5odt` | `hwp5.hwp5odt:main` |
| `hwp5txt` | `hwp5.hwp5txt:main` |
| `hwp5html` | `hwp5.hwp5html:main` |
| `hwp5view` | `hwp5.hwp5view:main` |

**Sources:** [setup.py:181-188]()

### Python Package Import

Verify the core library is importable:

```python
import hwp5
import hwp5.storage
import hwp5.binmodel
import hwp5.xmlmodel
```

The package structure is defined in [setup.py:147-156]():

```python
packages=[
    'hwp5',
    'hwp5.binmodel',
    'hwp5.binmodel.controls',
    'hwp5.plat',
    'hwp5.plat._uno',
    'hwp5.proc',
    'hwp5.storage',
    'hwp5.transforms',
]
```

**Sources:** [setup.py:147-156]()

### Running Tests

To verify installation completeness, run the test suite:

```bash
# Run all tests with tox
tox

# Run specific environment
tox -e py38

# Run tests for current Python
python -m unittest discover tests/
```

The test configuration is defined in [tox.ini:5-17]() and Travis CI configuration in [.travis.yml:1-53]().

**Sources:** [tox.ini:5-17](), [.travis.yml:1-53]()

## Package Metadata

The package is configured with comprehensive metadata in [setup.py:119-192]():

| Metadata | Value |
|----------|-------|
| Name | `pyhwp` |
| Version | Read from [VERSION.txt]() via [setup.py:63-66]() |
| Description | `hwp file format parser` |
| Author | mete0r |
| License | GNU Affero General Public License v3 or later (AGPLv3+) |
| URL | https://github.com/mete0r/pyhwp |
| Package Directory | `src/` ([setup.py:158-160]()) |

The package is marked as **not zip-safe** [setup.py:178]() due to bundled data files including:
- XSLT stylesheets: `xsl/*.xsl`
- RelaxNG schemas: `odf-relaxng/*.rng`
- Message catalogs: `locale/*/*/*.mo`

These are specified in [setup.py:162-172]().

**Sources:** [setup.py:119-192](), [setup.py:162-172]()

## Troubleshooting

### Common Issues

**Issue: ImportError for cryptography/lxml on Jython**
- **Cause**: These are native extensions excluded for Jython
- **Solution**: Ensure using conditional imports or Jython-compatible alternatives

**Issue: xsltproc command not found**
- **Cause**: System dependency missing
- **Solution**: Install libxml2-utils package:
  ```bash
  # Ubuntu/Debian
  sudo apt-get install libxml2-utils xsltproc
  
  # macOS
  brew install libxml2
  ```

**Issue: Message catalog compilation fails**
- **Cause**: babel not installed
- **Solution**: Ensure babel is in setup_requires [setup.py:143-145]()

For additional troubleshooting, see [Troubleshooting Guide](#9.4).

**Sources:** [setup.py:143-145](), [.travis.yml:38-39]()

---

# Page: Quick Start Guide

# Quick Start Guide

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
- [misc/test-cli.in](misc/test-cli.in)
- [misc/test-cli.py](misc/test-cli.py)

</details>



## Purpose and Scope

This guide walks through the most common pyhwp operations for working with HWP v5 files. It provides practical examples for inspecting file metadata, converting documents to other formats, and extracting content. These examples assume you have already installed pyhwp according to the instructions in [Installation](#2.1).

For detailed documentation on all available commands and options, see [hwp5proc - Document Processing](#4.1) and [Document Converters](#4.2).

## Prerequisites

Before proceeding, ensure:
- pyhwp is installed and available in your PATH
- You have one or more `.hwp` files to work with
- For conversion commands, external tools (`xsltproc`, `xmllint`) may be required for optimal functionality

You can verify installation by checking the version:

```bash
hwp5proc --version
```

Sources: [README:15-22]()

## Basic File Inspection

### Checking File Format Version

The `version` subcommand displays the HWP file format version:

```bash
hwp5proc version sample.hwp
```

This outputs the version information (e.g., `5.0.1.7`) which indicates the specific HWP format revision.

```mermaid
graph LR
    User["User"] --> |"hwp5proc version"| CLI["hwp5proc CLI"]
    CLI --> |"open"| HWP["sample.hwp"]
    HWP --> |"read FileHeader"| Header["FileHeader Stream"]
    Header --> |"extract version"| Output["5.0.1.7"]
```

**File Inspection Flow**

Sources: [docs/hwp5proc.rst:13-23](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:47-53]()

### Viewing File Header and Metadata

The `header` subcommand displays the FileHeader structure:

```bash
hwp5proc header sample.hwp
```

Output includes flags such as:
- `compressed`: Whether internal streams are compressed
- `password`: Whether the file is password-protected
- `drm`: Whether DRM is applied
- `signature`: File signature validation

For document properties and summary information:

```bash
hwp5proc summaryinfo sample.hwp
```

This displays metadata like title, author, creation date, and modification date.

| Command | Purpose | Key Information |
|---------|---------|-----------------|
| `version` | File format version | HWP specification compliance |
| `header` | FileHeader flags | Compression, security, DRM status |
| `summaryinfo` | Document properties | Title, author, dates, statistics |

Sources: [docs/hwp5proc.rst:25-46](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:70-88]()

### Listing Internal Streams

HWP files use the OLE compound document format with multiple internal streams. List them using:

```bash
hwp5proc ls sample.hwp
```

Common streams include:
- `FileHeader`: File header information
- `DocInfo`: Document information and styles
- `BodyText/Section0`, `Section1`, etc.: Document content by section
- `BinData/BIN0001.jpg`, etc.: Embedded binary resources (images, fonts)
- `PrvText`: Preview text

To include virtual streams (decompressed and transformed views):

```bash
hwp5proc ls --vstreams sample.hwp
```

Virtual streams provide convenient access to:
- `PrvText.utf8`: Preview text in UTF-8 encoding
- `FileHeader.txt`: Human-readable header information

Sources: [docs/hwp5proc.rst:49-96]()

## Document Conversion

pyhwp provides experimental converters for transforming HWP documents to open formats. These conversions use XSLT internally.

### Converting to OpenDocument Format (ODT)

The `hwp5odt` command converts HWP files to ODT format compatible with LibreOffice and OpenOffice:

```bash
hwp5odt sample.hwp
```

This creates `sample.odt` in the current directory. The conversion process:

```mermaid
graph LR
    HWP["sample.hwp"] --> |"hwp5proc xml"| XML["Intermediate XML"]
    XML --> |"XSLT Transform"| ODTXML["ODT Content XML"]
    ODTXML --> |"Package"| ODT["sample.odt"]
    
    XSLT["odt-content.xsl<br/>odt-styles.xsl"] -.->|"stylesheets"| ODTXML
```

**ODT Conversion Pipeline**

For a flat ODT file (single XML document):

```bash
hwp5odt --document sample.hwp -o sample.fodt
```

To extract only specific components:

```bash
# Content only
hwp5odt --content sample.hwp -o content.xml

# Styles only
hwp5odt --styles sample.hwp -o styles.xml
```

Sources: [docs/hwp5proc.rst:208-230](), [docs/translated/ko/LC_MESSAGES/converters.po:96-121](), [CHANGES:109-110]()

### Converting to HTML

The `hwp5html` command generates HTML/XHTML output:

```bash
hwp5html sample.hwp
```

This creates `sample.xhtml` with embedded CSS styling for layout and formatting.

### Extracting Plain Text

For simple text extraction without formatting:

```bash
hwp5txt sample.hwp
```

This creates `sample.txt` containing the document's text content. Note that all formatting, images, and layout information are discarded.

| Converter | Output Format | Preserves Formatting | Use Case |
|-----------|---------------|---------------------|----------|
| `hwp5odt` | ODT/FODT | Yes | Editing in LibreOffice |
| `hwp5html` | XHTML+CSS | Partial | Web display |
| `hwp5txt` | Plain text | No | Text extraction, indexing |

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:122-141](), [README:10]()

## Content Extraction

### Extracting Individual Streams

Use the `cat` subcommand to extract specific streams to stdout:

```bash
# Extract an embedded image
hwp5proc cat sample.hwp BinData/BIN0002.jpg > image.jpg

# Extract preview text and convert encoding
hwp5proc cat sample.hwp PrvText | iconv -f utf-16le -t utf-8

# Extract using virtual stream for automatic encoding
hwp5proc cat --vstreams sample.hwp PrvText.utf8
```

The `cat` command is useful for:
- Extracting embedded media files
- Accessing raw binary data
- Piping content to other Unix tools

Sources: [docs/hwp5proc.rst:60-96]()

### Unpacking All Streams

To extract all streams to a directory:

```bash
hwp5proc unpack sample.hwp
```

This creates a directory named `sample-5017/` (based on the filename) containing all internal streams in their original structure:

```
sample-5017/
├── FileHeader
├── DocInfo
├── BodyText/
│   ├── Section0
│   └── Section1
└── BinData/
    ├── BIN0001.png
    └── BIN0002.jpg
```

With virtual streams:

```bash
hwp5proc unpack --vstreams sample.hwp
```

This includes additional transformed streams like `PrvText.utf8` and `FileHeader.txt`.

Sources: [docs/hwp5proc.rst:98-118]()

## Structural Analysis

### Viewing Record Structure

For deeper inspection, view the internal record structure:

```bash
hwp5proc records sample.hwp DocInfo
```

This displays the tagged record structure of the `DocInfo` stream. To limit output:

```bash
hwp5proc records sample.hwp DocInfo --range=0-2
```

```mermaid
graph TD
    Stream["DocInfo Stream"] --> Decompress["Decompress<br/>if compressed"]
    Decompress --> Parse["Parse Record<br/>Structure"]
    Parse --> Record1["Record 0:<br/>HWPTAG_DOCUMENT_PROPERTIES"]
    Parse --> Record2["Record 1:<br/>HWPTAG_ID_MAPPINGS"]
    Parse --> Record3["Record 2:<br/>HWPTAG_BIN_DATA"]
    
    Parse --> RecordN["..."]
```

**Record Parsing Process**

### Viewing Parsed Models

The `models` subcommand shows parsed binary models with semantic structure:

```bash
hwp5proc models sample.hwp DocInfo
hwp5proc models sample.hwp BodyText/Section0
```

Simplified output format:

```bash
hwp5proc models --simple sample.hwp bodytext/0
```

This hierarchy represents the document's logical structure (sections, paragraphs, text runs, formatting).

Sources: [docs/hwp5proc.rst:119-185](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:155-184]()

## Workflow Examples

### Complete Document Workflow

```mermaid
graph TB
    Start["Receive HWP File"] --> Check["hwp5proc version<br/>hwp5proc header"]
    Check --> Decide{"Conversion<br/>Needed?"}
    
    Decide -->|"Yes"| Convert["hwp5odt sample.hwp"]
    Convert --> Edit["Edit in<br/>LibreOffice"]
    
    Decide -->|"Text Only"| Extract["hwp5txt sample.hwp"]
    Extract --> Process["Process<br/>Text"]
    
    Decide -->|"Analysis"| Inspect["hwp5proc records<br/>hwp5proc models"]
    Inspect --> Analyze["Analyze<br/>Structure"]
```

**Typical Usage Workflow**

### Command Composition

pyhwp commands follow Unix philosophy and can be composed:

```bash
# Extract and validate an embedded image
hwp5proc cat sample.hwp BinData/BIN0002.jpg | file -

# Convert to XML and transform with custom XSLT
hwp5proc xml sample.hwp | xsltproc custom.xsl -

# Find all paragraphs
hwp5proc find --model=Paragraph sample.hwp
```

Sources: [docs/hwp5proc.rst:186-207]()

## Next Steps

After familiarizing yourself with these basic operations:

- Explore all `hwp5proc` subcommands in detail: [hwp5proc - Document Processing](#4.1)
- Learn about the conversion system architecture: [XSLT Conversion System](#5)
- Understand the HWP file format structure: [HWP File Format](#3.1)
- For programmatic access, see the API reference: [API Reference](#8)

## Common Command Reference

| Task | Command |
|------|---------|
| Check version | `hwp5proc version sample.hwp` |
| View metadata | `hwp5proc summaryinfo sample.hwp` |
| List streams | `hwp5proc ls sample.hwp` |
| Convert to ODT | `hwp5odt sample.hwp` |
| Convert to HTML | `hwp5html sample.hwp` |
| Extract text | `hwp5txt sample.hwp` |
| Extract stream | `hwp5proc cat sample.hwp StreamName` |
| Unpack all | `hwp5proc unpack sample.hwp` |
| View records | `hwp5proc records sample.hwp DocInfo` |
| View models | `hwp5proc models sample.hwp DocInfo` |

Sources: [docs/hwp5proc.rst:1-253](), [README:1-74]()

---

# Page: Core Library Architecture

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [classifiers.txt](classifiers.txt)
- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [ez_setup.py](ez_setup.py)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the internal architecture of the `hwp5` core library package, explaining how its components are organized and how they work together to parse and process HWP v5 files. This page provides an architectural overview of the core library itself.

For details about the HWP file format structure, see [HWP File Format](#3.1). For the step-by-step data processing flow, see [Parsing Pipeline](#3.2). For information about command-line tools built on this library, see [Command-Line Tools](#4).

## Package Structure

The `hwp5` package is organized into several sub-packages and modules, each with distinct responsibilities:

```mermaid
graph TD
    hwp5["hwp5<br/>(main package)"]
    
    hwp5 --> filestructure["filestructure<br/>(file access)"]
    hwp5 --> recordstream["recordstream<br/>(record parsing)"]
    hwp5 --> tagids["tagids<br/>(tag identifiers)"]
    hwp5 --> dataio["dataio<br/>(I/O primitives)"]
    hwp5 --> utils["utils<br/>(utilities)"]
    
    hwp5 --> binmodel["binmodel/<br/>(binary models)"]
    binmodel --> controls["binmodel/controls/<br/>(control structures)"]
    
    hwp5 --> xmlmodel_pkg["xmlmodel<br/>(XML models)"]
    hwp5 --> xmlformat["xmlformat<br/>(XML formatting)"]
    hwp5 --> treeop["treeop<br/>(tree operations)"]
    
    hwp5 --> storage_pkg["storage/<br/>(storage layer)"]
    
    hwp5 --> transforms["transforms/<br/>(XSLT resources)"]
    
    hwp5 --> plat["plat/<br/>(platform integration)"]
    plat --> uno["plat/_uno/<br/>(UNO bridge)"]
    
    hwp5 --> proc["proc/<br/>(processing tools)"]
```

**Sources:** [setup.py:147-156](), [docs/hwp5.rst:4-62]()

## Layered Architecture

The core library implements a four-layer parsing architecture that progressively transforms HWP binary data into structured models:

```mermaid
graph TB
    subgraph Layer1["Layer 1: Storage Access"]
        olefile["olefile library<br/>(external)"]
        storage["hwp5.storage<br/>(storage abstraction)"]
        filestructure["hwp5.filestructure<br/>(HWP file structure)"]
    end
    
    subgraph Layer2["Layer 2: Decompression"]
        compressed["compressed streams<br/>(zlib -15 wbits)"]
        rawstream["raw byte streams"]
    end
    
    subgraph Layer3["Layer 3: Record Structure"]
        recordstream["hwp5.recordstream<br/>(record parser)"]
        tagids["hwp5.tagids<br/>(HWPTAG_* constants)"]
        dataio["hwp5.dataio<br/>(data I/O)"]
    end
    
    subgraph Layer4["Layer 4: Models"]
        binmodel["hwp5.binmodel<br/>(binary models)"]
        xmlmodel["hwp5.xmlmodel<br/>(XML models)"]
        xmlformat["hwp5.xmlformat<br/>(XML output)"]
        treeop["hwp5.treeop<br/>(tree manipulation)"]
    end
    
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
```

**Sources:** [docs/hwp5.rst:4-62]()

## Core Modules

### File Structure and Storage

| Module | Purpose | Key Classes/Functions |
|--------|---------|---------------------|
| `hwp5.filestructure` | Provides high-level access to HWP file structure | `Hwp5File` class for file access |
| `hwp5.storage` | Abstracts OLE compound file storage | Storage layer interfaces |

The `filestructure` module is the entry point for opening HWP files. It wraps the storage layer to provide convenient access to internal streams like `FileHeader`, `DocInfo`, `BodyText`, and `BinData`.

**Sources:** [docs/hwp5.rst:4-7](), [setup.py:154]()

### Record Parsing

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `hwp5.recordstream` | Parses the record structure from decompressed streams | Record iteration and parsing |
| `hwp5.tagids` | Defines tag ID constants | `HWPTAG_*` constants for record types |
| `hwp5.dataio` | Provides low-level data I/O operations | Struct reading/writing primitives |

The `recordstream` module reads tagged records from decompressed streams. Each record has a tag ID (from `tagids`), size, and payload. The `dataio` module handles reading typed data from byte streams.

**Sources:** [docs/hwp5.rst:9-12,34-37,39-42]()

### Binary Models

```mermaid
graph LR
    recordstream["recordstream<br/>(tag+size+payload)"]
    binmodel["binmodel<br/>(struct definitions)"]
    controls["binmodel/controls<br/>(control models)"]
    
    recordstream --> binmodel
    binmodel --> controls
    
    binmodel --> |"parse"| instances["Model Instances<br/>(Python objects)"]
```

The `hwp5.binmodel` package defines Python classes that correspond to HWP binary data structures. It includes:

- **binmodel**: Core model definitions and parsing logic
- **binmodel/controls**: Specialized models for control structures (e.g., tables, images, text boxes)

Binary models use type annotations (via `bintype`) to declaratively specify field types, sizes, and parsing rules.

**Sources:** [docs/hwp5.rst:14-17](), [setup.py:149-150]()

### XML Models

```mermaid
graph LR
    binmodel_instances["Binary Model<br/>Instances"]
    xmlmodel["hwp5.xmlmodel<br/>(event generation)"]
    xmlformat["hwp5.xmlformat<br/>(SAX formatting)"]
    treeop["hwp5.treeop<br/>(tree manipulation)"]
    
    binmodel_instances --> xmlmodel
    xmlmodel --> xmlformat
    xmlmodel --> treeop
    
    xmlformat --> xml_output["XML Output<br/>(bytes/text)"]
    treeop --> xml_trees["XML Trees<br/>(lxml)"]
```

The XML modeling layer converts binary models to XML representations:

- **xmlmodel**: Generates SAX-like events from binary models
- **xmlformat**: Formats events into XML text
- **treeop**: Provides utilities for XML tree construction and manipulation

This layer enables XSLT-based transformations for document conversion.

**Sources:** [docs/hwp5.rst:19-27,54-57]()

## Data Flow

The following diagram shows how data flows through the architecture when processing an HWP file:

```mermaid
graph TD
    hwp_file["HWP v5 File<br/>(OLE compound)"]
    
    hwp_file --> filestructure["hwp5.filestructure<br/>Hwp5File class"]
    
    filestructure --> streams["Internal Streams<br/>FileHeader, DocInfo, BodyText"]
    
    streams --> decompress["Decompression<br/>(zlib wbits=-15)"]
    
    decompress --> recordstream["hwp5.recordstream<br/>Record iteration"]
    
    recordstream --> records["Tagged Records<br/>HWPTAG_* + payload"]
    
    records --> choice{Processing Path}
    
    choice --> |"Binary"| binmodel["hwp5.binmodel<br/>Model parsing"]
    choice --> |"XML"| xmlmodel["hwp5.xmlmodel<br/>Event generation"]
    
    binmodel --> python_objects["Python Objects<br/>(structured data)"]
    
    xmlmodel --> xml_events["SAX Events"]
    
    xml_events --> xmlformat["hwp5.xmlformat<br/>XML serialization"]
    
    xmlformat --> xml_doc["XML Document"]
    
    xml_doc --> xslt["XSLT Transform<br/>(hwp5.transforms)"]
    
    xslt --> output["Output Formats<br/>ODT, HTML, TXT"]
```

**Sources:** [docs/hwp5.rst:1-62](), [setup.py:147-156]()

## Component Interactions

The following table summarizes how the major components interact:

| Component | Depends On | Consumed By | Primary Role |
|-----------|-----------|-------------|--------------|
| `filestructure` | `storage` | User code, proc tools | HWP file access |
| `storage` | `olefile` | `filestructure` | OLE abstraction |
| `recordstream` | `dataio`, `tagids` | `binmodel`, `xmlmodel` | Record parsing |
| `dataio` | Standard library | `recordstream`, `binmodel` | Binary I/O |
| `tagids` | None | `recordstream`, `binmodel` | Tag constants |
| `binmodel` | `recordstream`, `dataio` | User code, proc tools | Structure parsing |
| `xmlmodel` | `binmodel` | Converters | XML generation |
| `xmlformat` | `xmlmodel` | Converters | XML serialization |
| `treeop` | `lxml` | `xmlmodel`, converters | Tree utilities |
| `transforms` | None | Converters | XSLT resources |

**Sources:** [docs/hwp5.rst:1-62](), [setup.py:147-156]()

## Platform Integration

```mermaid
graph LR
    plat["hwp5.plat<br/>(platform module)"]
    uno["hwp5.plat._uno<br/>(UNO bridge)"]
    
    plat --> uno
    
    uno --> libreoffice["LibreOffice<br/>via UNO"]
```

The `hwp5.plat` package provides platform-specific integrations:

- **plat**: Platform detection and abstraction
- **plat/_uno**: Bridge to LibreOffice/OpenOffice via Universal Network Objects (UNO)

These modules enable the LibreOffice extension functionality.

**Sources:** [docs/hwp5.rst:44-47](), [setup.py:151-152]()

## Processing Tools

The `hwp5.proc` package contains implementation code for command-line processing tools:

```mermaid
graph TD
    proc["hwp5.proc<br/>(processing implementations)"]
    
    proc --> hwp5proc["hwp5proc CLI<br/>(analysis tool)"]
    proc --> converters["Conversion Tools<br/>hwp5odt, hwp5html, hwp5txt"]
    proc --> viewer["hwp5view<br/>(document viewer)"]
```

While the main command-line entry points are defined in [setup.py:180-189](), the actual implementation logic resides in the `proc` package.

**Sources:** [setup.py:153,180-189]()

## Design Principles

The architecture follows these key principles:

1. **Layered Processing**: Each layer builds on the previous layer, enabling progressive refinement of data
2. **Separation of Concerns**: Storage, parsing, modeling, and output are cleanly separated
3. **Multiple Output Paths**: Binary models and XML models serve different use cases
4. **Extensibility**: Platform-specific code is isolated in `plat`, and control structures are in separate sub-packages

For detailed information about each layer:
- Storage and file access: see [Storage Layer](#3.5)
- Decompression: see [Compression Handling](#3.6)
- Record parsing: see [Parsing Pipeline](#3.2)
- Binary structures: see [Binary Models](#3.3)
- XML generation: see [XML Models and Tree Operations](#3.4)

**Sources:** [setup.py:147-156](), [docs/hwp5.rst:1-62]()

---

# Page: HWP File Format

# HWP File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [samples/sample-5017-pics.hwp](samples/sample-5017-pics.hwp)
- [samples/sample-5017.hwp](samples/sample-5017.hwp)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



## Purpose and Scope

This document describes the internal structure of HWP v5 document files, including the OLE compound file container format, standard streams, record-based binary format, and compression scheme. This information is essential for understanding how pyhwp parses and processes HWP documents at the lowest level.

For information about the parsing pipeline that processes this format, see [Parsing Pipeline](#3.2). For implementation details of the storage abstraction layer, see [Storage Layer](#3.5). For compression handling specifics, see [Compression Handling](#3.6).

---

## File Format Overview

HWP v5 files use the Microsoft OLE2 compound file format as a container, similar to older Microsoft Office formats. The format consists of multiple named streams organized in a directory structure, where each stream contains either metadata or compressed document content structured as tagged records.

**Format Architecture**

```mermaid
graph TB
    subgraph "Physical File Structure"
        OLE["OLE2 Compound File<br/>(CFB Format)"]
    end
    
    subgraph "Logical Stream Organization"
        ROOT["Root Entry<br/>(Directory)"]
        FH["FileHeader Stream<br/>(Metadata)"]
        DI["DocInfo Stream<br/>(Document Properties)"]
        BT["BodyText Stream<br/>(Sections Directory)"]
        SEC["Section0, Section1, ...<br/>(Content Streams)"]
        BD["BinData Stream<br/>(Embedded Objects)"]
        SCRIPTS["Scripts Stream<br/>(Macros)"]
    end
    
    subgraph "Content Format"
        RECORDS["Tagged Records<br/>(tag + size + payload)"]
        COMPRESSED["Zlib Compressed<br/>(wbits=-15)"]
    end
    
    OLE --> ROOT
    ROOT --> FH
    ROOT --> DI
    ROOT --> BT
    ROOT --> SEC
    ROOT --> BD
    ROOT --> SCRIPTS
    
    FH --> RECORDS
    DI --> COMPRESSED
    SEC --> COMPRESSED
    COMPRESSED --> RECORDS
    
    style OLE fill:#e1f5ff
    style RECORDS fill:#fff4e1
    style COMPRESSED fill:#ffe1e1
```

Sources: [samples/sample-5017.hwp:1-32](), [samples/tabdef.hwp:1-32](), [samples/textbox.hwp:1-32]()

---

## OLE Compound File Structure

HWP v5 files begin with the OLE2 compound file signature and use the Compound File Binary (CFB) format, also known as OLE Structured Storage. This provides a file-system-like structure within a single binary file.

### File Signature

```
Offset  Value (hex)         Description
------  ------------------  -----------
0x00    D0 CF 11 E0 A1 B1   OLE2 signature
0x06    1A E1              
```

The pyhwp library uses the `olefile` Python package to parse this container format.

### Stream Directory Structure

```mermaid
graph TD
    Root["Root Entry"]
    
    Root --> FileHeader["FileHeader<br/>(uncompressed)"]
    Root --> DocInfo["DocInfo<br/>(compressed)"]
    Root --> BodyText["BodyText<br/>(directory)"]
    Root --> BinData["BinData<br/>(directory)"]
    Root --> Scripts["Scripts<br/>(directory)"]
    Root --> PreviewText["PrvText<br/>(optional)"]
    Root --> PreviewImage["PrvImage<br/>(optional)"]
    Root --> Summary["HwpSummaryInformation<br/>(optional)"]
    Root --> DocOptions["DocOptions<br/>(optional)"]
    
    BodyText --> Section0["Section0<br/>(compressed)"]
    BodyText --> Section1["Section1<br/>(compressed)"]
    BodyText --> SectionN["Section2, ...<br/>(compressed)"]
    
    BinData --> BinItems["BIN0002.jpg<br/>BIN0002.png<br/>...<br/>(embedded files)"]
    
    Scripts --> JSVer["JSScriptVersion"]
    Scripts --> DefaultJS["DefaultJScript"]
    
    style FileHeader fill:#e1f5ff
    style DocInfo fill:#ffe1e1
    style Section0 fill:#ffe1e1
    style Section1 fill:#ffe1e1
    style SectionN fill:#ffe1e1
```

Sources: [samples/sample-5017.hwp:1-200](), [samples/tabdef.hwp:1-150](), [samples/textbox.hwp:1-150]()

---

## Standard Streams

### FileHeader Stream

The `FileHeader` stream is **uncompressed** and contains file format metadata. It is always present and must be the first stream parsed.

| Field | Size | Description |
|-------|------|-------------|
| Signature | 32 bytes | "HWP Document File" (padded with nulls) |
| Version | 4 bytes | Format version (e.g., 5.0.0.7, 5.0.1.7, 5.0.2.5) |
| Flags | 4 bytes | Feature flags (compressed, password-protected, etc.) |
| Reserved | Variable | Additional metadata fields |

The signature string is visible in the samples at various offsets:

```
"HWP Document File\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
```

Sources: [samples/sample-5017.hwp:20-30](), [samples/tabdef.hwp:20-30]()

### DocInfo Stream

The `DocInfo` stream is **compressed** and contains document-level properties and resources:

- Font definitions (`HWPTAG_FACE_NAME`)
- Style definitions (`HWPTAG_STYLE`)
- Character shapes (`HWPTAG_CHAR_SHAPE`)
- Tab definitions (`HWPTAG_TAB_DEF`)
- Paragraph shapes (`HWPTAG_PARA_SHAPE`)
- Border definitions (`HWPTAG_BORDER_FILL`)
- Document properties

All records in this stream follow the standard record format.

Sources: [samples/match-field-start-end.dat:1-82]()

### BodyText Directory

`BodyText` is a **directory** (not a stream), containing numbered section streams:

- `Section0` - First section content (compressed)
- `Section1` - Second section content (compressed)
- `Section2`, `Section3`, ... - Additional sections (compressed)

Each section stream contains the actual document content structured as tagged records.

Sources: [samples/sample-5017.hwp:1-50](), [samples/textbox.hwp:1-50]()

### BinData Directory

`BinData` is a **directory** containing embedded binary objects:

- Image files: `BIN0002.jpg`, `BIN0002.png`, etc.
- OLE objects
- Other embedded resources

Filenames follow the pattern `BIN####.ext` where `####` is a zero-padded number.

Sources: [samples/sample-5017.hwp:1-200]()

---

## Record Structure

All document content and metadata in HWP files is stored as **tagged records**. Each record consists of a header followed by a variable-length payload.

### Record Header Format

```
Offset  Size    Type      Description
------  ------  --------  -----------
0x00    4       uint32    Tag (combined tag ID and level)
0x04    4       uint32    Size (payload size in bytes)
0x08    N       bytes     Payload (N = Size)
```

### Tag Encoding

The 4-byte tag field encodes both the record type ID and nesting level:

```
Bits 0-9:   Tag ID (10 bits, 0-1023)
Bits 10-19: Level (10 bits, nesting depth)
Bits 20-31: Reserved (12 bits)
```

### Common Tag IDs

```mermaid
graph LR
    subgraph "Paragraph Records"
        TAG66["HWPTAG_PARA_HEADER<br/>Tag ID: 66<br/>Header for paragraph"]
        TAG67["HWPTAG_PARA_TEXT<br/>Tag ID: 67<br/>Text content"]
        TAG68["HWPTAG_PARA_CHAR_SHAPE<br/>Tag ID: 68<br/>Character formatting"]
        TAG69["HWPTAG_PARA_LINE_SEG<br/>Tag ID: 69<br/>Line layout"]
    end
    
    subgraph "Control Records"
        TAG71["HWPTAG_CTRL_HEADER<br/>Tag ID: 71<br/>Control object header"]
        TAG99["HWPTAG_FIELD_START<br/>Field begin marker"]
        TAG100["HWPTAG_FIELD_END<br/>Field end marker"]
    end
    
    subgraph "Document Info Records"
        TAG10["HWPTAG_FACE_NAME<br/>Font definition"]
        TAG14["HWPTAG_CHAR_SHAPE<br/>Character style"]
        TAG15["HWPTAG_TAB_DEF<br/>Tab stop definition"]
        TAG16["HWPTAG_PARA_SHAPE<br/>Paragraph style"]
    end
    
    style TAG66 fill:#e1f5ff
    style TAG67 fill:#e1f5ff
    style TAG68 fill:#e1f5ff
    style TAG69 fill:#e1f5ff
```

Sources: [samples/match-field-start-end.dat:1-82]()

### Example Record from Sample

From `match-field-start-end.dat`, a `HWPTAG_PARA_HEADER` record:

```python
{
  'level': 2,
  'seqno': 196,
  'tagid': 66,
  'tagname': 'HWPTAG_PARA_HEADER',
  'payload': b'\x1c\x00\x00\x00\x18\x00\x00\x00\x04\x00\x00\x00\x01\x00\x00\x00\x01\x00\x00\x00\x00\x80',
  'size': 22
}
```

The payload contains paragraph-specific metadata like text length, line count, and formatting references.

Sources: [samples/match-field-start-end.dat:1-23]()

---

## Compression

Most content streams in HWP files (except `FileHeader`) are compressed using **zlib deflate** with raw mode.

### Compression Parameters

- **Algorithm**: zlib DEFLATE
- **Mode**: Raw deflate (no zlib wrapper)
- **Window bits**: -15 (negative indicates raw mode)
- **Compression level**: Typically default (6)

### Detecting Compressed Streams

The `FileHeader` flags field indicates which streams are compressed. In practice:

- **Compressed**: `DocInfo`, `Section0`, `Section1`, etc.
- **Uncompressed**: `FileHeader`, binary data in `BinData`

### Decompression Code Reference

The decompression is handled by the `compressed` module with the specific parameter `wbits=-15` to handle raw deflate streams without headers.

Sources: High-level architecture diagram (Layer 2: Decompression)

---

## Stream Content Organization

### DocInfo Stream Structure

```mermaid
graph TD
    DocInfo["DocInfo Stream<br/>(compressed)"]
    
    DocInfo --> DOCPROP["Document Properties<br/>HWPTAG_DOCUMENT_PROPERTIES"]
    DocInfo --> IDMAP["ID Mappings<br/>HWPTAG_ID_MAPPINGS"]
    DocInfo --> FONTS["Font Definitions<br/>HWPTAG_FACE_NAME"]
    DocInfo --> STYLES["Styles<br/>HWPTAG_STYLE"]
    DocInfo --> CHARSHAPES["Character Shapes<br/>HWPTAG_CHAR_SHAPE"]
    DocInfo --> TABDEFS["Tab Definitions<br/>HWPTAG_TAB_DEF"]
    DocInfo --> PARASHAPES["Paragraph Shapes<br/>HWPTAG_PARA_SHAPE"]
    DocInfo --> BORDERS["Border/Fill Styles<br/>HWPTAG_BORDER_FILL"]
    DocInfo --> BULLETS["Bullet Definitions<br/>HWPTAG_BULLET"]
    
    style DocInfo fill:#ffe1e1
    style FONTS fill:#fff4e1
    style STYLES fill:#fff4e1
    style CHARSHAPES fill:#fff4e1
```

All style and formatting definitions are stored in `DocInfo` and referenced by ID from section content.

Sources: Architecture overview

### Section Stream Structure

```mermaid
graph TD
    Section["Section Stream<br/>(e.g., Section0)<br/>(compressed)"]
    
    Section --> PARAS["Paragraphs<br/>(multiple)"]
    PARAS --> PARA1["Paragraph 1"]
    PARAS --> PARA2["Paragraph 2"]
    
    PARA1 --> PH1["HWPTAG_PARA_HEADER<br/>Tag 66"]
    PARA1 --> PT1["HWPTAG_PARA_TEXT<br/>Tag 67<br/>(text content)"]
    PARA1 --> PC1["HWPTAG_PARA_CHAR_SHAPE<br/>Tag 68<br/>(formatting refs)"]
    PARA1 --> PL1["HWPTAG_PARA_LINE_SEG<br/>Tag 69<br/>(line layout)"]
    PARA1 --> CTRL["Control Objects<br/>(optional)"]
    
    CTRL --> CTRLHDR["HWPTAG_CTRL_HEADER<br/>Tag 71"]
    CTRL --> CTRLDATA["Control-specific data<br/>(tables, images, etc.)"]
    
    style Section fill:#ffe1e1
    style PH1 fill:#e1f5ff
    style PT1 fill:#e1f5ff
    style PC1 fill:#e1f5ff
    style PL1 fill:#e1f5ff
```

Sources: [samples/match-field-start-end.dat:1-82]()

---

## Version Information

The format version is stored in the `FileHeader` stream as a 4-byte integer with format `MAJOR.MINOR.MICRO.BUILD`:

Common versions observed:
- **5.0.0.7** - HWP 2007
- **5.0.1.7** - HWP 2010
- **5.0.2.5** - HWP 2014
- **5.0.3.x** - HWP 2018+

The version determines available features and record types. Later versions may include additional tag IDs and extended record formats while maintaining backward compatibility.

Sources: [samples/sample-5017.hwp:1-100]()

---

## Record Hierarchy and Nesting

Records can be nested to represent document structure. The `level` field in the tag indicates nesting depth:

```
Level 0: Top-level document structure
Level 1: Sections, page definitions
Level 2: Paragraphs, tables
Level 3: Text runs, inline objects
Level 4+: Nested controls, fields
```

Example hierarchy from `match-field-start-end.dat`:

```python
# Level 2: Paragraph
{'level': 2, 'tagid': 66, 'tagname': 'HWPTAG_PARA_HEADER'}

# Level 3: Paragraph content (nested within paragraph)
{'level': 3, 'tagid': 67, 'tagname': 'HWPTAG_PARA_TEXT'}
{'level': 3, 'tagid': 68, 'tagname': 'HWPTAG_PARA_CHAR_SHAPE'}
{'level': 3, 'tagid': 69, 'tagname': 'HWPTAG_PARA_LINE_SEG'}
{'level': 3, 'tagid': 71, 'tagname': 'HWPTAG_CTRL_HEADER'}
```

Sources: [samples/match-field-start-end.dat:1-82]()

---

## File Format Summary

```mermaid
graph LR
    subgraph "Container"
        OLE["OLE2 CFB<br/>Signature: D0CF11E0"]
    end
    
    subgraph "Streams (Uncompressed)"
        FH["FileHeader<br/>version, flags"]
    end
    
    subgraph "Streams (Compressed)"
        DI["DocInfo<br/>styles, fonts"]
        SEC["Section0-N<br/>content"]
    end
    
    subgraph "Directories"
        BT["BodyText/<br/>(sections)"]
        BD["BinData/<br/>(images, objects)"]
        SC["Scripts/<br/>(macros)"]
    end
    
    subgraph "Record Format"
        REC["tag | size | payload"]
        TAG["10 bits: tag ID<br/>10 bits: level"]
    end
    
    OLE --> FH
    OLE --> DI
    OLE --> BT
    OLE --> BD
    OLE --> SC
    
    BT --> SEC
    
    DI --> REC
    SEC --> REC
    REC --> TAG
    
    style OLE fill:#e1f5ff
    style FH fill:#fff4e1
    style DI fill:#ffe1e1
    style SEC fill:#ffe1e1
```

**Key Characteristics:**

1. **Container**: OLE2 Compound File Binary format
2. **Signature**: "HWP Document File" in `FileHeader`
3. **Compression**: Zlib deflate (wbits=-15) for most streams
4. **Structure**: Tagged records with hierarchical nesting
5. **Separation**: Styles in `DocInfo`, content in `Section*` streams
6. **Embeds**: Binary objects in `BinData` directory

Sources: [samples/sample-5017.hwp:1-200](), [samples/tabdef.hwp:1-200](), [samples/textbox.hwp:1-200]()

---

# Page: Parsing Pipeline

# Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document explains the four-layer parsing pipeline that transforms HWP v5 files from their on-disk OLE compound format into structured data models. The pipeline processes data sequentially through storage access, decompression, record parsing, and model construction layers.

For information about the HWP file format structure itself, see [HWP File Format](#3.1). For detailed information about the binary model system, see [Binary Models](#3.3). For XML transformation, see [XML Models and Tree Operations](#3.4). For storage implementation details, see [Storage Layer](#3.5), and for decompression specifics, see [Compression Handling](#3.6).

## Four-Layer Architecture

The parsing pipeline implements a clear separation of concerns across four distinct processing layers. Each layer receives input from the previous layer and transforms it for the next layer. This design allows components to be tested independently and supports both low-level inspection tools (`hwp5proc`) and high-level conversion tools (`hwp5odt`, `hwp5html`).

```mermaid
graph TD
    Input["HWP v5 File<br/>(OLE Compound)"]
    
    Layer1["Layer 1: Storage Access<br/>olefile library"]
    Streams["Named Streams<br/>FileHeader, DocInfo,<br/>BodyText, BinData"]
    
    Layer2["Layer 2: Decompression<br/>compressed.py"]
    Raw["Raw Record Bytes<br/>(uncompressed)"]
    
    Layer3["Layer 3: Record Parsing<br/>recordstream module"]
    Records["Tagged Records<br/>HWPTAG_* structures"]
    
    Layer4A["Layer 4a: Binary Models<br/>binmodel module"]
    Layer4B["Layer 4b: XML Models<br/>xmlmodel module"]
    
    OutputA["Binary Model Objects<br/>(Python dicts)"]
    OutputB["XML Tree<br/>(lxml elements)"]
    
    Input --> Layer1
    Layer1 --> Streams
    Streams --> Layer2
    Layer2 --> Raw
    Raw --> Layer3
    Layer3 --> Records
    Records --> Layer4A
    Records --> Layer4B
    Layer4A --> OutputA
    Layer4B --> OutputB
```

**Sources:** Based on architecture overview from high-level diagrams and structure inferred from `src/hwp5/compressed.py`

## Layer 1: Storage Access

The first layer extracts named streams from the OLE compound file structure. HWP v5 files use Microsoft's OLE2 (Object Linking and Embedding) format, which organizes data as a hierarchical filesystem within a single file.

### Stream Identification

The OLE container contains several well-defined streams:

| Stream Name | Purpose | Compression |
|-------------|---------|-------------|
| `FileHeader` | Format version and document metadata | Uncompressed |
| `DocInfo` | Document structure definitions (styles, fonts, layouts) | Compressed |
| `BodyText` | Main document content with sections | Compressed |
| `Section0`, `Section1`, ... | Individual section data | Compressed |
| `BinData/*` | Embedded binary objects (images, OLE objects) | Variable |

```mermaid
graph LR
    HWP["HWP File<br/>(OLE Container)"]
    
    OLE["olefile.OleFileIO"]
    
    FH["FileHeader<br/>stream"]
    DI["DocInfo<br/>stream"]
    BT["BodyText<br/>stream"]
    S0["Section0<br/>stream"]
    BD["BinData/*<br/>streams"]
    
    HWP --> OLE
    OLE --> FH
    OLE --> DI
    OLE --> BT
    OLE --> S0
    OLE --> BD
```

The storage layer uses the external `olefile` library to navigate the OLE structure. Applications access streams by name, and the storage layer returns file-like objects for reading.

**Sources:** Architecture diagrams, `samples/tabdef.hwp`, `samples/textbox.hwp` showing stream structure

## Layer 2: Decompression

Most HWP streams are compressed using zlib deflate compression. The decompression layer wraps compressed streams with decompressors that transparently handle the compressed data.

### ZLib Configuration

HWP uses **raw deflate format** (without zlib or gzip headers), which requires a specific configuration:

- **`wbits=-15`**: Negative window bits specify raw deflate format
- Standard zlib decompression with window size 15 (32KB)

The `compressed.py` module provides several decompression interfaces:

```mermaid
graph TD
    CompStream["Compressed<br/>Stream"]
    
    DEC["ZLibIncrementalDecoder<br/>wbits=-15"]
    
    DECOMP["decompress()<br/>whole-stream"]
    DEXP["decompress_experimental()<br/>incremental"]
    DGEN["decompress_gen()<br/>generator"]
    
    Raw["Raw Decompressed<br/>Bytes"]
    
    CompStream --> DECOMP
    CompStream --> DEXP
    CompStream --> DGEN
    
    DECOMP --> Raw
    DEXP --> Raw
    DGEN --> Raw
    
    DEC -.used by.-> DEXP
    DEC -.used by.-> DGEN
```

The `ZLibIncrementalDecoder` class [src/hwp5/compressed.py:29-43]() implements incremental decompression using Python's `codecs.IncrementalDecoder` interface. The `decompress_gen()` function [src/hwp5/compressed.py:46-53]() provides a generator-based interface for streaming decompression.

The main `decompress()` function [src/hwp5/compressed.py:65-79]() currently reads the entire stream into memory before decompression, which handles edge cases where streams may not actually be compressed.

**Sources:** `src/hwp5/compressed.py:1-80`

## Layer 3: Record Parsing

After decompression, the data consists of a sequence of **tagged records**. Each record has a fixed header structure followed by a variable-length payload.

### Record Structure

Each record follows this binary format:

```
[4 bytes: tag+level+size] [N bytes: payload]
```

The 4-byte header encodes:
- **Tag ID** (HWPTAG_*): Identifies the record type
- **Level**: Nesting depth in the document tree
- **Size**: Payload length in bytes

```mermaid
graph LR
    Stream["Decompressed<br/>Stream"]
    
    Header["Read 4-byte<br/>Header"]
    Parse["Parse<br/>tag+level+size"]
    Payload["Read N bytes<br/>Payload"]
    
    Record["Tagged Record<br/>Object"]
    
    Stream --> Header
    Header --> Parse
    Parse --> Payload
    Payload --> Record
    
    Record --> Stream
```

### Common Record Tags

The sample files show typical record sequences:

| Tag ID | Tag Name | Purpose |
|--------|----------|---------|
| 66 | `HWPTAG_PARA_HEADER` | Paragraph metadata |
| 67 | `HWPTAG_PARA_TEXT` | Paragraph text content |
| 68 | `HWPTAG_PARA_CHAR_SHAPE` | Character formatting |
| 69 | `HWPTAG_PARA_LINE_SEG` | Line segmentation info |
| 71 | `HWPTAG_CTRL_HEADER` | Control/field header |

Record parsing maintains the hierarchical structure through the **level** field. Higher-level records contain lower-level records as children, forming a tree structure.

**Sources:** `samples/match-field-start-end.dat:1-83` showing record structure with tag IDs and levels

## Layer 4: Model Construction

The final layer transforms tagged records into structured data models. The pipeline supports two parallel paths:

1. **Binary Models**: Python dictionaries and objects preserving the binary structure
2. **XML Models**: XML/HTML document trees suitable for transformation

```mermaid
graph TD
    Records["Tagged<br/>Records"]
    
    BinType["bintype module<br/>Type Definitions"]
    BinModel["binmodel module<br/>Model Classes"]
    
    XmlType["xmlmodel module<br/>XML Schema"]
    TreeOp["treeop module<br/>Tree Operations"]
    
    BinObj["Binary Model<br/>Objects"]
    XmlTree["XML Document<br/>Tree"]
    
    Records --> BinType
    Records --> XmlType
    
    BinType --> BinModel
    XmlType --> TreeOp
    
    BinModel --> BinObj
    TreeOp --> XmlTree
    
    BinObj -.JSON export.-> JSON["JSON Output"]
    XmlTree -.XSLT.-> ODT["ODT/HTML/TXT"]
```

### Binary Model Path

The binary model path creates Python objects that directly represent the HWP binary structures. This path is used by:
- `hwp5proc models`: Inspect document structure
- `hwp5proc find`: Search within models
- Low-level analysis tools

### XML Model Path

The XML model path creates an XML representation suitable for XSLT transformation. This path is used by:
- `hwp5proc xml`: Generate XML output
- `hwp5odt`: Convert to OpenDocument
- `hwp5html`: Convert to HTML
- `hwp5txt`: Extract plain text

The XML structure preserves document semantics while providing a platform for stylesheet-based transformations.

**Sources:** Architecture overview from high-level diagrams

## Complete Pipeline Flow

The following diagram shows the complete data flow with actual code entities:

```mermaid
graph TB
    File["HWP File<br/>on disk"]
    
    subgraph "Layer 1: Storage"
        OleFile["olefile.OleFileIO"]
        GetStream["get_stream()<br/>by name"]
        Stream["Stream Object<br/>(file-like)"]
    end
    
    subgraph "Layer 2: Decompression"
        CheckComp{"Is<br/>Compressed?"}
        Decompress["decompress()<br/>wbits=-15"]
        RawStream["BytesIO<br/>(raw bytes)"]
    end
    
    subgraph "Layer 3: Record Parsing"
        ReadHeader["Read 4-byte<br/>header"]
        ParseTag["Parse tag ID,<br/>level, size"]
        ReadPayload["Read N-byte<br/>payload"]
        RecordObj["Record object<br/>(tag, level,<br/>payload)"]
    end
    
    subgraph "Layer 4a: Binary Models"
        TypeDef["bintype<br/>definitions"]
        ParseBin["Parse payload<br/>to model"]
        BinDict["Python dict<br/>(structured)"]
    end
    
    subgraph "Layer 4b: XML Models"
        BuildXml["Build XML<br/>element"]
        AddAttrs["Add attributes<br/>from record"]
        XmlElem["lxml.etree<br/>Element"]
    end
    
    File --> OleFile
    OleFile --> GetStream
    GetStream --> Stream
    
    Stream --> CheckComp
    CheckComp -->|Yes| Decompress
    CheckComp -->|No| RawStream
    Decompress --> RawStream
    
    RawStream --> ReadHeader
    ReadHeader --> ParseTag
    ParseTag --> ReadPayload
    ReadPayload --> RecordObj
    
    RecordObj --> TypeDef
    RecordObj --> BuildXml
    
    TypeDef --> ParseBin
    ParseBin --> BinDict
    
    BuildXml --> AddAttrs
    AddAttrs --> XmlElem
    
    RecordObj -.next record.-> ReadHeader
```

### Pipeline Entry Points

Different tools enter the pipeline at different layers:

| Tool | Entry Layer | Output |
|------|-------------|--------|
| `hwp5proc version` | Layer 1 | FileHeader only |
| `hwp5proc cat` | Layer 1 | Raw stream bytes |
| `hwp5proc rawunz` | Layer 2 | Decompressed bytes |
| `hwp5proc records` | Layer 3 | Record structures |
| `hwp5proc models` | Layer 4a | Binary models |
| `hwp5proc xml` | Layer 4b | XML tree |
| `hwp5odt` | Layer 4b + XSLT | ODT document |

**Sources:** `src/hwp5/compressed.py`, architecture diagrams

## Error Handling and Edge Cases

The pipeline handles several edge cases:

### Uncompressed Streams

The `FileHeader` stream is never compressed. The decompression layer detects this by attempting decompression and catching `zlib.error` exceptions [src/hwp5/compressed.py:72-79]().

### Partial Decompression

The incremental decoder interface [src/hwp5/compressed.py:29-43]() supports streaming decompression for large documents, avoiding memory exhaustion.

### Corrupted Records

If record parsing encounters invalid data, the pipeline can:
- Skip malformed records
- Log warnings for debugging
- Continue processing subsequent records

This robustness is essential for handling real-world documents that may have minor format violations.

**Sources:** `src/hwp5/compressed.py:65-79`

## Pipeline Performance Characteristics

The four-layer design has specific performance implications:

| Layer | Time Complexity | Memory Usage | Bottleneck |
|-------|----------------|--------------|------------|
| Storage Access | O(1) per stream | Low | Disk I/O |
| Decompression | O(n) | O(n) or streaming | CPU (decompression) |
| Record Parsing | O(n) | O(1) per record | CPU (parsing) |
| Model Construction | O(n) | O(n) | CPU (object creation) |

For large documents, decompression and model construction dominate processing time. The streaming decompression interface (`decompress_experimental`, `decompress_gen`) reduces peak memory usage by processing data in chunks rather than loading entire streams.

**Sources:** `src/hwp5/compressed.py:46-62`

---

# Page: Binary Models

# Binary Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



## Purpose and Scope

This document describes the binary model system in pyhwp, which provides Python representations of HWP document data structures. Binary models are the result of parsing HWP record payloads into structured Python objects, forming the foundational data layer for document inspection and transformation.

For information about the overall parsing pipeline, see [Parsing Pipeline](#3.2). For XML-based document representations, see [XML Models and Tree Operations](#3.4). For detailed API documentation, see [Binary Model API](#8.2).

---

## Overview

The binary model system transforms raw HWP record data into typed Python objects that mirror the HWP file format specification. This layer sits at the top of the parsing pipeline (Layer 4) and provides:

- **Type-safe data structures** for HWP document elements
- **Declarative model definitions** that map to the binary specification
- **Automatic parsing** from record payloads
- **Serialization support** for JSON output and inspection

```mermaid
graph TB
    RawRecords["Raw Records<br/>(Layer 3)"]
    BinModel["binmodel Module<br/>Model Definitions"]
    BinType["bintype Module<br/>Type System"]
    ParsedModels["Parsed Models<br/>(Python Objects)"]
    JSON["JSON Output"]
    XMLModels["XML Models<br/>(Layer 4)"]
    
    RawRecords --> BinModel
    BinType --> BinModel
    BinModel --> ParsedModels
    ParsedModels --> JSON
    ParsedModels --> XMLModels
    
    subgraph "Binary Model System"
        BinModel
        BinType
    end
```

**Sources:** High-level architecture diagrams, [CHANGES:1-125]()

---

## Architecture Components

The binary model system consists of two primary modules that work together to define and parse HWP data structures:

### Core Modules

| Module | Purpose | Responsibility |
|--------|---------|----------------|
| `binmodel` | Model definitions | Defines Python classes for HWP structures |
| `bintype` | Type system | Provides primitive and compound types |
| `dataio` | I/O operations | Handles binary reading/writing |
| `tagids` | Tag identifiers | Maps HWPTAG_* constants to models |

```mermaid
graph LR
    TagIDs["tagids<br/>HWPTAG_* constants"]
    BinType["bintype<br/>Type definitions"]
    DataIO["dataio<br/>Binary I/O"]
    BinModel["binmodel<br/>Model classes"]
    RecordStream["Record Stream"]
    
    TagIDs --> BinModel
    BinType --> BinModel
    DataIO --> BinModel
    RecordStream --> BinModel
    
    BinModel --> ParaHeader["ParaHeader model"]
    BinModel --> ParaText["ParaText model"]
    BinModel --> TableCell["TableCell model"]
    BinModel --> GShapeObject["GShapeObject model"]
```

**Sources:** High-level architecture diagrams, [CHANGES:78-79](), [CHANGES:91-92]()

---

## Type System

The `bintype` module provides the foundational type system for defining model fields. Types handle parsing binary data from record payloads and converting them to Python values.

### Primitive Types

```mermaid
graph TD
    BinType["bintype Module"]
    
    BinType --> Integers["Integer Types<br/>BYTE, WORD, DWORD<br/>INT8, INT16, INT32<br/>UINT8, UINT16, UINT32"]
    BinType --> Strings["String Types<br/>BSTR, WCHAR<br/>UTF-16LE encoding"]
    BinType --> Flags["Flag Types<br/>FlagsType<br/>Bit-level flags"]
    BinType --> Arrays["Array Types<br/>Fixed/Variable length<br/>Nested structures"]
    
    Integers --> Signed["Signed integers<br/>can be negative"]
    Integers --> Unsigned["Unsigned integers<br/>always positive"]
```

### Compound Types

The type system supports complex nested structures:

| Type Category | Description | Example Usage |
|---------------|-------------|---------------|
| **Struct** | Fixed-size compound structure | Document header, record header |
| **Array** | Sequence of values (fixed or variable) | List of paragraphs, table cells |
| **Enum** | Enumerated values with named constants | Numbering kind, alignment type |
| **Flags** | Bit flags with hexBinary representation | Document properties, format flags |
| **String** | Variable-length UTF-16LE text | Paragraph text, style names |

**Sources:** [CHANGES:118](), High-level architecture diagrams

---

## Model Definition System

Models are defined declaratively using a class-based system where field definitions specify the binary structure.

### Model Structure

```mermaid
graph TB
    Model["Model Base Class"]
    
    Model --> Attributes["Model Attributes<br/>__modelname__<br/>__tag__<br/>__version__"]
    Model --> Fields["Field Definitions<br/>field_name = Type(...)"]
    Model --> Methods["Methods<br/>parse_from_payload()<br/>to_dict()<br/>to_json()"]
    
    Fields --> FieldTypes["Field Type Options<br/>- Simple types<br/>- Nested models<br/>- Conditional fields<br/>- Version-dependent"]
    
    Attributes --> TagMapping["Tag to Model Mapping<br/>HWPTAG_PARA_HEADER → ParaHeader<br/>HWPTAG_PARA_TEXT → ParaText<br/>HWPTAG_TABLE → Table"]
```

### Version-Dependent Fields

The HWP format evolves across versions, and models support version-specific fields:

| Version Check | Field Behavior | Example |
|---------------|----------------|---------|
| `>= 5.0.1.6` | Field only present in newer versions | IdMappings.memoshape |
| `> 5.0.0.0` | Feature introduced in v5 | Various document properties |
| Conditional | Field depends on flags or other fields | Optional attributes |

**Sources:** [CHANGES:103]()

---

## Key Model Types

The binary model system defines hundreds of models representing different HWP document elements. Here are the primary categories:

### Document Structure Models

```mermaid
graph TD
    DocInfo["DocInfo Models<br/>Document metadata"]
    
    DocInfo --> IdMappings["IdMappings<br/>ID-to-name mappings<br/>(styles, fonts)"]
    DocInfo --> BinData["BinData<br/>Embedded binary data"]
    DocInfo --> FaceName["FaceName<br/>Font definitions"]
    DocInfo --> Style["Style<br/>Document styles"]
    
    IdMappings --> MemoShape["memoshape field<br/>version > 5.0.1.6"]
    
    BodyText["BodyText Models<br/>Document content"]
    
    BodyText --> ParaHeader["ParaHeader<br/>Paragraph properties"]
    BodyText --> ParaText["ParaText<br/>Text content"]
    BodyText --> ParaCharShape["ParaCharShape<br/>Character formatting"]
```

### Content Models

```mermaid
graph TD
    Table["Table Models"]
    
    Table --> TableControl["TableControl<br/>Table properties"]
    Table --> TableCell["TableCell<br/>signed dimensions"]
    Table --> TableBody["TableBody<br/>Cell contents"]
    
    GShape["Graphics Models"]
    
    GShape --> GShapeObject["GShapeObject<br/>Graphic objects"]
    GShape --> GShapeCaption["GShapeObjectCaption<br/>Object captions"]
    GShape --> Picture["Picture<br/>Image data"]
    
    Control["Control Models"]
    
    Control --> TextBox["TextBox<br/>Text containers"]
    Control --> TableCtrl["TableControl"]
    Control --> GenShapeObj["GenShapeObject"]
```

**Sources:** [CHANGES:78](), [CHANGES:91](), [CHANGES:116](), [CHANGES:125]()

---

## Parsing Process

The binary model parser transforms record payloads into model instances through a multi-step process:

```mermaid
sequenceDiagram
    participant RS as Record Stream
    participant TagID as Tag ID Lookup
    participant ModelDef as Model Definition
    participant Parser as Binary Parser
    participant Instance as Model Instance
    
    RS->>TagID: Get record (tag, size, payload)
    TagID->>ModelDef: Lookup model class by tag
    ModelDef->>Parser: Create parser with model spec
    Parser->>Parser: Read fields from payload
    Parser->>Parser: Apply type conversions
    Parser->>Parser: Handle version checks
    Parser->>Instance: Construct model object
    Instance-->>RS: Return parsed model
```

### Parsing Steps

1. **Tag Resolution**: Map HWPTAG_* constant to model class
2. **Field Reading**: Sequentially read fields based on type definitions
3. **Type Conversion**: Convert raw bytes to Python types
4. **Validation**: Check constraints and version compatibility
5. **Object Construction**: Create model instance with parsed data

**Sources:** High-level architecture Diagram 2, Layer 4

---

## Data Type Handling

### Integer Types and Signedness

One important aspect of the binary model system is correct handling of signed vs unsigned integers:

| HWP Type | Python Type | Range | Use Case |
|----------|-------------|-------|----------|
| BYTE | int | 0-255 | Flags, small counts |
| WORD | int | 0-65535 | Sizes, offsets |
| DWORD | int | 0-4294967295 | Large sizes, file positions |
| INT16 | int | -32768 to 32767 | Signed dimensions |
| INT32 | int | -2147483648 to 2147483647 | Signed coordinates |

**Example:** TableCell dimensions were changed to signed integers to correctly represent negative offsets.

**Sources:** [CHANGES:91]()

---

## Flags and Enumerations

### FlagsType

Flags are represented as hexadecimal binary values in XML output for clarity:

```mermaid
graph LR
    RawFlags["Raw Flags<br/>0x00000103"]
    FlagsType["FlagsType Handler"]
    XMLOutput["XML Output<br/>xsd:hexBinary<br/>00000103"]
    JSONOutput["JSON Output<br/>'flags': 259"]
    
    RawFlags --> FlagsType
    FlagsType --> XMLOutput
    FlagsType --> JSONOutput
```

**Sources:** [CHANGES:118]()

### Numbering Kind

Enumerations map numeric values to semantic meaning. For example, `Numbering.Kind`:

| Value | Meaning | Specification Status |
|-------|---------|---------------------|
| 0-5 | Standard numbering types | Documented |
| 6 | Unknown type | Undocumented, added in 0.1b15 |

**Sources:** [CHANGES:14-15]()

---

## Model Events System

The binary model system supports an event-based parsing mode for streaming processing:

```mermaid
graph LR
    RecordStream["Record Stream"]
    EventParser["Event Parser<br/>--events flag"]
    
    RecordStream --> EventParser
    
    EventParser --> StartModel["START_MODEL event"]
    EventParser --> FieldEvent["FIELD events"]
    EventParser --> EndModel["END_MODEL event"]
    
    StartModel --> Consumer["Event Consumer"]
    FieldEvent --> Consumer
    EndModel --> Consumer
```

This mode enables:
- **Incremental processing** of large documents
- **Memory-efficient** parsing
- **Streaming transformations** without loading entire document

**Sources:** [CHANGES:74]()

---

## Output Formats

### JSON Serialization

Binary models can be serialized to JSON for inspection and interchange:

```mermaid
graph LR
    Model["Model Instance"]
    Dict["Python Dict<br/>to_dict()"]
    JSON["JSON Output<br/>to_json()"]
    Pretty["Pretty-printed<br/>for humans"]
    Compact["Compact<br/>for machines"]
    
    Model --> Dict
    Dict --> JSON
    JSON --> Pretty
    JSON --> Compact
```

**Features:**
- Nested structures preserved
- Type information retained
- Version fields included
- Flags as readable hex values

### Model Inspection

The `hwp5proc models` command outputs parsed models in various formats:

| Option | Output | Use Case |
|--------|--------|----------|
| Default | Structured text | Human inspection |
| `--format json` | JSON | Machine processing |
| `--seqno` | Include sequence numbers | Record correlation |
| `--events` | Event stream | Streaming processing |

**Sources:** [CHANGES:74-75]()

---

## Common Model Types Reference

### Document Metadata

| Model | Tag | Description |
|-------|-----|-------------|
| `FileHeader` | N/A | HWP file version and signature |
| `DocInfo` | N/A | Document properties stream |
| `DocOptions` | N/A | Document-level options |
| `IdMappings` | Various | Maps IDs to resource names |

### Paragraph Models

| Model | Tag | Description |
|-------|-----|-------------|
| `ParaHeader` | `HWPTAG_PARA_HEADER` | Paragraph properties |
| `ParaText` | `HWPTAG_PARA_TEXT` | Text content |
| `ParaCharShape` | `HWPTAG_PARA_CHAR_SHAPE` | Character formatting |
| `ParaLineSeg` | `HWPTAG_PARA_LINE_SEG` | Line segmentation |

### Control Models

| Model | Tag | Description |
|-------|-----|-------------|
| `TableControl` | `HWPTAG_TABLE` | Table structure |
| `TableCell` | N/A | Individual cell |
| `GShapeObject` | `HWPTAG_GSHAPE_OBJECT` | Graphic object |
| `GShapeObjectCaption` | N/A | Graphic caption |

**Sources:** [CHANGES:78](), [CHANGES:91](), High-level architecture diagrams

---

## Relationship to Record Layer

Binary models build directly on the record parsing layer:

```mermaid
graph TD
    RecordStream["Record Stream<br/>Layer 3"]
    
    RecordStream --> Header["Record Header<br/>tag + size + level"]
    RecordStream --> Payload["Record Payload<br/>raw bytes"]
    
    Header --> TagLookup["Tag to Model<br/>Mapping"]
    Payload --> BinParser["Binary Parser"]
    
    TagLookup --> ModelClass["Model Class"]
    ModelClass --> BinParser
    
    BinParser --> ModelInstance["Model Instance<br/>with typed fields"]
    
    ModelInstance --> ToDict["to_dict()"]
    ModelInstance --> ToJSON["to_json()"]
    ModelInstance --> ToXML["to_xml()"]
```

Each record type (identified by its tag) maps to a specific model class. The parser reads the payload bytes according to the model's field definitions, creating a structured Python object.

**Sources:** High-level architecture Diagram 2

---

## Usage Examples

### Accessing Models via hwp5proc

```bash
# List all models in a document
hwp5proc models document.hwp

# Output as JSON
hwp5proc models --format json document.hwp

# Include sequence numbers for correlation
hwp5proc models --seqno document.hwp

# Stream processing with events
hwp5proc models --events document.hwp
```

### Finding Specific Models

```bash
# Find all table controls
hwp5proc find document.hwp --type TableControl

# Search from stdin for piped processing
cat record-list.txt | hwp5proc find document.hwp --from-stdin
```

**Sources:** [CHANGES:74-77]()

---

## Extension and Customization

The binary model system is designed to be extended for new HWP format versions:

```mermaid
graph TD
    BaseModel["Base Model Class"]
    
    BaseModel --> VersionCheck["Version Check<br/>if version >= X"]
    BaseModel --> ConditionalField["Conditional Fields<br/>if flag is set"]
    BaseModel --> NewFields["Add New Fields<br/>for format updates"]
    
    VersionCheck --> BackCompat["Backward Compatible<br/>Old files still parse"]
    ConditionalField --> Flexible["Flexible Parsing<br/>Handles variants"]
    NewFields --> ForwardCompat["Forward Compatible<br/>New features supported"]
```

### Adding Version-Specific Features

When new HWP format versions introduce fields:

1. **Detect version** from FileHeader or DocInfo
2. **Conditionally parse** new fields only if version matches
3. **Maintain compatibility** with older files
4. **Document changes** in model definitions

**Example:** The `IdMappings.memoshape` field only exists in versions > 5.0.1.6

**Sources:** [CHANGES:103]()

---

## Summary

The binary model system provides:

- **Structured representation** of HWP binary data
- **Type-safe Python objects** for document inspection
- **Declarative definitions** that mirror format specification
- **Version-aware parsing** for format evolution
- **Multiple output formats** (JSON, XML, events)
- **Extensible architecture** for new format features

This layer bridges the low-level record stream with high-level document processing, enabling tools like `hwp5proc` to provide rich inspection capabilities and conversion systems to transform HWP documents into open formats.

**Sources:** [CHANGES:1-125](), High-level architecture diagrams, [VERSION.txt:1]()

---

# Page: XML Models and Tree Operations

# XML Models and Tree Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



## Purpose and Scope

This page documents the XML modeling layer and tree manipulation utilities in pyhwp. The XML model system transforms binary HWP structures into XML document trees suitable for XSLT-based conversion to other formats. This layer sits between the binary parsing layer (see [Binary Models](#3.3)) and the XSLT conversion system (see [XSLT Conversion System](#5)).

For information about the binary model representation, see [Binary Models](#3.3). For XSLT stylesheets that consume XML models, see [XSLT Stylesheets](#5.1).

---

## Architecture Overview

The XML modeling layer consists of three primary modules that work together to produce and manipulate XML representations of HWP documents:

```mermaid
graph TB
    subgraph "Layer 3: Record Parsing"
        RECORDS["Record Stream<br/>Tagged Records"]
    end
    
    subgraph "Layer 4A: Binary Models"
        BINMODEL["binmodel<br/>Python Objects"]
    end
    
    subgraph "Layer 4B: XML Models"
        XMLMODEL["xmlmodel<br/>XML Generation"]
        XMLFORMAT["xmlformat<br/>Formatting Control"]
        TREEOP["treeop<br/>Tree Operations"]
    end
    
    subgraph "Layer 5: XSLT Processing"
        XSLT["XSLT Stylesheets<br/>odt-content.xsl"]
    end
    
    RECORDS --> BINMODEL
    BINMODEL --> XMLMODEL
    XMLMODEL --> XMLFORMAT
    XMLFORMAT --> TREEOP
    TREEOP --> XSLT
    
    style XMLMODEL fill:#e1f5ff
    style XMLFORMAT fill:#e1f5ff
    style TREEOP fill:#e1f5ff
```

**Sources:** [docs/hwp5.rst:1-63](), [docs/converters.rst:1-58]()

The XML model layer serves as the bridge between binary parsing and document conversion. While binary models ([Binary Models](#3.3)) represent HWP structures as Python objects, XML models serialize these structures into XML trees that can be processed by XSLT transformations.

---

## Module Responsibilities

| Module | Primary Responsibility | Output Format |
|--------|----------------------|---------------|
| `xmlmodel` | Convert binary models to XML element trees | `lxml.etree.Element` |
| `xmlformat` | Control XML serialization and formatting | Formatted XML text |
| `treeop` | Manipulate and transform XML trees | Modified element trees |

**Sources:** [docs/hwp5.rst:19-27](), [docs/hwp5.rst:54-57]()

---

## XML Model Generation

### The xmlmodel Module

The `xmlmodel` module is responsible for converting parsed binary model objects into XML element trees. This transformation enables the use of standard XML processing tools and XSLT stylesheets for document conversion.

```mermaid
graph LR
    subgraph "Input: Binary Models"
        PARAHEADER["PARA_HEADER<br/>Python dict"]
        PARATEXT["PARA_TEXT<br/>Python dict"]
        PARACHARSHAPE["PARA_CHARSHAPE<br/>Python dict"]
    end
    
    subgraph "xmlmodel Processing"
        CONVERTER["Model to XML<br/>Converter"]
        NAMESPACES["Namespace<br/>Management"]
        ATTRIBUTES["Attribute<br/>Mapping"]
    end
    
    subgraph "Output: XML Elements"
        PARAELEM["&lt;PARA_HEADER&gt;<br/>lxml Element"]
        TEXTELEM["&lt;PARA_TEXT&gt;<br/>lxml Element"]
        SHAPEELEM["&lt;PARA_CHARSHAPE&gt;<br/>lxml Element"]
    end
    
    PARAHEADER --> CONVERTER
    PARATEXT --> CONVERTER
    PARACHARSHAPE --> CONVERTER
    
    CONVERTER --> NAMESPACES
    CONVERTER --> ATTRIBUTES
    
    NAMESPACES --> PARAELEM
    ATTRIBUTES --> PARAELEM
    NAMESPACES --> TEXTELEM
    ATTRIBUTES --> TEXTELEM
    NAMESPACES --> SHAPEELEM
    ATTRIBUTES --> SHAPEELEM
```

**Sources:** [docs/hwp5.rst:19-22]()

### Key Functionality

The `xmlmodel` module provides:

1. **Model-to-Element Conversion**: Transforms binary model dictionaries into XML elements with appropriate tag names and attributes
2. **Type Preservation**: Maintains type information from binary models in XML attributes for downstream processing
3. **Hierarchical Structure**: Preserves parent-child relationships from the binary model tree
4. **Namespace Support**: Applies appropriate XML namespaces for HWP document elements

The module is typically invoked through command-line tools like `hwp5proc xml` or programmatically when generating XML for conversion.

**Sources:** [docs/hwp5.rst:19-22](), [docs/converters.rst:1-16]()

---

## XML Formatting

### The xmlformat Module

The `xmlformat` module controls how XML trees are serialized to text. It provides formatting options that balance human readability with processing efficiency.

```mermaid
graph TB
    subgraph "Input"
        TREE["XML Element Tree"]
    end
    
    subgraph "xmlformat Options"
        INDENT["Indentation<br/>Control"]
        ENCODING["Character<br/>Encoding"]
        DECLARATION["XML<br/>Declaration"]
        PRETTY["Pretty Print<br/>Settings"]
    end
    
    subgraph "Output Formats"
        COMPACT["Compact XML<br/>No whitespace"]
        READABLE["Readable XML<br/>Indented"]
        STREAM["Streaming XML<br/>Event-based"]
    end
    
    TREE --> INDENT
    TREE --> ENCODING
    TREE --> DECLARATION
    TREE --> PRETTY
    
    INDENT --> COMPACT
    INDENT --> READABLE
    ENCODING --> STREAM
    PRETTY --> READABLE
```

**Sources:** [docs/hwp5.rst:24-27]()

### Formatting Considerations

The formatting layer addresses several concerns:

| Concern | Solution |
|---------|----------|
| **File Size** | Compact formatting removes unnecessary whitespace |
| **Debugging** | Pretty-printing with indentation for human inspection |
| **Encoding** | UTF-8 encoding for Korean text (Hangeul) content |
| **XSLT Compatibility** | Ensures output is valid input for XSLT processors |

The module works closely with `lxml`'s serialization capabilities while providing HWP-specific defaults.

**Sources:** [docs/hwp5.rst:24-27](), [docs/converters.rst:8-15]()

---

## Tree Operations

### The treeop Module

The `treeop` module provides utilities for manipulating XML element trees. These operations are essential for preprocessing XML models before XSLT transformation or for custom document analysis.

```mermaid
graph TB
    subgraph "Tree Query Operations"
        FIND["find()<br/>Locate elements"]
        FINDALL["findall()<br/>Collect elements"]
        XPATH["xpath()<br/>XPath queries"]
    end
    
    subgraph "Tree Modification"
        INSERT["insert()<br/>Add elements"]
        REMOVE["remove()<br/>Delete elements"]
        REPLACE["replace()<br/>Substitute elements"]
    end
    
    subgraph "Tree Analysis"
        TRAVERSE["traverse()<br/>Walk tree"]
        DEPTH["depth()<br/>Calculate depth"]
        ANCESTORS["ancestors()<br/>Parent chain"]
    end
    
    subgraph "Use Cases"
        CONVERT["Conversion<br/>Preprocessing"]
        EXTRACT["Content<br/>Extraction"]
        VALIDATE["Structure<br/>Validation"]
    end
    
    FIND --> CONVERT
    FINDALL --> EXTRACT
    XPATH --> VALIDATE
    
    INSERT --> CONVERT
    REMOVE --> CONVERT
    REPLACE --> CONVERT
    
    TRAVERSE --> EXTRACT
    DEPTH --> VALIDATE
    ANCESTORS --> VALIDATE
```

**Sources:** [docs/hwp5.rst:54-57]()

### Common Tree Operations

The `treeop` module provides several categories of operations:

#### 1. Element Navigation
- Traversing document structure
- Finding elements by tag name or attributes
- XPath-based queries

#### 2. Tree Transformation
- Inserting new elements at specific positions
- Removing elements based on criteria
- Replacing elements with transformed versions

#### 3. Structure Analysis
- Computing tree depth and breadth
- Identifying parent-child relationships
- Validating document structure

These operations are used internally by conversion tools and are available for custom processing scripts.

**Sources:** [docs/hwp5.rst:54-57]()

---

## Integration with Conversion Pipeline

### XML Model Workflow

The XML model layer integrates into the overall document processing pipeline as follows:

```mermaid
graph TD
    subgraph "Command: hwp5proc xml"
        INPUT["HWP File<br/>Binary Records"]
    end
    
    subgraph "Binary Parsing"
        BINPARSE["binmodel<br/>Parse Records"]
        MODELS["Model Objects<br/>Python Dicts"]
    end
    
    subgraph "XML Generation"
        XMLGEN["xmlmodel<br/>Generate XML"]
        XMLTREE["Element Tree<br/>lxml objects"]
    end
    
    subgraph "Optional Processing"
        TREEOPS["treeop<br/>Transform Tree"]
        FORMATTED["xmlformat<br/>Serialize XML"]
    end
    
    subgraph "Output"
        XMLFILE["XML File<br/>or stdout"]
        XSLTINPUT["XSLT Input<br/>for Conversion"]
    end
    
    INPUT --> BINPARSE
    BINPARSE --> MODELS
    MODELS --> XMLGEN
    XMLGEN --> XMLTREE
    XMLTREE --> TREEOPS
    TREEOPS --> FORMATTED
    FORMATTED --> XMLFILE
    FORMATTED --> XSLTINPUT
```

**Sources:** [docs/converters.rst:1-58](), [docs/hwp5.rst:1-63]()

### Usage in Converters

The conversion tools (`hwp5odt`, `hwp5html`, `hwp5txt`) all rely on the XML model layer:

1. **hwp5odt**: Generates XML from binary models, then applies XSLT stylesheets (`odt-content.xsl`, `odt-styles.xsl`) to produce OpenDocument format
2. **hwp5html**: Creates XML representation, then transforms it to HTML using `hwp5css.xsl`
3. **hwp5txt**: Extracts text content by traversing XML tree structure

```mermaid
graph LR
    subgraph "Conversion Tools"
        ODT["hwp5odt"]
        HTML["hwp5html"]
        TXT["hwp5txt"]
    end
    
    subgraph "XML Layer"
        XMLMODEL["xmlmodel"]
        TREEOP["treeop"]
        XMLFORMAT["xmlformat"]
    end
    
    subgraph "XSLT Layer"
        ODTXSL["odt-content.xsl<br/>odt-styles.xsl"]
        HTMLXSL["hwp5css.xsl"]
        TXTPROC["Text Extractor"]
    end
    
    ODT --> XMLMODEL
    HTML --> XMLMODEL
    TXT --> XMLMODEL
    
    XMLMODEL --> TREEOP
    TREEOP --> XMLFORMAT
    
    XMLFORMAT --> ODTXSL
    XMLFORMAT --> HTMLXSL
    XMLFORMAT --> TXTPROC
```

**Sources:** [docs/converters.rst:1-58]()

---

## XML Model vs Binary Model

The relationship between binary and XML models:

| Aspect | Binary Model ([3.3](#3.3)) | XML Model (This Page) |
|--------|---------------------------|----------------------|
| **Representation** | Python dictionaries and objects | lxml Element trees |
| **Primary Use** | Direct inspection, low-level analysis | Conversion, transformation |
| **Processing Tools** | Python code | XSLT, XPath, XML tools |
| **Output Format** | JSON (via `hwp5proc models`) | XML (via `hwp5proc xml`) |
| **Performance** | Faster for programmatic access | Slower, but enables XSLT |
| **Human Readability** | Moderate (JSON format) | High (hierarchical XML) |

Both representations contain the same semantic information but optimize for different use cases.

**Sources:** [docs/hwp5.rst:14-22]()

---

## Command-Line Access

### Generating XML Models

The primary interface for XML model generation is through `hwp5proc xml`:

```bash
# Generate XML representation of entire document
hwp5proc xml document.hwp > document.xml

# Pipe to XSLT processor for conversion
hwp5proc xml document.hwp | xsltproc stylesheet.xsl - > output.html

# Pretty-printed for human inspection
hwp5proc xml --pretty document.hwp > readable.xml
```

For detailed command options, see [XML and Transformation Commands](#4.1.4).

**Sources:** [docs/converters.rst:8-33]()

---

## External Tool Integration

### lxml Library

The XML model layer relies heavily on the `lxml` library:

- **Element Creation**: `lxml.etree.Element` for creating XML nodes
- **Tree Building**: `lxml.etree.ElementTree` for document structure
- **XPath Support**: `lxml.etree.XPath` for queries
- **XSLT Processing**: `lxml.etree.XSLT` for transformations (when used without external xsltproc)

```mermaid
graph TB
    subgraph "pyhwp XML Modules"
        XMLMODEL["xmlmodel"]
        TREEOP["treeop"]
        XMLFORMAT["xmlformat"]
    end
    
    subgraph "lxml Library"
        ELEMENT["lxml.etree.Element"]
        TREE["lxml.etree.ElementTree"]
        XPATH["lxml.etree.XPath"]
        XSLT["lxml.etree.XSLT"]
    end
    
    subgraph "Alternative: External Tools"
        XSLTPROC["xsltproc<br/>libxml2"]
        XMLLINT["xmllint<br/>validation"]
    end
    
    XMLMODEL --> ELEMENT
    XMLMODEL --> TREE
    TREEOP --> XPATH
    XMLFORMAT --> TREE
    
    TREE --> XSLT
    TREE --> XSLTPROC
    TREE --> XMLLINT
```

**Sources:** [docs/converters.rst:8-33]()

### Environment Variables

The system respects these environment variables for external tool integration:

- `PYHWP_XSLTPROC`: Path to xsltproc executable (if not using lxml for XSLT)
- `PYHWP_XMLLINT`: Path to xmllint executable (for validation)

When these are set, pyhwp prefers external tools over lxml for XSLT processing, which can improve performance for large documents.

**Sources:** [docs/converters.rst:31-33]()

---

## Summary

The XML modeling layer provides:

1. **Transformation**: Binary models → XML element trees (`xmlmodel`)
2. **Serialization**: XML trees → formatted text output (`xmlformat`)
3. **Manipulation**: Tree query and modification operations (`treeop`)

These modules enable the XSLT-based conversion pipeline that powers `hwp5odt`, `hwp5html`, and `hwp5txt` converters. The layer bridges Python object representation with standards-based XML processing tools.

**Key Files:**
- [hwp5/xmlmodel.py]() - XML generation from binary models
- [hwp5/xmlformat.py]() - XML serialization and formatting
- [hwp5/treeop.py]() - Tree operation utilities

**Sources:** [docs/hwp5.rst:1-63](), [docs/converters.rst:1-58]()

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [requirements.in](requirements.in)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)

</details>



## Purpose and Scope

The Storage Layer provides a unified abstraction for accessing the internal structure of HWP files, which are stored in the OLE (Object Linking and Embedding) compound document format. This layer sits at the foundation of the parsing pipeline and enables all higher-level components to read streams and directories within HWP files without dealing directly with the complexities of OLE format.

For information about how decompressed streams are processed, see [Compression Handling](#3.6). For details on the complete parsing pipeline, see [Parsing Pipeline](#3.2).

Sources: [CHANGES:1-125]()

## OLE Compound Format in HWP Files

HWP version 5 files use Microsoft's OLE Compound Document format (also known as Structured Storage or OLE2) as a container. This format organizes data as a hierarchical filesystem within a single file, containing directories and streams.

### HWP Stream Organization

```mermaid
graph TB
    Root["Root Directory"]
    Root --> FileHeader["FileHeader<br/>(stream)"]
    Root --> DocInfo["DocInfo<br/>(stream)"]
    Root --> PrvText["PrvText<br/>(stream)"]
    Root --> PrvImage["PrvImage<br/>(stream)"]
    Root --> DocOptions["DocOptions<br/>(stream)"]
    Root --> Scripts["Scripts<br/>(stream)"]
    Root --> XMLTemplate["XMLTemplate<br/>(stream)"]
    Root --> DocHistory["DocHistory<br/>(stream)"]
    Root --> BinData["BinData<br/>(directory)"]
    Root --> BodyTextDir["BodyText<br/>(directory)"]
    
    BinData --> BinItem1["BIN0001.jpg<br/>(stream)"]
    BinData --> BinItem2["BIN0002.png<br/>(stream)"]
    BinData --> BinItemN["...<br/>(stream)"]
    
    BodyTextDir --> Section0["Section0<br/>(stream)"]
    BodyTextDir --> Section1["Section1<br/>(stream)"]
    BodyTextDir --> SectionN["...<br/>(stream)"]
    
    style Root fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BinData fill:#e8f5e9,stroke:#4caf50,stroke-width:2px
    style BodyTextDir fill:#e8f5e9,stroke:#4caf50,stroke-width:2px
```

**HWP Internal Streams:**

| Stream Name | Purpose | Compressed |
|-------------|---------|------------|
| `FileHeader` | File format version and metadata | No |
| `DocInfo` | Document-level information (styles, fonts, layouts) | Yes |
| `BodyText/Section*` | Document content divided into sections | Yes |
| `BinData/*` | Embedded binary objects (images, OLE objects) | Varies |
| `PrvText` | Plain text preview | No |
| `PrvImage` | Thumbnail preview image | No |
| `DocOptions` | Document options and settings | No |
| `Scripts` | Embedded scripts | No |

Sources: [CHANGES:1-125]()

## Storage Abstraction Architecture

The Storage Layer provides a file-system-like interface to access streams and directories within OLE files, abstracting away the underlying implementation details.

```mermaid
graph TB
    subgraph "Application Layer"
        FileStructure["hwp5.filestructure<br/>HwpFileBase"]
        RecordStream["hwp5.recordstream"]
        BinModel["hwp5.binmodel"]
    end
    
    subgraph "Storage Abstraction"
        StorageInterface["Storage Interface"]
        StreamAccess["Stream Access API"]
        DirTraversal["Directory Traversal"]
    end
    
    subgraph "Implementation Layer"
        Olefile["olefile Implementation<br/>(Primary)"]
        Gsf["Gsf Implementation<br/>(Alternative, python-gi)"]
        OldOle["OleFileIO_PL<br/>(Deprecated)"]
    end
    
    subgraph "External Dependencies"
        OlefilePkg["olefile >= 0.46"]
        GsfLib["libgsf (GNOME)"]
    end
    
    FileStructure --> StorageInterface
    RecordStream --> StreamAccess
    BinModel --> StreamAccess
    
    StorageInterface --> Olefile
    StorageInterface --> Gsf
    StreamAccess --> Olefile
    StreamAccess --> Gsf
    DirTraversal --> Olefile
    DirTraversal --> Gsf
    
    Olefile --> OlefilePkg
    Gsf --> GsfLib
    
    OldOle -.migration.-> Olefile
    
    style StorageInterface fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style Olefile fill:#fff4e1,stroke:#ff9800,stroke-width:2px
```

Sources: [CHANGES:52-53](), [CHANGES:79-80](), [requirements.in:3]()

## Primary Implementation: olefile

The primary storage implementation uses the `olefile` library, which provides pure Python access to OLE compound documents. This library replaced the older `OleFileIO_PL` package starting in version 0.1b10.

### Key Features

**Dependency Specification:**
- Minimum version: `olefile >= 0.46` (now `>= 0.43` in current requirements)
- Platform: All except Jython (which has Java-based OLE support)
- License: BSD-compatible, actively maintained

**Stream Operations:**
```mermaid
graph LR
    Open["Open OLE File<br/>olefile.OleFileIO()"]
    List["List Streams<br/>listdir()"]
    Exists["Check Existence<br/>exists()"]
    OpenStream["Open Stream<br/>openstream()"]
    ReadData["Read Data<br/>read()"]
    GetSize["Get Size<br/>get_size()"]
    Close["Close File<br/>close()"]
    
    Open --> List
    Open --> Exists
    Open --> OpenStream
    OpenStream --> ReadData
    OpenStream --> GetSize
    List --> Close
    ReadData --> Close
    
    style Open fill:#e8f5e9,stroke:#4caf50,stroke-width:2px
    style OpenStream fill:#fff4e1,stroke:#ff9800,stroke-width:2px
```

### Migration from OleFileIO_PL

In version 0.1b10 (2019-03-21), pyhwp migrated from `OleFileIO_PL` to `olefile`:

| Aspect | OleFileIO_PL (Old) | olefile (Current) |
|--------|-------------------|-------------------|
| Package Name | `OleFileIO_PL` | `olefile` |
| Maintenance | Discontinued | Active |
| API | Compatible | Compatible with minor changes |
| Performance | Baseline | Improved |
| Installation | Separate package | Standalone package |

The API compatibility between the two libraries minimized migration effort, as both provide similar interfaces for OLE file access.

Sources: [CHANGES:52-53](), [requirements.in:1-3]()

## Alternative Implementation: Gsf (GNOME Structured File)

The Storage Layer also supports an alternative implementation using `libgsf` (GNOME Structured File Library) through Python GObject introspection (`python-gi`).

```mermaid
graph TB
    subgraph "Python Layer"
        GsfImpl["Gsf Storage Implementation"]
        GI["python-gi<br/>GObject Introspection"]
    end
    
    subgraph "Native Layer"
        LibGsf["libgsf<br/>GNOME Library"]
        GLib["GLib/GObject"]
    end
    
    GsfImpl --> GI
    GI --> LibGsf
    LibGsf --> GLib
    
    Note["Note: Optional implementation<br/>Provides native performance<br/>Requires system libraries"]
    
    GsfImpl -.-> Note
    
    style GsfImpl fill:#e8f5e9,stroke:#4caf50,stroke-width:2px
    style LibGsf fill:#fff4e1,stroke:#ff9800,stroke-width:2px
```

### Gsf vs olefile Comparison

| Feature | olefile | Gsf |
|---------|---------|-----|
| **Language** | Pure Python | C (via python-gi) |
| **Dependencies** | None (standalone) | libgsf, python-gi, GLib |
| **Performance** | Good | Excellent (native code) |
| **Portability** | Excellent | Requires GNOME libraries |
| **Maintenance** | pyhwp controls | Depends on GNOME project |
| **Use Case** | Default implementation | Performance-critical scenarios |

The Gsf implementation is optional and primarily used in environments where GNOME libraries are already available, such as Linux desktop systems with GTK+ applications.

Sources: [CHANGES:79]()

## Stream Access Patterns

The Storage Layer is accessed throughout the parsing pipeline by various components that need to read HWP file contents.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HwpFile as "HwpFileBase"
    participant Storage as "Storage Layer"
    participant OLE as "olefile.OleFileIO"
    participant Stream as "Stream Object"
    
    App->>HwpFile: Open HWP file
    HwpFile->>Storage: Initialize storage
    Storage->>OLE: Open OLE compound file
    
    App->>HwpFile: Get FileHeader
    HwpFile->>Storage: Open stream 'FileHeader'
    Storage->>OLE: openstream('FileHeader')
    OLE->>Stream: Return stream object
    Stream->>HwpFile: Read header data
    
    App->>HwpFile: List sections
    HwpFile->>Storage: List directory 'BodyText'
    Storage->>OLE: listdir('BodyText')
    OLE->>Storage: Return ['Section0', 'Section1', ...]
    Storage->>HwpFile: Return section list
    
    App->>HwpFile: Read section content
    HwpFile->>Storage: Open stream 'BodyText/Section0'
    Storage->>OLE: openstream('BodyText/Section0')
    OLE->>Stream: Return compressed stream
    Stream->>HwpFile: Return compressed data
    
    Note over HwpFile,Stream: Decompression happens at higher layer
    
    App->>HwpFile: Close file
    HwpFile->>Storage: Close storage
    Storage->>OLE: close()
```

### Common Access Patterns

**Pattern 1: Sequential Stream Reading**
Used by `hwp5proc cat` and record parsers to read entire streams.

**Pattern 2: Directory Enumeration**
Used by `hwp5proc ls` to list all streams and directories in the document.

**Pattern 3: Random Access**
Used by binary model parsers that need to seek within streams.

**Pattern 4: Existence Checking**
Used by optional stream handlers to check if streams like `PrvText` or `DocOptions` exist before attempting to read them.

Sources: [CHANGES:1-125]()

## Integration with Parsing Pipeline

The Storage Layer serves as the foundation (Layer 1) of the four-layer parsing pipeline:

```mermaid
graph TB
    subgraph "Layer 1: Storage Access"
        Storage["Storage Layer<br/>OLE compound file access"]
        FileHeader["FileHeader stream<br/>(uncompressed)"]
        DocInfo["DocInfo stream<br/>(compressed)"]
        BodyText["BodyText/* streams<br/>(compressed)"]
    end
    
    subgraph "Layer 2: Decompression"
        Decompress["hwp5.compressed<br/>Zlib decompression"]
    end
    
    subgraph "Layer 3: Record Parsing"
        Records["hwp5.recordstream<br/>Parse HWPTAG_* records"]
    end
    
    subgraph "Layer 4: Model Building"
        BinModel["hwp5.binmodel<br/>Binary structures"]
        XMLModel["hwp5.xmlmodel<br/>XML trees"]
    end
    
    Storage --> FileHeader
    Storage --> DocInfo
    Storage --> BodyText
    
    FileHeader -.uncompressed.-> Records
    DocInfo --> Decompress
    BodyText --> Decompress
    Decompress --> Records
    
    Records --> BinModel
    Records --> XMLModel
    
    style Storage fill:#e1f5ff,stroke:#0066cc,stroke-width:3px
```

### Stream Reading Flow

1. **Storage Layer** opens the OLE compound file and provides stream access
2. **FileHeader** is read directly (uncompressed) to determine file version
3. **DocInfo** and **BodyText sections** are read as compressed streams
4. Data passes to **Layer 2 (Decompression)** for zlib processing
5. Decompressed data flows to **Layer 3 (Record Parsing)** for structure extraction
6. Parsed records feed **Layer 4 (Model Building)** for semantic representation

Sources: [CHANGES:1-125]()

## Platform-Specific Considerations

### Jython Support

The `olefile` dependency uses environment markers to exclude Jython:
```
olefile >= 0.43 ; platform_python_implementation != "Jython"
```

Jython provides OLE access through Java's native OLE libraries (e.g., Apache POI), so a separate storage implementation exists for the Jython platform.

### Dependency Evolution

| Version | Change | Rationale |
|---------|--------|-----------|
| 0.1b10 | Switch from `OleFileIO_PL` to `olefile` | Active maintenance, better performance |
| 0.1b8 | Add Gsf implementation | Native performance for GNOME desktop |
| 0.1b16 | Update to `olefile >= 0.43` | Bug fixes and improvements |

Sources: [CHANGES:52-53](), [CHANGES:79-80](), [requirements.in:1-4]()

## Command-Line Integration

The Storage Layer is exposed through several `hwp5proc` commands that operate at the storage level:

### Storage-Level Commands

**`hwp5proc ls`** - List all streams and directories
- Enumerates the OLE directory tree
- Shows stream sizes and types
- Useful for inspecting document structure

**`hwp5proc cat`** - Extract raw stream data
- Reads entire stream contents
- Outputs to stdout or file
- Works with both compressed and uncompressed streams

**`hwp5proc unpack`** - Extract all streams to directory
- Creates filesystem mirror of OLE structure
- Preserves directory hierarchy
- Facilitates manual inspection and debugging

These commands operate purely at Layer 1 (Storage) and do not perform decompression or parsing.

Sources: [CHANGES:1-125]()

## Error Handling and Robustness

The Storage Layer handles various error conditions related to OLE file access:

### Common Error Scenarios

| Error Condition | Detection | Handling |
|-----------------|-----------|----------|
| Invalid OLE format | File signature check | Raise descriptive error |
| Missing required streams | Stream existence check | Raise MissingStreamError |
| Corrupted directory entries | Directory parsing | Attempt recovery or fail gracefully |
| Truncated files | Size validation | Report incomplete data |
| Unsupported OLE versions | Version check | Warn or fail based on severity |

The `olefile` library provides built-in validation and error detection for malformed OLE files, which the Storage Layer propagates to higher-level components with appropriate context.

Sources: [CHANGES:1-125]()

## Performance Characteristics

The Storage Layer's performance depends on the underlying implementation and access patterns:

### Sequential Read Performance
- **olefile**: Efficient for sequential stream reads (single-pass)
- **Gsf**: Slightly better due to native code optimization

### Random Access Performance
- **olefile**: Uses Python `seek()` operations on internal buffer
- **Gsf**: Native file I/O with OS-level optimization

### Memory Usage
- **olefile**: Loads FAT (File Allocation Table) into memory
- **Gsf**: Memory-mapped files for large documents

### Typical Performance
For most HWP documents (< 10MB), the performance difference between implementations is negligible. The bottleneck typically occurs in higher layers (decompression, parsing, conversion).

Sources: [CHANGES:79-80](), [requirements.in:3]()

---

# Page: Compression Handling

# Compression Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the compression and decompression mechanisms used to process HWP v5 files. HWP files store most of their internal streams (DocInfo, BodyText, etc.) in compressed format using the DEFLATE algorithm. The compression layer sits between the storage layer and the record parsing layer in the processing pipeline.

For information about the overall parsing pipeline, see [Parsing Pipeline](#3.2). For details about the storage layer that provides compressed streams, see [Storage Layer](#3.5).

**Sources:** [src/hwp5/compressed.py:1-80](), High-Level Architecture diagrams

---

## Overview

HWP v5 documents use zlib compression (DEFLATE algorithm) without gzip headers to reduce file size. The compression handling subsystem provides decompression functionality to convert compressed byte streams into readable data that can be parsed into records and models.

```mermaid
graph LR
    subgraph "Storage Layer"
        OLE["OLE Storage<br/>(olefile)"]
        STREAM["Compressed<br/>Stream"]
    end
    
    subgraph "Compression Layer"
        DECOMP["decompress()<br/>compressed.py"]
        DECODER["ZLibIncrementalDecoder"]
    end
    
    subgraph "Record Layer"
        RECORDS["Record Parser<br/>recordstream"]
    end
    
    OLE --> STREAM
    STREAM --> DECOMP
    DECOMP --> DECODER
    DECODER --> RECORDS
    
    style DECOMP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DECODER fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/hwp5/compressed.py:1-80](), Diagram 2 from High-Level Architecture

---

## Decompression Pipeline

The decompression process converts raw compressed bytes from OLE streams into uncompressed data suitable for record parsing. The system uses Python's `zlib` module with specific parameters for raw DEFLATE format.

### Pipeline Architecture

```mermaid
graph TD
    INPUT["Compressed Stream<br/>(file-like object)"]
    
    subgraph "Decompression Methods"
        FULL["decompress()<br/>Full Buffer"]
        INCR["decompress_gen()<br/>Incremental"]
        EXP["decompress_experimental()<br/>Generator Reader"]
    end
    
    subgraph "Implementation Details"
        ZLIBFULL["zlib.decompress()<br/>wbits=-15"]
        DECODER["ZLibIncrementalDecoder<br/>wbits=-15"]
        GENREAD["GeneratorReader<br/>utils.py"]
    end
    
    OUTPUT["Uncompressed Stream<br/>(BytesIO)"]
    
    INPUT --> FULL
    INPUT --> INCR
    INPUT --> EXP
    
    FULL --> ZLIBFULL
    INCR --> DECODER
    EXP --> DECODER
    EXP --> GENREAD
    
    ZLIBFULL --> OUTPUT
    DECODER --> OUTPUT
    GENREAD --> OUTPUT
```

**Sources:** [src/hwp5/compressed.py:46-79]()

---

## Key Components

### ZLibIncrementalDecoder

The `ZLibIncrementalDecoder` class provides streaming decompression capabilities using the codec interface pattern.

```mermaid
classDiagram
    class ZLibIncrementalDecoder {
        -errors: str
        -wbits: int
        -decompressobj: zlib.Decompress
        +__init__(errors, wbits)
        +decode(input, final) bytes
        +reset() void
    }
    
    class zlibDecompressobj {
        <<Python stdlib>>
        +decompress(data) bytes
        +flush() bytes
    }
    
    ZLibIncrementalDecoder --> zlibDecompressobj : uses
```

**Key Characteristics:**
- **Line 30**: Constructor accepts `wbits` parameter (default: 15)
- **Line 31**: Only supports 'strict' error handling
- **Line 33**: Initializes with custom window bits value
- **Line 36-40**: `decode()` method processes input chunks
- **Line 42-43**: `reset()` recreates the decompressor object

**Sources:** [src/hwp5/compressed.py:29-43]()

---

## The wbits=-15 Parameter

The critical parameter for HWP decompression is `wbits=-15`, which specifies raw DEFLATE format without headers.

| wbits Value | Format | Description |
|-------------|--------|-------------|
| 15 | zlib | Standard zlib with header and checksum |
| -15 | raw DEFLATE | No header, no checksum (HWP format) |
| 31 | gzip | gzip format with header |

**HWP Requirement:** HWP files use raw DEFLATE compression without the zlib wrapper, requiring `wbits=-15`.

```mermaid
graph LR
    subgraph "Compression Formats"
        GZIP["gzip<br/>wbits=31<br/>Header+Data+CRC"]
        ZLIB["zlib<br/>wbits=15<br/>Header+Data+Checksum"]
        RAW["raw DEFLATE<br/>wbits=-15<br/>Data only"]
    end
    
    subgraph "HWP v5"
        HWP["HWP Streams<br/>DocInfo, BodyText"]
    end
    
    HWP -.->|uses| RAW
    
    style RAW fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/hwp5/compressed.py:43](), [src/hwp5/compressed.py:47](), [src/hwp5/compressed.py:75]()

---

## Decompression Functions

### decompress() - Primary Implementation

The main decompression function used throughout the codebase.

```mermaid
flowchart TD
    START["decompress(stream)"]
    READ["Read all bytes<br/>from stream"]
    TRY["Try: zlib.decompress()<br/>wbits=-15"]
    ERROR{zlib.error?}
    UNCOMPRESSED["Return BytesIO<br/>(uncompressed)"]
    PASSTHROUGH["Return BytesIO<br/>(original data)"]
    
    START --> READ
    READ --> TRY
    TRY --> ERROR
    ERROR -->|No| UNCOMPRESSED
    ERROR -->|Yes| PASSTHROUGH
```

**Implementation Details:**
- **Lines 72-73**: Reads entire stream into memory (temporary workaround for issues #176, #175)
- **Line 75**: Attempts decompression with `wbits=-15`
- **Lines 76-77**: On `zlib.error`, assumes data is uncompressed and returns as-is
- **Lines 78-79**: Returns `BytesIO` wrapper for file-like interface

**Sources:** [src/hwp5/compressed.py:65-79]()

---

### decompress_gen() - Incremental Generator

Provides memory-efficient streaming decompression using generators.

```mermaid
sequenceDiagram
    participant Caller
    participant decompress_gen
    participant ZLibIncrementalDecoder
    participant Source Stream
    
    Caller->>decompress_gen: call with source, bufsize=4096
    decompress_gen->>ZLibIncrementalDecoder: create (wbits=-15)
    
    loop While not exhausted
        decompress_gen->>Source Stream: read(bufsize)
        Source Stream-->>decompress_gen: chunk
        decompress_gen->>ZLibIncrementalDecoder: decode(chunk, final?)
        ZLibIncrementalDecoder-->>decompress_gen: decompressed
        decompress_gen-->>Caller: yield decompressed
    end
```

**Characteristics:**
- **Line 47**: Creates `ZLibIncrementalDecoder` with `wbits=-15`
- **Line 49-53**: Reads in 4KB chunks by default
- **Line 51**: Marks final chunk when input exhausted
- **Line 53**: Yields decompressed output progressively

**Sources:** [src/hwp5/compressed.py:46-53]()

---

### decompress_experimental() - Generator Reader

Wraps the generator in a `GeneratorReader` for file-like interface.

| Function | Interface | Memory Usage | Status |
|----------|-----------|--------------|--------|
| `decompress()` | file-like | High (loads all) | Primary |
| `decompress_gen()` | generator | Low (streaming) | Internal |
| `decompress_experimental()` | file-like | Low (streaming) | Experimental |

**Implementation:**
- **Line 62**: Returns `GeneratorReader(decompress_gen(source, bufsize))`
- Combines streaming benefits with file-like interface
- Not used in production code (experimental status)

**Sources:** [src/hwp5/compressed.py:56-62](), [src/hwp5/compressed.py:26]()

---

## Error Handling and Edge Cases

### Uncompressed Data Detection

The `decompress()` function includes fallback logic for potentially uncompressed streams:

```mermaid
graph TD
    INPUT["Stream Data"]
    ATTEMPT["zlib.decompress<br/>wbits=-15"]
    SUCCESS{Successful?}
    ZLIBERROR["zlib.error<br/>Exception"]
    RETURN_DECOMP["Return<br/>Decompressed"]
    RETURN_ORIG["Return<br/>Original Data"]
    
    INPUT --> ATTEMPT
    ATTEMPT --> SUCCESS
    SUCCESS -->|Yes| RETURN_DECOMP
    SUCCESS -->|No| ZLIBERROR
    ZLIBERROR --> RETURN_ORIG
    
    style ZLIBERROR fill:#fff0f0,stroke:#333
```

**Rationale:**
- **Comment on line 72**: References issues #176 and #175
- Some streams may not be compressed
- Allows graceful handling of mixed content
- Returns original data if decompression fails

**Sources:** [src/hwp5/compressed.py:72-79]()

---

## Integration with Parsing Pipeline

The compression layer is positioned between storage access and record parsing:

```mermaid
graph TB
    subgraph "Layer 1: Storage"
        OLEFILE["olefile.OleFile"]
        OPENSTREAM["openstream()"]
    end
    
    subgraph "Layer 2: Compression"
        DECOMPRESS["decompress()"]
        BYTESIO["BytesIO<br/>(uncompressed)"]
    end
    
    subgraph "Layer 3: Record Parsing"
        RECORDSTREAM["RecordStream"]
        RECORDS["Record instances"]
    end
    
    subgraph "Example Streams"
        DOCINFO["DocInfo stream"]
        BODYTEXT["BodyText/Section0"]
    end
    
    DOCINFO --> OPENSTREAM
    BODYTEXT --> OPENSTREAM
    OPENSTREAM --> DECOMPRESS
    DECOMPRESS --> BYTESIO
    BYTESIO --> RECORDSTREAM
    RECORDSTREAM --> RECORDS
    
    style DECOMPRESS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Usage Pattern:**
1. Storage layer provides compressed stream from OLE file
2. `decompress()` converts to uncompressed BytesIO
3. Record parser reads uncompressed data
4. Models are built from parsed records

**Sources:** [src/hwp5/compressed.py:1-80](), Diagram 2 from High-Level Architecture

---

## Dependencies

### Internal Dependencies

| Module | Purpose |
|--------|---------|
| `hwp5.utils` | Provides `GeneratorReader` class |

### External Dependencies

| Module | Usage |
|--------|-------|
| `zlib` | Core decompression via `decompress()` and `decompressobj()` |
| `io.BytesIO` | File-like wrapper for decompressed bytes |
| `codecs` | Base class for `IncrementalDecoder` |

**Import Structure:**
```
compressed.py
├── from io import BytesIO (line 22)
├── import codecs (line 23)
├── import zlib (line 24)
└── from .utils import GeneratorReader (line 26)
```

**Sources:** [src/hwp5/compressed.py:19-26]()

---

## Technical Specifications

### Buffer Sizes

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `bufsize` | 4096 bytes | Read buffer size for incremental decompression |

### Error Handling

| Exception | Handling | Location |
|-----------|----------|----------|
| `zlib.error` | Return original data (assume uncompressed) | Line 76-77 |
| Other exceptions | Propagate to caller | N/A |

### Window Bits Values

```mermaid
graph LR
    subgraph "Decompression Initialization"
        DECODER["ZLibIncrementalDecoder"]
        DECOMP_GEN["decompress_gen"]
        DECOMP_MAIN["decompress"]
    end
    
    WBITS["-15<br/>(raw DEFLATE)"]
    
    DECODER -->|line 30| WBITS
    DECOMP_GEN -->|line 47| WBITS
    DECOMP_MAIN -->|line 75| WBITS
    
    style WBITS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/hwp5/compressed.py:30](), [src/hwp5/compressed.py:47](), [src/hwp5/compressed.py:75]()

---

## Known Issues and Workarounds

### Issue #176 and #175 - Memory-Intensive Approach

**Current Implementation:**
- **Line 72-73**: Reads entire stream into memory before decompression
- Comment: "임시방편을 사용한다" (using temporary measure)

**Impact:**
- High memory usage for large documents
- Not suitable for very large HWP files
- Blocking operation (not streaming)

**Alternative:**
- `decompress_experimental()` provides streaming alternative
- Not yet adopted as primary implementation

**Sources:** [src/hwp5/compressed.py:72-73]()

---

## Code Entity Reference

### Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `ZLibIncrementalDecoder` | [src/hwp5/compressed.py:29-43]() | Incremental decompression codec |

### Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `decompress_gen()` | [src/hwp5/compressed.py:46-53]() | Generator-based decompression |
| `decompress_experimental()` | [src/hwp5/compressed.py:56-62]() | Experimental streaming decompression |
| `decompress()` | [src/hwp5/compressed.py:65-79]() | Primary decompression function |

### Key Parameters

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `wbits` | -15 | Multiple | Enable raw DEFLATE without headers |
| `bufsize` | 4096 | Line 46, 56 | Read buffer size |
| `errors` | 'strict' | Line 31 | Error handling mode |

**Sources:** [src/hwp5/compressed.py:1-80]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [MANIFEST.in](MANIFEST.in)
- [README](README)
- [VERSION.txt](VERSION.txt)
- [classifiers.txt](classifiers.txt)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [ez_setup.py](ez_setup.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides an overview of the command-line interface provided by pyhwp. The pyhwp package includes six primary command-line tools for analyzing, inspecting, and converting HWP v5 documents. This page covers the general architecture, installation, and relationships between the tools. For detailed documentation of specific tools and their subcommands, see:

- [hwp5proc - Document Processing](#4.1) for analysis and inspection operations
- [Document Converters](#4.2) for format conversion tools (hwp5odt, hwp5html, hwp5txt)
- [hwp5view - Document Viewer](#4.3) for the experimental GUI viewer
- [pyhwp-unpack Utility](#4.4) for archive extraction

For information about the underlying library APIs these tools utilize, see [Core Library Architecture](#3).

## Command-Line Tools Architecture

The command-line tools are organized as console script entry points that invoke main functions in specific modules. Each tool serves a distinct purpose in the document processing pipeline.

```mermaid
graph TB
    subgraph "Entry Points"
        hwp5spec["hwp5spec<br/>(Binary Spec)"]
        hwp5proc["hwp5proc<br/>(Document Processing)"]
        hwp5odt["hwp5odt<br/>(ODT Conversion)"]
        hwp5html["hwp5html<br/>(HTML Conversion)"]
        hwp5txt["hwp5txt<br/>(Text Extraction)"]
        hwp5view["hwp5view<br/>(Document Viewer)"]
    end
    
    subgraph "Module Entry Points"
        binspec["hwp5.binspec:main"]
        hwp5procmain["hwp5.hwp5proc:main"]
        odtmain["hwp5.hwp5odt:main"]
        htmlmain["hwp5.hwp5html:main"]
        txtmain["hwp5.hwp5txt:main"]
        viewmain["hwp5.hwp5view:main"]
    end
    
    subgraph "Core Library"
        filestructure["hwp5.filestructure<br/>Hwp5File"]
        storage["hwp5.storage<br/>OLE Access"]
        recordstream["hwp5.recordstream<br/>Record Parsing"]
        binmodel["hwp5.binmodel<br/>Binary Models"]
        xmlmodel["hwp5.xmlmodel<br/>XML Trees"]
    end
    
    hwp5spec --> binspec
    hwp5proc --> hwp5procmain
    hwp5odt --> odtmain
    hwp5html --> htmlmain
    hwp5txt --> txtmain
    hwp5view --> viewmain
    
    binspec --> filestructure
    hwp5procmain --> filestructure
    odtmain --> filestructure
    htmlmain --> filestructure
    txtmain --> filestructure
    viewmain --> filestructure
    
    filestructure --> storage
    filestructure --> recordstream
    recordstream --> binmodel
    binmodel --> xmlmodel
```

**Sources:** [setup.py:180-189](), [README:9-10]()

## Tool Installation and Access

All command-line tools are installed automatically when the pyhwp package is installed via pip. The tools become available in the system PATH as standalone executables.

### Installation

```bash
pip install --pre pyhwp
```

After installation, all six commands are available:

```bash
hwp5spec --help
hwp5proc --help
hwp5odt --help
hwp5html --help
hwp5txt --help
hwp5view --help
```

### Entry Point Configuration

The command-line tools are registered as console script entry points in the package setup:

| Command | Module Entry Point | Primary Function |
|---------|-------------------|------------------|
| `hwp5spec` | `hwp5.binspec:main` | Display binary specification |
| `hwp5proc` | `hwp5.hwp5proc:main` | Document processing and analysis |
| `hwp5odt` | `hwp5.hwp5odt:main` | OpenDocument conversion |
| `hwp5txt` | `hwp5.hwp5txt:main` | Plain text extraction |
| `hwp5html` | `hwp5.hwp5html:main` | HTML/XHTML conversion |
| `hwp5view` | `hwp5.hwp5view:main` | Document viewer (experimental) |

**Sources:** [setup.py:180-189](), [README:15-22]()

## Tool Categories

The command-line tools fall into three functional categories based on their primary purpose.

```mermaid
graph LR
    subgraph "Analysis and Inspection"
        hwp5spec_cat["hwp5spec"]
        hwp5proc_cat["hwp5proc<br/>12+ subcommands"]
    end
    
    subgraph "Document Conversion"
        hwp5odt_cat["hwp5odt<br/>→ ODT/FODT"]
        hwp5html_cat["hwp5html<br/>→ HTML/XHTML"]
        hwp5txt_cat["hwp5txt<br/>→ Plain Text"]
    end
    
    subgraph "Visualization"
        hwp5view_cat["hwp5view<br/>WebKitGTK+ Viewer"]
    end
    
    hwp5spec_cat --> |"Binary<br/>Structure"| Output1["Specification<br/>Display"]
    hwp5proc_cat --> |"Metadata<br/>Streams<br/>Records<br/>Models"| Output2["Analysis<br/>Results"]
    
    hwp5odt_cat --> |"XSLT<br/>Transform"| Output3["ODT<br/>Package"]
    hwp5html_cat --> |"XSLT<br/>Transform"| Output4["HTML<br/>Files"]
    hwp5txt_cat --> |"Text<br/>Extract"| Output5["Text<br/>Output"]
    
    hwp5view_cat --> |"Render"| Output6["Visual<br/>Display"]
```

**Sources:** [README:9-10](), [setup.py:180-189](), [CHANGES:1-125]()

### 1. Analysis and Inspection Tools

These tools provide low-level access to HWP document structure without transformation.

- **hwp5spec**: Displays the binary specification for HWP file structures
- **hwp5proc**: Multi-purpose tool with 12+ subcommands for inspecting file metadata, internal streams, record structure, and parsed models

### 2. Document Conversion Tools

These tools transform HWP documents into other formats using XSLT-based pipelines.

- **hwp5odt**: Converts to OpenDocument Format (ODT/FODT)
- **hwp5html**: Converts to HTML/XHTML with CSS styling
- **hwp5txt**: Extracts plain text content

All conversion tools are marked as **experimental** in the project documentation and may produce incomplete or imperfect conversions for complex documents.

### 3. Visualization Tools

- **hwp5view**: Experimental document viewer using WebKitGTK+ for visual rendering

**Sources:** [README:9-10](), [CHANGES:72](), [docs/hwp5proc.rst:1-253]()

## Command-Line Tool to Code Module Mapping

The following diagram shows how command-line invocations map to specific Python modules and their internal structure.

```mermaid
graph TB
    subgraph "User Space"
        user["$ hwp5proc version file.hwp"]
    end
    
    subgraph "hwp5.hwp5proc Module"
        main_argparser["main_argparser()<br/>ArgumentParser"]
        main_func["main(args)"]
        subcommands["Subcommand Modules<br/>hwp5.proc.*"]
    end
    
    subgraph "hwp5.proc Submodules"
        version_mod["hwp5.proc.version"]
        header_mod["hwp5.proc.header"]
        summaryinfo_mod["hwp5.proc.summaryinfo"]
        ls_mod["hwp5.proc.ls"]
        cat_mod["hwp5.proc.cat"]
        unpack_mod["hwp5.proc.unpack"]
        records_mod["hwp5.proc.records"]
        models_mod["hwp5.proc.models"]
        find_mod["hwp5.proc.find"]
        xml_mod["hwp5.proc.xml"]
        rawunz_mod["hwp5.proc.rawunz"]
        diststream_mod["hwp5.proc.diststream"]
    end
    
    subgraph "Core Classes"
        Hwp5File["Hwp5File<br/>hwp5.filestructure"]
        OleStorage["OleStorage<br/>hwp5.storage"]
        RecordStream["recordstream<br/>hwp5.recordstream"]
    end
    
    user --> main_func
    main_func --> main_argparser
    main_argparser --> subcommands
    
    subcommands --> version_mod
    subcommands --> header_mod
    subcommands --> summaryinfo_mod
    subcommands --> ls_mod
    subcommands --> cat_mod
    subcommands --> unpack_mod
    subcommands --> records_mod
    subcommands --> models_mod
    subcommands --> find_mod
    subcommands --> xml_mod
    subcommands --> rawunz_mod
    subcommands --> diststream_mod
    
    version_mod --> Hwp5File
    header_mod --> Hwp5File
    summaryinfo_mod --> Hwp5File
    ls_mod --> Hwp5File
    cat_mod --> Hwp5File
    unpack_mod --> Hwp5File
    records_mod --> RecordStream
    models_mod --> RecordStream
    find_mod --> RecordStream
    xml_mod --> Hwp5File
    
    Hwp5File --> OleStorage
    Hwp5File --> RecordStream
```

**Sources:** [setup.py:180-189](), [docs/hwp5proc.rst:1-253]()

## hwp5proc Subcommand Organization

The `hwp5proc` tool is the primary interface for document analysis. It provides multiple subcommands organized by function.

| Category | Subcommands | Purpose |
|----------|-------------|---------|
| **Metadata** | `version`, `header`, `summaryinfo` | Extract document metadata and properties |
| **Stream Access** | `ls`, `cat`, `unpack` | List, extract, and unpack internal OLE streams |
| **Structure Analysis** | `records`, `models` | Parse and display record/model structure |
| **Search** | `find` | Search for specific models or records |
| **Transformation** | `xml` | Convert to XML representation |
| **Utilities** | `rawunz`, `diststream` | Decompress and decode special streams |

### Subcommand Progression

Commands are designed to work in a progression from high-level to low-level inspection:

```
version → header → summaryinfo
   ↓
ls → cat → unpack
   ↓
records → models → find
   ↓
xml
```

**Sources:** [docs/hwp5proc.rst:10-253](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:20-237]()

## Common Usage Patterns

### Pattern 1: Document Inspection Workflow

```bash
# Check file version
hwp5proc version document.hwp

# View file header
hwp5proc header document.hwp

# List internal streams
hwp5proc ls document.hwp

# Extract a specific stream
hwp5proc cat document.hwp DocInfo > docinfo.bin
```

### Pattern 2: Record and Model Analysis

```bash
# View records in a stream
hwp5proc records document.hwp DocInfo

# View parsed models
hwp5proc models document.hwp DocInfo

# Find specific model types
hwp5proc find --model=Paragraph document.hwp
```

### Pattern 3: Conversion Pipeline

```bash
# Convert to XML intermediate format
hwp5proc xml document.hwp > document.xml

# Convert to OpenDocument Format
hwp5odt document.hwp -o output.odt

# Convert to HTML
hwp5html document.hwp -o output.xhtml

# Extract plain text
hwp5txt document.hwp -o output.txt
```

**Sources:** [docs/hwp5proc.rst:71-231]()

## Tool Dependencies and Requirements

### Runtime Dependencies

All command-line tools share the core runtime dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `cryptography` | ≥ 40.0.1 | Distribution document decryption |
| `lxml` | ≥ 4.9.2 | XML processing and XSLT transformation |
| `olefile` | ≥ 0.46 | OLE2 compound file parsing |

### Optional Dependencies

Certain tools have optional dependencies for extended functionality:

- **hwp5view**: Requires `webkitgtk+` for GUI rendering
- **hwp5odt/html/txt**: Can use external `xsltproc` and `xmllint` from `libxml2-utils` as alternatives to lxml

### Environment Variables

The conversion tools respect optional environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `PYHWP_XSLTPROC` | Path to xsltproc executable | Search in `$PATH` |
| `PYHWP_XMLLINT` | Path to xmllint executable | Search in `$PATH` |

**Sources:** [CHANGES:7-8](), [README:24-30](), [docs/translated/ko/LC_MESSAGES/converters.po:86-91]()

## Internationalization Support

The command-line tools include full internationalization support with message catalogs in multiple languages.

### Translation Domains

Each tool has its own message domain for modular translation:

| Tool | Domain | Message Catalog Path |
|------|--------|---------------------|
| hwp5proc | `hwp5proc` | `hwp5/locale/*/LC_MESSAGES/hwp5proc.mo` |
| hwp5html | `hwp5html` | `hwp5/locale/*/LC_MESSAGES/hwp5html.mo` |
| hwp5odt | `hwp5odt` | `hwp5/locale/*/LC_MESSAGES/hwp5odt.mo` |
| hwp5txt | `hwp5txt` | `hwp5/locale/*/LC_MESSAGES/hwp5txt.mo` |
| hwp5view | `hwp5view` | `hwp5/locale/*/LC_MESSAGES/hwp5view.mo` |

### Supported Languages

The project provides Korean translations for all command-line tools, reflecting the primary user base for HWP documents.

**Sources:** [setup.py:96-102](), [setup.py:170](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:1-237]()

## Tool Evolution and Version History

### Major Feature Additions

The command-line tools have evolved significantly across versions:

| Version | Tool | Feature Added |
|---------|------|---------------|
| 0.1b8 | hwp5view | Experimental viewer with webkitgtk+ |
| 0.1b8 | hwp5proc | `xml --formats` (flat, nested) |
| 0.1b8 | hwp5proc | `models --events` (experimental) |
| 0.1b8 | hwp5proc | `find --from-stdin`, `find --format` |
| 0.1b7 | hwp5proc | Distribution document support |
| 0.1b4 | hwp5proc | `records --raw-header` |
| 0.1b4 | hwp5odt | `--document` option for FODT output |
| 0.1b4 | hwp5odt | `--styles`, `--content` options |
| 0.1b3 | hwp5proc | `records --raw-payload` |
| 0.1b9 | hwp5html | Horizontal page layouts, single page layout |

### Framework Changes

| Version | Change |
|---------|--------|
| 0.1b13 | Replaced docopt with argparse for argument parsing |
| 0.1b12 | Added Python 3.x support |
| 0.1b11 | Removed PyCrypto dependency, added cryptography |

**Sources:** [CHANGES:1-125]()

## Integration with Core Library

All command-line tools are thin wrappers around the core library APIs. The typical execution flow:

1. **Argument Parsing**: Tools use argparse to process command-line arguments
2. **File Opening**: Create `Hwp5File` instance from input path
3. **Operation Execution**: Call appropriate core library functions
4. **Output Formatting**: Format results for console output

```mermaid
graph LR
    CLI["Command-Line<br/>Invocation"] --> ArgParse["Argument<br/>Parsing<br/>argparse"]
    ArgParse --> Open["Open File<br/>Hwp5File()"]
    Open --> Execute["Execute<br/>Core Library<br/>Functions"]
    Execute --> Format["Format<br/>Output"]
    Format --> Display["Display to<br/>stdout/file"]
    
    Execute --> |"hwp5proc"| ProcOps["version()<br/>header()<br/>records()<br/>models()"]
    Execute --> |"hwp5odt"| OdtOps["transform_xsl()<br/>package_odt()"]
    Execute --> |"hwp5html"| HtmlOps["transform_xsl()<br/>generate_css()"]
    Execute --> |"hwp5txt"| TxtOps["extract_text()"]
```

**Sources:** [setup.py:180-189](), [CHANGES:27]()

## Error Handling and Exit Codes

The command-line tools follow Unix conventions for exit codes and error reporting:

- **Exit Code 0**: Successful execution
- **Exit Code 1**: General errors (file not found, parsing errors)
- **Exit Code 2**: Command-line argument errors

Errors are reported to stderr, while normal output goes to stdout, enabling proper Unix pipeline usage.

**Sources:** [setup.py:180-189]()

## Performance Considerations

### Processing Large Files

- **hwp5proc records/models**: Process records incrementally, suitable for large documents
- **hwp5proc xml**: Requires loading entire document into memory
- **Conversion tools**: Memory usage depends on document complexity

### Caching and Incremental Processing

Some subcommands support incremental processing:

- `hwp5proc records --range=0-10`: Process only specified record range
- `hwp5proc models --seqno=4`: Display specific model by sequence number

**Sources:** [docs/hwp5proc.rst:130-185]()

---

# Page: hwp5proc - Document Processing

# hwp5proc - Document Processing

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
- [requirements.in](requirements.in)

</details>



## Purpose and Scope

This page provides a comprehensive reference for `hwp5proc`, the primary command-line tool for analyzing and inspecting HWP v5 files. The tool offers 12+ subcommands organized into four functional categories: metadata extraction, stream manipulation, structural analysis, and format transformation.

For document format conversion (ODT, HTML, text), see [Document Converters](#4.2). For the experimental GUI viewer, see [hwp5view - Document Viewer](#4.3).

## Overview

`hwp5proc` is the main inspection and analysis tool in the pyhwp ecosystem. It provides low-level access to HWP file internals, enabling users to examine file structure, extract embedded data, parse record streams, and transform documents into XML for further processing.

The tool follows the Unix philosophy: each subcommand does one specific task well, and commands can be composed via pipes for complex workflows.

**Sources:** [docs/hwp5proc.rst:1-8](), [pyhwp/hwp5/proc/__init__.py](), [README:9-10]()

## System Architecture Context

```mermaid
graph TB
    subgraph "User Interface"
        CLI["Command Line"]
    end
    
    subgraph "hwp5proc Entry Point"
        MAIN["hwp5proc main<br/>pyhwp/hwp5/hwp5proc.py"]
        ARGPARSE["main_argparser()<br/>Subcommand Routing"]
    end
    
    subgraph "Subcommand Modules"
        VERSION["version.py<br/>version_main()"]
        HEADER["header.py<br/>header_main()"]
        SUMMARYINFO["summaryinfo.py<br/>summaryinfo_main()"]
        LS["ls.py<br/>ls_main()"]
        CAT["cat.py<br/>cat_main()"]
        UNPACK["unpack.py<br/>unpack_main()"]
        RECORDS["records.py<br/>records_main()"]
        MODELS["models.py<br/>models_main()"]
        FIND["find.py<br/>find_main()"]
        XML["xml.py<br/>xml_main()"]
        RAWUNZ["rawunz.py<br/>rawunz_main()"]
        DISTSTREAM["diststream.py<br/>diststream_main()"]
    end
    
    subgraph "Core Library"
        HWP5FILE["Hwp5File<br/>filestructure.py"]
        RECORDSTREAM["RecordStream<br/>recordstream.py"]
        BINMODEL["BinModel Parsing<br/>binmodel/"]
        XMLMODEL["XML Generation<br/>xmlmodel/"]
        STORAGE["OLE Storage<br/>storage/"]
    end
    
    CLI --> MAIN
    MAIN --> ARGPARSE
    
    ARGPARSE --> VERSION
    ARGPARSE --> HEADER
    ARGPARSE --> SUMMARYINFO
    ARGPARSE --> LS
    ARGPARSE --> CAT
    ARGPARSE --> UNPACK
    ARGPARSE --> RECORDS
    ARGPARSE --> MODELS
    ARGPARSE --> FIND
    ARGPARSE --> XML
    ARGPARSE --> RAWUNZ
    ARGPARSE --> DISTSTREAM
    
    VERSION --> HWP5FILE
    HEADER --> HWP5FILE
    SUMMARYINFO --> HWP5FILE
    LS --> HWP5FILE
    CAT --> HWP5FILE
    UNPACK --> HWP5FILE
    
    RECORDS --> RECORDSTREAM
    MODELS --> RECORDSTREAM
    MODELS --> BINMODEL
    FIND --> BINMODEL
    
    XML --> XMLMODEL
    XML --> HWP5FILE
    
    HWP5FILE --> STORAGE
    RECORDSTREAM --> STORAGE
```

**Sources:** [docs/hwp5proc.rst:1-253](), [pyhwp/hwp5/proc/__init__.py]()

## Command Organization

The 12 subcommands are functionally organized into four categories, each covered in detail on dedicated child pages:

| Category | Subcommands | Child Page | Purpose |
|----------|-------------|------------|---------|
| **Metadata Commands** | `version`, `header`, `summaryinfo` | [4.1.1](#4.1.1) | Extract document metadata and file information |
| **Stream Commands** | `ls`, `cat`, `unpack` | [4.1.2](#4.1.2) | List, extract, and manipulate internal OLE streams |
| **Record and Model Commands** | `records`, `models`, `find` | [4.1.3](#4.1.3) | Parse and analyze record structure and binary models |
| **XML and Transformation Commands** | `xml`, `rawunz`, `diststream` | [4.1.4](#4.1.4) | Transform formats and handle compressed/encrypted data |

**Sources:** [docs/hwp5proc.rst:10-253](), [pyhwp/hwp5/proc/]()

## Internal Architecture

### Command Dispatch Flow

```mermaid
graph LR
    USER["User invokes:<br/>hwp5proc <cmd> <args>"]
    
    ENTRY["hwp5proc entry point<br/>hwp5.hwp5proc.main()"]
    
    PARSER["main_argparser()<br/>argparse.ArgumentParser"]
    
    SUBPARSER["Subparser Lookup<br/>cmd → module.main_func"]
    
    CMDMODULE["Command Module<br/>pyhwp/hwp5/proc/<cmd>.py"]
    
    EXECUTE["Execute:<br/><cmd>_main(args)"]
    
    OUTPUT["Output to stdout/file"]
    
    USER --> ENTRY
    ENTRY --> PARSER
    PARSER --> SUBPARSER
    SUBPARSER --> CMDMODULE
    CMDMODULE --> EXECUTE
    EXECUTE --> OUTPUT
```

**Sources:** [pyhwp/hwp5/hwp5proc.py](), [docs/hwp5proc.rst:4-8]()

### Data Flow Layers

The subcommands operate at different abstraction layers of the HWP file structure:

```mermaid
graph TB
    subgraph "Layer 1: File Level"
        L1_VERSION["version<br/>Read signature bytes"]
        L1_HEADER["header<br/>Parse FileHeader"]
        L1_SUMMARY["summaryinfo<br/>Read SummaryInfo stream"]
    end
    
    subgraph "Layer 2: Storage Level"
        L2_LS["ls<br/>List OLE streams"]
        L2_CAT["cat<br/>Extract stream bytes"]
        L2_UNPACK["unpack<br/>Extract all streams"]
    end
    
    subgraph "Layer 3: Record Level"
        L3_RECORDS["records<br/>Parse record headers"]
        L3_RAWUNZ["rawunz<br/>Decompress raw streams"]
        L3_DISTSTREAM["diststream<br/>Decrypt dist docs"]
    end
    
    subgraph "Layer 4: Model Level"
        L4_MODELS["models<br/>Parse to BinModel"]
        L4_FIND["find<br/>Query BinModel instances"]
        L4_XML["xml<br/>Convert to XML tree"]
    end
    
    HWP["HWP v5 File"]
    
    HWP --> L1_VERSION
    HWP --> L1_HEADER
    HWP --> L1_SUMMARY
    
    HWP --> L2_LS
    HWP --> L2_CAT
    HWP --> L2_UNPACK
    
    L2_CAT -.stream bytes.-> L3_RECORDS
    L2_CAT -.compressed.-> L3_RAWUNZ
    L2_CAT -.encrypted.-> L3_DISTSTREAM
    
    L3_RECORDS -.record stream.-> L4_MODELS
    L4_MODELS -.model stream.-> L4_FIND
    L4_MODELS -.model tree.-> L4_XML
```

**Sources:** [docs/hwp5proc.rst:10-253](), [CHANGES:73-94]()

## Command-to-Module Mapping

Each subcommand is implemented as a separate module under `pyhwp/hwp5/proc/`:

| Subcommand | Module Path | Entry Function | Line Reference |
|------------|-------------|----------------|----------------|
| `version` | `pyhwp/hwp5/proc/version.py` | `version_main()` | [pyhwp/hwp5/proc/version.py]() |
| `header` | `pyhwp/hwp5/proc/header.py` | `header_main()` | [pyhwp/hwp5/proc/header.py]() |
| `summaryinfo` | `pyhwp/hwp5/proc/summaryinfo.py` | `summaryinfo_main()` | [pyhwp/hwp5/proc/summaryinfo.py]() |
| `ls` | `pyhwp/hwp5/proc/ls.py` | `ls_main()` | [pyhwp/hwp5/proc/ls.py]() |
| `cat` | `pyhwp/hwp5/proc/cat.py` | `cat_main()` | [pyhwp/hwp5/proc/cat.py]() |
| `unpack` | `pyhwp/hwp5/proc/unpack.py` | `unpack_main()` | [pyhwp/hwp5/proc/unpack.py]() |
| `records` | `pyhwp/hwp5/proc/records.py` | `records_main()` | [pyhwp/hwp5/proc/records.py]() |
| `models` | `pyhwp/hwp5/proc/models.py` | `models_main()` | [pyhwp/hwp5/proc/models.py]() |
| `find` | `pyhwp/hwp5/proc/find.py` | `find_main()` | [pyhwp/hwp5/proc/find.py]() |
| `xml` | `pyhwp/hwp5/proc/xml.py` | `xml_main()` | [pyhwp/hwp5/proc/xml.py]() |
| `rawunz` | `pyhwp/hwp5/proc/rawunz.py` | `rawunz_main()` | [pyhwp/hwp5/proc/rawunz.py]() |
| `diststream` | `pyhwp/hwp5/proc/diststream.py` | `diststream_main()` | [pyhwp/hwp5/proc/diststream.py]() |

**Sources:** [pyhwp/hwp5/proc/](), [docs/hwp5proc.rst:10-253]()

## Core Dependencies

### File Access Pattern

```mermaid
graph LR
    CMDMODULE["Command Module<br/>proc/<cmd>.py"]
    
    HWP5FILE["Hwp5File class<br/>filestructure.py"]
    
    STORAGE["OLE Storage<br/>storage.py"]
    
    OLEFILE["olefile library<br/>External dependency"]
    
    STREAMS["Internal Streams<br/>FileHeader, DocInfo,<br/>BodyText/*, BinData/*"]
    
    CMDMODULE -->|"open_hwp5file()"| HWP5FILE
    HWP5FILE -->|"self.storage"| STORAGE
    STORAGE -->|"olefile.OleFile"| OLEFILE
    HWP5FILE -->|"get_stream()"| STREAMS
```

**Sources:** [pyhwp/hwp5/filestructure.py](), [pyhwp/hwp5/storage.py](), [requirements.in:3]()

### Record Processing Pattern

For commands that work with record streams (`records`, `models`, `find`):

```mermaid
graph TD
    INPUT["Input: Stream bytes"]
    
    RECORDSTREAM["RecordStream<br/>recordstream.py<br/>decompression + parsing"]
    
    RECORDS["Record Iterator<br/>yields (tagid, level, data)"]
    
    BINMODEL["BinModel Parser<br/>binmodel/<br/>type-specific parsing"]
    
    MODELS["Model Instances<br/>Paragraph, CharShape, etc."]
    
    OUTPUT["Output: JSON/text/XML"]
    
    INPUT --> RECORDSTREAM
    RECORDSTREAM --> RECORDS
    RECORDS -->|"models command"| BINMODEL
    BINMODEL --> MODELS
    MODELS --> OUTPUT
    
    RECORDS -->|"records command"| OUTPUT
```

**Sources:** [pyhwp/hwp5/recordstream.py](), [pyhwp/hwp5/binmodel/](), [docs/hwp5proc.rst:119-185]()

## Common Usage Patterns

### Pipeline Composition

Commands are designed to be composable via Unix pipes:

```
# Extract a stream → parse records → filter models
$ hwp5proc cat file.hwp BodyText/Section0 | \
  hwp5proc records -V 5.0.1.7 | \
  hwp5proc models -V 5.0.1.7 | \
  hwp5proc find --model=Paragraph
```

**Sources:** [docs/hwp5proc.rst:138-146](), [docs/hwp5proc.rst:177-185]()

### Virtual Stream Access

Many commands support `--vstreams` to access pre-processed virtual streams:

```
# Access decoded text without manual encoding conversion
$ hwp5proc cat --vstreams file.hwp PrvText.utf8

# Access human-readable FileHeader
$ hwp5proc cat --vstreams file.hwp FileHeader.txt
```

**Sources:** [docs/hwp5proc.rst:79-97](), [docs/hwp5proc.rst:114-118]()

### Cross-Command Workflows

```mermaid
graph LR
    UNPACK["hwp5proc unpack<br/>Extract all streams"]
    
    RECORDS["hwp5proc records<br/>Analyze structure"]
    
    MODELS["hwp5proc models<br/>Parse semantics"]
    
    XML["hwp5proc xml<br/>Full XML conversion"]
    
    XSLT["xsltproc<br/>Transform to ODT/HTML"]
    
    UNPACK -.inspect streams.-> RECORDS
    RECORDS -.analyze records.-> MODELS
    MODELS -.convert full doc.-> XML
    XML -.apply stylesheet.-> XSLT
```

**Sources:** [docs/hwp5proc.rst:109-118](), [docs/hwp5proc.rst:219-231]()

## Evolution and Features

Key features added across versions:

| Version | Feature | Subcommand | Description |
|---------|---------|------------|-------------|
| 0.1b3 | Raw payload extraction | `records` | `--raw-payload` option |
| 0.1b4 | Raw header extraction | `records` | `--raw-header` option |
| 0.1b5 | No XML declaration | `xml` | `--no-xml-decl` option |
| 0.1b6 | Experimental XML | `xml` | Command marked experimental |
| 0.1b7 | Distribution docs | `diststream` | Support for dist doc decoding |
| 0.1b8 | XML formats | `xml` | `--formats` (flat/nested) option |
| 0.1b8 | Model events | `models` | `--events` (experimental) |
| 0.1b8 | Find from stdin | `find` | `--from-stdin` option |
| 0.1b9 | SHA1 offset fix | `diststream` | By Hodong Kim |
| 0.1b12 | Argparse migration | All | Replace docopt with argparse |

**Sources:** [CHANGES:27-125]()

## Implementation Details

### Argument Parsing Structure

Since version 0.1b12, `hwp5proc` uses `argparse` with subparsers:

```mermaid
graph TB
    MAIN["main_argparser()<br/>Root ArgumentParser"]
    
    SUBPARSERS["add_subparsers()<br/>Command dispatcher"]
    
    VERSION_PARSER["version subparser"]
    HEADER_PARSER["header subparser"]
    LS_PARSER["ls subparser"]
    CAT_PARSER["cat subparser"]
    RECORDS_PARSER["records subparser"]
    MODELS_PARSER["models subparser"]
    FIND_PARSER["find subparser"]
    XML_PARSER["xml subparser"]
    
    MAIN --> SUBPARSERS
    SUBPARSERS --> VERSION_PARSER
    SUBPARSERS --> HEADER_PARSER
    SUBPARSERS --> LS_PARSER
    SUBPARSERS --> CAT_PARSER
    SUBPARSERS --> RECORDS_PARSER
    SUBPARSERS --> MODELS_PARSER
    SUBPARSERS --> FIND_PARSER
    SUBPARSERS --> XML_PARSER
```

**Sources:** [CHANGES:27](), [docs/hwp5proc.rst:4-8]()

### Common Options

All file-reading commands share common options:

- `--loglevel`: Control logging verbosity (DEBUG, INFO, WARNING, ERROR)
- `--logfile`: Redirect logs to a file
- `-V, --format-version`: Specify HWP format version for stdin input

**Sources:** [docs/hwp5proc.rst](), [pyhwp/hwp5/proc/]()

## See Also

- [4.1.1 - Metadata Commands](#4.1.1): Details on `version`, `header`, `summaryinfo`
- [4.1.2 - Stream Commands](#4.1.2): Details on `ls`, `cat`, `unpack`
- [4.1.3 - Record and Model Commands](#4.1.3): Details on `records`, `models`, `find`
- [4.1.4 - XML and Transformation Commands](#4.1.4): Details on `xml`, `rawunz`, `diststream`
- [3.2 - Parsing Pipeline](#3.2): Understanding the four-layer parsing architecture
- [4.2 - Document Converters](#4.2): High-level conversion tools (ODT, HTML, text)

**Sources:** [docs/hwp5proc.rst:1-253](), [README:1-74]()

---

# Page: Metadata Commands

# Metadata Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [misc/test-cli.in](misc/test-cli.in)
- [misc/test-cli.py](misc/test-cli.py)

</details>



## Purpose and Scope

This page documents the metadata extraction commands provided by `hwp5proc`: `version`, `header`, and `summaryinfo`. These commands allow users to inspect document-level metadata without processing the full content of HWP files.

For commands that work with internal streams and file structure, see [Stream Commands](#4.1.2). For deep structural analysis of records and models, see [Record and Model Commands](#4.1.3).

## Overview

The metadata commands operate at the outermost layers of the HWP file structure, extracting information from:
- The file format signature and version identifier
- The FileHeader stream containing document flags and configuration
- The SummaryInformation stream containing document properties (title, author, keywords, etc.)

These commands are implemented as subcommands of `hwp5proc` and are the fastest way to inspect basic document information.

## Command Summary

| Command | Purpose | Primary Data Source | Output Format |
|---------|---------|---------------------|---------------|
| `version` | File format version | FileHeader signature | Plain text (version string) |
| `header` | File header metadata | FileHeader stream | Key-value pairs |
| `summaryinfo` | Document properties | \x05SummaryInformation | Key-value pairs |

Sources: [docs/hwp5proc.rst:13-47](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:45-88]()

## Command Architecture

```mermaid
graph TD
    CLI["hwp5proc CLI Entry Point"]
    
    subgraph "Metadata Commands"
        VERSION["version subcommand<br/>hwp5.proc.version"]
        HEADER["header subcommand<br/>hwp5.proc.header"]
        SUMMARY["summaryinfo subcommand<br/>hwp5.proc.summaryinfo"]
    end
    
    subgraph "Core Library"
        HWP5FILE["Hwp5File class<br/>hwp5.filestructure"]
        STORAGE["OLE Storage Layer<br/>olefile"]
    end
    
    subgraph "HWP File Structure"
        FILEHEADER["FileHeader stream<br/>32-byte header"]
        SUMINFO["\x05SummaryInformation<br/>OLE property set"]
        DOCINFO["DocInfo stream"]
        BODYTEXT["BodyText/* streams"]
    end
    
    CLI --> VERSION
    CLI --> HEADER
    CLI --> SUMMARY
    
    VERSION --> HWP5FILE
    HEADER --> HWP5FILE
    SUMMARY --> HWP5FILE
    
    HWP5FILE --> STORAGE
    STORAGE --> FILEHEADER
    STORAGE --> SUMINFO
    
    FILEHEADER -.header command reads.-> HEADER
    SUMINFO -.summaryinfo reads.-> SUMMARY
    FILEHEADER -.version extracts from.-> VERSION
    
    DOCINFO -.not accessed by<br/>metadata commands.-> HWP5FILE
    BODYTEXT -.not accessed by<br/>metadata commands.-> HWP5FILE
```

**Metadata Command Data Flow**: This diagram shows how metadata commands access different parts of the HWP file structure without requiring full document parsing. The commands operate directly on the storage layer.

Sources: [docs/hwp5proc.rst:1-47](), [pyhwp/hwp5/proc/__init__.py:1]()

## Command Reference

### version Command

**Purpose**: Extract and display the HWP file format version from the document signature.

**Module**: `hwp5.proc.version`

**Implementation Location**: [pyhwp/hwp5/proc/version.py]()

**Usage**:
```bash
hwp5proc version <hwp5file>
```

**Output Format**: Version string in the format `M.m.b.r` (major.minor.build.revision), e.g., `5.0.1.7`

**Data Source**: The version is extracted from the FileHeader stream's signature field, which contains the string "HWP Document File" followed by version bytes.

**Example**:
```bash
$ hwp5proc version sample-5017.hwp
5.0.1.7
```

**Use Cases**:
- Quick version identification for compatibility checking
- Batch processing to filter files by version
- Automated scripts that need to handle different HWP versions

Sources: [docs/hwp5proc.rst:13-23](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:47-54]()

### header Command

**Purpose**: Display the complete FileHeader structure including all document configuration flags.

**Module**: `hwp5.proc.header`

**Implementation Location**: [pyhwp/hwp5/proc/header.py]()

**Usage**:
```bash
hwp5proc header <hwp5file>
```

**Output Format**: Key-value pairs showing all FileHeader fields.

**FileHeader Structure Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `signature` | String | "HWP Document File" |
| `version` | Version | File format version (M.m.b.r) |
| `compressed` | Boolean | Whether streams are compressed |
| `password` | Boolean | Password protection flag |
| `distributable` | Boolean | Distribution document flag |
| `script` | Boolean | Contains scripts |
| `drm` | Boolean | DRM protected |
| `xmltemplate_storage` | Boolean | Has XML template storage |
| `history` | Boolean | Has revision history |
| `cert_signed` | Boolean | Digital signature present |
| `cert_encrypted` | Boolean | Certificate encryption |
| `cert_signature_extra` | Boolean | Extra signature data |
| `cert_drm` | Boolean | Certificate-based DRM |
| `ccl` | Boolean | CCL (Content Control List) |

**Example Output**:
```
ccl: 0
cert_drm: 0
cert_encrypted: 0
cert_signature_extra: 0
cert_signed: 0
compressed: 1
distributable: 0
drm: 0
history: 0
password: 0
script: 0
signature: HWP Document File
version: 5.0.1.7
xmltemplate_storage: 0
```

**Use Cases**:
- Check if a document is compressed (most common case)
- Detect password-protected or DRM-protected documents
- Identify distribution documents (with limited editing capability)
- Security auditing for script or signature presence

Sources: [docs/hwp5proc.rst:25-35](), [docs/hwp5proc.rst:71-96](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:70-77]()

### summaryinfo Command

**Purpose**: Extract OLE document summary information including title, author, keywords, and other metadata.

**Module**: `hwp5.proc.summaryinfo`

**Implementation Location**: [pyhwp/hwp5/proc/summaryinfo.py]()

**Usage**:
```bash
hwp5proc summaryinfo <hwp5file>
```

**Output Format**: Key-value pairs from the OLE SummaryInformation property set.

**SummaryInformation Fields**:

| Property | Description |
|----------|-------------|
| `title` | Document title |
| `subject` | Document subject |
| `author` | Original author name |
| `keywords` | Search keywords |
| `comments` | User comments |
| `template` | Template filename |
| `last_saved_by` | Last modifier name |
| `revision_number` | Revision count |
| `total_editing_time` | Total edit duration |
| `last_printed` | Last print timestamp |
| `create_time` | Creation timestamp |
| `last_saved_time` | Last save timestamp |
| `num_pages` | Page count |
| `num_words` | Word count |
| `num_chars` | Character count |
| `thumbnail` | Preview image (if present) |
| `appname` | Creating application name |

**Data Format**: The SummaryInformation stream follows the OLE2 property set specification and is stored in the `\x05SummaryInformation` stream within the HWP file's OLE compound document structure.

**Use Cases**:
- Document discovery and cataloging
- Metadata extraction for search indexing
- Author and timestamp tracking
- Quick document statistics (pages, words, characters)

Sources: [docs/hwp5proc.rst:37-47](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:79-88]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "Command Modules"
        VCMD["version.py<br/>main() function"]
        HCMD["header.py<br/>main() function"]
        SCMD["summaryinfo.py<br/>main() function"]
    end
    
    subgraph "Core File Access"
        HWP5["Hwp5File<br/>filestructure module"]
        FHEADER["FileHeader class<br/>32-byte structure"]
        OLE["olefile.OleFileIO<br/>OLE2 storage"]
    end
    
    subgraph "Data Parsing"
        HPARSE["FileHeader parser<br/>fixed structure"]
        SPARSE["PropertySet parser<br/>OLE2 format"]
    end
    
    subgraph "Output"
        VOUT["Version string"]
        HOUT["Header dict"]
        SOUT["Summary dict"]
    end
    
    VCMD --> HWP5
    HCMD --> HWP5
    SCMD --> HWP5
    
    HWP5 --> OLE
    
    VCMD --> FHEADER
    HCMD --> FHEADER
    
    FHEADER --> HPARSE
    HPARSE --> HOUT
    HPARSE --> VOUT
    
    SCMD --> OLE
    OLE --> SPARSE
    SPARSE --> SOUT
    
    VOUT -.stdout.-> USER["User"]
    HOUT -.stdout.-> USER
    SOUT -.stdout.-> USER
```

**Command Implementation Flow**: Each metadata command follows a similar pattern: open the HWP file via `Hwp5File`, access the appropriate stream through the OLE storage layer, parse the data structure, and output formatted results.

Sources: [pyhwp/hwp5/proc/version.py](), [pyhwp/hwp5/proc/header.py](), [pyhwp/hwp5/proc/summaryinfo.py]()

## Data Extraction Process

The metadata commands operate in a minimal processing pipeline:

```mermaid
graph LR
    INPUT["HWP File<br/>.hwp"]
    
    subgraph "Layer 1: Storage"
        OPEN["Open OLE Storage<br/>olefile.OleFileIO"]
        LOCATE["Locate Stream"]
    end
    
    subgraph "Layer 2: Raw Read"
        READFH["Read FileHeader<br/>32 bytes"]
        READSI["Read SummaryInfo<br/>variable length"]
    end
    
    subgraph "Layer 3: Parse"
        PARSEFH["Parse FileHeader<br/>fixed structure"]
        PARSESI["Parse PropertySet<br/>OLE2 format"]
    end
    
    subgraph "Output"
        VERSION["version output"]
        HEADER["header output"]
        SUMMARY["summaryinfo output"]
    end
    
    INPUT --> OPEN
    OPEN --> LOCATE
    
    LOCATE --> READFH
    LOCATE --> READSI
    
    READFH --> PARSEFH
    PARSEFH --> VERSION
    PARSEFH --> HEADER
    
    READSI --> PARSESI
    PARSESI --> SUMMARY
```

**Note**: Unlike other `hwp5proc` commands that process records and models, metadata commands operate entirely at the storage and header level. They do not:
- Decompress streams (Layer 2 in full pipeline)
- Parse record structures (Layer 3 in full pipeline)
- Build binary models (Layer 4 in full pipeline)

This makes them extremely fast and suitable for batch operations on large document collections.

Sources: [docs/hwp5proc.rst:1-47](), High-Level Architecture Diagram 2

## Common Options

All metadata commands support the standard `hwp5proc` options:

| Option | Description |
|--------|-------------|
| `-h, --help` | Display command help |
| `--loglevel LEVEL` | Set logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| `--logfile FILE` | Write logs to file instead of stderr |

**Example with Options**:
```bash
# With logging
hwp5proc --loglevel=DEBUG header sample.hwp

# With log file
hwp5proc --logfile=header.log header sample.hwp
```

Sources: [docs/hwp5proc.rst:1-8](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:20-44]()

## Practical Usage Examples

### Batch Version Detection

Identify all files and their versions in a directory:

```bash
for file in *.hwp; do
    version=$(hwp5proc version "$file")
    echo "$file: $version"
done
```

### Check Compression Status

Determine if files need decompression:

```bash
hwp5proc header document.hwp | grep compressed
# Output: compressed: 1
```

### Extract Document Metadata for Indexing

Create a simple metadata catalog:

```bash
#!/bin/bash
for file in *.hwp; do
    echo "=== $file ==="
    hwp5proc summaryinfo "$file"
    echo ""
done > catalog.txt
```

### Identify Password-Protected Files

Screen documents before batch processing:

```bash
if hwp5proc header protected.hwp | grep -q "password: 1"; then
    echo "Password protected - skipping"
else
    echo "Not protected - processing"
    hwp5proc xml protected.hwp > output.xml
fi
```

### Integration with Other Tools

Pipe to JSON for structured processing:

```bash
# Convert header output to JSON (requires custom script)
hwp5proc header document.hwp | python -c "
import sys
data = {}
for line in sys.stdin:
    key, value = line.strip().split(': ', 1)
    data[key] = value
import json
print(json.dumps(data, indent=2))
"
```

Sources: [docs/hwp5proc.rst:71-96]()

## Performance Characteristics

Metadata commands are optimized for speed:

| Command | Typical Time | Data Read | Decompression Required |
|---------|--------------|-----------|------------------------|
| `version` | <10ms | ~32 bytes | No |
| `header` | <10ms | ~32 bytes | No |
| `summaryinfo` | <50ms | Variable (typically <10KB) | No |

These commands are significantly faster than full document processing operations like `xml`, `models`, or `records` because they:
1. Only read specific streams from the OLE storage
2. Do not decompress document content
3. Do not parse record structures
4. Do not build binary models or XML trees

This makes them ideal for:
- Pre-processing filters in batch operations
- Quick document triage and classification
- Metadata extraction pipelines
- Document management system integration

Sources: High-Level Architecture Diagram 2

## Error Handling

Common errors and their meanings:

| Error | Cause | Solution |
|-------|-------|----------|
| "Not an OLE2 file" | Invalid HWP file or corrupt | Verify file integrity |
| "Stream not found" | Incomplete or damaged file | Check file completeness |
| "Invalid version" | Non-HWP5 file (e.g., HWP3) | Use appropriate tool for file version |
| "Permission denied" | File access restrictions | Check file permissions |

**Example Error Output**:
```bash
$ hwp5proc header corrupted.hwp
ERROR: Not an OLE2 file
```

Sources: [pyhwp/hwp5/proc/version.py](), [pyhwp/hwp5/proc/header.py](), [pyhwp/hwp5/proc/summaryinfo.py]()

## Related Commands

For additional file inspection capabilities:

- **[ls](#4.1.2)**: List all streams in the document
- **[cat](#4.1.2)**: Extract raw stream contents  
- **[unpack](#4.1.2)**: Extract all streams to a directory
- **[records](#4.1.3)**: Examine low-level record structure
- **[models](#4.1.3)**: View parsed document models

For document conversion:

- **[xml](#4.1.4)**: Convert to XML format (includes metadata)
- **[hwp5odt](#4.2.1)**: Convert to OpenDocument format
- **[hwp5txt](#4.2.3)**: Extract plain text

Sources: [docs/hwp5proc.rst:1-253](), Table of Contents

---

# Page: Stream Commands

# Stream Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [requirements.in](requirements.in)

</details>



## Purpose and Scope

This page documents the stream manipulation commands in `hwp5proc`: `ls`, `cat`, and `unpack`. These commands provide direct access to the internal stream structure of HWP v5 files, which are stored as OLE compound documents. These commands operate at the storage layer, before any parsing or model construction occurs.

For metadata extraction commands (`version`, `header`, `summaryinfo`), see [Metadata Commands](#4.1.1). For parsed record and model access, see [Record and Model Commands](#4.1.3). For information on the underlying HWP file format structure, see [HWP File Format](#3.1).

## Overview of Stream Operations

HWP v5 files use the OLE compound file format, organizing content into multiple named streams. Stream commands provide Unix-like utilities to inspect and extract these streams without requiring knowledge of the HWP binary format.

```mermaid
graph LR
    subgraph "HWP Document File"
        OLE["OLE Compound<br/>Storage"]
        FS["FileHeader"]
        DI["DocInfo"]
        BT["BodyText/Section*"]
        BD["BinData/*"]
        SI["SummaryInformation"]
        PT["PrvText"]
    end
    
    subgraph "Stream Commands"
        LS["ls command<br/>List streams"]
        CAT["cat command<br/>Extract single stream"]
        UNPACK["unpack command<br/>Extract all streams"]
    end
    
    subgraph "Output"
        STDOUT["Standard Output"]
        DIR["Directory Structure"]
    end
    
    OLE --> FS
    OLE --> DI
    OLE --> BT
    OLE --> BD
    OLE --> SI
    OLE --> PT
    
    FS --> LS
    DI --> LS
    BT --> LS
    BD --> LS
    
    FS --> CAT
    DI --> CAT
    BT --> CAT
    BD --> CAT
    
    FS --> UNPACK
    DI --> UNPACK
    BT --> UNPACK
    BD --> UNPACK
    
    CAT --> STDOUT
    UNPACK --> DIR
```

**Sources:** [docs/hwp5proc.rst:49-118](), [README:9]()

## Stream Structure

HWP v5 documents contain multiple stream types organized hierarchically:

| Stream Type | Path Pattern | Content | Compression |
|------------|--------------|---------|-------------|
| File Header | `FileHeader` | Document metadata and version | Compressed |
| Document Info | `DocInfo` | Document-level structures and styles | Compressed |
| Body Text | `BodyText/Section0`, `BodyText/Section1`, ... | Paragraph content and formatting | Compressed |
| Binary Data | `BinData/BIN0001.*`, `BinData/BIN0002.*`, ... | Embedded images and objects | Usually uncompressed |
| Preview Text | `PrvText` | Plain text preview in UTF-16LE | Uncompressed |
| Summary | `SummaryInformation` | OLE summary properties | Uncompressed |

**Sources:** [docs/hwp5proc.rst:71-96]()

## The `ls` Command

The `ls` command lists all streams present in an HWP file, similar to the Unix `ls` utility.

### Basic Usage

```
hwp5proc ls <hwp5file>
```

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Include virtual streams (computed views of data) |

### Stream Types

The command differentiates between:

- **Physical streams**: Actual streams stored in the OLE file
- **Virtual streams**: Computed representations (e.g., decompressed views, text encodings)

### Examples

List physical streams only:
```bash
hwp5proc ls samples/sample-5017.hwp
```

List including virtual streams:
```bash
hwp5proc ls --vstreams samples/sample-5017.hwp
```

Virtual streams include:
- `*.records` - Parsed record structure
- `PrvText.utf8` - UTF-8 encoded preview text
- `FileHeader.txt` - Human-readable file header

**Sources:** [docs/hwp5proc.rst:49-57](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:93-108](), [pyhwp/hwp5/proc/ls.py:1]()

## The `cat` Command

The `cat` command extracts a specific stream from an HWP file to standard output, similar to the Unix `cat` utility.

### Basic Usage

```
hwp5proc cat <hwp5file> <stream-path>
```

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Enable access to virtual streams |

### Working with Binary Streams

Binary streams (especially `BinData/*`) can be piped to other utilities:

```bash
# Identify image type
hwp5proc cat sample.hwp BinData/BIN0002.jpg | file -

# Extract image to file
hwp5proc cat sample.hwp BinData/BIN0002.jpg > BIN0002.jpg
```

### Working with Text Streams

Preview text is stored in UTF-16LE encoding:

```bash
# Convert preview text to UTF-8
hwp5proc cat sample.hwp PrvText | iconv -f utf-16le -t utf-8
```

Or use virtual streams for automatic conversion:

```bash
# Access UTF-8 encoded preview text directly
hwp5proc cat --vstreams sample.hwp PrvText.utf8
```

### Virtual Stream Access

Virtual streams provide convenient access to processed views:

```bash
# Human-readable file header
hwp5proc cat --vstreams sample.hwp FileHeader.txt
```

Output example:
```
ccl: 0
cert_drm: 0
cert_encrypted: 0
cert_signature_extra: 0
cert_signed: 0
compressed: 1
distributable: 0
drm: 0
history: 0
password: 0
script: 0
signature: HWP Document File
version: 5.0.1.7
xmltemplate_storage: 0
```

**Sources:** [docs/hwp5proc.rst:60-97](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:111-142]()

## The `unpack` Command

The `unpack` command extracts all streams from an HWP file into a directory structure, similar to extracting an archive.

### Basic Usage

```
hwp5proc unpack <hwp5file> [output-directory]
```

If no output directory is specified, a directory is created based on the input filename (e.g., `sample.hwp` creates directory `sample/`).

### Options

| Option | Description |
|--------|-------------|
| `--vstreams` | Also extract virtual streams |

### Output Directory Structure

The command preserves the HWP file's internal hierarchy:

```
sample-5017/
├── FileHeader
├── DocInfo
├── BodyText/
│   ├── Section0
│   ├── Section1
│   └── ...
├── BinData/
│   ├── BIN0001.jpg
│   ├── BIN0002.png
│   └── ...
├── PrvText
└── SummaryInformation
```

With `--vstreams`:

```
sample-5017/
├── FileHeader
├── FileHeader.txt          # Virtual stream
├── DocInfo
├── DocInfo.records         # Virtual stream
├── BodyText/
│   ├── Section0
│   ├── Section0.records    # Virtual stream
│   └── ...
├── PrvText
└── PrvText.utf8            # Virtual stream
```

### Examples

Basic extraction:
```bash
hwp5proc unpack samples/sample-5017.hwp
ls sample-5017
```

Extract with virtual streams:
```bash
hwp5proc unpack --vstreams samples/sample-5017.hwp
cat sample-5017/PrvText.utf8
```

**Sources:** [docs/hwp5proc.rst:98-118](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:144-151]()

## Command Workflow

```mermaid
graph TD
    HWP["HWP File<br/>OLE Storage"]
    
    subgraph "ls Command"
        LS_OPEN["Open OLE file"]
        LS_ENUM["Enumerate streams"]
        LS_FILTER["Apply filters<br/>(--vstreams)"]
        LS_OUT["Output stream list"]
    end
    
    subgraph "cat Command"
        CAT_OPEN["Open OLE file"]
        CAT_FIND["Locate stream"]
        CAT_READ["Read stream data"]
        CAT_DECOMP["Decompress if needed"]
        CAT_STDOUT["Write to stdout"]
    end
    
    subgraph "unpack Command"
        UP_OPEN["Open OLE file"]
        UP_ENUM["Enumerate streams"]
        UP_MKDIR["Create directories"]
        UP_EXTRACT["Extract each stream"]
        UP_WRITE["Write to files"]
    end
    
    HWP --> LS_OPEN
    LS_OPEN --> LS_ENUM
    LS_ENUM --> LS_FILTER
    LS_FILTER --> LS_OUT
    
    HWP --> CAT_OPEN
    CAT_OPEN --> CAT_FIND
    CAT_FIND --> CAT_READ
    CAT_READ --> CAT_DECOMP
    CAT_DECOMP --> CAT_STDOUT
    
    HWP --> UP_OPEN
    UP_OPEN --> UP_ENUM
    UP_ENUM --> UP_MKDIR
    UP_MKDIR --> UP_EXTRACT
    UP_EXTRACT --> UP_WRITE
```

**Sources:** [docs/hwp5proc.rst:49-118]()

## Stream Access Implementation

The stream commands rely on the storage layer abstraction:

```mermaid
graph TB
    subgraph "Command Layer"
        LS["ls.py"]
        CAT["cat.py"]
        UNPACK["unpack.py"]
    end
    
    subgraph "Storage Layer"
        STORAGE["Storage abstraction"]
        OLEFILE["olefile library"]
        STREAMS["Stream interface"]
    end
    
    subgraph "Virtual Stream Layer"
        VSTREAMS["Virtual streams"]
        DECOMP["Decompression"]
        RECORDS["Record parsing"]
        CONV["Encoding conversion"]
    end
    
    LS --> STORAGE
    CAT --> STORAGE
    UNPACK --> STORAGE
    
    STORAGE --> OLEFILE
    STORAGE --> STREAMS
    
    CAT --> VSTREAMS
    UNPACK --> VSTREAMS
    
    VSTREAMS --> DECOMP
    VSTREAMS --> RECORDS
    VSTREAMS --> CONV
```

**Sources:** [docs/hwp5proc.rst:49-118](), [README:9]()

## Common Use Cases

### Inspecting File Structure

```bash
# List all streams
hwp5proc ls document.hwp

# Check if specific stream exists
hwp5proc ls document.hwp | grep "BinData"
```

### Extracting Embedded Images

```bash
# List all binary data
hwp5proc ls document.hwp | grep BinData

# Extract specific image
hwp5proc cat document.hwp BinData/BIN0001.jpg > image.jpg

# Extract all images
hwp5proc unpack document.hwp
ls document/BinData/
```

### Working with Preview Text

```bash
# Extract raw UTF-16LE preview text
hwp5proc cat document.hwp PrvText > preview.txt

# Convert to UTF-8
hwp5proc cat document.hwp PrvText | iconv -f utf-16le -t utf-8

# Use virtual stream for automatic conversion
hwp5proc cat --vstreams document.hwp PrvText.utf8
```

### Analyzing Document Structure

```bash
# Extract all streams for manual inspection
hwp5proc unpack --vstreams document.hwp

# Examine file header
cat document/FileHeader.txt

# View record structure
less document/DocInfo.records
```

### Batch Processing

```bash
# Extract streams from multiple files
for file in *.hwp; do
    hwp5proc unpack "$file"
done

# Extract preview text from all files
for file in *.hwp; do
    hwp5proc cat --vstreams "$file" PrvText.utf8 > "${file%.hwp}.txt"
done
```

**Sources:** [docs/hwp5proc.rst:71-118]()

## Stream Naming Conventions

| Pattern | Examples | Content Type |
|---------|----------|--------------|
| `FileHeader` | `FileHeader` | Single file header stream |
| `DocInfo` | `DocInfo` | Single document info stream |
| `BodyText/Section*` | `BodyText/Section0`, `BodyText/Section1` | Section content streams |
| `BinData/BIN####.*` | `BinData/BIN0001.jpg`, `BinData/BIN0002.png` | Binary data with extension |
| `PrvText` | `PrvText` | Preview text (UTF-16LE) |
| `*.utf8` | `PrvText.utf8` | Virtual stream (UTF-8 encoding) |
| `*.txt` | `FileHeader.txt` | Virtual stream (human-readable) |
| `*.records` | `DocInfo.records`, `BodyText/Section0.records` | Virtual stream (record structure) |

**Sources:** [docs/hwp5proc.rst:71-96]()

## Virtual Streams

Virtual streams are computed views of data that do not exist as physical streams in the OLE file but are generated on-demand:

| Virtual Stream | Based On | Transformation |
|----------------|----------|----------------|
| `PrvText.utf8` | `PrvText` | UTF-16LE → UTF-8 conversion |
| `FileHeader.txt` | `FileHeader` | Binary → key-value text format |
| `*.records` | Compressed streams | Decompression + record parsing |

Virtual streams are only accessible when the `--vstreams` option is specified.

**Sources:** [docs/hwp5proc.rst:79-82](), [docs/hwp5proc.rst:115-117]()

## Integration with Processing Pipeline

Stream commands form the foundation for higher-level operations:

```mermaid
graph LR
    subgraph "Stream Layer (4.1.2)"
        LS["ls"]
        CAT["cat"]
        UNPACK["unpack"]
    end
    
    subgraph "Record Layer (4.1.3)"
        RECORDS["records"]
        MODELS["models"]
    end
    
    subgraph "XML Layer (4.1.4)"
        XML["xml"]
    end
    
    subgraph "Conversion Layer (4.2)"
        ODT["hwp5odt"]
        HTML["hwp5html"]
    end
    
    CAT --> RECORDS
    RECORDS --> MODELS
    MODELS --> XML
    XML --> ODT
    XML --> HTML
```

Stream commands provide raw access to the underlying data, which is then consumed by higher-level parsing and conversion commands.

**Sources:** [docs/hwp5proc.rst:1-253]()

## Error Handling

### Stream Not Found

If the specified stream does not exist:
```bash
$ hwp5proc cat document.hwp NonexistentStream
# Error: stream not found
```

### Virtual Stream Without Flag

Attempting to access virtual streams without `--vstreams`:
```bash
$ hwp5proc cat document.hwp PrvText.utf8
# Error: stream not found (need --vstreams)

$ hwp5proc cat --vstreams document.hwp PrvText.utf8
# Success
```

### Binary Data to Terminal

Piping binary data directly to terminal may produce garbage output. Redirect to file or pipe to appropriate utility.

**Sources:** [docs/hwp5proc.rst:60-97]()

---

# Page: Record and Model Commands

# Record and Model Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)

</details>



## Purpose and Scope

This page documents the `hwp5proc` subcommands for deep structural analysis of HWP files: `records`, `models`, and `find`. These commands operate at Layer 3 (Record Parsing) and Layer 4 (Model Parsing) of the HWP document processing pipeline, providing low-level inspection capabilities for analyzing document structure, debugging parsing issues, and extracting specific content.

For metadata extraction commands (`version`, `header`, `summaryinfo`), see [4.1.1](#4.1.1). For stream manipulation commands (`ls`, `cat`, `unpack`), see [4.1.2](#4.1.2). For XML transformation commands (`xml`, `rawunz`, `diststream`), see [4.1.4](#4.1.4).

**Sources:** [docs/hwp5proc.rst](), [README]()

---

## Architecture: Records and Models

### Record Structure

HWP files store document content as a sequence of **records**. Each record is a self-contained binary structure with three components:

| Component | Size | Description |
|-----------|------|-------------|
| Tag ID | 4 bytes | Record type identifier (e.g., `HWPTAG_PARA_TEXT`, `HWPTAG_PARA_HEADER`) |
| Size | 4 bytes | Payload size in bytes |
| Payload | Variable | Binary data specific to the record type |

The `records` command exposes this raw record structure without interpreting the payload content.

### Model Parsing

**Models** are Python objects that represent the parsed payload of records. The binary model system interprets record payloads according to type-specific schemas defined in the `binmodel` and `bintype` modules. The `models` command performs this parsing and displays structured data.

**Sources:** [docs/hwp5proc.rst:119-185]()

### Processing Pipeline

```mermaid
graph LR
    subgraph "Stream Layer"
        STREAM["Compressed Stream<br/>(e.g., DocInfo, BodyText/Section0)"]
    end
    
    subgraph "Layer 3: Record Parsing"
        DECOMPRESS["Decompression<br/>(zlib wbits=-15)"]
        RECORDS["Record Stream<br/>tag + size + payload"]
        RECORDS_CMD["hwp5proc records<br/>--raw output"]
    end
    
    subgraph "Layer 4: Model Parsing"
        PARSE["Binary Model Parser<br/>(binmodel/bintype)"]
        MODELS["Parsed Models<br/>(Python objects)"]
        MODELS_CMD["hwp5proc models<br/>structured output"]
        FIND_CMD["hwp5proc find<br/>search/filter"]
    end
    
    subgraph "Output"
        JSON_OUT["JSON representation"]
        FILTERED["Matched models"]
    end
    
    STREAM --> DECOMPRESS
    DECOMPRESS --> RECORDS
    RECORDS --> RECORDS_CMD
    RECORDS --> PARSE
    PARSE --> MODELS
    MODELS --> MODELS_CMD
    MODELS --> FIND_CMD
    MODELS_CMD --> JSON_OUT
    FIND_CMD --> FILTERED
    
    RECORDS_CMD -.pipeline.-> MODELS_CMD
```

**Pipeline Composability:** The `records` command can output raw record streams (with `--raw` flag) that can be piped into the `models` command for two-stage processing. This enables advanced workflows like extracting specific record ranges for focused analysis.

**Sources:** [docs/hwp5proc.rst:119-207]()

---

## Command: `records`

### Purpose

The `records` command prints the record structure of HWP file streams, displaying each record's tag ID, size, sequence number, level, and optionally the raw payload bytes. This command is essential for:

- Debugging HWP file structure issues
- Understanding document organization
- Extracting raw records for further processing
- Verifying record integrity

### Usage

```
hwp5proc records [options] [<hwp5file>] [<record-stream>]
```

### Key Options

| Option | Description |
|--------|-------------|
| `--range=START-END` | Process only records in the specified sequence number range |
| `--raw` | Output raw binary record stream (pipeable to `models` command) |
| `-V VERSION` | Specify format version when reading from stdin (e.g., `5.0.1.7`) |

### Input Modes

The `records` command supports three input modes:

1. **HWP file + stream name**: `hwp5proc records file.hwp DocInfo`
2. **HWP file only** (processes all record streams): `hwp5proc records file.hwp`
3. **Standard input** (requires `-V` option): `cat stream.bin | hwp5proc records -V 5.0.1.7`

**Sources:** [docs/hwp5proc.rst:119-146]()

### Output Format

The default output displays one record per line with the following fields:

```
<level> <seqno> <tagid> <tagname> <size>
```

**Example output:**
```
0 0 16 HWPTAG_DOCUMENT_PROPERTIES 40
1 1 256 HWPTAG_ID_MAPPINGS 123
1 2 72 HWPTAG_BIN_DATA 89
2 3 66 HWPTAG_PARA_HEADER 22
3 4 67 HWPTAG_PARA_TEXT 56
```

Field descriptions:

| Field | Description |
|-------|-------------|
| `level` | Nesting depth in the record tree structure |
| `seqno` | Sequential record number (0-based) |
| `tagid` | Numeric tag identifier |
| `tagname` | Human-readable tag name (e.g., `HWPTAG_PARA_TEXT`) |
| `size` | Payload size in bytes |

**Sources:** [docs/hwp5proc.rst:119-146](), [samples/match-field-start-end.dat:1-83]()

### Examples

#### Basic Usage: Display All Records

```bash
hwp5proc records sample.hwp DocInfo
```

Outputs the complete record structure of the `DocInfo` stream.

#### Range Filtering

```bash
hwp5proc records sample.hwp DocInfo --range=0-2
```

Displays only the first three records (sequence numbers 0, 1, and 2).

#### Raw Output for Pipelining

```bash
hwp5proc records --raw sample.hwp DocInfo --range=0-2 > subset.rec
hwp5proc records < subset.rec
```

Extracts records 0-2 as raw binary data, then displays them by reading from stdin. This demonstrates the pipeline capability for advanced processing workflows.

#### Stream Name Shortcuts

```bash
# Full stream name
hwp5proc records sample.hwp DocInfo

# Lowercase shortcut
hwp5proc records sample.hwp docinfo

# Section shortcut
hwp5proc records sample.hwp BodyText/Section0
hwp5proc records sample.hwp bodytext/0
```

**Sources:** [docs/hwp5proc.rst:130-146]()

---

## Command: `models`

### Purpose

The `models` command parses record payloads into structured Python objects and displays their contents. Unlike `records`, which only shows record metadata, `models` interprets the binary payload according to type-specific schemas, revealing the actual document content and structure.

### Usage

```
hwp5proc models [options] [<hwp5file>] [<record-stream>]
```

### Key Options

| Option | Description |
|--------|-------------|
| `--simple` | Use simplified output format (more readable) |
| `--format=FORMAT` | Custom output format string (Python `%` formatting) |
| `--treegroup=N` | Limit output to specific tree group number |
| `--seqno=N` | Limit output to specific record sequence number |
| `-V VERSION` | Specify format version when reading from stdin |

### Output Formats

The `models` command supports two primary output modes:

#### Default Format (JSON-like)

Each model is output as a JSON structure with metadata and parsed fields:

```json
{
  "type": "Record",
  "tagid": 67,
  "tagname": "HWPTAG_PARA_TEXT",
  "level": 3,
  "seqno": 197,
  "size": 56,
  "content": {
    "charshape": [0, 19],
    "text": "sample text content..."
  }
}
```

#### Simple Format (`--simple`)

Outputs one line per model with tab-separated fields:

```
<level> <tagid> <tagname> [field1=value1] [field2=value2] ...
```

Example:
```
3   67  HWPTAG_PARA_TEXT    charshape=[0, 19]   text="sample text..."
2   66  HWPTAG_PARA_HEADER  nchars=56  controlmask=0x8000
```

**Sources:** [docs/hwp5proc.rst:147-185]()

### Custom Format Strings

The `--format` option accepts Python-style format strings with placeholders:

| Placeholder | Description |
|-------------|-------------|
| `%(level)s` | Nesting level |
| `%(seqno)s` | Sequence number |
| `%(tagid)s` | Tag ID (numeric) |
| `%(tagname)s` | Tag name (string) |
| `%(size)s` | Payload size |

Example:
```bash
hwp5proc models --format='%(level)s %(tagname)s\n' sample.hwp bodytext/0
```

Output:
```
0 HWPTAG_DOCUMENT_PROPERTIES
1 HWPTAG_PARA_HEADER
2 HWPTAG_PARA_TEXT
```

**Sources:** [docs/hwp5proc.rst:166-171]()

### Filtering Options

#### Tree Group Filtering

The `--treegroup` option limits output to a specific structural group within the record tree. HWP documents contain nested record structures; tree groups are logical subdivisions.

```bash
hwp5proc models --simple --treegroup=1 sample.hwp bodytext/0
```

#### Sequence Number Filtering

The `--seqno` option displays only the model at a specific sequence number:

```bash
hwp5proc models --simple --seqno=4 sample.hwp bodytext/0
```

**Sources:** [docs/hwp5proc.rst:173-176]()

### Examples

#### Basic Model Display

```bash
hwp5proc models sample.hwp DocInfo
hwp5proc models sample.hwp BodyText/Section0
```

#### Readable Format for Paragraph Analysis

```bash
hwp5proc models --simple sample.hwp bodytext/0
```

Output shows paragraph headers, text content, and formatting information in a compact format.

#### Pipeline from Extracted Stream

```bash
# Extract stream to file
hwp5proc cat sample.hwp BodyText/Section0 > Section0.bin

# Parse models from file
hwp5proc models -V 5.0.1.7 < Section0.bin
```

This demonstrates offline analysis: extract once, parse multiple times with different options.

#### Custom Format for Specific Fields

```bash
hwp5proc models --format='%(level)s %(tagname)s\n' sample.hwp bodytext/0
```

Displays only nesting level and tag names, useful for understanding document structure hierarchy.

**Sources:** [docs/hwp5proc.rst:158-185]()

---

## Command: `find`

### Purpose

The `find` command searches across one or more HWP files for record models matching specified predicates. It is designed for:

- Locating specific content types across multiple documents
- Finding parsing errors (incompletely parsed models)
- Bulk analysis and content extraction
- Quality assurance and testing

### Usage

```
hwp5proc find [options] <hwp5file> [<hwp5file> ...]
```

**Note:** Unlike `records` and `models`, the `find` command requires at least one HWP file and does not support stdin input, as it is designed for multi-file searching.

### Key Options

| Option | Description |
|--------|-------------|
| `--model=NAME` | Find models with the specified model name (e.g., `Paragraph`) |
| `--tag=TAG` | Find models with the specified tag name or numeric ID |
| `--incomplete` | Find models that were incompletely parsed (parsing errors) |
| `--dump` | Dump the raw record bytes of matched models |

**Sources:** [docs/hwp5proc.rst:186-207]()

### Predicate Types

#### Model Name Predicate

Searches by Python model class name. Model names are derived from tag names but are CamelCase and shortened.

```bash
hwp5proc find --model=Paragraph samples/*.hwp
```

Common model names:
- `Paragraph` (from `HWPTAG_PARA_TEXT`)
- `ParaHeader` (from `HWPTAG_PARA_HEADER`)
- `CharShape` (from `HWPTAG_PARA_CHAR_SHAPE`)
- `Table` (from `HWPTAG_TABLE`)

#### Tag Predicate

Searches by tag name (string) or tag ID (numeric).

By tag name:
```bash
hwp5proc find --tag=HWPTAG_PARA_TEXT samples/*.hwp
```

By numeric tag ID:
```bash
hwp5proc find --tag=66 samples/*.hwp
```

Tag IDs and names are defined in the `tagids` module. Common tags include:
- `66`: `HWPTAG_PARA_HEADER`
- `67`: `HWPTAG_PARA_TEXT`
- `68`: `HWPTAG_PARA_CHAR_SHAPE`
- `72`: `HWPTAG_BIN_DATA`

**Sources:** [docs/hwp5proc.rst:197-202]()

#### Incomplete Parse Predicate

The `--incomplete` flag finds records that the model parser could not fully interpret. This indicates:
- Unknown or undocumented record types
- Schema mismatches (parser expects different structure than actual payload)
- Potential parser bugs
- New or experimental features in HWP files

```bash
hwp5proc find --incomplete samples/*.hwp
```

Incomplete models often appear as generic `UnknownModel` objects or models with unparsed payload remainder.

**Sources:** [docs/hwp5proc.rst:203-207]()

### Output Format

The `find` command outputs one line per match in the format:

```
<hwp5file>:<stream>:<seqno> <tagid> <tagname>
```

Example:
```
sample-5017.hwp:BodyText/Section0:4 67 HWPTAG_PARA_TEXT
sample-5017.hwp:BodyText/Section0:12 67 HWPTAG_PARA_TEXT
sample-5017.hwp:BodyText/Section1:3 67 HWPTAG_PARA_TEXT
```

Each line identifies:
- The HWP file containing the match
- The stream name within the file
- The sequence number within the stream
- The tag ID and tag name

This format enables scripting workflows: each line can be parsed to extract the match location and processed further.

**Sources:** [docs/hwp5proc.rst:186-207]()

### Examples

#### Find All Paragraphs

```bash
hwp5proc find --model=Paragraph samples/*.hwp
```

Or equivalently by tag:
```bash
hwp5proc find --tag=HWPTAG_PARA_TEXT samples/*.hwp
hwp5proc find --tag=66 samples/*.hwp
```

#### Find Incompletely Parsed Records

```bash
hwp5proc find --tag=HWPTAG_LIST_HEADER --incomplete samples/*.hwp
```

This searches for `HWPTAG_LIST_HEADER` records that were not fully parsed, useful for identifying parser limitations or undocumented features.

#### Dump Raw Bytes of Matches

```bash
hwp5proc find --tag=HWPTAG_LIST_HEADER --incomplete --dump samples/*.hwp
```

The `--dump` option outputs the raw record bytes in hexadecimal format, enabling manual analysis or debugging of parsing issues. Output includes:
- The match identification line
- A hex dump of the record's tag, size, and payload

**Sources:** [docs/hwp5proc.rst:197-207]()

---

## Command Relationships and Workflows

### Record-to-Model Pipeline

```mermaid
graph TD
    INPUT["HWP File<br/>sample.hwp"]
    
    subgraph "Extract & Filter"
        RECORDS["hwp5proc records<br/>--raw --range=10-20"]
        RAWFILE["subset.rec<br/>(binary file)"]
    end
    
    subgraph "Parse & Analyze"
        MODELS["hwp5proc models<br/>-V 5.0.1.7"]
        JSON["Parsed models<br/>(JSON output)"]
    end
    
    INPUT --> RECORDS
    RECORDS --> RAWFILE
    RAWFILE --> MODELS
    MODELS --> JSON
```

**Workflow:** Extract specific record ranges as raw binary, then parse them separately. This is useful for:
- Isolating problematic records for debugging
- Reducing memory usage on large files
- Repeated analysis with different parsing options

**Sources:** [docs/hwp5proc.rst:138-146](), [docs/hwp5proc.rst:181-185]()

### Multi-File Search to Detailed Analysis

```mermaid
graph LR
    CORPUS["Document Corpus<br/>samples/*.hwp"]
    
    subgraph "Search Phase"
        FIND["hwp5proc find<br/>--model=Paragraph"]
        MATCHES["Match list<br/>file:stream:seqno"]
    end
    
    subgraph "Extract Phase"
        SCRIPT["Parse script"]
        CAT["hwp5proc cat<br/>extract stream"]
        STREAM["stream.bin"]
    end
    
    subgraph "Analysis Phase"
        MODELS["hwp5proc models<br/>--seqno=N"]
        DETAIL["Detailed model<br/>inspection"]
    end
    
    CORPUS --> FIND
    FIND --> MATCHES
    MATCHES --> SCRIPT
    SCRIPT --> CAT
    CAT --> STREAM
    STREAM --> MODELS
    MODELS --> DETAIL
```

**Workflow:** 
1. Use `find` to locate specific content across many files
2. Parse match locations from output
3. Use `cat` to extract relevant streams
4. Use `models` with `--seqno` to examine specific matches in detail

**Sources:** [docs/hwp5proc.rst:186-207]()

---

## Tag Identifiers

### Common Tag IDs

The following table lists frequently encountered tag identifiers in HWP files:

| Tag ID | Tag Name | Description |
|--------|----------|-------------|
| 16 | `HWPTAG_DOCUMENT_PROPERTIES` | Document-level properties and settings |
| 66 | `HWPTAG_PARA_HEADER` | Paragraph metadata (styling, layout) |
| 67 | `HWPTAG_PARA_TEXT` | Paragraph text content |
| 68 | `HWPTAG_PARA_CHAR_SHAPE` | Character shape (font, size, style) |
| 69 | `HWPTAG_PARA_LINE_SEG` | Line segmentation within paragraph |
| 71 | `HWPTAG_CTRL_HEADER` | Control element header (field, etc.) |
| 72 | `HWPTAG_BIN_DATA` | Binary data reference (images, etc.) |
| 256 | `HWPTAG_ID_MAPPINGS` | ID mapping tables |

### Tag Name Format

Tag names follow the pattern `HWPTAG_<CATEGORY>_<ELEMENT>`:
- `HWPTAG_PARA_*`: Paragraph-related records
- `HWPTAG_CTRL_*`: Control element records  
- `HWPTAG_LIST_*`: List structure records
- `HWPTAG_TABLE_*`: Table records

All tag identifiers are defined in the `tagids` module of the core library (see [8.1](#8.1) for API details).

**Sources:** [samples/match-field-start-end.dat:1-83]()

---

## Standard Input Processing

### Version Specification

When reading from stdin, both `records` and `models` require the `-V` option to specify the HWP format version:

```bash
cat stream.bin | hwp5proc records -V 5.0.1.7
cat stream.bin | hwp5proc models -V 5.0.1.7
```

Common version values:
- `5.0.0.1`
- `5.0.1.7`
- `5.0.2.4`
- `5.0.3.0`

The version string must match the HWP file's format version for correct parsing. You can determine a file's version with:

```bash
hwp5proc version file.hwp
```

### Pipeline Example

```bash
# Extract raw record stream
hwp5proc records --raw sample.hwp DocInfo > docinfo.rec

# Parse with different options
hwp5proc models -V 5.0.1.7 < docinfo.rec --simple
hwp5proc models -V 5.0.1.7 < docinfo.rec --format='%(tagname)s\n'
```

**Sources:** [docs/hwp5proc.rst:138-146](), [docs/hwp5proc.rst:177-185]()

---

## Performance Considerations

### Large File Handling

For very large HWP files, consider:

1. **Stream-level processing**: Process one stream at a time instead of the entire file
   ```bash
   hwp5proc models sample.hwp BodyText/Section0
   ```

2. **Range filtering**: Use `--range` with `records` to limit processing
   ```bash
   hwp5proc records sample.hwp DocInfo --range=0-100
   ```

3. **Simple format**: Use `--simple` flag with `models` for lower memory usage
   ```bash
   hwp5proc models --simple sample.hwp bodytext/0
   ```

### Batch Processing

For processing multiple files, use `find` for initial filtering, then process matches individually:

```bash
# Find all files with incomplete parses
hwp5proc find --incomplete samples/*.hwp > incomplete.txt

# Process each match location individually
# (Parse incomplete.txt and use cat/models on specific streams)
```

**Sources:** [docs/hwp5proc.rst:119-207]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Unknown record tag" | File contains undocumented tag IDs | Use `--incomplete` with `find` to locate, then `--dump` to inspect raw bytes |
| "Version mismatch" error on stdin | `-V` option not specified or incorrect | Always specify `-V` when using stdin; verify with `hwp5proc version` |
| Incomplete model parsing | Parser schema mismatch or unknown structure | Report as issue; use `records` command to inspect raw structure |
| Empty output | Wrong stream name or file corrupted | Use `hwp5proc ls` to verify stream names |

### Debugging Workflow

For investigating parsing issues:

1. **Identify the problem record**:
   ```bash
   hwp5proc find --incomplete --tag=TAGNAME file.hwp
   ```

2. **Extract raw record**:
   ```bash
   hwp5proc records --raw file.hwp StreamName --range=N-N > record.bin
   ```

3. **Inspect hex dump**:
   ```bash
   hexdump -C record.bin
   ```

4. **Compare with HWP specification**: Refer to "HWP Binary Specification 1.1" from Hancom Inc.

**Sources:** [docs/hwp5proc.rst:203-207](), [README:72-74]()

---

# Page: XML and Transformation Commands

# XML and Transformation Commands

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

</details>



## Purpose and Scope

This page documents the `hwp5proc` commands that transform HWP document data into different formats or intermediate representations. These commands serve three primary purposes: generating XML representations of HWP documents, decompressing raw data streams, and decoding specialized distribution document formats.

For information about parsing and analyzing record structures before transformation, see [Record and Model Commands](#4.1.3). For conversion to final document formats like ODT or HTML, see [Document Converters](#4.2). For the underlying XSLT transformation system used by converters, see [XSLT Conversion System](#5).

---

## Overview

The XML and transformation commands occupy a critical position in the pyhwp processing pipeline, bridging the gap between binary models and final output formats. These commands provide:

| Command | Purpose | Status | Primary Use Case |
|---------|---------|--------|------------------|
| `xml` | Transform HWP to XML | Experimental | Intermediate format for XSLT processing |
| `rawunz` | Decompress zlib streams | Stable | Extract compressed data without headers |
| `diststream` | Decode distribution docs | Stable | Process encrypted distribution documents |

---

## Architecture: Transformation Pipeline

```mermaid
graph TB
    subgraph "Input Sources"
        HWP["HWP File"]
        RECSTREAM["Record Stream"]
        COMPRESSED["Compressed Stream"]
        DISTDOC["Distribution Doc"]
    end
    
    subgraph "hwp5proc Transformation Commands"
        XML["xml command<br/>hwp5.proc.xml"]
        RAWUNZ["rawunz command<br/>hwp5.proc.rawunz"]
        DISTSTREAM["diststream command<br/>hwp5.proc.diststream"]
    end
    
    subgraph "Intermediate Representations"
        XMLDOC["XML Document<br/>hwp5.xmlmodel"]
        RAWDATA["Decompressed Data"]
        PLAINSTREAM["Decoded Stream"]
    end
    
    subgraph "Downstream Processing"
        XSLT["XSLT Stylesheets<br/>odt-content.xsl<br/>hwp5css.xsl"]
        ANALYSIS["Manual Analysis"]
        BINDATA["Binary Data Access"]
    end
    
    HWP --> XML
    RECSTREAM --> XML
    XML --> XMLDOC
    
    COMPRESSED --> RAWUNZ
    RAWUNZ --> RAWDATA
    
    DISTDOC --> DISTSTREAM
    DISTSTREAM --> PLAINSTREAM
    
    XMLDOC --> XSLT
    XMLDOC --> ANALYSIS
    RAWDATA --> BINDATA
    PLAINSTREAM --> ANALYSIS
```

**Sources**: [docs/hwp5proc.rst:208-252]()

---

## The `xml` Command

### Purpose

The `xml` command transforms HWP binary models into an XML representation. This is the primary mechanism for converting HWP documents into a format suitable for XSLT-based transformations. The command is marked **experimental** because the XML schema is subject to change.

### Command Structure

```mermaid
graph LR
    subgraph "xml Command Flow"
        INPUT["hwp5file<br/>or stdin"]
        PARSER["Binary Model Parser<br/>hwp5.binmodel"]
        XMLGEN["XML Model Builder<br/>hwp5.xmlmodel"]
        FORMATTER["XML Formatter<br/>hwp5.xmlformat"]
        OUTPUT["XML Output<br/>stdout or file"]
    end
    
    INPUT --> PARSER
    PARSER --> XMLGEN
    XMLGEN --> FORMATTER
    FORMATTER --> OUTPUT
    
    subgraph "Options"
        FORMATS["--formats<br/>flat or nested"]
        EMBEDBIN["--embedbin<br/>base64 encode BinData"]
        NOXMLDECL["--no-xml-decl<br/>omit declaration"]
    end
    
    FORMATS -.configures.-> FORMATTER
    EMBEDBIN -.configures.-> XMLGEN
    NOXMLDECL -.configures.-> FORMATTER
```

**Sources**: [docs/hwp5proc.rst:208-230](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:209-233]()

### Usage Patterns

**Basic XML Generation**:
```bash
$ hwp5proc xml samples/sample-5017.hwp > sample-5017.xml
$ xmllint --format sample-5017.xml
```

**Embedding Binary Data**:
```bash
# Embed base64-encoded BinData/* files in XML
$ hwp5proc xml --embedbin samples/sample-5017.hwp > sample-with-bin.xml
```

**Format Options** (Version 0.1b8+):
```bash
# Generate flat XML structure
$ hwp5proc xml --formats flat samples/sample-5017.hwp

# Generate nested XML structure
$ hwp5proc xml --formats nested samples/sample-5017.hwp
```

**Omit XML Declaration**:
```bash
# For embedding in larger XML documents
$ hwp5proc xml --no-xml-decl samples/sample-5017.hwp
```

### XML Output Structure

The generated XML follows the structure of HWP binary models, with elements corresponding to record types:

```mermaid
graph TB
    subgraph "XML Document Structure"
        ROOT["Root Element<br/>HWPDocument"]
        DOCINFO["DocInfo Element<br/>Document Metadata"]
        BODYTEXT["BodyText Element<br/>Content Sections"]
        BINDATA["BinData Elements<br/>Optional with --embedbin"]
    end
    
    subgraph "DocInfo Children"
        IDMAPPINGS["IdMappings<br/>Style/Font References"]
        BINPROPS["BinData Properties"]
        STYLES["Styles Definitions"]
    end
    
    subgraph "BodyText Children"
        SECTION0["Section0<br/>First Section"]
        SECTIONN["Section1...N<br/>Additional Sections"]
    end
    
    subgraph "Section Contents"
        PARA["Paragraph Elements<br/>HWPTAG_PARA_HEADER"]
        PARATEXT["ParaText Elements<br/>HWPTAG_PARA_TEXT"]
        CONTROLS["Control Elements<br/>Tables, Images, etc"]
    end
    
    ROOT --> DOCINFO
    ROOT --> BODYTEXT
    ROOT --> BINDATA
    
    DOCINFO --> IDMAPPINGS
    DOCINFO --> BINPROPS
    DOCINFO --> STYLES
    
    BODYTEXT --> SECTION0
    BODYTEXT --> SECTIONN
    
    SECTION0 --> PARA
    SECTION0 --> PARATEXT
    SECTION0 --> CONTROLS
```

**Sources**: [docs/hwp5proc.rst:219-230](), [CHANGES:73-74](), [CHANGES:101]()

### Command Options Reference

| Option | Description | Version Added |
|--------|-------------|---------------|
| `--formats` | Output format: `flat` or `nested` | 0.1b8 |
| `--embedbin` | Embed base64-encoded `BinData/*` files | 0.1b5 |
| `--no-xml-decl` | Omit XML declaration | 0.1b5 |
| `--help` | Show help message | All |

### Pipeline Integration

The `xml` command serves as the foundation for document conversion:

```mermaid
graph LR
    subgraph "Conversion Pipeline"
        HWP["HWP File"]
        XML["xml command"]
        XSLT["XSLT Processor"]
        ODT["ODT File"]
        HTML["HTML File"]
        TXT["Text File"]
    end
    
    HWP --> XML
    XML -->|"odt-content.xsl"| XSLT
    XML -->|"hwp5css.xsl"| XSLT
    XSLT --> ODT
    XSLT --> HTML
    XSLT --> TXT
    
    note["Note: hwp5odt, hwp5html,<br/>hwp5txt use this pipeline"]
```

**Sources**: [docs/hwp5proc.rst:208-230](), [docs/converters.rst:36-44]()

---

## The `rawunz` Command

### Purpose

The `rawunz` command decompresses headerless zlib-compressed streams. HWP v5 files use raw DEFLATE compression (without zlib headers) for internal streams, requiring specialized decompression with `wbits=-15`.

### Technical Background

HWP v5 compression uses raw DEFLATE format:

```mermaid
graph TD
    subgraph "Standard Zlib Stream"
        ZHEADER["Zlib Header<br/>2 bytes CMF+FLG"]
        ZDATA["DEFLATE Data"]
        ZADLER["Adler-32 Checksum<br/>4 bytes"]
    end
    
    subgraph "HWP Raw Stream"
        HWPDATA["DEFLATE Data<br/>No header, no checksum"]
    end
    
    subgraph "Decompression Process"
        RAWUNZ["rawunz command<br/>zlib.decompressobj<br/>wbits=-15"]
        OUTPUT["Decompressed Data"]
    end
    
    ZHEADER --> ZDATA
    ZDATA --> ZADLER
    
    HWPDATA --> RAWUNZ
    RAWUNZ --> OUTPUT
```

**Sources**: [docs/hwp5proc.rst:232-241](), [Core Library Architecture](#3.6)

### Usage Patterns

**Decompress Internal Streams**:
```bash
# Extract and decompress a stream
$ hwp5proc cat samples/sample-5017.hwp BodyText/Section0 | hwp5proc rawunz > section0.bin

# Verify the output is now readable records
$ hwp5proc records < section0.bin
```

**Pipeline with Stream Commands**:
```bash
# Chain with cat for direct decompression
$ hwp5proc cat file.hwp BodyText/Section0 | hwp5proc rawunz | hwp5proc records -V 5.0.1.7
```

### Implementation Details

The `rawunz` command uses `zlib.decompressobj()` with `wbits=-15`:

- **wbits=-15**: Negative value indicates raw DEFLATE (no zlib wrapper)
- **Window size**: 15 bits (32KB window)
- **No header**: Skips 2-byte zlib header check
- **No checksum**: Skips 4-byte Adler-32 checksum

This matches the compression used by [hwp5.compressed]() module.

**Sources**: [docs/hwp5proc.rst:232-241]()

---

## The `diststream` Command

### Purpose

The `diststream` command decodes distribution document streams. HWP supports "distribution documents" (배포용 문서) that are encrypted to prevent editing while allowing viewing. This command decrypts such streams using the `cryptography` library.

### Distribution Document Architecture

```mermaid
graph TB
    subgraph "Distribution Document Structure"
        DISTDOC["Distribution HWP<br/>FileHeader.distributable=1"]
        DSTREAM["DistDoc Stream<br/>Encrypted Content"]
        KEY["Encryption Key<br/>Derived from password"]
    end
    
    subgraph "Decryption Process"
        DISTSTREAM["diststream command"]
        CRYPTO["cryptography library<br/>AES or RC4"]
        PLAIN["Plaintext Stream"]
    end
    
    subgraph "Processing Decrypted Content"
        RECORDS["records command"]
        MODELS["models command"]
        XML["xml command"]
    end
    
    DISTDOC --> DSTREAM
    DISTDOC --> KEY
    DSTREAM --> DISTSTREAM
    KEY --> DISTSTREAM
    DISTSTREAM --> CRYPTO
    CRYPTO --> PLAIN
    
    PLAIN --> RECORDS
    PLAIN --> MODELS
    PLAIN --> XML
```

**Sources**: [docs/hwp5proc.rst:243-252](), [CHANGES:86-87]()

### Usage Patterns

**Decode Distribution Stream**:
```bash
# Decode a distribution document stream
$ hwp5proc diststream samples/dist-doc.hwp > decoded-stream.bin

# Process the decoded stream
$ hwp5proc records < decoded-stream.bin
```

**Verify Distribution Documents**:
```bash
# Check if file is distributable
$ hwp5proc header file.hwp | grep distributable

# Extract and decode if distributable
$ hwp5proc diststream file.hwp | hwp5proc xml -V 5.0.1.7
```

### Security Notes

The `diststream` command requires the `cryptography` library (>=40.0.1 to address CVE-2023-0286). The decryption algorithm used depends on the HWP file version:

| HWP Version | Algorithm | Key Derivation |
|-------------|-----------|----------------|
| 5.0.1.x | RC4 | Password-based |
| 5.0.2.x+ | AES-256 | PBKDF2 |

**Sources**: [docs/hwp5proc.rst:243-252](), [CHANGES:7](), [CHANGES:43-45]()

---

## Command Comparison Matrix

| Feature | xml | rawunz | diststream |
|---------|-----|--------|------------|
| **Input** | HWP file | Compressed stream | Distribution HWP |
| **Output** | XML | Raw data | Decrypted stream |
| **Status** | Experimental | Stable | Stable |
| **Dependencies** | lxml (optional) | zlib (built-in) | cryptography |
| **Primary Use** | Format conversion | Stream extraction | DRM decryption |
| **Pipeline Position** | Middle | Late | Early |

---

## Integration with Other Commands

### Workflow Example: Complete Document Analysis

```mermaid
graph TB
    START["HWP File"]
    
    subgraph "Phase 1: Inspection"
        VERSION["hwp5proc version"]
        HEADER["hwp5proc header"]
        LS["hwp5proc ls"]
    end
    
    subgraph "Phase 2: Transformation"
        DISTCHECK{"Distributable?"}
        DISTSTREAM["hwp5proc diststream"]
        RAWUNZ["hwp5proc rawunz"]
        XML["hwp5proc xml"]
    end
    
    subgraph "Phase 3: Analysis"
        RECORDS["hwp5proc records"]
        MODELS["hwp5proc models"]
        FIND["hwp5proc find"]
    end
    
    subgraph "Phase 4: Conversion"
        ODT["hwp5odt"]
        HTML["hwp5html"]
        TXT["hwp5txt"]
    end
    
    START --> VERSION
    START --> HEADER
    START --> LS
    
    HEADER --> DISTCHECK
    DISTCHECK -->|Yes| DISTSTREAM
    DISTCHECK -->|No| XML
    DISTSTREAM --> XML
    
    LS --> RAWUNZ
    RAWUNZ --> RECORDS
    
    XML --> MODELS
    MODELS --> FIND
    
    XML --> ODT
    XML --> HTML
    XML --> TXT
```

**Sources**: [docs/hwp5proc.rst:1-252]()

---

## Error Handling and Diagnostics

### Common Issues

**XML Command**:
- **Experimental warning**: Output format may change between versions
- **Incomplete parsing**: Some records may not be fully parsed (use `--incomplete` with `find`)
- **Binary data size**: `--embedbin` significantly increases XML size

**rawunz Command**:
- **Invalid compressed data**: If stream is not raw DEFLATE compressed
- **Partial decompression**: Some streams may be corrupted or truncated

**diststream Command**:
- **Missing cryptography**: Requires `cryptography>=40.0.1`
- **Wrong password**: Cannot decrypt without correct password
- **Unsupported encryption**: Old or non-standard encryption methods

### Debugging Strategy

```bash
# 1. Verify file version
$ hwp5proc version file.hwp

# 2. Check file header flags
$ hwp5proc header file.hwp

# 3. Test XML generation
$ hwp5proc xml file.hwp 2>&1 | head -50

# 4. Find problematic records
$ hwp5proc find --incomplete file.hwp

# 5. Dump raw records for analysis
$ hwp5proc records --raw-payload file.hwp DocInfo --range=0-10 > debug.rec
```

**Sources**: [docs/hwp5proc.rst:1-252](), [CHANGES:1-125]()

---

## Version History

| Version | Changes |
|---------|---------|
| 0.1b16 | Security updates: cryptography >=40.0.1, lxml >=4.9.2 |
| 0.1b8 | Added `xml --formats` option (flat/nested) |
| 0.1b7 | Support for distribution docs (diststream) |
| 0.1b5 | Added `xml --no-xml-decl` option |
| 0.1b4 | Added `xml --embedbin` option |
| 0.1b3 | Initial experimental `xml` command |

**Sources**: [CHANGES:1-125]()

---

## See Also

- [Record and Model Commands](#4.1.3) - For parsing before transformation
- [Document Converters](#4.2) - For final format conversion (ODT, HTML, TXT)
- [XSLT Conversion System](#5) - For XSLT stylesheet details
- [XML Models and Tree Operations](#3.4) - For XML model internals
- [Compression Handling](#3.6) - For compression algorithm details

---

# Page: Document Converters

# Document Converters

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
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

This document describes the document conversion subsystem in pyhwp, which transforms HWP v5 files into open document formats. Three command-line converters are provided: `hwp5odt` for OpenDocument format, `hwp5html` for HTML/XHTML, and `hwp5txt` for plain text extraction. These tools are marked as experimental and use XSLT-based transformation pipelines.

For detailed usage of the analysis tool `hwp5proc` that prepares documents for conversion, see [hwp5proc - Document Processing](#4.1). For information about the XSLT stylesheet architecture, see [XSLT Conversion System](#5).

---

## Converter Architecture Overview

The converters operate as a pipeline that transforms binary HWP documents through XML intermediates into final output formats using XSLT processors.

```mermaid
graph TB
    subgraph "Input Layer"
        HWP["HWP v5 File<br/>.hwp"]
    end
    
    subgraph "Core Library"
        PARSER["hwp5 Package<br/>Binary Parser"]
        XMLGEN["XML Generator<br/>hwp5proc xml"]
    end
    
    subgraph "Converter Commands"
        ODT["hwp5odt<br/>OpenDocument Converter"]
        HTML["hwp5html<br/>HTML Converter"]
        TXT["hwp5txt<br/>Text Extractor"]
    end
    
    subgraph "XSLT Engine"
        LXML["lxml Library<br/>Python XSLT"]
        XSLTPROC["xsltproc<br/>System Binary"]
    end
    
    subgraph "Stylesheets"
        ODTXSL["odt-content.xsl<br/>odt-styles.xsl"]
        HTMLXSL["hwp5css.xsl<br/>HTML Templates"]
    end
    
    subgraph "Output Formats"
        ODTOUT[".odt Package<br/>.fodt Flat XML"]
        HTMLOUT[".html / .xhtml<br/>with CSS"]
        TXTOUT[".txt<br/>Plain Text"]
    end
    
    HWP --> PARSER
    PARSER --> XMLGEN
    
    XMLGEN --> ODT
    XMLGEN --> HTML
    XMLGEN --> TXT
    
    ODT --> LXML
    ODT --> XSLTPROC
    HTML --> LXML
    HTML --> XSLTPROC
    TXT --> LXML
    TXT --> XSLTPROC
    
    LXML --> ODTXSL
    XSLTPROC --> ODTXSL
    LXML --> HTMLXSL
    XSLTPROC --> HTMLXSL
    
    ODTXSL --> ODTOUT
    HTMLXSL --> HTMLOUT
    TXT --> TXTOUT
```

**Sources:**
- [docs/converters.rst:1-44]()
- [README:10-11]()
- High-level architecture Diagram 1 and Diagram 2

---

## Conversion Pipeline

The conversion process follows a multi-stage pipeline from binary HWP format through XML intermediate to final output formats.

```mermaid
graph LR
    subgraph "Stage 1: Parse"
        A["HWP File"]
        B["hwp5 Parser<br/>Storage + Records"]
    end
    
    subgraph "Stage 2: XML Generation"
        C["hwp5proc xml<br/>--embedbin option"]
        D["XML Document<br/>with BinData"]
    end
    
    subgraph "Stage 3: XSLT Transform"
        E1["odt-content.xsl"]
        E2["odt-styles.xsl"]
        E3["hwp5css.xsl"]
    end
    
    subgraph "Stage 4: Output"
        F1["content.xml<br/>styles.xml"]
        F2["document.fodt"]
        F3["output.odt"]
        F4["output.html"]
        F5["output.txt"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E1
    D --> E2
    D --> E3
    
    E1 --> F1
    E2 --> F1
    F1 --> F3
    
    E1 --> F2
    E2 --> F2
    
    E3 --> F4
    
    D --> F5
```

**Sources:**
- [docs/converters.rst:8-11]()
- [docs/hwp5proc.rst:208-230]()
- High-level architecture Diagram 2

---

## Converter Tools Overview

| Tool | Output Format | Primary Use Case | Key Options |
|------|---------------|------------------|-------------|
| `hwp5odt` | OpenDocument Text (.odt, .fodt) | Editing in LibreOffice/OpenOffice | `--document`, `--styles`, `--content` |
| `hwp5html` | HTML/XHTML with CSS | Web display, archival | CSS styling, layout preservation |
| `hwp5txt` | Plain text (.txt) | Text extraction, indexing | Minimal formatting |

**Sources:**
- [docs/converters.rst:36-44]()
- [README:10]()

---

## Requirements and Dependencies

### XSLT Processor Options

Converters require an XSLT 1.0 processor. Two options are supported:

#### Option 1: lxml (Python Library)

```
pip install lxml>=4.9.2
```

The `lxml` library provides Python bindings to libxml2 and libxslt. Version 4.9.2 or higher is required to address CVE-2022-2309.

#### Option 2: System Tools (xsltproc/xmllint)

```bash
apt-get install libxml2-utils
```

System binaries from libxml2 package. Paths can be configured via environment variables:

- `PYHWP_XSLTPROC`: Path to xsltproc binary
- `PYHWP_XMLLINT`: Path to xmllint binary

If not set, tools must be in `PATH`.

**Sources:**
- [docs/converters.rst:11-31]()
- [CHANGES:8]()
- [README:28-30]()

---

## hwp5odt: OpenDocument Converter

### Command Syntax

```bash
hwp5odt [options] <hwp5file> [output]
```

### Output Modes

```mermaid
graph TD
    INPUT["hwp5odt command"]
    
    subgraph "Mode Selection"
        DEFAULT["Default Mode<br/>--output file.odt"]
        DOCUMENT["Document Mode<br/>--document"]
        PARTS["Parts Mode<br/>--styles --content"]
    end
    
    subgraph "Outputs"
        ODT["Package Format<br/>file.odt<br/>ZIP with XML files"]
        FODT["Flat XML<br/>file.fodt<br/>Single XML document"]
        STYLES["styles.xml<br/>Document styles"]
        CONTENT["content.xml<br/>Document content"]
    end
    
    INPUT --> DEFAULT
    INPUT --> DOCUMENT
    INPUT --> PARTS
    
    DEFAULT --> ODT
    DOCUMENT --> FODT
    PARTS --> STYLES
    PARTS --> CONTENT
```

### Options

- `--document`: Generate flat ODT (`.fodt`) as single XML file
- `--styles`: Generate only `styles.xml` 
- `--content`: Generate only `content.xml`
- `--output <file>`: Specify output file path (default: `<input>.odt`)

### XSLT Stylesheets Used

- `odt-content.xsl`: Transforms document content structure
- `odt-styles.xsl`: Transforms formatting and style definitions

**Sources:**
- [docs/converters.rst:36-38]()
- [CHANGES:109-111]()

---

## hwp5html: HTML Converter  

### Command Syntax

```bash
hwp5html [options] <hwp5file> [output]
```

### Output Format

Generates XHTML documents with CSS styling. As of version 0.1b5, the converter produces `.xhtml` files instead of `.html` for standards compliance.

### Features

- CSS-based styling via `hwp5css.xsl` stylesheet
- Language-specific font families (lang-* CSS classes)
- Horizontal and vertical page layouts
- Single page and multi-page layout modes
- Enhanced positioning for tables and graphic objects

### Layout Options

```mermaid
graph LR
    subgraph "Input"
        HWP["HWP Document<br/>Multiple Pages"]
    end
    
    subgraph "Layout Modes"
        SINGLE["Single Page<br/>Continuous scroll"]
        HORIZ["Horizontal<br/>Side-by-side pages"]
        VERT["Vertical<br/>Stacked pages"]
    end
    
    subgraph "Output Structure"
        CSS["hwp5css.xsl<br/>Generated CSS"]
        XHTML["XHTML Document<br/>Semantic markup"]
    end
    
    HWP --> SINGLE
    HWP --> HORIZ
    HWP --> VERT
    
    SINGLE --> CSS
    HORIZ --> CSS
    VERT --> CSS
    
    CSS --> XHTML
```

**Sources:**
- [docs/converters.rst:40-42]()
- [CHANGES:62-66]()
- [CHANGES:100]()

---

## hwp5txt: Text Extraction

### Command Syntax

```bash
hwp5txt [options] <hwp5file> [output]
```

### Output Characteristics

Extracts plain text content from HWP documents. This converter:

- Strips all formatting information
- Preserves paragraph breaks
- Removes embedded objects (images, tables, etc.)
- Outputs UTF-8 encoded text

### Use Cases

- Text indexing for search engines
- Content analysis and natural language processing
- Quick preview of document content
- Accessibility (screen readers)

**Sources:**
- [docs/converters.rst:44]()
- [README:10]()

---

## XSLT Processing Architecture

### Processor Selection

```mermaid
graph TB
    CONV["Converter Command<br/>hwp5odt/hwp5html/hwp5txt"]
    
    subgraph "Detection Logic"
        CHECK{"XSLT Processor<br/>Available?"}
    end
    
    subgraph "Option 1: Python"
        LXML_CHECK{"lxml<br/>installed?"}
        LXML_USE["Use lxml.etree<br/>In-process XSLT"]
    end
    
    subgraph "Option 2: System"
        XSLT_CHECK{"xsltproc<br/>in PATH?"}
        XSLT_USE["Spawn xsltproc<br/>Subprocess XSLT"]
    end
    
    subgraph "Failure"
        ERROR["Error: No XSLT<br/>processor found"]
    end
    
    CONV --> CHECK
    CHECK --> LXML_CHECK
    LXML_CHECK -->|Yes| LXML_USE
    LXML_CHECK -->|No| XSLT_CHECK
    XSLT_CHECK -->|Yes| XSLT_USE
    XSLT_CHECK -->|No| ERROR
```

### Environment Configuration

| Variable | Purpose | Default |
|----------|---------|---------|
| `PYHWP_XSLTPROC` | Path to xsltproc binary | Search in `PATH` |
| `PYHWP_XMLLINT` | Path to xmllint binary | Search in `PATH` |

**Sources:**
- [docs/converters.rst:31-35]()
- [docs/converters.rst:11-21]()

---

## XML Intermediate Format

### Generation Command

```bash
hwp5proc xml [--embedbin] <hwp5file> > output.xml
```

The `hwp5proc xml` command generates an XML representation of the HWP document that serves as input to XSLT transformations.

### Key Features

- `--embedbin`: Embeds base64-encoded `BinData/*` files (images) in XML
- `--formats`: Supports "flat" and "nested" XML structures
- `--no-xml-decl`: Omits XML declaration for pipeline processing

### XML Structure

The generated XML contains:
- Document metadata (FileHeader, DocInfo)
- Content structure (BodyText sections)
- Formatting information (styles, layouts)
- Binary data references or embedded content

**Sources:**
- [docs/hwp5proc.rst:208-230]()
- [CHANGES:73-74]()
- [CHANGES:101]()

---

## Output Format Validation

### RelaxNG Schema Validation

For OpenDocument output, the conversion pipeline can validate against ODF RelaxNG schemas to ensure standards compliance.

```mermaid
graph LR
    subgraph "Transform"
        XML["XML Input"]
        XSLT["XSLT Processor"]
        ODT["ODT Output"]
    end
    
    subgraph "Validate"
        RNG["RelaxNG Schema<br/>ODF Specification"]
        VALID{"Schema<br/>Valid?"}
    end
    
    XML --> XSLT
    XSLT --> ODT
    ODT --> RNG
    RNG --> VALID
    VALID -->|Yes| PASS["Valid ODF"]
    VALID -->|No| FAIL["Validation Errors"]
```

The `xmllint` tool performs validation when available.

**Sources:**
- [docs/converters.rst:8-10]()
- High-level architecture Diagram 1

---

## Experimental Status

All converters are marked as **experimental** in the codebase. This designation indicates:

- Output format may change between versions
- Not all HWP features are supported
- Complex documents may have conversion issues
- API and command-line options subject to change

Users should verify converted output for production use.

**Sources:**
- [README:10]()
- [docs/converters.rst:2]()
- [docs/translated/ko/LC_MESSAGES/converters.po:22-23]()

---

# Page: hwp5odt - OpenDocument Conversion

# hwp5odt - OpenDocument Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [requirements.in](requirements.in)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

This document describes `hwp5odt`, the command-line tool for converting HWP v5 documents to OpenDocument Format (ODF). The tool provides multiple output modes including packaged ODT files, flat OpenDocument XML (FODT), and separate styles/content XML files. The conversion is performed using XSLT-based transformation from the HWP document's XML representation.

For information about other converters, see [hwp5html - HTML Conversion](#4.2.2) and [hwp5txt - Text Extraction](#4.2.3). For details on the XSLT transformation system, see [XSLT Conversion System](#5).

**Sources:** [CHANGES:109-111]()

---

## Overview

`hwp5odt` is one of three primary document converters in the pyhwp toolkit. It transforms HWP documents into OpenDocument Format, which can be opened by LibreOffice, OpenOffice, and other ODF-compatible applications. The converter operates as a command-line pipeline that extracts the HWP document structure into XML, then applies XSLT stylesheets to transform it into ODF format.

The tool supports three conversion modes:

| Mode | Output | Description |
|------|--------|-------------|
| **Package Mode** (default) | `.odt` file | Complete ODF package with manifest, styles, content, and media |
| **Flat Document Mode** | `.fodt` file | Single XML file containing all document components |
| **Separate XML Mode** | `styles.xml`, `content.xml` | Individual ODF XML files for styles and content |

**Sources:** [CHANGES:109-111]()

---

## Command Execution Architecture

```mermaid
graph TB
    subgraph "User Interface"
        USER["User invokes hwp5odt"]
        ARGS["Command Arguments:<br/>input.hwp<br/>--document<br/>--styles<br/>--content"]
    end
    
    subgraph "hwp5odt Command Entry Point"
        MAIN["hwp5odt main()"]
        ARGPARSE["Argument Parser"]
        OPTIONS["Option Handler:<br/>document_mode<br/>styles_only<br/>content_only"]
    end
    
    subgraph "Conversion Pipeline"
        HWPFILE["HWP Document<br/>input.hwp"]
        XML["hwp5proc xml<br/>Generate XML"]
        XSLT["XSLT Processor<br/>xsltproc"]
        STYLESHEETS["Stylesheets:<br/>odt-styles.xsl<br/>odt-content.xsl<br/>odt-document.xsl"]
    end
    
    subgraph "Output Generation"
        FODT["Flat ODT<br/>output.fodt"]
        ODT["ODT Package<br/>output.odt"]
        SEPARATE["Separate Files<br/>styles.xml<br/>content.xml"]
    end
    
    USER --> ARGS
    ARGS --> MAIN
    MAIN --> ARGPARSE
    ARGPARSE --> OPTIONS
    OPTIONS --> HWPFILE
    HWPFILE --> XML
    XML --> XSLT
    STYLESHEETS --> XSLT
    XSLT --> FODT
    XSLT --> ODT
    XSLT --> SEPARATE
    
    style HWPFILE fill:#f9f9f9
    style XSLT fill:#e8f5e9
    style STYLESHEETS fill:#fff3e0
```

**Sources:** [CHANGES:109-111]()

---

## Conversion Pipeline

The following diagram shows the complete transformation pipeline from HWP binary format to OpenDocument output:

```mermaid
graph LR
    subgraph "Input Stage"
        HWP["HWP v5 File<br/>input.hwp<br/>(OLE Compound)"]
    end
    
    subgraph "Extraction Stage"
        STORAGE["Storage Access<br/>olefile"]
        DECOMP["Decompression<br/>zlib wbits=-15"]
        RECORDS["Record Parsing<br/>HWPTAG_* records"]
    end
    
    subgraph "XML Generation Stage"
        BINMODEL["Binary Models<br/>binmodel"]
        XMLMODEL["XML Models<br/>xmlmodel"]
        HWPXML["HWP XML<br/>(intermediate)"]
    end
    
    subgraph "XSLT Transformation Stage"
        ODT_STYLES_XSL["odt-styles.xsl"]
        ODT_CONTENT_XSL["odt-content.xsl"]
        ODT_DOC_XSL["odt-document.xsl"]
        XSLTPROC["xsltproc"]
    end
    
    subgraph "Output Stage"
        STYLES_XML["styles.xml"]
        CONTENT_XML["content.xml"]
        META_XML["meta.xml"]
        MANIFEST["META-INF/manifest.xml"]
        MEDIA["Pictures/BIN*.jpg"]
        FODT_OUT["output.fodt<br/>(Flat ODF)"]
        ODT_OUT["output.odt<br/>(ZIP Package)"]
    end
    
    HWP --> STORAGE
    STORAGE --> DECOMP
    DECOMP --> RECORDS
    RECORDS --> BINMODEL
    BINMODEL --> XMLMODEL
    XMLMODEL --> HWPXML
    
    HWPXML --> ODT_STYLES_XSL
    HWPXML --> ODT_CONTENT_XSL
    HWPXML --> ODT_DOC_XSL
    
    ODT_STYLES_XSL --> XSLTPROC
    ODT_CONTENT_XSL --> XSLTPROC
    ODT_DOC_XSL --> XSLTPROC
    
    XSLTPROC --> STYLES_XML
    XSLTPROC --> CONTENT_XML
    XSLTPROC --> META_XML
    STYLES_XML --> ODT_OUT
    CONTENT_XML --> ODT_OUT
    META_XML --> ODT_OUT
    MANIFEST --> ODT_OUT
    MEDIA --> ODT_OUT
    
    XSLTPROC --> FODT_OUT
    
    style HWP fill:#f9f9f9
    style HWPXML fill:#e1f5ff
    style XSLTPROC fill:#e8f5e9
    style ODT_OUT fill:#fff3e0
    style FODT_OUT fill:#fff3e0
```

**Sources:** [CHANGES:92-111]()

---

## Command-Line Options

### Basic Usage

The simplest invocation converts an HWP file to ODT package format:

```bash
hwp5odt input.hwp output.odt
```

This produces a complete `.odt` file (ZIP archive) containing all document components: styles, content, metadata, manifest, and embedded media files.

### Document Mode (Flat ODT)

The `--document` option produces a single XML file in Flat OpenDocument format:

```bash
hwp5odt --document input.hwp output.fodt
```

**Output:** `output.fodt` - A single XML file containing all document data.

**Use Cases:**
- Version control friendly (plain text XML)
- Easier to diff and inspect
- Simpler for programmatic processing
- Direct import into LibreOffice

The `.fodt` format embeds all styles, content, and metadata in a single `<office:document>` element, making it self-contained and human-readable.

**Sources:** [CHANGES:109]()

### Styles and Content Options

For fine-grained control, generate separate ODF XML components:

```bash
# Generate only styles.xml
hwp5odt --styles input.hwp styles.xml

# Generate only content.xml
hwp5odt --content input.hwp content.xml

# Generate both
hwp5odt --styles input.hwp styles.xml
hwp5odt --content input.hwp content.xml
```

**Use Cases:**
- Custom ODF package assembly
- Merging styles from multiple documents
- Content extraction for analysis
- Building custom document templates

**Sources:** [CHANGES:110]()

### Additional Options Summary

| Option | Description |
|--------|-------------|
| `--help` | Display help message and exit |
| `--version` | Show version information |
| `--loglevel LEVEL` | Set logging verbosity (DEBUG, INFO, WARNING, ERROR) |
| `--no-xml-decl` | Omit XML declaration from output |

**Sources:** [CHANGES:101]()

---

## Output Formats

### ODT Package Format

The default ODT output is a ZIP archive conforming to the OpenDocument Package specification:

```
output.odt/
├── META-INF/
│   └── manifest.xml          # Package manifest
├── mimetype                   # MIME type declaration
├── content.xml                # Document content
├── styles.xml                 # Document styles
├── meta.xml                   # Document metadata
├── settings.xml               # Application settings
└── Pictures/                  # Embedded images
    ├── BIN0001.jpg
    └── BIN0002.jpg
```

The package includes:
- **`content.xml`**: All text content, paragraphs, tables, and inline formatting
- **`styles.xml`**: Style definitions, page layouts, master pages
- **`meta.xml`**: Document properties, creation date, modification date
- **`manifest.xml`**: Lists all files in the package with MIME types
- **`Pictures/`**: Embedded binary data (images) extracted from HWP BinData streams

### Flat OpenDocument (FODT)

Generated with the `--document` option, FODT is a single XML file:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<office:document xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
                 xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0"
                 xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
                 office:version="1.2"
                 office:mimetype="application/vnd.oasis.opendocument.text">
  <office:meta>
    <!-- Document metadata -->
  </office:meta>
  <office:styles>
    <!-- Style definitions -->
  </office:styles>
  <office:automatic-styles>
    <!-- Automatic styles -->
  </office:automatic-styles>
  <office:body>
    <office:text>
      <!-- Document content -->
    </office:text>
  </office:body>
</office:document>
```

### Separate Styles and Content XML

The `--styles` and `--content` options produce individual ODF XML files that can be integrated into custom packages:

**styles.xml:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<office:document-styles xmlns:office="..." office:version="1.2">
  <office:font-face-decls>
    <!-- Font declarations -->
  </office:font-face-decls>
  <office:styles>
    <!-- Named styles -->
  </office:styles>
  <office:automatic-styles>
    <!-- Page layouts, master pages -->
  </office:automatic-styles>
  <office:master-styles>
    <!-- Master page definitions -->
  </office:master-styles>
</office:document-styles>
```

**content.xml:**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<office:document-content xmlns:office="..." office:version="1.2">
  <office:automatic-styles>
    <!-- Content-specific automatic styles -->
  </office:automatic-styles>
  <office:body>
    <office:text>
      <!-- Paragraphs, tables, frames -->
    </office:text>
  </office:body>
</office:document-content>
```

**Sources:** [CHANGES:109-111]()

---

## XSLT Transformation Architecture

The conversion from HWP XML to ODF relies on XSLT stylesheets that map HWP document structures to OpenDocument equivalents:

```mermaid
graph TB
    subgraph "HWP XML Structure"
        HWPML["hwpml:hwpml<br/>(root)"]
        HEAD["hwpml:head"]
        BODY["hwpml:body"]
        SECTION["hwpml:section"]
        PARA["hwpml:p<br/>(paragraph)"]
        STYLE["hwpml:style"]
    end
    
    subgraph "XSLT Stylesheets"
        ODT_DOC["odt-document.xsl<br/>Flat ODF generation"]
        ODT_STYLES["odt-styles.xsl<br/>Style mapping:<br/>hwpml:style → style:style"]
        ODT_CONTENT["odt-content.xsl<br/>Content mapping:<br/>hwpml:p → text:p"]
        COMMON["Common templates:<br/>fonts, colors,<br/>measurements"]
    end
    
    subgraph "ODF XML Structure"
        OFFICE_DOC["office:document"]
        OFFICE_STYLES["office:styles"]
        OFFICE_CONTENT["office:body"]
        STYLE_STYLE["style:style"]
        TEXT_P["text:p"]
        TEXT_SPAN["text:span"]
    end
    
    HWPML --> ODT_DOC
    HEAD --> ODT_STYLES
    STYLE --> ODT_STYLES
    BODY --> ODT_CONTENT
    PARA --> ODT_CONTENT
    
    ODT_STYLES --> COMMON
    ODT_CONTENT --> COMMON
    
    ODT_DOC --> OFFICE_DOC
    ODT_STYLES --> OFFICE_STYLES
    ODT_STYLES --> STYLE_STYLE
    ODT_CONTENT --> OFFICE_CONTENT
    ODT_CONTENT --> TEXT_P
    ODT_CONTENT --> TEXT_SPAN
    
    style HWPML fill:#f9f9f9
    style ODT_STYLES fill:#fff3e0
    style ODT_CONTENT fill:#e8f5e9
    style OFFICE_DOC fill:#e1f5ff
```

### Key XSLT Transformations

The stylesheets perform several critical mappings:

| HWP Structure | XSLT Template | ODF Output |
|---------------|---------------|------------|
| `hwpml:style[@id]` | Match style by ID | `style:style[@style:name]` |
| `hwpml:p` | Paragraph template | `text:p` |
| `hwpml:run` | Text run template | `text:span` |
| `hwpml:table` | Table template | `table:table` |
| `hwpml:img` | Image template | `draw:frame` with `draw:image` |
| Font names | Font mapping | `style:font-face` |
| Color values | RGB conversion | `fo:color` attributes |
| Measurements (HWPUNIT) | Unit conversion | Points/centimeters |

### Style Name Normalization

A key aspect of the transformation is NCName compliance for ODF style names. HWP style names may contain characters invalid in XML NCNames (e.g., `/`, `:`, spaces):

```
HWP Style Name        → ODF NCName
"Heading/Level 1"     → "Heading_Level_1"
"My:Custom:Style"     → "My_Custom_Style"
"Style with spaces"   → "Style_with_spaces"
```

This normalization prevents XML validation errors in the generated ODF documents.

**Sources:** [CHANGES:92, 102]()

---

## Common Use Cases

### 1. Batch Conversion

Convert multiple HWP files to ODT:

```bash
for file in *.hwp; do
    hwp5odt "$file" "${file%.hwp}.odt"
done
```

### 2. Version Control Workflow

Use flat ODT for better diff visibility:

```bash
hwp5odt --document input.hwp output.fodt
git add output.fodt
git commit -m "Update document"
```

### 3. LibreOffice Import Filter Integration

The `hwp5odt` converter is used by the LibreOffice extension (hwp5.oxt) as its import filter backend. When a user opens an HWP file in LibreOffice, the extension:

1. Invokes `hwp5odt --document` to generate FODT
2. Loads the FODT into LibreOffice
3. Displays the converted document

**Sources:** [CHANGES:109-111]()

### 4. Style Extraction for Template Creation

Extract styles from an HWP document to build ODF templates:

```bash
hwp5odt --styles template.hwp template-styles.xml
# Edit template-styles.xml
# Repackage into custom ODT template
```

### 5. Content Merging

Extract content from multiple HWP documents and merge:

```bash
hwp5odt --content doc1.hwp content1.xml
hwp5odt --content doc2.hwp content2.xml
# Programmatically merge content1.xml and content2.xml
```

---

## Limitations and Known Issues

### 1. Unsupported HWP Features

Some HWP-specific features have no direct ODF equivalents:

- **Distribution documents** (distdoc): Special compressed format for document distribution
- **Korean-specific typography**: Certain advanced Korean text layout features
- **HWP-specific scripting**: Embedded HWP scripts (DefaultJScript)
- **Custom shapes**: Some complex shape objects may not convert perfectly

### 2. Style Fidelity

While `hwp5odt` preserves most formatting, some differences may occur:

- Font substitution when fonts are unavailable
- Minor layout differences due to different text rendering engines
- Page break positions may shift slightly

### 3. Embedded Media

- Images are extracted and embedded as `BIN*.jpg` files
- Other binary data types (OLE objects, equations) may not convert
- Large documents with many images may produce large ODT files

### 4. Performance Considerations

For very large HWP documents:
- XML generation can be memory-intensive
- XSLT processing may take significant time
- Consider using `--content` or `--styles` for partial conversion if only specific components are needed

### 5. XSLT Processor Dependencies

The conversion requires `xsltproc` (libxslt) to be installed:

```bash
# Verify xsltproc is available
which xsltproc

# If not installed:
# Ubuntu/Debian
sudo apt-get install xsltproc

# macOS
brew install libxslt
```

**Sources:** [CHANGES:92, 102]()

---

## Related Documentation

- For the underlying XSLT stylesheets and transformation details, see [XSLT Conversion System](#5)
- For information about the XML intermediate format, see [XML Models and Tree Operations](#3.4)
- For the LibreOffice extension that uses hwp5odt, see [OXT Extension Architecture](#6.1)
- For other conversion formats, see [hwp5html - HTML Conversion](#4.2.2) and [hwp5txt - Text Extraction](#4.2.3)

**Sources:** [CHANGES:92-111]()

---

# Page: hwp5html - HTML Conversion

# hwp5html - HTML Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [requirements.in](requirements.in)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

The `hwp5html` tool converts HWP v5 documents to HTML or XHTML format with CSS styling. It produces web-viewable output that preserves document structure, formatting, and layout properties from the original HWP document.

This page covers the HTML/XHTML conversion functionality. For ODT conversion, see [hwp5odt - OpenDocument Conversion](#4.2.1). For plain text extraction, see [hwp5txt - Text Extraction](#4.2.3). For details on the underlying XSLT transformation system, see [XSLT Conversion System](#5).

Sources: [CHANGES:54](), [CHANGES:62-66](), [CHANGES:100]()

## Conversion Pipeline

The `hwp5html` tool follows a multi-stage pipeline to convert HWP documents to HTML:

```mermaid
graph TD
    HWP["HWP v5 File<br/>(OLE Compound)"]
    PARSE["hwp5 Parser<br/>Binary to Models"]
    XML["XML Document Tree<br/>(xmlmodel)"]
    XSLT["XSLT Transformation<br/>(hwp5css.xsl)"]
    CSS["CSS Generation<br/>(inline/embedded)"]
    HTML["HTML/XHTML Output<br/>(.html/.xhtml)"]
    
    HWP --> PARSE
    PARSE --> XML
    XML --> XSLT
    XSLT --> CSS
    CSS --> HTML
    
    XSLT -.uses.-> STYLESHEET["hwp5css.xsl<br/>hwp5html.xsl"]
    PARSE -.uses.-> BINMODEL["binmodel<br/>recordstream"]
    XML -.uses.-> XMLMODEL["xmlmodel<br/>xmlformat"]
```

**Pipeline Stages:**

1. **Binary Parsing**: The HWP file is parsed through the storage layer to extract compressed record streams
2. **Model Building**: Binary records are converted to structured XML models representing document elements
3. **XSLT Transformation**: The `hwp5css.xsl` stylesheet transforms the XML to HTML structure
4. **CSS Generation**: Styling information is extracted and formatted as CSS (inline or in `<style>` blocks)
5. **Output Formatting**: Final HTML/XHTML is generated with proper DOCTYPE and encoding

Sources: [CHANGES:100]()

## Output Format Evolution

Starting from version 0.1b5, `hwp5html` generates `.xhtml` files instead of `.html` by default. This change ensures:

- Well-formed XML structure
- Better compatibility with XML processing tools
- Stricter validation of output markup
- Proper namespace declarations

The XHTML output includes appropriate DOCTYPE declarations and XML namespace attributes.

Sources: [CHANGES:100]()

## CSS Styling System

### Font Family and Language Classes

The CSS generation system adds `lang-*` classes to `<span>` elements based on character properties, with associated CSS font-family declarations:

```mermaid
graph LR
    CHAR["Character Properties<br/>(from ParaText)"]
    LANG["Language Detection"]
    SPAN["span.lang-ko<br/>span.lang-en<br/>span.lang-zh"]
    CSS["font-family: rules<br/>in style block"]
    
    CHAR --> LANG
    LANG --> SPAN
    SPAN --> CSS
```

This allows proper font rendering for mixed-language content, ensuring Korean, English, Chinese, and other scripts use appropriate fonts.

Sources: [CHANGES:62-66]()

## Layout Options

### Page Layout Modes

The tool supports multiple page layout strategies:

| Layout Mode | Description | Use Case |
|-------------|-------------|----------|
| **Single Page** | Entire document as one continuous page | Web reading, scrolling content |
| **Horizontal Layout** | Pages arranged horizontally | Side-by-side comparison, presentations |
| **Vertical Layout** | Traditional stacked pages | Print-like reading experience |

### Positioning Enhancements

Enhanced horizontal positioning for specific HWP control types:

- **TableControl**: Precise table alignment and cell positioning
- **GShapeObject**: Accurate placement of graphical shapes and drawings

These improvements ensure that complex layouts maintain their intended visual structure in HTML output.

Sources: [CHANGES:62-66]()

## Special Element Handling

### Control Type Mapping

```mermaid
graph TD
    HWPCONTROLS["HWP Control Types"]
    
    TABLE["TableControl"]
    GSHAPE["GShapeObject"]
    PICTURE["PictureControl"]
    CONTAINER["ShapeContainer"]
    
    HTMLTABLE["HTML table element"]
    DIV["div with positioning"]
    IMG["img tag"]
    WRAPPER["positioned wrapper"]
    
    HWPCONTROLS --> TABLE
    HWPCONTROLS --> GSHAPE
    HWPCONTROLS --> PICTURE
    HWPCONTROLS --> CONTAINER
    
    TABLE --> HTMLTABLE
    GSHAPE --> DIV
    PICTURE --> IMG
    CONTAINER --> WRAPPER
```

**Element Transformations:**

- **TableControl**: Converted to HTML `<table>` with cell merging, borders, and alignment preserved
- **GShapeObject**: Rendered as positioned `<div>` elements with CSS transforms
- **PictureControl**: Embedded images with proper scaling and positioning
- **ShapeContainer**: Nested positioned containers maintaining parent-child relationships

Sources: [CHANGES:62-66](), [samples/shaperect.hwp](), [samples/shapecontainer-2.hwp](), [samples/shapepict-scaled.hwp]()

## Character Encoding and Path Handling

Path names in the conversion process are represented as bytes internally to handle various character encodings properly. This ensures:

- Correct handling of non-ASCII filenames
- Platform-independent path processing
- Proper encoding of embedded resource references

Sources: [CHANGES:54]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        MAIN["hwp5html main()"]
        ARGS["ArgumentParser<br/>--output, --single-page"]
    end
    
    subgraph "Conversion Core"
        LOADER["HWP Document Loader"]
        XMLGEN["XML Generator<br/>(xmlmodel)"]
        XSLTPROC["XSLT Processor<br/>(lxml/xsltproc)"]
    end
    
    subgraph "Stylesheets"
        HWPCSS["hwp5css.xsl"]
        LAYOUTS["layout templates"]
    end
    
    subgraph "Output"
        WRITER["HTML Writer"]
        CSSEMBED["CSS Embedder"]
    end
    
    MAIN --> ARGS
    ARGS --> LOADER
    LOADER --> XMLGEN
    XMLGEN --> XSLTPROC
    XSLTPROC --> HWPCSS
    HWPCSS --> LAYOUTS
    XSLTPROC --> WRITER
    WRITER --> CSSEMBED
```

**Key Components:**

- **CLI Layer**: Argument parsing and option handling
- **Document Loader**: Opens HWP files through storage layer
- **XML Generator**: Builds intermediate XML representation using `xmlmodel`
- **XSLT Processor**: Applies transformations via `hwp5css.xsl`
- **HTML Writer**: Serializes output with proper encoding
- **CSS Embedder**: Injects styling information

Sources: [CHANGES:100]()

## Command-Line Usage Pattern

The typical invocation pattern:

```
hwp5html [options] <input.hwp> [output.html]
```

Common options include:
- Output file specification
- Single-page mode flag
- Layout mode selection
- CSS embedding preferences

The tool integrates with the broader `hwp5proc` pipeline and can be chained with other processing commands for custom workflows.

Sources: [CHANGES:62-66]()

## Alignment and Text Formatting

The conversion system handles various text alignment modes as demonstrated in test documents:

```mermaid
graph LR
    ALIGN["Alignment Properties"]
    
    LEFT["left 0<br/>left 10"]
    CENTER["center 0<br/>center -10"]
    RIGHT["right 0<br/>right 10"]
    INSIDE["inside 0"]
    OUTSIDE["outside 0<br/>outside 10"]
    
    CSSLEFT["text-align: left"]
    CSSCENTER["text-align: center"]
    CSSRIGHT["text-align: right"]
    CSSINSIDE["margin-left: auto"]
    CSSOUTSIDE["margin-right: auto"]
    
    ALIGN --> LEFT
    ALIGN --> CENTER
    ALIGN --> RIGHT
    ALIGN --> INSIDE
    ALIGN --> OUTSIDE
    
    LEFT --> CSSLEFT
    CENTER --> CSSCENTER
    RIGHT --> CSSRIGHT
    INSIDE --> CSSINSIDE
    OUTSIDE --> CSSOUTSIDE
```

Vertical alignment (top, middle, bottom) and line spacing parameters are also preserved through CSS properties.

Sources: [samples/aligns.hwp]()

## Integration with XSLT System

The `hwp5html` tool relies on the XSLT conversion infrastructure described in [XSLT Conversion System](#5). Key stylesheets:

- **hwp5css.xsl**: Primary stylesheet for CSS generation and HTML structure
- **hwp5html.xsl**: HTML-specific templates
- **Common templates**: Shared transformation logic for document elements

The tool can use either:
- **lxml**: Python-based XSLT processing (default)
- **xsltproc**: External tool for potentially faster processing

Sources: [CHANGES:62-66]()

## Version History and Changes

Major improvements by version:

**0.1b5 (2013-10-29)**:
- Switch from `.html` to `.xhtml` output format
- Improved XHTML conformance

**0.1b9 (2016-02-26)**:
- Added `lang-*` classes with CSS font-family
- Horizontal page layouts
- Single page layout mode
- Enhanced positioning for TableControl and GShapeObject

These changes reflect ongoing refinement of the HTML output quality and layout fidelity.

Sources: [CHANGES:62-66](), [CHANGES:100]()

---

# Page: hwp5txt - Text Extraction

# hwp5txt - Text Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [VERSION.txt](VERSION.txt)
- [requirements.in](requirements.in)

</details>



## Purpose and Scope

This document describes the `hwp5txt` command-line tool, which extracts plain text from HWP v5 documents. The tool converts structured HWP content into unformatted text suitable for indexing, searching, and text analysis workflows.

For document conversion with formatting preservation, see [hwp5odt - OpenDocument Conversion](#4.2.1) or [hwp5html - HTML Conversion](#4.2.2). For structural document analysis, see [hwp5proc - Document Processing](#4.1).

## Overview

`hwp5txt` is a document converter that transforms HWP files into plain text by discarding all formatting, layout, and styling information. It extracts only the textual content of paragraphs, preserving basic document structure such as line breaks and paragraph boundaries.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Input Format** | HWP v5 files (.hwp) |
| **Output Format** | Plain text (.txt) |
| **Preservation** | Text content, paragraph boundaries |
| **Discarded** | Formatting, styles, images, tables structure, metadata |
| **Use Cases** | Search indexing, text analysis, content extraction |
| **Pipeline** | XML intermediate representation with XSLT transformation |

## Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        HWP["HWP File"]
    end
    
    subgraph "Core Library"
        OLE["OLE Storage Parser<br/>olefile"]
        DECOMP["Decompression Layer<br/>zlib wbits=-15"]
        RECORDS["Record Parser<br/>HWPTAG_PARA_TEXT"]
        MODELS["Binary Models<br/>binmodel"]
        XML["XML Generator<br/>xmlmodel"]
    end
    
    subgraph "Transformation Layer"
        XSLT["XSLT Stylesheet<br/>hwp5txt.xsl"]
        XSLTPROC["XSLT Processor<br/>lxml or xsltproc"]
    end
    
    subgraph "Output Layer"
        TXT["Plain Text<br/>.txt file"]
    end
    
    HWP --> OLE
    OLE --> DECOMP
    DECOMP --> RECORDS
    RECORDS --> MODELS
    MODELS --> XML
    XML --> XSLT
    XSLT --> XSLTPROC
    XSLTPROC --> TXT
```

**Text Extraction Pipeline Architecture**

The text extraction process follows a multi-stage pipeline that leverages the same core parsing infrastructure used by other converters, differing only in the final XSLT transformation stage.

Sources: High-level architecture diagrams (Diagram 1, Diagram 2)

## Command-Line Interface

### Basic Usage

```bash
hwp5txt input.hwp
```

This command reads `input.hwp` and writes extracted text to standard output.

### Output Redirection

```bash
hwp5txt input.hwp > output.txt
```

Redirect standard output to save the extracted text to a file.

### Pipeline Integration

```bash
hwp5txt document.hwp | grep "search term"
hwp5txt document.hwp | wc -w
cat files.txt | xargs -I {} hwp5txt {} > combined.txt
```

The tool integrates naturally with Unix pipeline workflows for text processing tasks.

```mermaid
graph LR
    INPUT["hwp5txt"]
    STDOUT["stdout"]
    GREP["grep"]
    WC["wc"]
    SORT["sort"]
    
    INPUT --> STDOUT
    STDOUT --> GREP
    STDOUT --> WC
    STDOUT --> SORT
```

**Unix Pipeline Integration Pattern**

Sources: High-level architecture diagrams (Diagram 4)

## Extraction Process

### Stage 1: Document Parsing

The extraction begins with the standard HWP parsing pipeline:

1. **OLE Container Access**: Opens the compound OLE file using `olefile` library
2. **Stream Decompression**: Decompresses internal streams (BodyText, DocInfo) using zlib with raw deflate format
3. **Record Decoding**: Parses tagged records, particularly `HWPTAG_PARA_TEXT` and `HWPTAG_PARA_HEADER`
4. **Model Construction**: Builds internal binary models representing document structure

```mermaid
graph TD
    subgraph "Record Types Processed"
        R1["HWPTAG_PARA_TEXT<br/>Text content"]
        R2["HWPTAG_PARA_HEADER<br/>Paragraph metadata"]
        R3["HWPTAG_LIST_HEADER<br/>List structure"]
        R4["HWPTAG_TABLE<br/>Table markers"]
    end
    
    subgraph "Text Extraction Logic"
        EXTRACT["Extract Text Runs"]
        CONCAT["Concatenate Paragraphs"]
        NEWLINE["Insert Line Breaks"]
    end
    
    R1 --> EXTRACT
    R2 --> EXTRACT
    R3 --> CONCAT
    R4 --> CONCAT
    EXTRACT --> CONCAT
    CONCAT --> NEWLINE
```

**Record Processing for Text Extraction**

Sources: High-level architecture diagrams (Diagram 2)

### Stage 2: XML Intermediary

The parsed document is converted to an XML representation using the `xmlmodel` module. This XML structure contains:

- Paragraph elements with text content
- Hierarchical document structure
- Character formatting metadata (which will be discarded)
- Inline objects and tables (which will be simplified or removed)

### Stage 3: XSLT Transformation

An XSLT stylesheet processes the XML document to:

1. **Extract text nodes**: Traverse the XML tree and collect text content
2. **Preserve paragraphs**: Insert newline characters between paragraph elements
3. **Discard formatting**: Remove all style, font, and color information
4. **Simplify structure**: Flatten nested structures while maintaining readability

```mermaid
graph TB
    subgraph "XML Structure"
        DOC["Document Root"]
        SEC["Section"]
        PARA["Paragraph"]
        TEXT["Text Run"]
        CHAR["CharShape"]
    end
    
    subgraph "XSLT Rules"
        R1["Match //text()<br/>Extract content"]
        R2["Match paragraph<br/>Add newline"]
        R3["Skip CharShape<br/>Discard formatting"]
        R4["Skip images<br/>Discard binary"]
    end
    
    DOC --> SEC
    SEC --> PARA
    PARA --> TEXT
    TEXT --> CHAR
    
    PARA --> R2
    TEXT --> R1
    CHAR --> R3
```

**XSLT Template Matching for Text Extraction**

Sources: High-level architecture diagrams (Diagram 1, Diagram 5)

## Output Format

### Text Content

The output contains:

- **Paragraph text**: All text content from paragraph elements
- **Line breaks**: Single newline (`\n`) between paragraphs
- **Character encoding**: UTF-8 encoding by default
- **No formatting**: Plain text without any markup

### What is Preserved

| Element | Preserved | Notes |
|---------|-----------|-------|
| Paragraph text | ✓ | Full content extraction |
| Paragraph breaks | ✓ | Single newline separator |
| Line breaks within paragraphs | ✓ | Preserves explicit line breaks |
| Special characters | ✓ | Hangul, Latin, symbols |
| Whitespace | Partial | Normalized whitespace |

### What is Discarded

| Element | Discarded | Rationale |
|---------|-----------|-----------|
| Font styling | ✓ | No format representation in plain text |
| Color information | ✓ | Not applicable to text output |
| Layout positioning | ✓ | Linear text flow only |
| Images and drawings | ✓ | Binary content cannot be represented |
| Tables structure | ✓ | Cells extracted as linear text |
| Headers and footers | ✓ | Main content focus |
| Footnotes | Partial | May be included inline or omitted |
| Hyperlinks | Partial | Text shown, URL typically lost |

## Limitations

### Structural Information Loss

```mermaid
graph LR
    subgraph "HWP Document"
        H1["Complex Table<br/>with merged cells"]
        H2["Multi-column Layout"]
        H3["Text Boxes"]
        H4["Footnotes"]
    end
    
    subgraph "Plain Text Output"
        T1["Linear text sequence"]
        T2["Single column flow"]
        T3["Inline text"]
        T4["Missing or inline"]
    end
    
    H1 -.loses structure.-> T1
    H2 -.loses layout.-> T2
    H3 -.loses positioning.-> T3
    H4 -.loses reference.-> T4
```

**Structural Loss During Text Extraction**

### Known Limitations

1. **Table Structure**: Tables are converted to linear text without preserving column alignment or cell boundaries
2. **Multi-column Layouts**: Text from multiple columns may be interleaved unpredictably
3. **Embedded Objects**: Images, charts, and equations produce no output or placeholder text
4. **Reading Order**: Complex layouts may not extract in the expected reading order
5. **Metadata Loss**: Document properties, author information, and modification history are not included
6. **Styling Cues**: Bold, italic, or colored text appears identical to normal text

Sources: High-level architecture diagrams

## Use Cases

### Full-Text Search Indexing

```bash
# Index all HWP files in a directory
for file in documents/*.hwp; do
    hwp5txt "$file" >> search_index.txt
done
```

Text extraction enables integration with search engines and full-text indexing systems.

### Content Analysis

```bash
# Word frequency analysis
hwp5txt report.hwp | tr ' ' '\n' | sort | uniq -c | sort -rn | head -20

# Character count
hwp5txt document.hwp | wc -m

# Line count
hwp5txt document.hwp | wc -l
```

Plain text output facilitates quantitative text analysis.

### Batch Processing

```bash
# Convert multiple files
find ./input -name "*.hwp" -exec sh -c 'hwp5txt "$1" > "./output/$(basename "$1" .hwp).txt"' _ {} \;
```

Scriptable interface supports automated document processing workflows.

### Data Extraction

```bash
# Extract specific patterns
hwp5txt contract.hwp | grep -E '\d{3}-\d{4}-\d{4}'

# Combine with other tools
hwp5txt minutes.hwp | awk '/^[0-9]+\./{ print }'
```

Regular expression matching on extracted text enables information extraction.

## Comparison with Other Converters

```mermaid
graph TB
    subgraph "Feature Matrix"
        direction TB
        F1["Text Content"]
        F2["Formatting"]
        F3["Layout"]
        F4["Images"]
        F5["Tables"]
        F6["File Size"]
    end
    
    subgraph "hwp5txt"
        T1["✓ Full"]
        T2["✗ None"]
        T3["✗ Linear"]
        T4["✗ Lost"]
        T5["✗ Linear"]
        T6["Smallest"]
    end
    
    subgraph "hwp5html"
        H1["✓ Full"]
        H2["✓ CSS"]
        H3["✓ Preserved"]
        H4["✓ Embedded"]
        H5["✓ Structured"]
        H6["Large"]
    end
    
    subgraph "hwp5odt"
        O1["✓ Full"]
        O2["✓ Styles"]
        O3["✓ Preserved"]
        O4["✓ Embedded"]
        O5["✓ Structured"]
        O6["Medium"]
    end
```

**Converter Feature Comparison**

### When to Use hwp5txt

| Scenario | Recommendation |
|----------|----------------|
| Search indexing | ✓ Use hwp5txt |
| Text analysis | ✓ Use hwp5txt |
| Content preview | ✓ Use hwp5txt |
| Document viewing | Use [hwp5html](#4.2.2) or [hwp5view](#4.3) |
| Format conversion | Use [hwp5odt](#4.2.1) |
| Structure preservation | Use [hwp5html](#4.2.2) or [hwp5odt](#4.2.1) |
| Print publishing | Use [hwp5odt](#4.2.1) |
| Archival | Use [hwp5odt](#4.2.1) |

Sources: High-level architecture diagrams (Diagram 1, Diagram 4)

## Integration with hwp5proc

For more granular control over text extraction, use [hwp5proc](#4.1) commands:

```bash
# Generate XML intermediate format
hwp5proc xml document.hwp > document.xml

# Apply custom XSLT for text extraction
xsltproc custom-text-extraction.xsl document.xml > output.txt

# Extract specific record types
hwp5proc records document.hwp | grep HWPTAG_PARA_TEXT
```

This approach allows customization of the extraction logic by modifying XSLT stylesheets or filtering specific record types.

Sources: High-level architecture diagrams (Diagram 4)

## Performance Considerations

### Processing Speed

Text extraction is generally faster than full document conversion because:

1. **Simplified XSLT**: Text-only transformation is less complex than layout generation
2. **No Style Resolution**: Skips style calculation and inheritance
3. **No Image Processing**: Binary data is ignored rather than encoded
4. **Minimal Output**: Plain text is compact compared to HTML or ODT

### Memory Usage

```mermaid
graph LR
    subgraph "Memory Profile"
        M1["Document Parse<br/>Moderate"]
        M2["XML Generation<br/>High"]
        M3["XSLT Transform<br/>Low"]
        M4["Text Output<br/>Minimal"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
```

**Memory Usage Across Pipeline Stages**

The XML generation stage typically consumes the most memory, as the entire document structure must be held in memory before XSLT transformation.

### Large Document Handling

For very large documents:

```bash
# Stream processing with external XSLT processor
hwp5proc xml large_document.hwp | xsltproc --maxdepth 100000 text-extraction.xsl - > output.txt

# Use hwp5proc for record-level extraction (more memory-efficient)
hwp5proc models large_document.hwp | python extract_text.py > output.txt
```

Sources: High-level architecture diagrams (Diagram 2)

## Dependencies and Requirements

### Runtime Dependencies

The text extraction functionality requires:

- `cryptography >= 40.0.1` - For encrypted document support
- `lxml >= 4.9.2` - XML processing and XSLT transformation
- `olefile >= 0.43` - OLE compound file parsing

These dependencies are shared across all pyhwp converters and are automatically installed with the package.

### External Tools

Optionally, the system can delegate XSLT processing to:

- `xsltproc` - libxml2 XSLT processor (faster for large documents)
- `xmllint` - XML validation utility

See [External Tool Integration](#5.3) for details on configuring external processors.

Sources: [requirements.in:1-3](), [CHANGES:7-8]()

## Error Handling

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| UnicodeDecodeError | Encoding issues | Check input file integrity |
| MemoryError | Document too large | Use hwp5proc for streaming |
| FileNotFoundError | Invalid input path | Verify file exists and is accessible |
| ParseError | Corrupted HWP file | Validate file with hwp5proc |
| XSLTApplyError | XSLT transformation failure | Check XSLT stylesheet compatibility |

### Debugging

Enable verbose logging to diagnose extraction issues:

```bash
# Set logging level
export PYHWP_LOGLEVEL=DEBUG
hwp5txt problematic.hwp > output.txt

# Inspect intermediate XML
hwp5proc xml problematic.hwp > intermediate.xml
```

See [hwp5proc - Document Processing](#4.1) for detailed debugging commands.

## Version History

The hwp5txt tool has been available since the early releases of pyhwp. Key milestones:

- **0.1b5 (2013-10-29)**: Transitioned from `.html` to `.xhtml` output for HTML converter (related architecture)
- **0.1b8 (2014-11-03)**: Added `hwp5view` experimental viewer, expanding converter ecosystem
- **0.1b12 (2019-04-08)**: Python 3.x support added, affecting all converters
- **0.1b16 (unreleased)**: Updated security dependencies affecting core parsing

Sources: [CHANGES:1-125](), [VERSION.txt:1]()

## Summary

`hwp5txt` provides a streamlined text extraction workflow for HWP documents, suitable for applications where formatting and layout are not required. It leverages the same robust parsing infrastructure as other pyhwp converters while producing the simplest possible output format. For use cases requiring structure or formatting preservation, consider the [hwp5odt](#4.2.1) or [hwp5html](#4.2.2) converters instead.

---

# Page: hwp5view - Document Viewer

# hwp5view - Document Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGES](CHANGES)
- [MANIFEST.in](MANIFEST.in)
- [VERSION.txt](VERSION.txt)
- [classifiers.txt](classifiers.txt)
- [ez_setup.py](ez_setup.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes `hwp5view`, the experimental document viewer component of pyhwp. `hwp5view` provides visual display of HWP documents through a WebKitGTK+-based graphical interface. For information about converting HWP documents to other formats, see [Document Converters](#4.2). For HTML conversion specifically, see [hwp5html - HTML Conversion](#4.2.2).

**Sources:** [CHANGES:1-125](), [setup.py:1-206]()

## Overview

`hwp5view` is an experimental graphical document viewer that renders HWP documents visually in a native window. Introduced in version 0.1b8 (2014-11-03), it leverages the WebKitGTK+ browser engine to display HWP documents by converting them to HTML/XHTML internally and rendering the result in a GTK+ window.

Unlike the conversion tools (`hwp5odt`, `hwp5html`, `hwp5txt`) which produce output files, `hwp5view` provides immediate visual feedback for document inspection and validation during development and testing.

**Key characteristics:**

| Characteristic | Description |
|---------------|-------------|
| **Status** | Experimental (as of 0.1b8) |
| **UI Framework** | GTK+ (via WebKitGTK+) |
| **Rendering Engine** | WebKit |
| **Internal Format** | HTML/XHTML |
| **Entry Point** | `hwp5view` console script |
| **i18n Domain** | `hwp5view` |

**Sources:** [CHANGES:72-72](), [setup.py:101-101](), [setup.py:187-187]()

## System Architecture

### Position in the Ecosystem

```mermaid
graph TB
    HWP["HWP v5 File"]
    
    subgraph "Core Library"
        PARSER["hwp5 Package<br/>Parser & Models"]
        XMLMODEL["XML Model Layer<br/>xmlmodel"]
    end
    
    subgraph "Conversion Tools"
        ODT["hwp5odt<br/>→ .odt/.fodt"]
        HTML["hwp5html<br/>→ .html/.xhtml"]
        TXT["hwp5txt<br/>→ .txt"]
    end
    
    subgraph "Viewer"
        VIEW["hwp5view<br/>entry point"]
        HTMLGEN["HTML Generator<br/>Internal Conversion"]
        WEBKIT["WebKitGTK+<br/>Browser Engine"]
        GTK["GTK+ Window<br/>UI Container"]
    end
    
    HWP --> PARSER
    PARSER --> XMLMODEL
    XMLMODEL --> ODT
    XMLMODEL --> HTML
    XMLMODEL --> TXT
    XMLMODEL --> VIEW
    
    VIEW --> HTMLGEN
    HTMLGEN --> WEBKIT
    WEBKIT --> GTK
    
    HTML -.similar pipeline.-> HTMLGEN
```

**Sources:** [setup.py:187-187](), [CHANGES:72-72]()

### Rendering Pipeline

`hwp5view` follows a multi-stage rendering pipeline that reuses the existing HTML conversion infrastructure:

```mermaid
graph LR
    subgraph "Input Processing"
        HWPFILE["HWP File"]
        OLEPARSE["OLE Storage<br/>Parsing"]
        DECOMPRESS["Stream<br/>Decompression"]
        RECORDS["Record<br/>Parsing"]
    end
    
    subgraph "Model Building"
        BINMODEL["Binary Models<br/>binmodel"]
        XMLMODEL["XML Models<br/>xmlmodel"]
    end
    
    subgraph "HTML Generation"
        XSLT["XSLT Transform<br/>hwp5css.xsl"]
        HTMLDOC["HTML/XHTML<br/>Document"]
        CSS["CSS Styling<br/>Embedded"]
    end
    
    subgraph "Rendering"
        WEBKIT["WebKitGTK+<br/>HTML Rendering"]
        DISPLAY["GTK+ Window<br/>Visual Display"]
    end
    
    HWPFILE --> OLEPARSE
    OLEPARSE --> DECOMPRESS
    DECOMPRESS --> RECORDS
    RECORDS --> BINMODEL
    BINMODEL --> XMLMODEL
    XMLMODEL --> XSLT
    XSLT --> HTMLDOC
    CSS --> HTMLDOC
    HTMLDOC --> WEBKIT
    WEBKIT --> DISPLAY
```

**Sources:** [setup.py:187-187]()

## Component Details

### Entry Point Structure

The `hwp5view` command is registered as a console script entry point in the package setup:

```
hwp5view=hwp5.hwp5view:main
```

This creates the `hwp5view` command-line utility that invokes the `main()` function in the `hwp5.hwp5view` module.

**Sources:** [setup.py:187-187]()

### Internationalization Support

`hwp5view` has its own message domain for internationalization, allowing UI strings to be translated independently from other tools:

| Component | Message Domain | Catalog Compilation |
|-----------|---------------|---------------------|
| hwp5view | `hwp5view` | `compile_catalog --domain=hwp5view` |
| Message catalogs | `src/hwp5/locale/*/*/hwp5view.mo` | Included in package data |

The build system automatically compiles message catalogs for the `hwp5view` domain during the build process.

**Sources:** [setup.py:96-111](), [setup.py:170-170]()

### Dependencies

```mermaid
graph TD
    subgraph "Runtime Dependencies"
        PYHWP["pyhwp Package<br/>Core Library"]
        WEBKIT["webkitgtk+<br/>Browser Engine"]
        GTK["GTK+ 3.x<br/>UI Framework"]
        GOBJECT["PyGObject<br/>Python-GObject Bindings"]
    end
    
    subgraph "Transitive Dependencies"
        LXML["lxml<br/>XML Processing"]
        OLE["olefile<br/>OLE Storage"]
        CRYPT["cryptography<br/>Encryption Support"]
    end
    
    subgraph "System Libraries"
        WEBKIT_LIB["libwebkit2gtk-4.0<br/>Native WebKit"]
        GTK_LIB["libgtk-3<br/>Native GTK+"]
    end
    
    HWPVIEW["hwp5view"]
    
    HWPVIEW --> PYHWP
    HWPVIEW --> WEBKIT
    HWPVIEW --> GTK
    HWPVIEW --> GOBJECT
    
    WEBKIT --> WEBKIT_LIB
    GTK --> GTK_LIB
    
    PYHWP --> LXML
    PYHWP --> OLE
    PYHWP --> CRYPT
```

**Note:** `webkitgtk+` is an optional dependency. The viewer will not function without it, but the rest of pyhwp can be used without WebKitGTK+ installed.

**Sources:** [CHANGES:72-72]()

## Installation

### Platform Requirements

`hwp5view` requires a graphical environment and platform-specific dependencies:

| Platform | WebKitGTK+ Package | Additional Requirements |
|----------|-------------------|------------------------|
| **Debian/Ubuntu** | `gir1.2-webkit2-4.0` | `python-gi`, `gir1.2-gtk-3.0` |
| **Fedora/RHEL** | `webkit2gtk3` | `python3-gobject`, `gtk3` |
| **Arch Linux** | `webkit2gtk` | `python-gobject`, `gtk3` |
| **macOS** | Homebrew: `gtk+3`, `webkitgtk` | PyGObject via pip or brew |
| **Windows** | Not officially supported | Requires MSYS2/GTK+ setup |

### Installation Steps

1. **Install system dependencies** (example for Ubuntu/Debian):
   ```bash
   sudo apt-get install gir1.2-webkit2-4.0 gir1.2-gtk-3.0 python3-gi
   ```

2. **Install pyhwp** (if not already installed):
   ```bash
   pip install pyhwp
   ```

3. **Verify installation**:
   ```bash
   which hwp5view
   hwp5view --help
   ```

**Sources:** [setup.py:187-187]()

## Usage

### Basic Command Syntax

```
hwp5view [options] <hwp-file>
```

### Common Usage Patterns

| Use Case | Command | Description |
|----------|---------|-------------|
| **View document** | `hwp5view document.hwp` | Opens document in viewer window |
| **Quick preview** | `hwp5view sample.hwp` | Preview during development |
| **Format validation** | `hwp5view test.hwp` | Visual verification of parsing |

### Integration with Conversion Tools

`hwp5view` complements the conversion tools by providing immediate visual feedback:

```mermaid
graph TD
    SAMPLE["Sample HWP File"]
    
    subgraph "Development Workflow"
        EDIT["Edit Parser Code<br/>binmodel, xmlmodel"]
        TEST["Run Unit Tests<br/>unittest"]
        VIEW["Visual Inspection<br/>hwp5view"]
        CONVERT["Generate Output<br/>hwp5html, hwp5odt"]
        VALIDATE["Compare Results"]
    end
    
    SAMPLE --> EDIT
    EDIT --> TEST
    TEST --> VIEW
    VIEW --> CONVERT
    CONVERT --> VALIDATE
    VALIDATE -.iterate.-> EDIT
```

**Sources:** [setup.py:187-187]()

## Technical Details

### Relationship to hwp5html

`hwp5view` shares significant infrastructure with `hwp5html`:

| Aspect | hwp5html | hwp5view |
|--------|----------|----------|
| **XML Model** | Uses `xmlmodel` | Uses `xmlmodel` |
| **XSLT Transform** | `hwp5css.xsl` | Similar/same XSLT |
| **Output Format** | XHTML file on disk | XHTML in memory |
| **CSS** | Embedded or separate | Embedded |
| **Rendering** | External browser | WebKitGTK+ |
| **Use Case** | File conversion | Interactive viewing |

This code reuse ensures that `hwp5view` displays documents consistently with `hwp5html` output.

**Sources:** [setup.py:98-98](), [setup.py:186-186](), [setup.py:187-187]()

### WebKitGTK+ Integration

The viewer uses WebKitGTK+ through Python GObject introspection (PyGI):

```mermaid
graph LR
    subgraph "Python Layer"
        MAIN["hwp5view.main"]
        HTMLGEN["HTML Generator"]
        GTKAPP["GTK+ Application"]
    end
    
    subgraph "PyGObject Bindings"
        GI["gi.repository"]
        WEBKIT["gi.repository.WebKit2"]
        GTK["gi.repository.Gtk"]
    end
    
    subgraph "Native Libraries"
        WEBKIT_LIB["libwebkit2gtk-4.0.so"]
        GTK_LIB["libgtk-3.so"]
    end
    
    MAIN --> HTMLGEN
    MAIN --> GTKAPP
    GTKAPP --> GTK
    GTKAPP --> WEBKIT
    GTK --> GI
    WEBKIT --> GI
    
    GI --> GTK_LIB
    GI --> WEBKIT_LIB
```

**Sources:** [CHANGES:72-72]()

## Status and Limitations

### Experimental Status

`hwp5view` is marked as **experimental** since its introduction in version 0.1b8. This designation indicates:

- **API Stability:** Command-line interface may change
- **Feature Completeness:** May not support all HWP features
- **Platform Support:** Limited testing across platforms
- **Dependencies:** Requires optional system libraries
- **Maintenance:** Lower priority than core conversion tools

**Sources:** [CHANGES:72-72]()

### Known Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| **Platform-specific setup** | Difficult installation on some systems | Use `hwp5html` + browser |
| **WebKitGTK+ dependency** | Large optional dependency | Skip if only CLI tools needed |
| **Limited rendering options** | Fewer options than `hwp5html` | Use conversion tools for customization |
| **No export from viewer** | Cannot save rendered view | Use `hwp5html` for export |
| **Experimental status** | May have bugs or incomplete features | Validate with conversion tools |

### Alternative Approaches

If `hwp5view` is unavailable or unsuitable:

1. **Use hwp5html + browser:**
   ```bash
   hwp5html document.hwp document.xhtml
   firefox document.xhtml
   ```

2. **Use hwp5odt + LibreOffice:**
   ```bash
   hwp5odt document.hwp document.odt
   libreoffice document.odt
   ```

3. **Use hwp5txt for text inspection:**
   ```bash
   hwp5txt document.hwp | less
   ```

**Sources:** [CHANGES:72-72]()

## Development Context

### Version History

| Version | Date | Changes |
|---------|------|---------|
| **0.1b8** | 2014-11-03 | Initial introduction of `hwp5view` with WebKitGTK+ |

**Sources:** [CHANGES:69-81]()

### Build System Integration

The build system includes `hwp5view` in several processes:

1. **Message catalog compilation:**
   - Domain: `hwp5view`
   - Compiled during `setup.py build`
   - Output: `src/hwp5/locale/*/*/hwp5view.mo`

2. **Entry point registration:**
   - Registered in `setup.py` entry_points
   - Creates `hwp5view` console script
   - Linked to `hwp5.hwp5view:main`

3. **Package data inclusion:**
   - Message catalogs included in distribution
   - Pattern: `locale/*/*/*.mo`

**Sources:** [setup.py:96-111](), [setup.py:162-172](), [setup.py:180-189]()

## Future Directions

As an experimental component, potential improvements for `hwp5view` could include:

- Migration to more modern rendering backends (e.g., WebKit2GTK with WebKitGTK4)
- Export functionality from viewer
- Better integration with system file managers
- Enhanced navigation controls (zoom, search, bookmarks)
- Support for additional platforms through alternative GTK+ backends

However, given its experimental status, development focus remains primarily on the core library and conversion tools.

**Sources:** [CHANGES:72-72]()

---

**Related Documentation:**
- For general command-line tools overview, see [Command-Line Tools](#4)
- For HTML conversion details, see [hwp5html - HTML Conversion](#4.2.2)
- For XSLT transformation system, see [XSLT Conversion System](#5)
- For development environment setup, see [Development Environment Setup](#7.1)

---

# Page: pyhwp-unpack Utility

# pyhwp-unpack Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the `pyhwp-unpack` utility, a command-line tool for extracting archive files with automatic top-level directory stripping. This utility is part of the pyhwp development toolchain and is primarily used in build and deployment workflows.

For information about other command-line tools provided by pyhwp, see [Command-Line Tools](#4). For the main document processing utility, see [hwp5proc - Document Processing](#4.1).

## Overview

The `pyhwp-unpack` utility extracts compressed archives (tar.gz, zip, etc.) and automatically strips the top-level directory if one exists. This behavior is useful in build automation where downloaded archives typically contain a single top-level directory (e.g., `package-1.0/`) that should be removed during extraction.

**Key Features:**
- Automatic archive format detection via `setuptools.archive_util`
- Strips single top-level directory from extracted content
- Creates destination directory if it doesn't exist
- Validates that archive contains only one top-level item when stripping
- Cleans up existing files in destination before extraction

**Common Use Cases:**
- Build system dependency extraction
- Development environment setup
- CI/CD pipeline automation
- Package deployment scripts

Sources: [tools/unpack/pyhwp_unpack.py:1-51]()

## Installation

The utility is packaged as `pyhwp.develop.unpack` and can be installed via pip:

```bash
pip install tools/unpack/
```

This creates the `pyhwp-unpack` console script entry point.

**Dependencies:**
- Python 2.7 or 3.x
- setuptools (for `setuptools.archive_util.unpack_archive`)

Sources: [tools/unpack/setup.py:1-7]()

## Command-Line Interface

### Basic Usage

```bash
pyhwp-unpack <source-archive> <destination-directory>
```

### Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `source-archive` | Path | Path to the archive file to extract (tar.gz, zip, etc.) |
| `destination-directory` | Path | Target directory for extracted contents |

### Example

```bash
# Extract archive and strip top-level directory
pyhwp-unpack package-1.0.tar.gz ./build/extracted/

# Result: contents of package-1.0/ are placed directly in ./build/extracted/
```

Sources: [tools/unpack/pyhwp_unpack.py:14-51]()

## Operational Flow

### Main Execution Flow

```mermaid
graph TD
    Start["main()"]
    ParseArgs["Parse sys.argv[1] (src)<br/>and sys.argv[2] (dst)"]
    CheckDst{"Destination<br/>exists?"}
    MkDir["os.makedirs(dst)"]
    ValidateDir{"Is dst a<br/>directory?"}
    ErrorNotDir["Log error:<br/>not a directory"]
    StripCheck{"strip_toplevel_dir<br/>== True?"}
    CreateTemp["tempfile.mkdtemp()"]
    UnpackTemp["setuptools.archive_util<br/>.unpack_archive(src, tempdir)"]
    ListItems["os.listdir(tempdir)"]
    ValidateOne{"len(toplevel_items)<br/>== 1?"}
    ErrorMultiple["Log error:<br/>no single top-level directory"]
    GetRoot["root = os.path.join<br/>(tempdir, toplevel_items[0])"]
    IterateItems["for item in os.listdir(root)"]
    CheckExists{"dst_item<br/>exists?"}
    IsDir{"Is<br/>directory?"}
    RmTree["shutil.rmtree(dst_item)"]
    Unlink["os.unlink(dst_item)"]
    Move["shutil.move(src_item, dst)"]
    Cleanup["shutil.rmtree(tempdir)"]
    DirectUnpack["setuptools.archive_util<br/>.unpack_archive(src, dst)"]
    End["Exit"]

    Start --> ParseArgs
    ParseArgs --> CheckDst
    CheckDst -->|No| MkDir
    CheckDst -->|Yes| ValidateDir
    MkDir --> ValidateDir
    ValidateDir -->|No| ErrorNotDir
    ErrorNotDir --> End
    ValidateDir -->|Yes| StripCheck
    StripCheck -->|Yes| CreateTemp
    StripCheck -->|No| DirectUnpack
    DirectUnpack --> End
    CreateTemp --> UnpackTemp
    UnpackTemp --> ListItems
    ListItems --> ValidateOne
    ValidateOne -->|No| ErrorMultiple
    ErrorMultiple --> End
    ValidateOne -->|Yes| GetRoot
    GetRoot --> IterateItems
    IterateItems --> CheckExists
    CheckExists -->|Yes| IsDir
    CheckExists -->|No| Move
    IsDir -->|Yes| RmTree
    IsDir -->|No| Unlink
    RmTree --> Move
    Unlink --> Move
    Move --> IterateItems
    IterateItems -->|Done| Cleanup
    Cleanup --> End
```

**Diagram: Main execution flow with top-level directory stripping logic**

Sources: [tools/unpack/pyhwp_unpack.py:14-51]()

## Implementation Details

### Module Structure

```mermaid
graph LR
    Entry["console_scripts entry point:<br/>pyhwp-unpack"]
    Main["pyhwp_unpack.main()"]
    Logger["logging.Logger instance:<br/>logger"]
    SetuptoolsUtil["setuptools.archive_util<br/>.unpack_archive()"]
    Tempfile["tempfile.mkdtemp()"]
    Shutil["shutil module:<br/>move(), rmtree()"]
    Os["os module:<br/>makedirs(), listdir(),<br/>exists(), isdir()"]

    Entry --> Main
    Main --> Logger
    Main --> SetuptoolsUtil
    Main --> Tempfile
    Main --> Shutil
    Main --> Os
```

**Diagram: Module dependencies and function relationships**

Sources: [tools/unpack/pyhwp_unpack.py:1-11](), [tools/unpack/setup.py:1-7]()

### Core Functions

#### `main()` Function

The entry point for the utility. Located at [tools/unpack/pyhwp_unpack.py:14-51]().

**Behavior:**
1. **Initialize logging** - Sets up basic logging with DEBUG level [tools/unpack/pyhwp_unpack.py:15-16]()
2. **Parse arguments** - Reads `sys.argv[1]` (source) and `sys.argv[2]` (destination) [tools/unpack/pyhwp_unpack.py:18-19]()
3. **Set configuration** - `strip_toplevel_dir = True` is hardcoded [tools/unpack/pyhwp_unpack.py:21]()
4. **Prepare destination** - Creates destination directory if it doesn't exist [tools/unpack/pyhwp_unpack.py:23-24]()
5. **Validate destination** - Ensures destination is a directory [tools/unpack/pyhwp_unpack.py:26-27]()
6. **Extract with stripping** - Implements the two-stage extraction process [tools/unpack/pyhwp_unpack.py:29-48]()

### Strip Top-Level Directory Algorithm

The core algorithm operates in two stages when `strip_toplevel_dir` is enabled:

**Stage 1: Extract to Temporary Location**
```
tempdir = tempfile.mkdtemp()
setuptools.archive_util.unpack_archive(src, tempdir)
```

**Stage 2: Validate and Move Contents**
```
toplevel_items = os.listdir(tempdir)
assert len(toplevel_items) == 1
root = os.path.join(tempdir, toplevel_items[0])
for item in os.listdir(root):
    shutil.move(src_item, dst)
```

This ensures that archives with a single top-level directory have that directory stripped, placing the actual content directly in the destination.

Sources: [tools/unpack/pyhwp_unpack.py:29-48]()

### Archive Format Support

The utility delegates format detection and extraction to `setuptools.archive_util.unpack_archive()`, which supports:

| Format | Extensions | Notes |
|--------|-----------|-------|
| Gzip tarball | `.tar.gz`, `.tgz` | Most common format |
| Bzip2 tarball | `.tar.bz2`, `.tbz2` | Higher compression |
| Xz tarball | `.tar.xz`, `.txz` | Modern compression |
| Zip archive | `.zip` | Cross-platform |
| Plain tarball | `.tar` | No compression |

The format is automatically detected based on file extension and content.

Sources: [tools/unpack/pyhwp_unpack.py:32](), [tools/unpack/pyhwp_unpack.py:50]()

## Error Handling

### Validation Errors

The utility performs validation at multiple stages:

| Error Condition | Detection Point | Action |
|----------------|-----------------|--------|
| Destination is not a directory | Line 26-27 | Log error and continue (potential bug) |
| Archive has multiple top-level items | Line 34-36 | Log error and exit with code 1 |
| Destination item exists | Line 41-45 | Remove existing item (rmtree or unlink) |

**Note:** The "destination is not a directory" error logs but does not exit, which may be a bug in the implementation [tools/unpack/pyhwp_unpack.py:26-27]().

### Cleanup Guarantees

The utility uses a `try/finally` block to ensure temporary directory cleanup:

```python
try:
    setuptools.archive_util.unpack_archive(src, tempdir)
    # ... processing ...
finally:
    shutil.rmtree(tempdir)
```

This guarantees cleanup even if an exception occurs during extraction or moving.

Sources: [tools/unpack/pyhwp_unpack.py:31-48]()

## Logging Configuration

The utility uses Python's standard `logging` module:

```python
logger = logging.getLogger(__name__)

def main():
    logging.basicConfig()
    logger.setLevel(logging.DEBUG)
```

**Log Levels:**
- `DEBUG` - All operations logged at this level
- `ERROR` - Validation failures and error conditions

Sources: [tools/unpack/pyhwp_unpack.py:11-16]()

## Integration with Build System

While not directly referenced in the buildout configuration files provided, this utility is designed for use in development workflows, particularly for:

1. **Dependency extraction** - Unpacking downloaded dependencies
2. **Artifact preparation** - Preparing release artifacts
3. **Test fixture setup** - Extracting test data archives

The tool follows the pattern used in Python build toolchains where archives from external sources need to be integrated into the project structure without their containing directory.

Sources: [tools/unpack/setup.py:3]()

## Package Configuration

### Setup Configuration

The package is defined in [tools/unpack/setup.py:1-7]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `name` | `pyhwp.develop.unpack` | Package identifier |
| `py_modules` | `['pyhwp_unpack']` | Single module package |
| `install_requires` | `['setuptools']` | Runtime dependency |
| `entry_points` | `console_scripts` | Command-line interface |

### Entry Point Definition

```python
entry_points=dict(
    console_scripts=['pyhwp-unpack = pyhwp_unpack:main']
)
```

This creates the `pyhwp-unpack` command that calls `pyhwp_unpack.main()`.

Sources: [tools/unpack/setup.py:6]()

## Limitations and Considerations

### Current Limitations

1. **Hardcoded behavior** - `strip_toplevel_dir` is always `True` with no command-line option [tools/unpack/pyhwp_unpack.py:21]()
2. **Limited error recovery** - Some error conditions log but don't exit properly [tools/unpack/pyhwp_unpack.py:26-27]()
3. **No dry-run mode** - Cannot preview extraction without performing it
4. **No verbosity control** - Logging is always at DEBUG level
5. **Destructive by default** - Overwrites existing files without confirmation [tools/unpack/pyhwp_unpack.py:42-45]()

### Best Practices

When using `pyhwp-unpack` in build scripts:

- **Verify archive structure** - Ensure archives have a single top-level directory
- **Clean destinations** - Pre-clean destination directories if partial extractions are problematic
- **Error handling** - Check exit codes (0 for success, 1 for error)
- **Logging** - Redirect stderr if log output interferes with automation

Sources: [tools/unpack/pyhwp_unpack.py:14-51]()

## Comparison with Standard Tools

### vs. `tar` command

| Feature | pyhwp-unpack | tar |
|---------|--------------|-----|
| Auto strip top-level | Yes (built-in) | Requires `--strip-components=1` |
| Format detection | Automatic | Manual flags needed |
| Cross-platform | Pure Python | May vary by OS |
| Overwrite handling | Automatic cleanup | Flags required |

### vs. `setuptools.archive_util.unpack_archive()`

`pyhwp-unpack` is a thin wrapper that adds:
- Automatic top-level directory stripping
- Destination validation
- Existing file cleanup
- Command-line interface

Sources: [tools/unpack/pyhwp_unpack.py:32](), [tools/unpack/pyhwp_unpack.py:50]()

---

# Page: XSLT Conversion System

# XSLT Conversion System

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
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

The XSLT Conversion System transforms HWP documents into open document formats using XSLT stylesheets. This system serves as the core transformation engine for converting the intermediate XML representation of HWP documents into OpenDocument (ODT), HTML/XHTML, and plain text formats.

This page covers the architecture, processing pipeline, and integration mechanisms of the XSLT-based conversion system. For details on individual stylesheets, see [XSLT Stylesheets](#5.1). For validation mechanisms, see [RelaxNG Validation](#5.2). For external tool integration specifics, see [External Tool Integration](#5.3). For command-line converter tools that use this system, see [Document Converters](#4.2).

Sources: [README:10](), [docs/translated/en/LC_MESSAGES/converters.po:38-40]()

## Architecture Overview

The XSLT Conversion System operates as a transformation layer between the XML model representation (see [XML Models and Tree Operations](#3.4)) and final output formats. It implements a two-stage pipeline:

1. **XML Generation**: HWP binary structures are parsed into an intermediate XML representation
2. **XSLT Transformation**: XML is transformed to target formats using format-specific stylesheets

```mermaid
graph LR
    HWP["HWP File<br/>(Binary)"]
    PARSE["hwp5proc xml"]
    XMLDOC["XML Document<br/>(Intermediate)"]
    XSLT["XSLT Processor<br/>(lxml or xsltproc)"]
    ODT_XSL["odt-content.xsl<br/>odt-styles.xsl"]
    HTML_XSL["hwp5css.xsl<br/>HTML templates"]
    TXT_XSL["Text extraction<br/>stylesheets"]
    ODT["ODT/FODT<br/>Output"]
    HTML["HTML/XHTML<br/>Output"]
    TXT["Plain Text<br/>Output"]
    
    HWP --> PARSE
    PARSE --> XMLDOC
    XMLDOC --> XSLT
    ODT_XSL --> XSLT
    HTML_XSL --> XSLT
    TXT_XSL --> XSLT
    XSLT --> ODT
    XSLT --> HTML
    XSLT --> TXT
```

**XSLT Transformation Pipeline**

The system supports two XSLT processor implementations, providing flexibility based on deployment requirements:

| Processor | Implementation | Advantages | Configuration |
|-----------|---------------|------------|---------------|
| **lxml** | Python library | Integrated, no external dependencies | Automatic if installed |
| **xsltproc** | libxml2 utility | Native performance, system-level caching | `PYHWP_XSLTPROC` environment variable |

Sources: [docs/translated/en/LC_MESSAGES/converters.po:45-79](), [CHANGES:111]()

## Conversion Pipeline

### End-to-End Transformation Flow

```mermaid
graph TD
    INPUT["HWP Binary<br/>Input File"]
    STORAGE["Storage Layer<br/>OLE/Stream Access"]
    DECOMPRESS["Decompression<br/>Layer"]
    RECORDS["Record<br/>Parsing"]
    XMLMODEL["XML Model<br/>Builder"]
    XMLDOC["XML Document<br/>(hwp5:* namespace)"]
    
    PROCESSOR{{"XSLT Processor<br/>Selection"}}
    LXML["lxml.etree<br/>XSLT Engine"]
    XSLTPROC["xsltproc<br/>External Process"]
    
    STYLESHEET["XSLT Stylesheet<br/>(format-specific)"]
    TRANSFORM["XSLT<br/>Transformation"]
    VALIDATE["RelaxNG<br/>Validation"]
    OUTPUT["Output<br/>Document"]
    
    INPUT --> STORAGE
    STORAGE --> DECOMPRESS
    DECOMPRESS --> RECORDS
    RECORDS --> XMLMODEL
    XMLMODEL --> XMLDOC
    
    XMLDOC --> PROCESSOR
    PROCESSOR -->|"lxml available"| LXML
    PROCESSOR -->|"fallback"| XSLTPROC
    
    STYLESHEET --> LXML
    STYLESHEET --> XSLTPROC
    
    LXML --> TRANSFORM
    XSLTPROC --> TRANSFORM
    
    TRANSFORM --> VALIDATE
    VALIDATE --> OUTPUT
```

**XSLT Conversion Pipeline Stages**

### Processor Selection Logic

The system determines the XSLT processor at runtime using the following priority:

1. **lxml (Python)**: If `lxml` package is installed and importable
2. **xsltproc (External)**: Falls back to `xsltproc` executable
3. **Configuration Override**: `PYHWP_XSLTPROC` environment variable explicitly specifies `xsltproc` path

```mermaid
graph TD
    START["Converter<br/>Initialization"]
    CHECK_ENV{{"PYHWP_XSLTPROC<br/>set?"}}
    USE_ENV["Use specified<br/>xsltproc path"]
    CHECK_LXML{{"lxml<br/>importable?"}}
    USE_LXML["Use lxml.etree<br/>XSLT processor"]
    CHECK_XSLTPROC{{"xsltproc<br/>in PATH?"}}
    USE_XSLTPROC["Use system<br/>xsltproc"]
    ERROR["Raise error:<br/>No XSLT processor"]
    
    START --> CHECK_ENV
    CHECK_ENV -->|"Yes"| USE_ENV
    CHECK_ENV -->|"No"| CHECK_LXML
    CHECK_LXML -->|"Yes"| USE_LXML
    CHECK_LXML -->|"No"| CHECK_XSLTPROC
    CHECK_XSLTPROC -->|"Yes"| USE_XSLTPROC
    CHECK_XSLTPROC -->|"No"| ERROR
```

**XSLT Processor Selection Decision Tree**

Sources: [docs/translated/en/LC_MESSAGES/converters.po:75-79]()

## XSLT Stylesheets Organization

The XSLT Conversion System uses format-specific stylesheets to generate different output types:

### ODT (OpenDocument) Conversion

ODT conversion utilizes multiple stylesheets to generate the various components of an OpenDocument package:

| Stylesheet | Purpose | Output Component |
|------------|---------|------------------|
| `odt-content.xsl` | Document content transformation | `content.xml` in ODT package |
| `odt-styles.xsl` | Style definitions and formatting | `styles.xml` in ODT package |
| Supporting modules | Common templates and utilities | Referenced by main stylesheets |

The `hwp5odt` converter supports three operational modes:

- `--document`: Produces flat ODT (`.fodt`) single-XML format
- `--styles`: Generates only the styles component
- `--content`: Generates only the content component

```mermaid
graph TD
    XML["HWP XML<br/>Document"]
    
    ODT_CONTENT["odt-content.xsl"]
    ODT_STYLES["odt-styles.xsl"]
    
    CONTENT_XML["content.xml"]
    STYLES_XML["styles.xml"]
    META["meta.xml<br/>(generated)"]
    MANIFEST["META-INF/manifest.xml<br/>(generated)"]
    
    ODT_PKG["ODT Package<br/>(ZIP)"]
    FODT["Flat ODT<br/>(Single XML)"]
    
    XML --> ODT_CONTENT
    XML --> ODT_STYLES
    
    ODT_CONTENT --> CONTENT_XML
    ODT_STYLES --> STYLES_XML
    
    CONTENT_XML --> ODT_PKG
    STYLES_XML --> ODT_PKG
    META --> ODT_PKG
    MANIFEST --> ODT_PKG
    
    CONTENT_XML --> FODT
    STYLES_XML --> FODT
```

**ODT Conversion Component Generation**

Sources: [CHANGES:109-111](), [docs/translated/en/LC_MESSAGES/converters.po:82-107]()

### HTML/XHTML Conversion

HTML conversion generates web-formatted output with CSS styling:

| Component | Stylesheet/Module | Purpose |
|-----------|------------------|---------|
| HTML structure | HTML conversion templates | Semantic HTML5 elements |
| CSS styling | `hwp5css.xsl` | Visual presentation rules |
| Layout | Layout-specific templates | Page and section layouts |

The `hwp5html` converter produces XHTML output with:
- Embedded or external CSS stylesheets
- Semantic HTML markup
- Layout preservation where possible
- Horizontal and vertical page layouts

Sources: [docs/translated/en/LC_MESSAGES/converters.po:109-117]()

### Text Extraction

Plain text conversion extracts textual content while discarding formatting:

- Paragraph text extraction
- Minimal structure preservation
- Character encoding normalization (UTF-8)

Sources: [docs/translated/en/LC_MESSAGES/converters.po:119-127]()

## Converter Integration

### Command-Line Converter Architecture

The conversion tools (`hwp5odt`, `hwp5html`, `hwp5txt`) integrate with the XSLT system through a common pattern:

```mermaid
graph TD
    CLI["Command-line<br/>Converter"]
    ARGS["Argument<br/>Parser"]
    HWPFILE["HWP File<br/>Object"]
    XMLGEN["XML Generation<br/>(hwp5proc xml)"]
    XSLT_SEL["XSLT Processor<br/>Selection"]
    XSLT_EXEC["XSLT<br/>Execution"]
    VALIDATION["Output<br/>Validation"]
    OUTPUT["Write Output<br/>File"]
    
    CLI --> ARGS
    ARGS --> HWPFILE
    HWPFILE --> XMLGEN
    XMLGEN --> XSLT_SEL
    XSLT_SEL --> XSLT_EXEC
    XSLT_EXEC --> VALIDATION
    VALIDATION --> OUTPUT
```

**Converter Tool Architecture**

Each converter (`hwp5odt.py`, `hwp5html.py`, `hwp5txt.py`) implements:

1. **Argument parsing**: Command-line options and file paths
2. **HWP loading**: Opens the input HWP file using the storage layer
3. **XML generation**: Invokes the XML model builder to create intermediate XML
4. **XSLT processing**: Applies format-specific stylesheets
5. **Validation** (optional): Verifies output against RelaxNG schemas for ODT
6. **Output writing**: Writes the transformed document to disk

Sources: [docs/translated/en/LC_MESSAGES/converters.po:87-127]()

## XSLT Parameters and Configuration

### Runtime Parameters

XSLT transformations accept runtime parameters to control output characteristics:

| Parameter Type | Purpose | Example |
|----------------|---------|---------|
| Document options | Control included components | `--embedbin` to embed binary data |
| Output format | Select format variant | `--format` for XHTML vs HTML |
| Validation flags | Enable/disable validation | `--no-validate` to skip schema checks |

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PYHWP_XSLTPROC` | Path to xsltproc executable | Search in `PATH` |
| `PYHWP_XMLLINT` | Path to xmllint executable | Search in `PATH` |

Sources: [docs/translated/en/LC_MESSAGES/converters.po:75-79]()

## Error Handling and Validation

### Transformation Error Detection

The XSLT system handles errors at multiple stages:

```mermaid
graph TD
    START["Begin<br/>Transformation"]
    
    XML_PARSE{{"XML Valid?"}}
    XML_ERROR["XML Parse<br/>Error"]
    
    XSL_LOAD{{"Stylesheet<br/>Loadable?"}}
    XSL_ERROR["Stylesheet<br/>Error"]
    
    TRANSFORM{{"Transformation<br/>Success?"}}
    XSLT_ERROR["XSLT Runtime<br/>Error"]
    
    VALIDATE{{"Validation<br/>Enabled?"}}
    RNG_CHECK{{"RelaxNG<br/>Valid?"}}
    RNG_ERROR["Validation<br/>Error"]
    
    SUCCESS["Output<br/>Written"]
    
    START --> XML_PARSE
    XML_PARSE -->|"No"| XML_ERROR
    XML_PARSE -->|"Yes"| XSL_LOAD
    
    XSL_LOAD -->|"No"| XSL_ERROR
    XSL_LOAD -->|"Yes"| TRANSFORM
    
    TRANSFORM -->|"No"| XSLT_ERROR
    TRANSFORM -->|"Yes"| VALIDATE
    
    VALIDATE -->|"No"| SUCCESS
    VALIDATE -->|"Yes"| RNG_CHECK
    
    RNG_CHECK -->|"No"| RNG_ERROR
    RNG_CHECK -->|"Yes"| SUCCESS
```

**XSLT Error Handling Flow**

### Validation Integration

For ODT output, the system optionally validates generated XML against ODF RelaxNG schemas:

- **xmllint**: External validation using `xmllint --relaxng`
- **lxml**: In-process validation using `lxml.etree.RelaxNG`
- Schema source: ODF specification schemas

Validation can be disabled for faster processing or when output will be further processed.

Sources: [docs/translated/en/LC_MESSAGES/converters.po:38-40]()

## Performance Characteristics

### Processor Performance Comparison

| Aspect | lxml | xsltproc |
|--------|------|----------|
| Startup overhead | Low (in-process) | Medium (process spawn) |
| Memory usage | Python heap | Separate process |
| Large document handling | Memory-bound | Efficient streaming |
| Error reporting | Python exceptions | stderr parsing |

### Optimization Strategies

- **Caching**: Compiled stylesheets can be reused across multiple documents
- **Streaming**: For large documents, xsltproc may provide better memory characteristics
- **Batch processing**: In-process lxml is more efficient for processing multiple files

Sources: [docs/translated/en/LC_MESSAGES/converters.po:45-79]()

## XML Namespace Handling

The XSLT system processes XML documents using the HWP-specific namespace scheme:

| Namespace Prefix | URI | Purpose |
|-----------------|-----|---------|
| `hwp5` | HWP5 namespace | Core HWP structures |
| `office` | ODF namespace | OpenDocument elements (output) |
| `style` | ODF namespace | OpenDocument styles (output) |

Stylesheets must correctly map from the `hwp5` namespace in source documents to appropriate output namespaces (ODF for ODT, HTML namespace for XHTML).

## Experimental Status

As noted in project documentation, the conversion features are marked as **experimental**. This designation indicates:

- Conversion accuracy may vary depending on document complexity
- Not all HWP features may be supported in output formats
- Output validation may fail for complex documents
- API and command-line interfaces may change in future versions

Users should verify conversion results, especially for production use cases.

Sources: [README:10](), [docs/translated/en/LC_MESSAGES/converters.po:22-28]()

---

# Page: XSLT Stylesheets

# XSLT Stylesheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



This page documents the XSLT stylesheets used in pyhwp for transforming HWP documents into various output formats. These stylesheets are the core transformation engine that converts the intermediate XML representation of HWP documents into OpenDocument Format (ODT), HTML, and CSS.

**Scope**: This page covers the organization, purpose, and structure of the XSLT stylesheet files themselves. For information about XSLT testing procedures, see [7.4.3](#7.4.3). For details on external XSLT processors and tool integration, see [5.3](#5.3). For ODF schema validation, see [5.2](#5.2).

---

## Overview

The pyhwp conversion system uses XSLT 1.0 stylesheets to transform the intermediate XML representation of HWP documents into target formats. The transformation occurs in two stages:

1. **HWP → XML**: The `hwp5proc xml` command generates an XML representation of the HWP document structure
2. **XML → Target Format**: XSLT stylesheets transform this XML into ODT, HTML, or extract styling information

```mermaid
graph LR
    HWP["HWP File<br/>.hwp"]
    XML["Intermediate XML<br/>hwp5proc xml"]
    ODT_CONTENT["odt-content.xsl"]
    ODT_STYLES["odt-styles.xsl"]
    CSS["hwp5css.xsl"]
    ODT_OUT["ODT Content<br/>content.xml"]
    ODT_STYLES_OUT["ODT Styles<br/>styles.xml"]
    CSS_OUT["CSS Styles<br/>.css"]
    
    HWP --> XML
    XML --> ODT_CONTENT
    XML --> ODT_STYLES
    XML --> CSS
    ODT_CONTENT --> ODT_OUT
    ODT_STYLES --> ODT_STYLES_OUT
    CSS --> CSS_OUT
```

**Sources**: [buildouts/developer.cfg:288-337]()

---

## Stylesheet Location

All XSLT stylesheets are located in the `pyhwp/hwp5/xsl/` directory within the source tree. The stylesheets are included in the Python package distribution and accessed at runtime for document conversion.

| Stylesheet | Purpose | Output Format |
|------------|---------|---------------|
| `odt-content.xsl` | Transforms HWP document content to ODF content.xml | OpenDocument XML |
| `odt-styles.xsl` | Transforms HWP styles to ODF styles.xml | OpenDocument XML |
| `hwp5css.xsl` | Extracts styling information as CSS | CSS |

**Sources**: [buildouts/developer.cfg:59](), [buildouts/tester.cfg:58-59]()

---

## Core Stylesheets

### odt-content.xsl

This stylesheet transforms the document content structure from HWP XML format into OpenDocument Format's `content.xml`. It handles:

- **Paragraph content**: Text runs, formatting, and inline elements
- **Document structure**: Sections, paragraphs, lists
- **Embedded objects**: Tables, shapes, pictures
- **Text attributes**: Character formatting, styles, and properties

The output conforms to the ODF 1.2 specification for office document content.

### odt-styles.xsl

This stylesheet generates the `styles.xml` component of an ODT file, containing:

- **Style definitions**: Paragraph styles, character styles, page layouts
- **Font declarations**: Font families and embedded font references
- **Automatic styles**: Generated styles for formatting
- **Master pages**: Page layout definitions

The stylesheet maps HWP's style system to ODF's style hierarchy.

### hwp5css.xsl

This stylesheet extracts styling information and generates CSS suitable for HTML rendering. It produces style rules for:

- **Text formatting**: Font properties, colors, decorations
- **Layout properties**: Margins, padding, alignment
- **Document structure**: Section and paragraph styling

This stylesheet is used by `hwp5html` to generate styled HTML output.

**Sources**: [buildouts/developer.cfg:288-337]()

---

## Transformation Pipeline

The following diagram shows how the XSLT stylesheets are invoked in the conversion workflow:

```mermaid
graph TD
    subgraph "Input Processing"
        HWP_FILE["HWP Document"]
        HWPPROC["hwp5proc xml"]
        XML_OUTPUT["Intermediate XML"]
    end
    
    subgraph "XSLT Transformation Layer"
        XSLTPROC["xsltproc<br/>xmllint"]
        LXML["lxml XSLT processor"]
        XALAN["Xalan-J<br/>(for testing)"]
    end
    
    subgraph "Stylesheets"
        ODT_C["odt-content.xsl"]
        ODT_S["odt-styles.xsl"]
        CSS_XSL["hwp5css.xsl"]
    end
    
    subgraph "Output Generation"
        ODT_PKG["ODT Package<br/>hwp5odt"]
        HTML_OUT["HTML Output<br/>hwp5html"]
        FODT["Flat ODT<br/>.fodt"]
    end
    
    HWP_FILE --> HWPPROC
    HWPPROC --> XML_OUTPUT
    
    XML_OUTPUT --> XSLTPROC
    XML_OUTPUT --> LXML
    
    XSLTPROC --> ODT_C
    XSLTPROC --> ODT_S
    XSLTPROC --> CSS_XSL
    LXML --> ODT_C
    LXML --> ODT_S
    LXML --> CSS_XSL
    
    XALAN --> ODT_C
    XALAN --> ODT_S
    
    ODT_C --> ODT_PKG
    ODT_S --> ODT_PKG
    ODT_C --> FODT
    ODT_S --> FODT
    CSS_XSL --> HTML_OUT
    ODT_C --> HTML_OUT
```

**Sources**: [buildouts/developer.cfg:35-48](), [buildouts/developer.cfg:288-337](), [buildouts/components/xalan-j-2.7.2.cfg:1-18]()

---

## XSLT Processing Flow

The conversion tools invoke stylesheets in a specific sequence:

```mermaid
graph TD
    START["hwp5odt invocation"]
    XML_GEN["Generate XML<br/>hwp5proc xml"]
    CONTENT_XSL["Apply odt-content.xsl<br/>xsltproc/lxml"]
    STYLES_XSL["Apply odt-styles.xsl<br/>xsltproc/lxml"]
    C14N["Canonicalize XML<br/>xmllint --c14n"]
    FORMAT["Format XML<br/>xmllint --format"]
    PACKAGE["Package into .odt<br/>ZIP archive"]
    VALIDATE["Validate against<br/>ODF RelaxNG schema"]
    
    START --> XML_GEN
    XML_GEN --> CONTENT_XSL
    XML_GEN --> STYLES_XSL
    CONTENT_XSL --> C14N
    STYLES_XSL --> C14N
    C14N --> FORMAT
    FORMAT --> VALIDATE
    VALIDATE --> PACKAGE
```

The pipeline performs XML canonicalization (`xmllint --c14n`) and formatting (`xmllint --format`) to ensure consistent, readable output. This process is visible in the expected output update workflow.

**Sources**: [buildouts/developer.cfg:288-337](), specifically lines 312-316 showing the xml_c14n and xml_format functions

---

## Test Infrastructure

The XSLT stylesheets are tested using a dedicated test infrastructure:

```mermaid
graph LR
    subgraph "Test Setup"
        FIXTURES["Fixture HWP Files<br/>pyhwp-tests/hwp5_tests/fixtures"]
        PREPARE["prepare-hwp5-xsl-fixtures.py"]
        FIXTURE_XML["Generated XML Fixtures<br/>envtmpdir/hwp5_xsl_fixtures"]
    end
    
    subgraph "Test Execution"
        XSLTEST["xsltest tool<br/>tools/xsltest"]
        TEST_SPECS["Test Specifications<br/>pyhwp-tests/hwp5_xsl_tests"]
        STYLES_DIR["Stylesheet Directory<br/>pyhwp/hwp5/xsl"]
    end
    
    subgraph "Coverage"
        JXML_COV["jxml-cov-test<br/>Coverage Analysis"]
        XALAN_J["Xalan-J 2.7.2<br/>CLASSPATH"]
    end
    
    FIXTURES --> PREPARE
    PREPARE --> FIXTURE_XML
    FIXTURE_XML --> XSLTEST
    STYLES_DIR --> XSLTEST
    TEST_SPECS --> XSLTEST
    
    XALAN_J --> JXML_COV
    JXML_COV --> XSLTEST
```

**Test workflow**:

1. **Fixture preparation**: [buildouts/tester.cfg:58]() shows `prepare-hwp5-xsl-fixtures.py` generating XML from test HWP files
2. **Test execution**: [buildouts/developer.cfg:59]() shows `xsltest` running against the stylesheets
3. **Coverage analysis**: [buildouts/developer.cfg:41-47]() shows `test-xsl-cov` using jxml with Xalan-J

**Sources**: [buildouts/developer.cfg:35-48](), [buildouts/tester.cfg:58-59](), [buildouts/components/xalan-j-2.7.2.cfg:1-18]()

---

## Stylesheet Invocation Patterns

The stylesheets are invoked through two primary mechanisms:

### Command-Line Invocation

```bash
# Direct xsltproc invocation
hwp5proc xml document.hwp | xsltproc pyhwp/hwp5/xsl/odt-content.xsl -

# With xmllint post-processing
hwp5proc xml document.hwp | \
  xsltproc pyhwp/hwp5/xsl/odt-content.xsl - | \
  xmllint --c14n --encode utf-8 - | \
  xmllint --format --encode utf-8 - > content.xml
```

### Python/lxml Invocation

The conversion tools (`hwp5odt`, `hwp5html`) use lxml's XSLT processor to apply stylesheets programmatically. The stylesheets are loaded as resources from the package and compiled into XSLT transform objects for repeated use.

**Sources**: [buildouts/developer.cfg:312-317]()

---

## Dependencies and External Processors

The XSLT stylesheets support multiple XSLT processors:

| Processor | Version | Purpose | Integration Point |
|-----------|---------|---------|-------------------|
| **xsltproc** | libxslt 1.x | Production transformation | System package, CLI invocation |
| **lxml** | 4.9.2+ | Python integration | Python library, programmatic use |
| **Xalan-J** | 2.7.2 | Test coverage analysis | [buildouts/components/xalan-j-2.7.2.cfg]() |

All stylesheets are written to be compatible with XSLT 1.0 specification to ensure broad processor support.

**Sources**: [buildouts/components/xalan-j-2.7.2.cfg:1-18](), [buildouts/developer.cfg:41-47]()

---

## Output Validation

After XSLT transformation, the generated ODF XML is validated against RelaxNG schemas:

```mermaid
graph LR
    XSL_OUT["XSLT Output<br/>content.xml / styles.xml"]
    VALIDATE["xmllint validation"]
    RNG_SCHEMA["ODF RelaxNG Schema<br/>.rng files"]
    VALID["Valid ODF XML"]
    ERROR["Validation Errors"]
    
    XSL_OUT --> VALIDATE
    RNG_SCHEMA --> VALIDATE
    VALIDATE -->|success| VALID
    VALIDATE -->|failure| ERROR
```

The validation process ensures that the generated OpenDocument XML conforms to the ODF 1.2 specification. See [5.2](#5.2) for details on RelaxNG validation.

**Sources**: [buildouts/developer.cfg:206]()

---

## Integration with Conversion Commands

The XSLT stylesheets are invoked by higher-level conversion commands:

### hwp5odt Integration

The `hwp5odt` command supports multiple output modes through XSLT:

- `--content`: Apply `odt-content.xsl` only
- `--styles`: Apply `odt-styles.xsl` only  
- `--document`: Apply both stylesheets and package as `.odt`

### hwp5html Integration

The `hwp5html` command uses:
- `odt-content.xsl` for document structure
- `hwp5css.xsl` for styling information
- Additional transformations for HTML-specific formatting

**Sources**: [buildouts/developer.cfg:288-337]()

---

# Page: RelaxNG Validation

# RelaxNG Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

This document describes the RelaxNG validation system used in pyhwp's document conversion pipeline. RelaxNG (Regular Language for XML Next Generation) schemas validate that generated ODF (OpenDocument Format) documents conform to the ODF specification before output. For information about the XSLT stylesheets that generate the XML being validated, see [XSLT Stylesheets](#5.1). For details on the external tool integration that performs validation, see [External Tool Integration](#5.3).

## Overview

RelaxNG validation serves as a quality assurance mechanism in the XSLT-based conversion pipeline. When pyhwp converts HWP documents to OpenDocument formats (.odt, .fodt), the resulting XML is optionally validated against ODF RelaxNG schemas to ensure structural correctness. This validation step is **optional** and depends on the availability of validation tools (`xmllint` or `lxml`).

**Key characteristics:**
- Validates ODF XML output, primarily for ODT conversions
- Operates as a post-transformation verification step
- Optional - conversions proceed even if validation tools are unavailable
- Uses standard ODF RelaxNG schemas
- Provides early detection of malformed output

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:37-42](), [docs/translated/en/LC_MESSAGES/converters.po:36-40]()

## Validation Architecture

```mermaid
graph TD
    HWP["HWP Document"]
    XML["hwp5proc xml<br/>XML Representation"]
    XSLT["XSLT Transformation<br/>odt-content.xsl<br/>odt-styles.xsl"]
    ODT_XML["ODF XML Output<br/>content.xml<br/>styles.xml"]
    VALIDATOR["RelaxNG Validator"]
    SCHEMAS["ODF RelaxNG Schemas<br/>.rng files"]
    SUCCESS["Valid ODF Document"]
    ERROR["Validation Errors"]
    OUTPUT["Final Output<br/>.odt or .fodt"]
    
    HWP --> XML
    XML --> XSLT
    XSLT --> ODT_XML
    ODT_XML --> VALIDATOR
    SCHEMAS --> VALIDATOR
    VALIDATOR -->|"Valid"| SUCCESS
    VALIDATOR -->|"Invalid"| ERROR
    SUCCESS --> OUTPUT
    ERROR -.->|"Warning only"| OUTPUT
    
    style VALIDATOR fill:#f9f9f9
    style SCHEMAS fill:#f9f9f9
```

**Validation Architecture: RelaxNG validation as quality gate in conversion pipeline**

The validation process sits between XSLT transformation and final output generation. It verifies that the XML generated by XSLT stylesheets conforms to ODF structural requirements.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:37-55](), [README:8-10]()

## Validation Requirements

The RelaxNG validation system requires external validation tools:

| Tool | Source | Purpose | Configuration |
|------|--------|---------|---------------|
| `xmllint` | libxml2 | Command-line XML validator | Set `PYHWP_XMLLINT` env var to binary path |
| `lxml` | Python library | Python XML processing with validation | Install via pip: `pip install lxml` |

**Installation:**

For `xmllint` (Debian/Ubuntu):
```bash
sudo apt-get install libxml2-utils
```

For `lxml`:
```bash
pip install lxml
```

**Environment Variables:**
- `PYHWP_XMLLINT` - Optional path to `xmllint` binary. If not set, searches `PATH`.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:69-91](), [docs/translated/en/LC_MESSAGES/converters.po:68-79]()

## Validation Process Flow

```mermaid
sequenceDiagram
    participant Converter as hwp5odt
    participant XSLT as XSLT Processor
    participant Validator as ValidationService
    participant xmllint as xmllint
    participant Schema as ODF RNG Schema
    
    Converter->>XSLT: Transform HWP to ODF XML
    XSLT-->>Converter: Generated XML
    Converter->>Validator: validate(xml_content)
    Validator->>Validator: Check tool availability
    
    alt xmllint available
        Validator->>xmllint: Execute with --relaxng
        xmllint->>Schema: Load schema
        Schema-->>xmllint: Schema definition
        xmllint->>xmllint: Validate XML
        xmllint-->>Validator: Validation result
    else lxml available
        Validator->>Validator: Parse with lxml
        Validator->>Schema: Load schema via lxml
        Schema-->>Validator: Schema object
        Validator->>Validator: Validate with schema
    else No tools available
        Validator-->>Converter: Skip validation
    end
    
    Validator-->>Converter: Result/Warning
    Converter->>Converter: Generate output file
```

**Validation Sequence: Interaction between conversion components and validation tools**

The validation process follows these steps:

1. **Tool Detection** - Check for `xmllint` or `lxml` availability
2. **Schema Loading** - Load appropriate ODF RelaxNG schema files
3. **Validation Execution** - Validate generated XML against schema
4. **Result Handling** - Log errors/warnings but allow conversion to complete
5. **Output Generation** - Proceed with .odt/.fodt file creation

**Failure Handling:**
- If validation tools are unavailable: conversion proceeds with warning
- If validation fails: errors are logged, conversion completes with potentially invalid output
- If validation succeeds: proceed normally

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:37-42]()

## ODF Schema Structure

```mermaid
graph LR
    subgraph "ODF Specification"
        ODF_MAIN["OpenDocument v1.2 Spec"]
        ODF_SCHEMA["ODF RelaxNG Schema"]
    end
    
    subgraph "Schema Components"
        CONTENT["content.xml schema<br/>Document content"]
        STYLES["styles.xml schema<br/>Style definitions"]
        META["meta.xml schema<br/>Metadata"]
        MANIFEST["manifest.xml schema<br/>Package manifest"]
    end
    
    subgraph "Validated Elements"
        TEXT["Text paragraphs<br/>office:text"]
        PARA["Paragraph styles<br/>text:p"]
        CHAR["Character styles<br/>text:span"]
        TABLES["Tables<br/>table:table"]
        SECTIONS["Sections<br/>text:section"]
    end
    
    ODF_MAIN --> ODF_SCHEMA
    ODF_SCHEMA --> CONTENT
    ODF_SCHEMA --> STYLES
    ODF_SCHEMA --> META
    ODF_SCHEMA --> MANIFEST
    
    CONTENT --> TEXT
    CONTENT --> PARA
    CONTENT --> CHAR
    CONTENT --> TABLES
    CONTENT --> SECTIONS
```

**ODF RelaxNG Schema Structure: Components validated during ODT conversion**

The ODF specification defines RelaxNG schemas for different parts of an ODT package:

- **content.xml** - Main document content, including text, paragraphs, tables
- **styles.xml** - Style definitions (paragraph, character, page styles)
- **meta.xml** - Document metadata (author, date, statistics)
- **manifest.xml** - Package manifest (file listing)

pyhwp's XSLT transformations primarily generate content.xml and styles.xml, which are the primary validation targets.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:37-42]()

## Validation Errors and Debugging

Common validation errors encountered during HWP to ODF conversion:

| Error Type | Cause | Resolution |
|------------|-------|------------|
| Missing required elements | XSLT template doesn't generate mandatory ODF elements | Update XSLT stylesheet to include element |
| Invalid element nesting | Incorrect parent-child relationships | Fix XSLT output structure |
| Unknown attributes | XSLT generates non-standard attributes | Remove or map to valid ODF attributes |
| Namespace errors | Incorrect XML namespace declarations | Verify namespace prefixes in XSLT |
| Datatype mismatches | Invalid attribute values (e.g., non-numeric length) | Convert values to correct format in XSLT |

**Debugging Process:**

1. **Enable verbose logging** - Capture full validation output
2. **Extract failing XML** - Save intermediate XML for inspection
3. **Validate manually** - Run `xmllint --relaxng` directly on extracted XML
4. **Compare with reference** - Check valid ODF examples
5. **Update XSLT** - Fix transformation logic
6. **Re-test** - Verify fix with original HWP document

**Manual Validation Example:**

```bash
# Extract XML from conversion
hwp5proc xml sample.hwp > sample.xml

# Apply XSLT transformation
xsltproc odt-content.xsl sample.xml > content.xml

# Validate against schema
xmllint --relaxng OpenDocument-v1.2-os-schema.rng content.xml
```

Sources: [docs/hwp5proc.rst:219-230]()

## Integration Points

```mermaid
graph TB
    subgraph "Converter Commands"
        ODT["hwp5odt"]
        HTML["hwp5html"]
        TXT["hwp5txt"]
    end
    
    subgraph "Validation Layer"
        VALIDATE["Validation Module"]
        TOOL_DETECT["Tool Detection"]
        SCHEMA_LOAD["Schema Loader"]
    end
    
    subgraph "External Tools"
        XMLLINT["xmllint<br/>--relaxng option"]
        LXML["lxml.etree<br/>RelaxNG class"]
    end
    
    subgraph "Schemas"
        ODF_SCHEMAS["ODF RelaxNG Schemas<br/>.rng files"]
    end
    
    ODT --> VALIDATE
    HTML -.-> VALIDATE
    TXT -.-> VALIDATE
    
    VALIDATE --> TOOL_DETECT
    VALIDATE --> SCHEMA_LOAD
    
    TOOL_DETECT --> XMLLINT
    TOOL_DETECT --> LXML
    
    SCHEMA_LOAD --> ODF_SCHEMAS
    
    XMLLINT --> ODF_SCHEMAS
    LXML --> ODF_SCHEMAS
    
    style VALIDATE fill:#f9f9f9
    style ODF_SCHEMAS fill:#f9f9f9
```

**Integration Points: How validation connects to conversion tools**

RelaxNG validation integrates primarily with:

1. **hwp5odt** - Primary validation target for ODT output
2. **hwp5html** - Optional validation (HTML output not validated against RelaxNG)
3. **hwp5txt** - No validation (plain text output)

The validation module abstracts tool detection and execution, allowing converters to call validation without knowing which tool is available.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:96-127](), [docs/translated/en/LC_MESSAGES/converters.po:82-127]()

## Validation Configuration

Validation behavior can be controlled through:

| Configuration | Method | Effect |
|---------------|--------|--------|
| Enable/disable validation | Command-line flag (if implemented) | Skip validation entirely |
| Specify xmllint path | `PYHWP_XMLLINT` environment variable | Use specific xmllint binary |
| Schema location | Internal to pyhwp or external | Which ODF schema version to validate against |
| Error handling | Code-level configuration | Continue on error vs. abort |

**Default Behavior:**
- Validation is attempted if tools are available
- Validation failures produce warnings but don't abort conversion
- Uses standard ODF 1.2 schemas (most common)

**Customization Options:**
- Set `PYHWP_XMLLINT` to use specific validator version
- Install specific lxml version for Python-based validation
- Modify error handling in conversion scripts

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:86-91](), [docs/translated/en/LC_MESSAGES/converters.po:74-79]()

## Validation Status Reporting

```mermaid
stateDiagram-v2
    [*] --> ToolCheck
    ToolCheck --> ValidatorAvailable: xmllint or lxml found
    ToolCheck --> NoValidator: No tools found
    
    ValidatorAvailable --> SchemaLoad
    SchemaLoad --> SchemaLoaded: Success
    SchemaLoad --> SchemaError: Schema not found
    
    SchemaLoaded --> Validating
    Validating --> Valid: Passes validation
    Validating --> Invalid: Validation errors
    
    Valid --> [*]: Success
    Invalid --> [*]: Warning logged
    SchemaError --> [*]: Warning logged
    NoValidator --> [*]: Warning logged
```

**Validation State Machine: Status flow during validation process**

The validation process tracks multiple states:

1. **Tool Check** - Determine if validation is possible
2. **Schema Load** - Load appropriate RelaxNG schema files
3. **Validating** - Execute validation
4. **Result** - Success, warning, or error

All non-success paths generate warnings but allow conversion to complete, ensuring that lack of validation tools doesn't block document conversion.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:37-42]()

## Performance Considerations

RelaxNG validation adds overhead to the conversion process:

| Factor | Impact | Mitigation |
|--------|--------|------------|
| Schema parsing | One-time cost per conversion | Cache parsed schemas in memory |
| XML validation | Proportional to document size | Skip for large documents with flag |
| External process spawn | Overhead for xmllint invocation | Prefer lxml for batch conversions |
| I/O operations | Reading schema files from disk | Bundle schemas with pyhwp |

**Performance Tips:**
- Use lxml for better performance in batch conversions (in-process)
- Cache validation results for identical inputs
- Disable validation for production conversions if output quality is verified
- Use xmllint for one-off conversions (simpler setup)

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:69-75]()

## Testing and Verification

To verify RelaxNG validation is working correctly:

```bash
# Check if xmllint is available and supports RelaxNG
xmllint --version | grep -i relaxng

# Test validation with sample document
hwp5proc xml samples/sample-5017.hwp > test.xml
xsltproc pyhwp/hwp5/xsl/odt-content.xsl test.xml > content.xml
xmllint --relaxng /path/to/OpenDocument-schema.rng content.xml

# Run conversion with validation
hwp5odt samples/sample-5017.hwp -o test.odt
# Check logs for validation status
```

**Test Coverage:**
- Valid ODF documents should pass validation
- Invalid ODF documents should fail with clear error messages
- Missing validation tools should produce warnings, not errors
- Conversion should complete regardless of validation status

Sources: [docs/hwp5proc.rst:219-230]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document describes how pyhwp integrates with external command-line tools and libraries for XSLT transformation and XML validation. These external tools are essential for the document conversion pipeline. For information about the XSLT stylesheets themselves, see [XSLT Stylesheets](#5.1). For information about the conversion commands that use these tools, see [Document Converters](#4.2).

---

## Overview

The pyhwp conversion system supports two backends for XSLT processing and XML validation:

1. **Python Library Backend**: Uses the `lxml` Python package
2. **System Tool Backend**: Uses `xsltproc` and `xmllint` command-line utilities from libxml2

This dual-backend approach provides flexibility in deployment environments and allows fallback mechanisms when one backend is unavailable.

```mermaid
graph TB
    subgraph "Conversion Commands"
        ODTCMD["hwp5odt"]
        HTMLCMD["hwp5html"]
        TXTCMD["hwp5txt"]
    end
    
    subgraph "XSLT Processing Layer"
        XSLTPROC["XSLT Processor<br/>Interface"]
    end
    
    subgraph "Backend Selection"
        LXMLBACK["lxml Backend<br/>Python Library"]
        TOOLBACK["Tool Backend<br/>System Commands"]
    end
    
    subgraph "External Dependencies"
        LXML["lxml>=4.9.2<br/>Python Package"]
        XSLT["xsltproc<br/>libxml2-utils"]
        XMLLINT["xmllint<br/>libxml2-utils"]
    end
    
    ODTCMD --> XSLTPROC
    HTMLCMD --> XSLTPROC
    TXTCMD --> XSLTPROC
    
    XSLTPROC --> LXMLBACK
    XSLTPROC --> TOOLBACK
    
    LXMLBACK --> LXML
    TOOLBACK --> XSLT
    TOOLBACK --> XMLLINT
```

**Diagram: External Tool Integration Architecture**

Sources: [.travis.yml:38-39](), [requirements.txt:11](), [README:28-30]()

---

## XSLT Processing Backends

### Backend Capabilities

Both backends provide the following capabilities:

| Capability | lxml Backend | Tool Backend |
|------------|--------------|--------------|
| XSLT 1.0 Transformation | ✓ | ✓ |
| XML Validation | ✓ (via xmllint) | ✓ (via xmllint) |
| RelaxNG Schema Validation | ✓ | ✓ |
| Performance | Fast (in-process) | Fast (native C) |
| Platform Support | Python 2.7, 3.5+ | Any Unix-like system |
| Jython Compatibility | ✗ | ✓ |

The primary difference is deployment: `lxml` requires Python C extensions, while system tools can be installed via package managers.

Sources: [requirements.txt:11](), [.travis.yml:38-39]()

---

## lxml Integration

### Installation

The `lxml` library is specified as a runtime dependency with a minimum version addressing security vulnerabilities:

```
lxml==4.9.2 ; platform_python_implementation != "Jython"
```

The version `4.9.2` includes fixes for CVE-2022-2309. The Jython exclusion is necessary because `lxml` requires CPython C extensions.

### Dependency Specification

| File | Version Constraint | Purpose |
|------|-------------------|---------|
| `requirements.txt` | `lxml==4.9.2` | Runtime dependency |
| `requirements/test.txt` | `lxml==4.9.2` | Test environment |
| `requirements/dev.txt` | `lxml` | Development environment |

Sources: [requirements.txt:11-14](), [requirements/test.txt:13-14](), [requirements/dev.txt:6]()

---

## libxml2 Tools Integration

### System Package Installation

The CI configuration demonstrates the installation approach for Debian/Ubuntu systems:

```yaml
before_install:
  - sudo apt-get -qq update
  - sudo apt-get install -y libxml2-utils xsltproc
```

This installs:
- **libxml2-utils**: Provides `xmllint` for XML validation
- **xsltproc**: Provides XSLT 1.0 transformation engine

### Tool Executables

| Tool | Purpose | Package Source |
|------|---------|----------------|
| `xsltproc` | XSLT transformation | libxml2-utils |
| `xmllint` | XML validation and formatting | libxml2-utils |

Sources: [.travis.yml:37-39]()

---

## Environment Configuration

### Configuring Tool Paths

The system supports environment variables to specify custom paths for external tools:

```mermaid
graph LR
    subgraph "Environment Variables"
        XSLTVAR["PYHWP_XSLTPROC"]
        XMLVAR["PYHWP_XMLLINT"]
    end
    
    subgraph "Path Resolution"
        CUSTOM["Custom Path<br/>if env var set"]
        SYSTEM["System PATH<br/>if env var unset"]
    end
    
    subgraph "Tool Execution"
        XSLTEXEC["xsltproc<br/>executable"]
        XMLEXEC["xmllint<br/>executable"]
    end
    
    XSLTVAR --> CUSTOM
    XMLVAR --> CUSTOM
    CUSTOM --> XSLTEXEC
    CUSTOM --> XMLEXEC
    
    SYSTEM --> XSLTEXEC
    SYSTEM --> XMLEXEC
```

**Diagram: Tool Path Configuration**

### Environment Variable Behavior

| Variable | Default Behavior | Custom Path Behavior |
|----------|-----------------|---------------------|
| `PYHWP_XSLTPROC` | Search `xsltproc` in `PATH` | Use specified path |
| `PYHWP_XMLLINT` | Search `xmllint` in `PATH` | Use specified path |

If these variables are not set, the system searches for the tools in directories specified by the `PATH` environment variable.

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:86-92](), [docs/translated/en/LC_MESSAGES/converters.po:73-79]()

---

## Tool Execution Flow

### XSLT Transformation Pipeline

```mermaid
graph TD
    INPUT["HWP XML<br/>Document"]
    
    subgraph "Backend Detection"
        CHECK{"Backend<br/>Available?"}
        TRYLXML["Try lxml import"]
        TRYTOOL["Check xsltproc<br/>in PATH/env var"]
    end
    
    subgraph "XSLT Execution"
        LXMLXSL["lxml.etree.XSLT<br/>in-process"]
        PROCXSL["subprocess.Popen<br/>xsltproc"]
    end
    
    subgraph "Validation (Optional)"
        VALIDATE["XML Validation"]
        LXMLVAL["lxml validation"]
        XMLLINTVAL["xmllint<br/>subprocess"]
    end
    
    OUTPUT["Transformed<br/>Output"]
    
    INPUT --> CHECK
    CHECK -->|"lxml available"| TRYLXML
    CHECK -->|"lxml unavailable"| TRYTOOL
    
    TRYLXML --> LXMLXSL
    TRYTOOL --> PROCXSL
    
    LXMLXSL --> VALIDATE
    PROCXSL --> VALIDATE
    
    VALIDATE -->|"if enabled"| LXMLVAL
    VALIDATE -->|"if enabled"| XMLLINTVAL
    
    LXMLVAL --> OUTPUT
    XMLLINTVAL --> OUTPUT
    VALIDATE -->|"skip"| OUTPUT
```

**Diagram: XSLT Processing Flow with Tool Selection**

Sources: [docs/translated/ko/LC_MESSAGES/converters.po:36-55](), [docs/translated/en/LC_MESSAGES/converters.po:36-49]()

---

## Testing and Validation

### CI/CD Integration

The Travis CI configuration ensures both backends are available during testing:

```yaml
install:
  - pip install -U setuptools pip wheel jip
  - pip install -U zc.buildout tox coverage python-coveralls
  - buildout
```

The system tools are installed in the `before_install` phase, while Python dependencies are installed in the `install` phase.

### Test Environments

The `tox.ini` configuration defines multiple test environments that exercise external tool integration:

| Environment | Python Version | Tests External Tools |
|-------------|---------------|---------------------|
| `py27` | Python 2.7 | ✓ |
| `py35-py38` | Python 3.5-3.8 | ✓ |
| `pypy` | PyPy | ✓ |
| `jy27` | Jython 2.7 | ✓ (tools only) |

The Jython environment specifically tests the system tool backend since `lxml` is not available on Jython.

### CLI Testing

The CLI test suite validates external tool integration:

```bash
env LANG=C clitest --prefix 3 \
    tests/cli_tests/hwp5proc.txt \
    tests/cli_tests/hwp5odt.txt \
    tests/cli_tests/hwp5html.txt \
    tests/cli_tests/hwp5txt.txt
```

These tests execute conversion commands that internally use XSLT processing tools.

Sources: [.travis.yml:40-49](), [tox.ini:5-14](), [Makefile:134-136]()

---

## Platform Compatibility

### Supported Platforms

| Platform | lxml Backend | Tool Backend | Notes |
|----------|--------------|--------------|-------|
| CPython 2.7 | ✓ | ✓ | Both backends available |
| CPython 3.5-3.8 | ✓ | ✓ | Both backends available |
| PyPy | ✓ | ✓ | Both backends available |
| Jython 2.7 | ✗ | ✓ | Tools only (no C extensions) |

### Platform-Specific Considerations

**Jython**: The platform implementation check excludes `lxml` from Jython environments:

```
platform_python_implementation != "Jython"
```

This ensures the build succeeds on Jython, which relies on the system tool backend.

Sources: [requirements.txt:9-14](), [tox.ini:23-26](), [.travis.yml:28-36]()

---

## Security Considerations

### CVE Mitigations

The minimum version constraints address known security vulnerabilities:

| Dependency | Minimum Version | CVE Addressed |
|------------|----------------|---------------|
| `lxml` | 4.9.2 | CVE-2022-2309 |
| `cryptography` | 40.0.1 | CVE-2023-0286 |

These versions are enforced across all requirement files to ensure consistent security posture.

### Subprocess Security

When using the tool backend, the system executes external processes. The implementation should:

1. Validate tool paths to prevent command injection
2. Use absolute paths when `PYHWP_XSLTPROC` or `PYHWP_XMLLINT` are set
3. Sanitize input file paths passed as command-line arguments

Sources: [requirements.txt:9-11](), [README:28-30]()

---

## Summary

The external tool integration in pyhwp provides a flexible, dual-backend architecture for XSLT processing:

- **Primary Backend**: `lxml` Python library for in-process transformation
- **Fallback Backend**: `xsltproc`/`xmllint` system tools for environments without Python C extensions
- **Configuration**: Environment variables `PYHWP_XSLTPROC` and `PYHWP_XMLLINT` allow custom tool paths
- **Security**: Minimum versions enforce CVE mitigations
- **Testing**: Both backends validated across multiple Python implementations in CI/CD

This design ensures pyhwp can operate in diverse deployment scenarios while maintaining consistent functionality.

---

# Page: LibreOffice Integration

# LibreOffice Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/test-in-lo.py](misc/test-in-lo.py)
- [oxt/Addons.xcu](oxt/Addons.xcu)
- [oxt/Filter.xcu](oxt/Filter.xcu)
- [oxt/META-INF/manifest.xml](oxt/META-INF/manifest.xml)
- [oxt/Makefile](oxt/Makefile)
- [oxt/Types.xcu](oxt/Types.xcu)
- [oxt/description.xml](oxt/description.xml)
- [oxt/doc/references.txt](oxt/doc/references.txt)
- [pyhwp_uno/hwp5_uno/tests/__init__.py](pyhwp_uno/hwp5_uno/tests/__init__.py)
- [pyhwp_uno/setup.py](pyhwp_uno/setup.py)

</details>



This document describes the integration of pyhwp with LibreOffice and OpenOffice via the `hwp5.oxt` extension. It covers the architecture, configuration, and build process of the extension, as well as its role in enabling HWP v5 document import into LibreOffice Writer. The focus is on the technical structure and code artifacts that implement this integration.

For details on the XSLT-based document conversion pipeline, see [XSLT Conversion System](#5). For information about the UNO (Universal Network Objects) integration and Python UNO bridge, see [UNO Integration](#6.3).

---

## Purpose and Scope

This page documents:

- The structure and configuration of the `hwp5.oxt` LibreOffice extension.
- How type detection and import filtering are registered and implemented.
- The build and installation process for the extension.
- The mapping between pyhwp code entities and LibreOffice extension components.

It does **not** cover the internal parsing pipeline of HWP files (see [Parsing Pipeline](#3.2)), nor the details of the XSLT conversion system (see [XSLT Conversion System](#5)).

---

## Overview of LibreOffice Integration

The `hwp5.oxt` extension allows LibreOffice Writer to recognize and import HWP v5 documents. It does this by registering a new document type and import filter, and by providing the necessary configuration and Python UNO components to bridge pyhwp's conversion capabilities into the LibreOffice environment.

### Diagram: High-Level Integration Flow

```mermaid
flowchart TB
    subgraph "LibreOffice"
        A["TypeDetection (Types.xcu)"]
        B["Filter (Filter.xcu)"]
        C["UNO Service: hwp5.Detector"]
        D["UNO Service: hwp5.Importer"]
        E["Writer (com.sun.star.text.TextDocument)"]
    end
    subgraph "pyhwp"
        F["pyhwp core library"]
        G["hwp5odt converter"]
    end
    A --> C
    B --> D
    C --> D
    D --> G
    G --> F
    D --> E
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38]()

---

## Extension Structure and Configuration

The `hwp5.oxt` extension is a package containing configuration files, UNO service definitions, and Python code. Its main components are:

| File/Directory         | Purpose                                                      |
|-----------------------|--------------------------------------------------------------|
| `Types.xcu`           | Registers the HWP v5 document type and associates it with the `.hwp` extension and MIME type. |
| `Filter.xcu`          | Registers the import filter and links it to the HWP v5 type. |
| `META-INF/manifest.xml` | Declares the extension's configuration and Python components. |
| `description.xml`     | Provides metadata, version, and display information for the extension. |
| `components.py`       | (Not shown here) Implements UNO services for type detection and import. |
| `Addons.xcu`          | (Optional) Adds menu entries or UI elements.                 |

### Table: Key Configuration Properties

| File         | Property            | Value / Description                                 |
|--------------|---------------------|-----------------------------------------------------|
| Types.xcu    | Extensions          | `hwp`                                               |
| Types.xcu    | MediaType           | `application/x-hwp`                                 |
| Types.xcu    | DetectService       | `hwp5.Detector`                                     |
| Types.xcu    | PreferredFilter     | `hwp5`                                              |
| Filter.xcu   | FilterService       | `hwp5.Importer`                                     |
| Filter.xcu   | DocumentService     | `com.sun.star.text.TextDocument`                    |
| Filter.xcu   | Flags               | `IMPORT ALIEN 3RDPARTYFILTER`                       |

**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38](), [oxt/Addons.xcu:1-40]()

---

## Type Detection and Import Filter Registration

LibreOffice uses XML configuration files to register new document types and filters. The following files are central to this process:

- **Types.xcu**: Defines the HWP v5 type, associates it with `.hwp` files, and specifies the detection service (`hwp5.Detector`).
- **Filter.xcu**: Registers the import filter (`hwp5.Importer`) and links it to the HWP v5 type.

### Diagram: Configuration File Relationships

```mermaid
graph TD
    TypesXCU["Types.xcu [hwp5 Type]"]
    FilterXCU["Filter.xcu [hwp5 Filter]"]
    Manifest["META-INF/manifest.xml"]
    Description["description.xml"]
    Components["components.py"]
    UNO_Detector["hwp5.Detector (UNO Service)"]
    UNO_Importer["hwp5.Importer (UNO Service)"]

    TypesXCU --> UNO_Detector
    FilterXCU --> UNO_Importer
    Manifest --> Components
    Description --> Manifest
    UNO_Importer --> UNO_Detector
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38]()

---

## Build and Installation Process

The extension is built and installed using a Makefile and the `unopkg` tool provided by LibreOffice. The process involves packaging the extension, validating it, and installing it into the user's LibreOffice environment.

### Build Steps

1. **Build the OXT Package**:  
   The Makefile target invokes `../bin/oxt-build` to create the `.oxt` file.

2. **Validate the Extension**:  
   `unopkg validate -v hwp5.oxt` checks the extension for correctness.

3. **Install the Extension**:  
   `unopkg add -v -s hwp5.oxt` installs the extension system-wide.

4. **Uninstall/Reinstall**:  
   The Makefile provides targets for uninstalling and reinstalling the extension.

### Table: Makefile Targets

| Target      | Command                                      | Description                        |
|-------------|----------------------------------------------|------------------------------------|
| (default)   | `../bin/oxt-build`                           | Build the OXT package              |
| validate    | `unopkg validate -v hwp5.oxt`                | Validate the extension             |
| install     | `unopkg add -v -s hwp5.oxt`                  | Install the extension              |
| uninstall   | `unopkg remove -f hwp5.oxt`                  | Uninstall the extension            |
| reinstall   | Uninstall then install                       | Reinstall the extension            |
| clean       | Remove built OXT package                     | Clean build artifacts              |

**Sources:**  
[oxt/Makefile:1-22]()

---

## Mapping: pyhwp Entities to LibreOffice Extension Components

The following diagram shows how pyhwp code entities are mapped to LibreOffice extension components and UNO services.

### Diagram: Code Entity Mapping

```mermaid
flowchart LR
    subgraph "LibreOffice Extension (hwp5.oxt)"
        A["Types.xcu [hwp5 Type]"]
        B["Filter.xcu [hwp5 Filter]"]
        C["components.py"]
        D["hwp5.Detector (UNO Service)"]
        E["hwp5.Importer (UNO Service)"]
    end
    subgraph "pyhwp"
        F["pyhwp.hwp5odt (converter)"]
        G["pyhwp core library"]
    end
    D -- "Type detection" --> E
    E -- "Calls" --> F
    F -- "Uses" --> G
```
**Sources:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11]()

---

## Extension Metadata and Compatibility

The extension metadata is defined in `description.xml`. It specifies the extension identifier, version, display names (in English and Korean), supported platforms, and LibreOffice version compatibility.

### Table: Metadata Fields

| Field                | Value                                  |
|----------------------|----------------------------------------|
| Identifier           | `hwp5.oxt`                             |
| Version              | `0.1b1`                                |
| Display Name (en)    | `HWP Document Format v5 Filter`         |
| Display Name (ko)    | `HWP 문서 포맷 (버젼 5) 필터`           |
| Platform             | `all`                                  |
| Min LibreOffice Ver. | `3.3`                                  |
| Max LibreOffice Ver. | `3.6`                                  |
| Publisher            | `mete0r`                               |

**Sources:**  
[oxt/description.xml:1-38]()

---

## References and Further Reading

The file `oxt/doc/references.txt` contains references to relevant LibreOffice and OpenOffice documentation, including filter configuration, type detection, and the document loading process. This is useful for developers extending or debugging the integration.

**Sources:**  
[oxt/doc/references.txt:1-277]()

---

## Summary

The `hwp5.oxt` extension enables LibreOffice to recognize and import HWP v5 documents by registering new document types and import filters, and by bridging pyhwp's conversion logic into the LibreOffice environment via UNO services. The extension is built and installed using standard LibreOffice tools, and its configuration is defined in a set of XML files and Python components.

---

**Sources for this page:**  
[oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/META-INF/manifest.xml:1-11](), [oxt/description.xml:1-38](), [oxt/Makefile:1-22](), [oxt/Addons.xcu:1-40](), [oxt/doc/references.txt:1-277]()

---

# Page: OXT Extension Architecture

# OXT Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/test-in-lo.py](misc/test-in-lo.py)
- [oxt/Addons.xcu](oxt/Addons.xcu)
- [oxt/Filter.xcu](oxt/Filter.xcu)
- [oxt/META-INF/manifest.xml](oxt/META-INF/manifest.xml)
- [oxt/Makefile](oxt/Makefile)
- [oxt/Types.xcu](oxt/Types.xcu)
- [oxt/description.xml](oxt/description.xml)
- [oxt/doc/references.txt](oxt/doc/references.txt)
- [pyhwp_uno/hwp5_uno/tests/__init__.py](pyhwp_uno/hwp5_uno/tests/__init__.py)
- [pyhwp_uno/setup.py](pyhwp_uno/setup.py)

</details>



**Purpose:** This document describes the architecture of the `hwp5.oxt` LibreOffice/OpenOffice extension, which enables these office suites to detect and import HWP (v5) document files. It covers the extension's structure, type detection mechanism, import filter implementation, and configuration files.

**Scope:** This page focuses on the OXT extension package structure and how it integrates with LibreOffice's type detection and filter framework. For information about building and installing the extension, see [Building and Installing the Extension](#6.2). For details on the UNO bridge implementation, see [UNO Integration](#6.3). For the underlying HWP-to-ODT conversion logic, see [hwp5odt - OpenDocument Conversion](#4.2.1).

---

## Extension Overview

The `hwp5.oxt` extension is a LibreOffice/OpenOffice extension package that integrates HWP file format support into these office suites. It provides two primary services:

1. **Type Detection** - Identifies HWP files based on file extension and content
2. **Import Filter** - Converts HWP documents to OpenDocument format for display and editing

The extension registers itself with LibreOffice's type detection and filter framework, allowing HWP files to be opened directly from the File → Open dialog.

Sources: [oxt/description.xml:1-37](), [oxt/Types.xcu:1-21](), [oxt/Filter.xcu:1-18]()

---

## Extension Architecture

```mermaid
graph TB
    subgraph "LibreOffice Framework"
        TDF["TypeDetection Framework"]
        FF["FilterFactory"]
        FL["FrameLoader"]
    end
    
    subgraph "hwp5.oxt Extension Package"
        DESC["description.xml<br/>Extension Metadata"]
        MANIFEST["META-INF/manifest.xml<br/>Package Manifest"]
        TYPES["Types.xcu<br/>Type Registration"]
        FILTER["Filter.xcu<br/>Filter Registration"]
        COMP["components.py<br/>UNO Components"]
    end
    
    subgraph "UNO Services"
        DETECTOR["hwp5.Detector<br/>Type Detection Service"]
        IMPORTER["hwp5.Importer<br/>Import Filter Service"]
    end
    
    subgraph "pyhwp Core"
        HWP5["hwp5 package"]
        ODT["hwp5odt converter"]
    end
    
    MANIFEST --> DESC
    MANIFEST --> TYPES
    MANIFEST --> FILTER
    MANIFEST --> COMP
    
    TYPES --> TDF
    FILTER --> FF
    
    TDF --> DETECTOR
    FF --> IMPORTER
    FL --> IMPORTER
    
    DETECTOR --> HWP5
    IMPORTER --> ODT
    ODT --> HWP5
    
    style DESC fill:#f9f9f9
    style DETECTOR fill:#e8f5e9
    style IMPORTER fill:#e8f5e9
```

**Extension Package Structure**

The extension follows the OpenOffice/LibreOffice extension specification with these key components:

| Component | Purpose |
|-----------|---------|
| `description.xml` | Extension metadata, version, compatibility |
| `META-INF/manifest.xml` | Declares all files and their media types |
| `Types.xcu` | Registers the `hwp5` file type |
| `Filter.xcu` | Registers the `hwp5` import filter |
| `components.py` | Python UNO component implementations |

Sources: [oxt/META-INF/manifest.xml:1-10](), [oxt/description.xml:1-37]()

---

## Extension Metadata

The `description.xml` file defines extension identity, version, compatibility, and localized descriptions:

```mermaid
graph LR
    DESC["description.xml"]
    
    DESC --> ID["identifier: hwp5.oxt"]
    DESC --> VER["version: 0.1b1"]
    DESC --> PLAT["platform: all"]
    DESC --> DEPS["dependencies"]
    DESC --> REG["registration"]
    DESC --> PUB["publisher: mete0r"]
    DESC --> EXDESC["extension-description"]
    
    DEPS --> OOOMIN["OpenOffice.org-minimal-version: 3.3"]
    DEPS --> OOOMAX["OpenOffice.org-maximal-version: 3.6"]
    
    REG --> LIC["simple-license<br/>COPYING.txt"]
    
    EXDESC --> EN["desc_en.txt"]
    EXDESC --> KO["desc_ko.txt"]
```

**Key Metadata Fields:**

| Field | Value | Description |
|-------|-------|-------------|
| `identifier` | `hwp5.oxt` | Unique extension ID |
| `version` | `0.1b1` | Extension version number |
| `platform` | `all` | Platform compatibility |
| `OpenOffice.org-minimal-version` | `3.3` | Minimum LibreOffice/OpenOffice version |
| `OpenOffice.org-maximal-version` | `3.6` | Maximum tested version |

The extension provides bilingual UI strings with English and Korean (`lang="en"`, `lang="ko"`) display names: "HWP Document Format v5 Filter" / "HWP 문서 포맷 (버젼 5) 필터".

Sources: [oxt/description.xml:1-37]()

---

## Package Manifest

The `META-INF/manifest.xml` file declares all configuration and component files with their media types:

```mermaid
graph TD
    MANIFEST["manifest.xml"]
    
    MANIFEST --> T["Types.xcu<br/>media-type: configuration-data"]
    MANIFEST --> F["Filter.xcu<br/>media-type: configuration-data"]
    MANIFEST --> C["components.py<br/>media-type: uno-component;type=Python"]
    
    T --> TDF["TypeDetection Framework"]
    F --> FF["FilterFactory"]
    C --> UNO["UNO Component Runtime"]
```

**Manifest Entries:**

| File | Media Type | Purpose |
|------|------------|---------|
| `Types.xcu` | `application/vnd.sun.star.configuration-data` | Type detection configuration |
| `Filter.xcu` | `application/vnd.sun.star.configuration-data` | Filter configuration |
| `components.py` | `application/vnd.sun.star.uno-component;type=Python` | Python UNO component |

The `uno-component;type=Python` media type indicates that `components.py` contains Python-based UNO service implementations that will be loaded by LibreOffice's Python bridge.

Sources: [oxt/META-INF/manifest.xml:1-10]()

---

## Type Detection Configuration

The `Types.xcu` file registers the `hwp5` file type with LibreOffice's type detection system:

```mermaid
graph TB
    TYPES["Types.xcu<br/>org.openoffice.TypeDetection.Types"]
    
    subgraph "hwp5 Type Node"
        DS["DetectService: hwp5.Detector"]
        EXT["Extensions: hwp"]
        MT["MediaType: application/x-hwp"]
        PREF["Preferred: true"]
        PREFF["PreferredFilter: hwp5"]
        UI["UIName: HWP Document Format v5"]
    end
    
    TYPES --> DS
    TYPES --> EXT
    TYPES --> MT
    TYPES --> PREF
    TYPES --> PREFF
    TYPES --> UI
    
    DS --> DETECTOR["hwp5.Detector service<br/>implemented in components.py"]
```

**Type Properties:**

| Property | Value | Description |
|----------|-------|-------------|
| `DetectService` | `hwp5.Detector` | UNO service for deep content detection |
| `Extensions` | `hwp` | File extension pattern |
| `MediaType` | `application/x-hwp` | MIME type |
| `Preferred` | `true` | Prioritize this type for `.hwp` files |
| `PreferredFilter` | `hwp5` | Default filter for this type |
| `UIName` | `HWP Document Format v5` | User-visible type name |

The `DetectService` property references `hwp5.Detector`, a custom UNO service that performs deep content inspection beyond simple file extension matching. This service is implemented in `components.py`.

Sources: [oxt/Types.xcu:1-21]()

---

## Import Filter Configuration

The `Filter.xcu` file registers the import filter that converts HWP documents:

```mermaid
graph TB
    FILTER["Filter.xcu<br/>org.openoffice.TypeDetection.Filter"]
    
    subgraph "hwp5 Filter Node"
        VER["FileFormatVersion: 5"]
        TYPE["Type: hwp5"]
        DOCSVC["DocumentService:<br/>com.sun.star.text.TextDocument"]
        FILTSVC["FilterService: hwp5.Importer"]
        FLAGS["Flags: IMPORT ALIEN 3RDPARTYFILTER"]
        UINAME["UIName: HWP Document Format v5"]
    end
    
    FILTER --> VER
    FILTER --> TYPE
    FILTER --> DOCSVC
    FILTER --> FILTSVC
    FILTER --> FLAGS
    FILTER --> UINAME
    
    TYPE --> TYPEREF["References hwp5 type<br/>defined in Types.xcu"]
    DOCSVC --> WRITER["Text Document Model"]
    FILTSVC --> IMPORTER["hwp5.Importer service<br/>implemented in components.py"]
```

**Filter Properties:**

| Property | Value | Description |
|----------|-------|-------------|
| `FileFormatVersion` | `5` | HWP format version supported |
| `Type` | `hwp5` | References type defined in `Types.xcu` |
| `DocumentService` | `com.sun.star.text.TextDocument` | Target LibreOffice document model |
| `FilterService` | `hwp5.Importer` | UNO service that performs conversion |
| `Flags` | `IMPORT ALIEN 3RDPARTYFILTER` | Filter capabilities |

**Filter Flags Explained:**

- `IMPORT` - Filter supports importing (read-only, no export)
- `ALIEN` - Foreign file format (not native ODF)
- `3RDPARTYFILTER` - External filter implementation (not built into LibreOffice)

The `FilterService` property references `hwp5.Importer`, which is responsible for converting HWP documents to OpenDocument format that LibreOffice can display.

Sources: [oxt/Filter.xcu:1-18]()

---

## Type Detection and Import Flow

```mermaid
sequenceDiagram
    participant User
    participant LO as "LibreOffice"
    participant TD as "TypeDetection"
    participant DET as "hwp5.Detector"
    participant FF as "FilterFactory"
    participant IMP as "hwp5.Importer"
    participant ODT as "hwp5odt converter"
    
    User->>LO: Open file.hwp
    LO->>TD: detectTypeByURL()
    TD->>TD: Check extension: .hwp
    TD->>TD: Find type: hwp5
    TD->>DET: detect(descriptor)
    DET->>DET: Inspect HWP file structure
    DET-->>TD: Return: hwp5 type
    TD-->>LO: Type: hwp5
    
    LO->>FF: Create filter for hwp5
    FF->>FF: Lookup FilterService: hwp5.Importer
    FF->>IMP: load(descriptor, frame)
    IMP->>ODT: Convert HWP to ODT
    ODT->>ODT: Parse HWP structure
    ODT->>ODT: Generate ODT package
    IMP->>IMP: Create temporary ODT
    IMP->>LO: Load ODT into TextDocument
    LO-->>User: Display document
```

**Detection Phase:**

1. LibreOffice's `TypeDetection` framework checks file extension (`.hwp`)
2. Finds registered `hwp5` type in `Types.xcu`
3. Invokes `hwp5.Detector` service for deep content inspection
4. Detector verifies HWP file structure (OLE compound format, magic bytes)
5. Returns confirmed type to framework

**Import Phase:**

1. `FilterFactory` looks up `hwp5` filter in `Filter.xcu`
2. Instantiates `hwp5.Importer` service
3. Importer calls `hwp5odt` conversion logic
4. Generates temporary ODT package
5. Loads ODT into `com.sun.star.text.TextDocument` model
6. LibreOffice displays the document

Sources: [oxt/Types.xcu:8-9](), [oxt/Filter.xcu:11](), [oxt/doc/references.txt:20-138]()

---

## UNO Component Registration

The extension uses Python-based UNO components to implement the detection and import services. The `components.py` file (referenced in the manifest) contains:

```mermaid
graph TB
    COMP["components.py"]
    
    subgraph "UNO Service Implementations"
        DET["hwp5.Detector<br/>XExtendedFilterDetection"]
        IMP["hwp5.Importer<br/>XImporter, XFilter"]
    end
    
    subgraph "Service Registry"
        REG["__g_ImplementationHelper"]
    end
    
    COMP --> DET
    COMP --> IMP
    COMP --> REG
    
    DET --> XEFD["XExtendedFilterDetection::detect()"]
    IMP --> XFILT["XFilter::filter()"]
    IMP --> XIMP["XImporter::setTargetDocument()"]
    
    REG --> DET
    REG --> IMP
```

**Service Interface Requirements:**

| Service | UNO Interfaces | Methods |
|---------|----------------|---------|
| `hwp5.Detector` | `XExtendedFilterDetection` | `detect(Descriptor)` |
| `hwp5.Importer` | `XImporter`, `XFilter` | `setTargetDocument(Document)`, `filter(Descriptor)` |

The `hwp5.Detector` service implements:
- **`detect()`** - Inspects file content to confirm HWP format

The `hwp5.Importer` service implements:
- **`setTargetDocument()`** - Receives the target LibreOffice document model
- **`filter()`** - Performs the actual HWP→ODT conversion and loads result

Sources: [oxt/META-INF/manifest.xml:8-9](), [oxt/doc/references.txt:16-18]()

---

## Build and Deployment Workflow

```mermaid
graph LR
    subgraph "Build Process"
        SRC["Source Files<br/>oxt/"]
        BUILD["bin/oxt-build"]
        PKG["dist/hwp5-VERSION.oxt"]
    end
    
    subgraph "Validation"
        VAL["unopkg validate"]
    end
    
    subgraph "Installation"
        INSTALL["unopkg add -s"]
        LO["LibreOffice<br/>Extension Manager"]
    end
    
    SRC --> BUILD
    BUILD --> PKG
    PKG --> VAL
    PKG --> INSTALL
    INSTALL --> LO
```

**Makefile Targets:**

| Target | Command | Description |
|--------|---------|-------------|
| `$(OXTPKG)` | `../bin/oxt-build` | Builds the `.oxt` package |
| `validate` | `unopkg validate -v hwp5.oxt` | Validates package structure |
| `install` | `unopkg add -v -s $(OXTPKG)` | Installs extension (shared mode) |
| `uninstall` | `unopkg remove -f hwp5.oxt` | Removes extension |
| `reinstall` | `uninstall install` | Reinstalls extension |

The build process:

1. **`oxt-build`** script packages all extension files into `.oxt` (which is a ZIP archive)
2. **`unopkg validate`** checks XML configuration files and manifest
3. **`unopkg add -s`** installs extension in shared mode (available to all users)

The `-s` flag in the install command installs the extension system-wide rather than per-user.

Sources: [oxt/Makefile:1-21]()

---

## Optional: Addon Menu Integration

The extension includes an optional `Addons.xcu` file that demonstrates menu integration:

```mermaid
graph TB
    ADDON["Addons.xcu<br/>org.openoffice.Office.Addons"]
    
    subgraph "AddonUI"
        MENU["OfficeMenuBar"]
    end
    
    subgraph "pyhwp Menu"
        ITEM["Insert Hello World"]
        URL["service:pyhwp.HelloWorld?insert"]
        CTX["Context: TextDocument"]
    end
    
    ADDON --> MENU
    MENU --> ITEM
    ITEM --> URL
    ITEM --> CTX
```

This configuration adds a "pyhwp" menu with an "Insert Hello World" command, demonstrating how extensions can add custom menu items. The `service:` URL scheme invokes UNO protocol handlers.

**Note:** This appears to be a demonstration/test feature rather than a core part of the import functionality.

Sources: [oxt/Addons.xcu:1-40]()

---

## Configuration Registry Hierarchy

The extension's configuration files integrate with LibreOffice's hierarchical registry:

```mermaid
graph TB
    ROOT["LibreOffice Configuration Registry"]
    
    subgraph "org.openoffice.TypeDetection"
        TD_TYPES["Types"]
        TD_FILTER["Filter"]
    end
    
    subgraph "org.openoffice.Office"
        ADDONS["Addons"]
    end
    
    ROOT --> TD_TYPES
    ROOT --> TD_FILTER
    ROOT --> ADDONS
    
    TD_TYPES --> HWP5TYPE["node: hwp5<br/>oor:op=fuse"]
    TD_FILTER --> HWP5FILT["node: hwp5<br/>oor:op=fuse"]
    
    HWP5TYPE --> PROPS1["DetectService<br/>Extensions<br/>MediaType<br/>Preferred<br/>PreferredFilter<br/>UIName"]
    
    HWP5FILT --> PROPS2["FileFormatVersion<br/>Type<br/>DocumentService<br/>FilterService<br/>Flags<br/>UIName"]
```

**Registry Operations:**

The `oor:op="fuse"` attribute in both `Types.xcu` and `Filter.xcu` indicates a **merge operation** - if the `hwp5` node already exists, properties are merged; otherwise, a new node is created. This allows the extension to cleanly integrate with or override existing configurations.

**Namespace Declarations:**

- `oor:` - OpenOffice Registry namespace
- `xs:` - XML Schema namespace

Sources: [oxt/Types.xcu:1-21](), [oxt/Filter.xcu:1-18]()

---

## Extension Development References

The `oxt/doc/references.txt` file contains valuable development notes and LibreOffice source code references for understanding the extension integration points:

**Key Implementation Areas:**

| Component | LibreOffice Source Path | Description |
|-----------|------------------------|-------------|
| `TypeDetection` | `filter/source/config/cache/typedetection.cxx` | Type detection cache implementation |
| `FilterFactory` | `filter/source/config/cache/filterfactory.cxx` | Filter instantiation |
| `OwnSubFilter` | `sfx2/source/doc/ownsubfilterservice.cxx` | Subfilter service pattern |
| `FormatDetector` | `sw/source/ui/uno/swdetect.cxx` | Writer deep detection example |
| `FrameLoader` | `sfx2/source/view/frmloader.cxx` | Frame loading mechanism |

The references document also includes notes on:
- Storage handling for embedded objects
- Graphic object resolution (`vnd.sun.star.Package:` URLs)
- Load-on-demand vs. immediate loading strategies
- XML import component initialization

These notes indicate that the extension development involved deep study of LibreOffice's internal filter architecture.

Sources: [oxt/doc/references.txt:1-277]()

---

## Summary

The `hwp5.oxt` extension provides HWP format support for LibreOffice through:

1. **Type registration** (`Types.xcu`) defining the `hwp5` type with custom `hwp5.Detector` service
2. **Filter registration** (`Filter.xcu`) defining import filter with `hwp5.Importer` service
3. **Python UNO components** (`components.py`) implementing detection and import logic
4. **Metadata** (`description.xml`, `manifest.xml`) packaging extension for deployment

The extension integrates seamlessly with LibreOffice's existing type detection and filter framework, allowing HWP files to be opened through standard file dialogs. The underlying conversion is performed by the `hwp5odt` tool, which generates OpenDocument packages that LibreOffice can natively display and edit.

Sources: [oxt/description.xml:1-37](), [oxt/Types.xcu:1-21](), [oxt/Filter.xcu:1-18](), [oxt/META-INF/manifest.xml:1-10](), [oxt/Makefile:1-21]()

---

# Page: Building and Installing the Extension

# Building and Installing the Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oxt/Addons.xcu](oxt/Addons.xcu)
- [oxt/Filter.xcu](oxt/Filter.xcu)
- [oxt/META-INF/manifest.xml](oxt/META-INF/manifest.xml)
- [oxt/Makefile](oxt/Makefile)
- [oxt/Types.xcu](oxt/Types.xcu)
- [oxt/description.xml](oxt/description.xml)
- [oxt/doc/references.txt](oxt/doc/references.txt)

</details>



This page documents the build and installation process for the hwp5.oxt LibreOffice/OpenOffice extension. This extension provides type detection and import filter functionality that enables LibreOffice to open HWP v5 files directly.

For information about the extension's internal architecture and UNO integration, see [6.1](#6.1) and [6.3](#6.3). For details about the conversion engine that the extension uses, see [5](#5).

---

## Build Process Overview

The hwp5.oxt extension is built using a custom build script and installed using LibreOffice's `unopkg` tool. The build process assembles Python components, configuration files, and metadata into an OpenOffice extension package (.oxt file, which is a ZIP archive).

**Build and Installation Workflow**

```mermaid
graph TD
    SRC["Source Files<br/>oxt/"]
    OXTBUILD["oxt-build script<br/>bin/oxt-build"]
    OXTPKG["Extension Package<br/>dist/hwp5-VERSION.oxt"]
    UNOPKG["unopkg tool<br/>(LibreOffice)"]
    VALIDATE["Validation"]
    INSTALL["Installation"]
    LO["LibreOffice<br/>User Profile"]
    
    SRC --> OXTBUILD
    OXTBUILD --> OXTPKG
    OXTPKG --> UNOPKG
    UNOPKG --> VALIDATE
    UNOPKG --> INSTALL
    INSTALL --> LO
    
    MAKEVALIDATE["make validate"]
    MAKEINSTALL["make install"]
    MAKEUNINSTALL["make uninstall"]
    MAKEREINSTALL["make reinstall"]
    
    MAKEVALIDATE -.-> VALIDATE
    MAKEINSTALL -.-> INSTALL
    MAKEUNINSTALL -.-> LO
    MAKEREINSTALL -.-> MAKEUNINSTALL
    MAKEREINSTALL -.-> MAKEINSTALL
```

Sources: [oxt/Makefile:1-21]()

---

## Building the Extension

The extension is built using the `oxt-build` script, typically invoked through the Makefile in the `oxt/` directory.

### Build Command

From the `oxt/` directory:

```bash
make
```

Or directly invoke the build script:

```bash
../bin/oxt-build
```

**Build Output**

The build process creates a versioned extension package:

```
dist/hwp5-<VERSION>.oxt
```

Where `<VERSION>` is determined by `git describe --dirty`, for example:
- `hwp5-0.1b1.oxt`
- `hwp5-0.1b1-5-g1a2b3c4.oxt` (with commits ahead)
- `hwp5-0.1b1-dirty.oxt` (with uncommitted changes)

Sources: [oxt/Makefile:1-5]()

### Build Process Details

```mermaid
graph LR
    subgraph "Source Components"
        COMPPYFILE["components.py<br/>UNO Components"]
        TYPES["Types.xcu<br/>Type Detection"]
        FILTER["Filter.xcu<br/>Import Filter"]
        DESC["description.xml<br/>Extension Metadata"]
        MANIFEST["META-INF/manifest.xml<br/>Package Manifest"]
        ADDONS["Addons.xcu<br/>UI Addons (optional)"]
    end
    
    subgraph "Build Script"
        OXTBUILD["bin/oxt-build"]
    end
    
    subgraph "Output"
        OXTZIP["hwp5-VERSION.oxt<br/>(ZIP archive)"]
    end
    
    COMPPYFILE --> OXTBUILD
    TYPES --> OXTBUILD
    FILTER --> OXTBUILD
    DESC --> OXTBUILD
    MANIFEST --> OXTBUILD
    ADDONS --> OXTBUILD
    
    OXTBUILD --> OXTZIP
```

Sources: [oxt/META-INF/manifest.xml:1-11](), [oxt/Types.xcu:1-22](), [oxt/Filter.xcu:1-19](), [oxt/description.xml:1-38](), [oxt/Addons.xcu:1-40]()

---

## Installing the Extension

Once built, the extension can be installed into LibreOffice or OpenOffice using the `unopkg` command-line tool.

### Installation Commands

| Command | Description | Makefile Target |
|---------|-------------|-----------------|
| `unopkg add -v -s <package.oxt>` | Install extension for current user | `make install` |
| `unopkg validate -v <package.oxt>` | Validate extension package | `make validate` |
| `unopkg remove -f hwp5.oxt` | Uninstall extension | `make uninstall` |
| N/A | Uninstall then reinstall | `make reinstall` |

### Installation Steps

**1. Validate the extension package (recommended):**

```bash
cd oxt
make validate
```

This runs: `unopkg validate -v hwp5.oxt`

**2. Install the extension:**

```bash
make install
```

This runs: `unopkg add -v -s dist/hwp5-<VERSION>.oxt`

**Flags explained:**
- `-v` : Verbose output
- `-s` : Suppress license dialog
- `-f` : Force removal (for uninstall)

Sources: [oxt/Makefile:7-16]()

### Installation Workflow

```mermaid
graph TD
    OXTPKG["hwp5.oxt Package"]
    UNOPKG["unopkg add"]
    
    subgraph "LibreOffice User Profile"
        USEREXT["user/uno_packages/cache/<br/>extensions/hwp5.oxt"]
        TYPEDB["TypeDetection Database"]
        FILTERDB["Filter Database"]
        COMPDB["Component Database"]
    end
    
    OXTPKG --> UNOPKG
    UNOPKG --> USEREXT
    
    USEREXT --> TYPEDB
    USEREXT --> FILTERDB
    USEREXT --> COMPDB
    
    TYPEDB --> HWPTYPE["hwp5 type<br/>DetectService=hwp5.Detector<br/>Extensions=.hwp"]
    FILTERDB --> HWPFILTER["hwp5 filter<br/>FilterService=hwp5.Importer<br/>Type=hwp5"]
    COMPDB --> DETECTOR["hwp5.Detector component"]
    COMPDB --> IMPORTER["hwp5.Importer component"]
```

Sources: [oxt/Types.xcu:8-19](), [oxt/Filter.xcu:5-16](), [oxt/META-INF/manifest.xml:8-9]()

---

## Package Structure

The .oxt extension package is a ZIP archive containing configuration files and Python components.

### Package Contents

```mermaid
graph TD
    OXT["hwp5.oxt<br/>(ZIP archive)"]
    
    subgraph "Configuration Files"
        TYPES["Types.xcu<br/>Type Detection Config"]
        FILTER["Filter.xcu<br/>Import Filter Config"]
        ADDONS["Addons.xcu<br/>UI Menu Extensions"]
        DESC["description.xml<br/>Extension Metadata"]
    end
    
    subgraph "Component"
        COMP["components.py<br/>Python UNO Component"]
    end
    
    subgraph "Metadata"
        MANIFEST["META-INF/manifest.xml<br/>Package Manifest"]
        LICENSE["registration/COPYING.txt<br/>License Text"]
        DESCEN["description/desc_en.txt"]
        DESCKO["description/desc_ko.txt"]
    end
    
    OXT --> TYPES
    OXT --> FILTER
    OXT --> ADDONS
    OXT --> DESC
    OXT --> COMP
    OXT --> MANIFEST
    OXT --> LICENSE
    OXT --> DESCEN
    OXT --> DESCKO
```

### Key Configuration Files

**Types.xcu** - Registers the HWP file type

| Property | Value | Purpose |
|----------|-------|---------|
| `DetectService` | `hwp5.Detector` | Service that detects HWP files |
| `Extensions` | `hwp` | File extension |
| `MediaType` | `application/x-hwp` | MIME type |
| `PreferredFilter` | `hwp5` | Default filter to use |

Sources: [oxt/Types.xcu:8-19]()

**Filter.xcu** - Registers the import filter

| Property | Value | Purpose |
|----------|-------|---------|
| `Type` | `hwp5` | Associated type |
| `DocumentService` | `com.sun.star.text.TextDocument` | Target document type |
| `FilterService` | `hwp5.Importer` | Import filter service |
| `Flags` | `IMPORT ALIEN 3RDPARTYFILTER` | Filter capabilities |
| `FileFormatVersion` | `5` | HWP version |

Sources: [oxt/Filter.xcu:5-16]()

**META-INF/manifest.xml** - Package manifest

Declares the components in the package:

```xml
<manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data"
                     manifest:full-path="Types.xcu" />
<manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data"
                     manifest:full-path="Filter.xcu" />
<manifest:file-entry manifest:media-type="application/vnd.sun.star.uno-component;type=Python"
                     manifest:full-path="components.py" />
```

Sources: [oxt/META-INF/manifest.xml:4-9]()

---

## Extension Metadata

The extension metadata is defined in `description.xml`:

| Field | Value |
|-------|-------|
| Identifier | `hwp5.oxt` |
| Version | `0.1b1` |
| Display Name (EN) | HWP Document Format v5 Filter |
| Display Name (KO) | HWP 문서 포맷 (버젼 5) 필터 |
| Platform | all |
| Minimum OO Version | 3.3 |
| Maximum OO Version | 3.6 |
| Publisher | mete0r |

Sources: [oxt/description.xml:5-30]()

---

## Verification

After installation, verify that the extension is properly registered:

**1. Check installed extensions:**

```bash
unopkg list
```

Look for `hwp5.oxt` in the output.

**2. In LibreOffice:**

- Open LibreOffice
- Go to **Tools → Extension Manager**
- Verify that "HWP Document Format v5 Filter" is listed and enabled

**3. Test file type detection:**

- Try opening a `.hwp` file through **File → Open**
- The file should appear in the file browser
- LibreOffice should automatically use the hwp5 filter to open it

---

## Uninstalling the Extension

### Remove the Extension

```bash
cd oxt
make uninstall
```

This runs: `unopkg remove -f hwp5.oxt`

The `-f` flag forces removal without confirmation.

### Clean Build Artifacts

```bash
make clean
```

This removes the built `.oxt` package from the `dist/` directory.

Sources: [oxt/Makefile:13-19]()

---

## Troubleshooting

### Validation Failures

If `make validate` fails:

1. Check that all required files are present in the package
2. Verify XML syntax in `.xcu` files
3. Ensure `META-INF/manifest.xml` correctly lists all components

### Installation Failures

**Error: "Extension with identifier already installed"**

Solution: Uninstall the existing version first:
```bash
make uninstall
make install
```

Or use:
```bash
make reinstall
```

**Error: "unopkg: command not found"**

Solution: Ensure LibreOffice is installed and `unopkg` is in your PATH. On Linux, it's typically located at:
- `/usr/lib/libreoffice/program/unopkg`
- `/opt/libreoffice*/program/unopkg`

You can specify a custom path in the Makefile:
```makefile
UNOPKG=/path/to/unopkg
```

Sources: [oxt/Makefile:2]()

### Runtime Errors

If the extension is installed but HWP files don't open:

1. Check LibreOffice's error console (Tools → Options → LibreOffice → Advanced → Open Expert Configuration)
2. Verify Python is available to LibreOffice
3. Ensure all dependencies (cryptography, lxml, olefile) are available in LibreOffice's Python environment
4. Check the UNO component logs for import errors

For detailed debugging of the UNO integration, see [6.3](#6.3).

---

## Advanced: Manual Package Inspection

Since `.oxt` files are ZIP archives, you can inspect them manually:

```bash
unzip -l dist/hwp5-*.oxt
```

Or extract:

```bash
unzip dist/hwp5-*.oxt -d /tmp/hwp5-inspect
```

This can be useful for:
- Verifying all files are included
- Checking XML configuration syntax
- Inspecting the Python component code
- Debugging packaging issues

Sources: [oxt/Makefile:1-21]()

---

# Page: UNO Integration

# UNO Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/test-in-lo.py](misc/test-in-lo.py)
- [oxt/Addons.xcu](oxt/Addons.xcu)
- [oxt/Filter.xcu](oxt/Filter.xcu)
- [oxt/META-INF/manifest.xml](oxt/META-INF/manifest.xml)
- [oxt/Makefile](oxt/Makefile)
- [oxt/Types.xcu](oxt/Types.xcu)
- [oxt/description.xml](oxt/description.xml)
- [oxt/doc/references.txt](oxt/doc/references.txt)
- [pyhwp_uno/hwp5_uno/tests/__init__.py](pyhwp_uno/hwp5_uno/tests/__init__.py)
- [pyhwp_uno/setup.py](pyhwp_uno/setup.py)

</details>



## Purpose and Scope

This document describes the UNO (Universal Network Objects) integration layer that enables pyhwp to function as a LibreOffice extension. It covers the Python-UNO bridge via `unokit`, the component architecture, service implementations, and how these components are registered and invoked by LibreOffice.

For information about the overall extension architecture and structure, see [OXT Extension Architecture](#6.1). For the build and installation process, see [Building and Installing the Extension](#6.2).

---

## Overview of UNO Integration

UNO (Universal Network Objects) is LibreOffice's component model that enables language-independent communication between software components. The pyhwp extension uses Python-UNO bindings to implement two core services that integrate with LibreOffice's type detection and import pipeline:

| Service Name | UNO Interface | Purpose |
|--------------|---------------|---------|
| `hwp5.Detector` | Type detection | Identifies HWP v5 files by examining file structure |
| `hwp5.Importer` | Import filter | Converts HWP documents to OpenDocument format |

The integration is facilitated by the `unokit` library, which provides utilities for implementing UNO services in Python.

**Sources:** [oxt/Types.xcu:9](), [oxt/Filter.xcu:11](), [pyhwp_uno/setup.py:3]()

---

## Component Architecture

### Python UNO Component Registration

```mermaid
graph TB
    subgraph "LibreOffice Extension System"
        UNOPKG["unopkg<br/>(Extension Manager)"]
        MANIFEST["META-INF/manifest.xml"]
        TYPEDETECT["Type Detection<br/>Framework"]
        FILTERFRAMEWORK["Filter Framework"]
    end
    
    subgraph "Python UNO Bridge"
        UNOKIT["unokit Library"]
        COMPPY["components.py"]
    end
    
    subgraph "Service Implementations"
        DETECTOR["hwp5.Detector<br/>Service"]
        IMPORTER["hwp5.Importer<br/>Service"]
    end
    
    subgraph "Core Library"
        PYHWP["pyhwp Package"]
    end
    
    UNOPKG --> MANIFEST
    MANIFEST --> COMPPY
    COMPPY --> UNOKIT
    COMPPY --> DETECTOR
    COMPPY --> IMPORTER
    
    DETECTOR --> PYHWP
    IMPORTER --> PYHWP
    
    TYPEDETECT --> DETECTOR
    FILTERFRAMEWORK --> IMPORTER
```

**Component Registration Flow:**

The extension manifest declares the Python UNO component using the media type `application/vnd.sun.star.uno-component;type=Python` and points to `components.py` as the entry point. When LibreOffice loads the extension, it invokes `components.py` to register available services.

**Sources:** [oxt/META-INF/manifest.xml:8-9]()

---

## The pyhwp_uno Package

The `pyhwp_uno` package serves as a bridge between the core `pyhwp` library and LibreOffice's UNO environment. It has two primary dependencies:

```python
# pyhwp_uno/setup.py
install_requires=['unokit', 'pyhwp']
```

| Dependency | Purpose |
|------------|---------|
| `unokit` | Provides Python-UNO utilities, service registration helpers, and interface implementations |
| `pyhwp` | Core HWP parsing and conversion library |

The package structure follows a standard Python package layout with test support:

```
pyhwp_uno/
├── setup.py                    # Package configuration
├── hwp5_uno/                   # Main package directory
│   └── tests/                  # Test suite
│       └── __init__.py
```

**Sources:** [pyhwp_uno/setup.py:1-4](), [pyhwp_uno/hwp5_uno/tests/__init__.py]()

---

## UNO Services Implementation

### Type Detection Service (hwp5.Detector)

The `hwp5.Detector` service implements LibreOffice's type detection interface. When a file is opened, LibreOffice queries registered detector services to identify the file type.

```mermaid
graph LR
    subgraph "Type Detection Pipeline"
        USER["User Opens File"]
        LO["LibreOffice<br/>TypeDetection<br/>Framework"]
        DETECTOR["hwp5.Detector"]
        HWPFILE["HWP File<br/>Structure Check"]
    end
    
    subgraph "Configuration"
        TYPESXCU["Types.xcu"]
    end
    
    USER --> LO
    TYPESXCU --> LO
    LO --> DETECTOR
    DETECTOR --> HWPFILE
    HWPFILE -->|"Returns: hwp5 type"| LO
    LO -->|"Selects Filter"| IMPORTER["hwp5.Importer"]
```

**Type Configuration in Types.xcu:**

| Property | Value | Purpose |
|----------|-------|---------|
| `DetectService` | `hwp5.Detector` | Service name for type detection |
| `Extensions` | `hwp` | File extension to check |
| `MediaType` | `application/x-hwp` | MIME type |
| `PreferredFilter` | `hwp5` | Default filter to use |
| `UIName` | "HWP Document Format v5" | Display name |

**Sources:** [oxt/Types.xcu:8-19]()

---

### Import Filter Service (hwp5.Importer)

The `hwp5.Importer` service implements the import filter interface, converting HWP documents to OpenDocument format for display in LibreOffice Writer.

```mermaid
graph TD
    subgraph "Import Pipeline"
        FILTERFW["Filter Framework"]
        IMPORTER["hwp5.Importer<br/>Service"]
        
        subgraph "Conversion Process"
            HWPPARSE["Parse HWP<br/>(pyhwp core)"]
            XMLGEN["Generate XML<br/>Models"]
            XSLTPROC["Apply XSLT<br/>Transformations"]
            ODTGEN["Create ODT<br/>Package"]
        end
        
        STORAGE["In-Memory<br/>Storage"]
        WRITER["Writer Document<br/>Model"]
    end
    
    FILTERFW --> IMPORTER
    IMPORTER --> HWPPARSE
    HWPPARSE --> XMLGEN
    XMLGEN --> XSLTPROC
    XSLTPROC --> ODTGEN
    ODTGEN --> STORAGE
    STORAGE --> WRITER
```

**Filter Configuration in Filter.xcu:**

| Property | Value | Purpose |
|----------|-------|---------|
| `FilterService` | `hwp5.Importer` | Service name for import |
| `Type` | `hwp5` | Associated type (from Types.xcu) |
| `DocumentService` | `com.sun.star.text.TextDocument` | Target document type |
| `Flags` | `IMPORT ALIEN 3RDPARTYFILTER` | Filter capabilities |
| `FileFormatVersion` | `5` | HWP format version |

**Sources:** [oxt/Filter.xcu:5-16]()

---

## Component Registration and Manifest

### Manifest Structure

The extension manifest declares all configuration files and the Python UNO component:

```mermaid
graph TB
    subgraph "Extension Package (hwp5.oxt)"
        MANIFEST["META-INF/manifest.xml"]
        
        subgraph "Configuration Files"
            TYPES["Types.xcu"]
            FILTER["Filter.xcu"]
        end
        
        subgraph "Python Component"
            COMPPY["components.py"]
        end
        
        subgraph "Metadata"
            DESC["description.xml"]
        end
    end
    
    MANIFEST -->|"Registers"| TYPES
    MANIFEST -->|"Registers"| FILTER
    MANIFEST -->|"Registers"| COMPPY
```

**Manifest Entries:**

| Full Path | Media Type | Purpose |
|-----------|------------|---------|
| `Types.xcu` | `application/vnd.sun.star.configuration-data` | Type detection configuration |
| `Filter.xcu` | `application/vnd.sun.star.configuration-data` | Filter configuration |
| `components.py` | `application/vnd.sun.star.uno-component;type=Python` | Python UNO component |

The `type=Python` attribute in the component media type instructs LibreOffice to use the Python-UNO bridge to load the component.

**Sources:** [oxt/META-INF/manifest.xml:1-10]()

---

## Integration Points with LibreOffice

### Service Invocation Flow

```mermaid
sequenceDiagram
    participant User
    participant LO as LibreOffice
    participant TD as TypeDetection
    participant Detector as hwp5.Detector
    participant FF as FilterFramework
    participant Importer as hwp5.Importer
    participant Writer
    
    User->>LO: Open file.hwp
    LO->>TD: Detect type
    TD->>Detector: detect(descriptor)
    Detector->>Detector: Check HWP structure
    Detector-->>TD: Return "hwp5" type
    TD-->>LO: Type: hwp5
    
    LO->>FF: Load with hwp5 filter
    FF->>Importer: filter(descriptor)
    Importer->>Importer: Parse & Convert
    Importer-->>FF: ODT stream
    FF->>Writer: Load ODT
    Writer-->>User: Display document
```

**Key UNO Interfaces:**

| Interface | Method | Parameters | Returns |
|-----------|--------|------------|---------|
| Type Detection | `detect()` | Descriptor (properties) | Type name string |
| Import Filter | `filter()` | Descriptor, target document | Success/failure |

**Sources:** [oxt/doc/references.txt:1-277]()

---

## Extension Management via unopkg

The `unopkg` command-line tool manages extension installation and lifecycle:

```mermaid
graph LR
    subgraph "Development Workflow"
        BUILD["oxt-build<br/>Create Extension"]
        VALIDATE["unopkg validate<br/>Check Structure"]
        INSTALL["unopkg add<br/>Install Extension"]
        TEST["Test in<br/>LibreOffice"]
        UNINSTALL["unopkg remove<br/>Uninstall"]
    end
    
    BUILD --> VALIDATE
    VALIDATE --> INSTALL
    INSTALL --> TEST
    TEST --> UNINSTALL
    UNINSTALL -->|"Iterate"| BUILD
```

**Common unopkg Commands:**

| Command | Purpose | Example |
|---------|---------|---------|
| `unopkg validate` | Validate extension structure | `unopkg validate -v hwp5.oxt` |
| `unopkg add` | Install extension | `unopkg add -v -s hwp5.oxt` |
| `unopkg remove` | Uninstall extension | `unopkg remove -f hwp5.oxt` |

The `-s` flag installs for a single user, while `-v` provides verbose output for debugging.

**Sources:** [oxt/Makefile:1-22]()

---

## Advanced Integration Topics

### Graphics and Embedded Objects

The `oxt/doc/references.txt` file contains extensive research notes on LibreOffice's internal mechanisms for handling embedded graphics and objects. Key findings include:

**GraphicObjectResolver Integration:**

When importing documents with embedded images, the importer must provide a `GraphicObjectResolver` to LibreOffice's XML parser. The resolver translates internal image references (e.g., `bindata/BIN0002.jpg`) into package URLs (e.g., `vnd.sun.star.Package:bindata/BIN0002.jpg`).

**Load-on-Demand vs. Immediate Loading:**

LibreOffice supports two image loading strategies:
- **Load-on-demand:** Images are loaded asynchronously when needed for display
- **Immediate loading:** Images are loaded during document import

The `SvXMLImport::IsGraphicLoadOnDemandSupported()` method controls this behavior. For temporary file-based conversions, immediate loading is more reliable as the source file may not persist.

**Sources:** [oxt/doc/references.txt:138-277]()

---

## Testing UNO Components

### Test Infrastructure

```mermaid
graph TB
    subgraph "Test Environment"
        TESTPY["misc/test-in-lo.py"]
        OXTTEST["oxt-test<br/>Test Runner"]
        TESTPARTS["buildout parts/<br/>test directory"]
    end
    
    subgraph "LibreOffice Instance"
        LO["LibreOffice<br/>Test Instance"]
        EXTENSION["Installed<br/>Extension"]
    end
    
    TESTPY --> OXTTEST
    OXTTEST --> TESTPARTS
    OXTTEST --> LO
    LO --> EXTENSION
```

The test infrastructure uses buildout to set up a test environment and invoke LibreOffice with the extension installed for integration testing.

**Sources:** [misc/test-in-lo.py:1-13]()

---

## Extension Metadata

The `description.xml` file provides metadata for display in LibreOffice's extension manager:

| Property | Value |
|----------|-------|
| Identifier | `hwp5.oxt` |
| Version | `0.1b1` |
| Display Name (EN) | "HWP Document Format v5 Filter" |
| Display Name (KO) | "HWP 문서 포맷 (버젼 5) 필터" |
| Platform | `all` |
| Supported Versions | OpenOffice.org 3.3 - 3.6 |

The extension includes localized descriptions and license information accessible through the extension manager UI.

**Sources:** [oxt/description.xml:1-37]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This guide provides a comprehensive overview of the pyhwp development infrastructure, including environment setup, build systems, testing frameworks, and release processes. It is intended for developers who wish to contribute to pyhwp or extend its functionality.

For specific subsystems, see:
- Development environment setup procedures: [Development Environment Setup](#7.1)
- Build system internals: [Build System](#7.2)
- Testing procedures: [Testing Framework](#7.4)
- Documentation contribution: [Documentation Build System](#7.9)

## Development Infrastructure Overview

The pyhwp project employs a sophisticated multi-layered development infrastructure designed to support Python 2.7-3.8, PyPy, and Jython 2.7. The system is built around three core technologies:

| Technology | Purpose | Configuration Files |
|------------|---------|-------------------|
| **pip-tools** | Reproducible dependency management with lock files | `requirements/*.in` → `requirements/*.txt` |
| **tox** | Multi-environment testing across Python versions | `tox.ini` |
| **buildout** | Development environment bootstrapping | `buildout.cfg`, `buildouts/*.cfg` |
| **Travis CI** | Continuous integration and automated testing | `.travis.yml` |
| **Sphinx** | Multi-language documentation generation | `docs/conf.py` |

Sources: [buildout.cfg:1-20](), [tox.ini:1-45](), [Makefile:1-146](), [.travis.yml:1-54]()

## Build System Architecture

```mermaid
graph TD
    subgraph "Bootstrap Layer"
        VE["virtualenv<br/>Python 2.7 or 3.x"]
        PIPTOOLS["pip-tools<br/>pip-compile<br/>pip-sync"]
        BUILDOUT["buildout<br/>zc.buildout"]
    end
    
    subgraph "Requirements Management"
        REQIN["requirements/*.in<br/>Abstract dependencies"]
        REQTXT["requirements/*.txt<br/>Locked versions"]
        REQDEV["requirements/dev.txt"]
        REQTEST["requirements/test.txt"]
        REQDOCS["requirements/docs.txt"]
        REQLINT["requirements/lint.txt"]
    end
    
    subgraph "Build Targets (Makefile)"
        BOOTSTRAP["make bootstrap"]
        UPDATE["make update-requirements"]
        EXTRACT["make extract-messages"]
        COMPILE["make compile-catalog"]
        TEST["make test"]
        CLITEST["make clitest"]
    end
    
    subgraph "Buildout Components"
        PYHWP["[pyhwp]<br/>zc.recipe.egg"]
        CLITEST_DL["[clitest]<br/>hexagonit.recipe.download"]
        DEVELOPER["buildouts/developer.cfg"]
        TESTER["buildouts/tester.cfg"]
    end
    
    BOOTSTRAP --> VE
    VE --> PIPTOOLS
    PIPTOOLS --> UPDATE
    UPDATE --> REQIN
    REQIN --> REQTXT
    REQTXT --> REQDEV
    REQTXT --> REQTEST
    REQTXT --> REQDOCS
    REQTXT --> REQLINT
    
    BUILDOUT --> PYHWP
    BUILDOUT --> CLITEST_DL
    BUILDOUT --> DEVELOPER
    BUILDOUT --> TESTER
    
    EXTRACT --> "babel extract_messages"
    COMPILE --> "babel compile_catalog"
    
    TEST --> "tox"
    CLITEST --> "bin/clitest"
```

**Build System Architecture**

The build system uses a two-tier approach: **pip-tools** for dependency management and **buildout** for component assembly. The `make bootstrap` target [Makefile:59-64]() initializes a virtualenv, installs pip-tools, and runs buildout to set up the development environment.

Sources: [Makefile:56-84](), [buildout.cfg:1-20](), [requirements/dev.txt:1-460]()

## Development Workflow

```mermaid
graph LR
    subgraph "Initial Setup"
        CLONE["git clone"]
        BOOT["make bootstrap"]
    end
    
    subgraph "Dependency Updates"
        EDITIN["Edit requirements/*.in"]
        COMPILE["pip-compile"]
        SYNC["pip-sync dev.txt"]
    end
    
    subgraph "Development Cycle"
        CODE["Edit source code"]
        UNIT["unittest discover"]
        CLI["clitest"]
        TOX["tox --parallel"]
    end
    
    subgraph "Quality Checks"
        LINT["flake8 pyhwp"]
        MANIFEST["check-manifest"]
        PYROMA["pyroma ."]
    end
    
    subgraph "Documentation"
        EXTRACT_POT["extract_messages"]
        UPDATE_PO["update_catalog"]
        BUILD_DOCS["sphinx-build"]
    end
    
    subgraph "Release"
        VERSION["Update version"]
        SDIST["python setup.py sdist"]
        WHEEL["python setup.py bdist_wheel"]
        UPLOAD["twine upload"]
    end
    
    CLONE --> BOOT
    BOOT --> CODE
    
    EDITIN --> COMPILE
    COMPILE --> SYNC
    SYNC --> CODE
    
    CODE --> UNIT
    UNIT --> CLI
    CLI --> TOX
    TOX --> LINT
    
    LINT --> MANIFEST
    MANIFEST --> PYROMA
    
    CODE --> EXTRACT_POT
    EXTRACT_POT --> UPDATE_PO
    UPDATE_PO --> BUILD_DOCS
    
    PYROMA --> VERSION
    VERSION --> SDIST
    SDIST --> WHEEL
    WHEEL --> UPLOAD
```

**Typical Developer Workflow**

Sources: [Makefile:59-146](), [tox.ini:1-45]()

## Dependency Management Strategy

The project uses **pip-tools** for deterministic dependency resolution, maintaining separate requirement files for different purposes:

| File | Purpose | Dependencies |
|------|---------|--------------|
| `requirements.in` | Core runtime dependencies | `cryptography>=40.0.1`, `lxml>=4.9.2`, `olefile>=0.46` |
| `requirements/test.in` | Testing dependencies | `coverage>=7.2.3` |
| `requirements/lint.in` | Code quality tools | `flake8==3.7.9`, `check-manifest==0.42`, `pyroma==2.6` |
| `requirements/docs.in` | Documentation tools | `sphinx>=1.5`, `sphinx-intl`, `babel>=2.12.1` |
| `requirements/dev.in` | Full development stack | All of the above plus `tox>=4.4.11`, `jupyter`, `zc.buildout>=3.0.1` |

The `pip-compile` command [Makefile:71-83]() generates `.txt` lock files with exact versions and transitive dependencies. The `make update-requirements` target [Makefile:66-68]() compiles all requirement files and synchronizes the current environment.

**Security-conscious versioning**: Both `cryptography>=40.0.1` and `lxml>=4.9.2` have explicit minimum versions addressing CVEs (CVE-2023-0286 and CVE-2022-2309 respectively) [requirements/dev.txt:67,180]().

Sources: [Makefile:66-83](), [requirements/dev.txt:1-460](), [requirements.txt:1-17](), [requirements/test.txt:1-19]()

## Multi-Environment Testing Infrastructure

```mermaid
graph TD
    subgraph "tox.ini Configuration"
        TOXINI["[tox]<br/>envlist"]
        PY27["py27"]
        PY35["py35"]
        PY36["py36"]
        PY37["py37"]
        PY38["py38"]
        PYPY["pypy"]
        PYPY3["pypy3"]
        JY27["jy27"]
        DOCS["docs"]
        LINT["lint"]
    end
    
    subgraph "Test Execution"
        UNITTEST["coverage run -m unittest discover"]
        CLITEST["env LANG=C clitest"]
        SAMPLES["tests/cli_tests/*.txt"]
    end
    
    subgraph "Coverage Collection"
        PARALLEL["--parallel mode"]
        COMBINE["coverage combine .tox/*/tmp"]
        REPORT["coverage report"]
        HTML["coverage html"]
        XML["coverage xml"]
    end
    
    subgraph "External Tools"
        LIBXML["libxml2-utils"]
        XSLTPROC["xsltproc"]
    end
    
    TOXINI --> PY27
    TOXINI --> PY35
    TOXINI --> PY36
    TOXINI --> PY37
    TOXINI --> PY38
    TOXINI --> PYPY
    TOXINI --> PYPY3
    TOXINI --> JY27
    TOXINI --> DOCS
    TOXINI --> LINT
    
    PY27 --> UNITTEST
    PY38 --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> SAMPLES
    
    UNITTEST --> PARALLEL
    PARALLEL --> COMBINE
    COMBINE --> REPORT
    REPORT --> HTML
    REPORT --> XML
    
    CLITEST --> LIBXML
    CLITEST --> XSLTPROC
```

**Multi-Environment Testing with tox**

The `tox.ini` configuration [tox.ini:1-45]() defines 10 test environments spanning Python 2.7, 3.5-3.8, PyPy, PyPy3, and Jython 2.7. Each `[testenv]` executes:

1. **Unit tests**: `coverage run --parallel -m unittest discover` [tox.ini:12]()
2. **CLI tests**: `clitest` for command-line interface validation [tox.ini:14]()
3. **Coverage aggregation**: Results from all environments are combined [Makefile:129]()

The Jython environment requires special setup with `make install-jython` [Makefile:139-145](), which downloads and installs Jython 2.7.1 to `parts/jython2.7/`.

Sources: [tox.ini:1-45](), [Makefile:123-133](), [.travis.yml:37-48]()

## Continuous Integration Pipeline

```mermaid
graph TD
    subgraph "Travis CI Matrix (.travis.yml)"
        MATRIX["Build Matrix"]
        PYTHON27["Python 2.7<br/>TOXENV=py27"]
        PYTHON35["Python 3.5<br/>TOXENV=py35"]
        PYTHON36["Python 3.6<br/>TOXENV=py36"]
        PYTHON37["Python 3.7<br/>TOXENV=py37"]
        PYTHON38_LINT["Python 3.8<br/>TOXENV=lint"]
        PYTHON38_TEST["Python 3.8<br/>TOXENV=py38"]
        PYPY_TEST["PyPy<br/>TOXENV=pypy"]
        PYPY3_TEST["PyPy3<br/>TOXENV=pypy3"]
        JY27_TEST["Jython 2.7<br/>TOXENV=jy27"]
    end
    
    subgraph "Before Install"
        APT["sudo apt-get update"]
        LIBXML_INSTALL["apt-get install<br/>libxml2-utils xsltproc"]
    end
    
    subgraph "Install Phase"
        PIP_UPGRADE["pip install -U<br/>setuptools pip wheel jip"]
        BUILDOUT_INSTALL["pip install -U<br/>zc.buildout tox coverage"]
        BUILDOUT_RUN["buildout"]
        JY_INSTALL["make install-jython"]
    end
    
    subgraph "Test Phase"
        TOX_RUN["tox"]
    end
    
    subgraph "After Success"
        COV_COMBINE["coverage combine .tox/*/tmp"]
        COV_REPORT["coverage report"]
        COVERALLS["coveralls"]
    end
    
    MATRIX --> PYTHON27
    MATRIX --> PYTHON35
    MATRIX --> PYTHON36
    MATRIX --> PYTHON37
    MATRIX --> PYTHON38_LINT
    MATRIX --> PYTHON38_TEST
    MATRIX --> PYPY_TEST
    MATRIX --> PYPY3_TEST
    MATRIX --> JY27_TEST
    
    APT --> LIBXML_INSTALL
    LIBXML_INSTALL --> PIP_UPGRADE
    PIP_UPGRADE --> BUILDOUT_INSTALL
    BUILDOUT_INSTALL --> BUILDOUT_RUN
    BUILDOUT_RUN --> JY_INSTALL
    JY_INSTALL --> TOX_RUN
    
    TOX_RUN --> COV_COMBINE
    COV_COMBINE --> COV_REPORT
    COV_REPORT --> COVERALLS
```

**Travis CI Configuration**

The `.travis.yml` [.travis.yml:1-54]() defines a build matrix with 9 test environments. Key aspects:

- **System dependencies**: `libxml2-utils` and `xsltproc` for XSLT processing [.travis.yml:38-39]()
- **Allowed failures**: PyPy and Jython environments [.travis.yml:30-36]()
- **Coverage reporting**: Results uploaded to Coveralls [.travis.yml:50-53]()
- **Platform-specific builds**: Python 3.7-3.8 require Ubuntu Xenial [.travis.yml:18-23]()

Sources: [.travis.yml:1-54](), [Makefile:123-133]()

## Code Quality and Linting

```mermaid
graph LR
    subgraph "Lint Tools (requirements/lint.txt)"
        FLAKE8["flake8==3.7.9<br/>PEP 8 compliance"]
        MANIFEST["check-manifest==0.42<br/>MANIFEST.in validation"]
        PYROMA["pyroma==2.6<br/>Package quality"]
    end
    
    subgraph "tox lint Environment"
        LINT_ENV["[testenv:lint]"]
        CHECK_CMD["check-manifest"]
        PYROMA_CMD["pyroma ."]
        FLAKE8_CMD["flake8 pyhwp"]
    end
    
    subgraph "Buildout Code Analysis"
        PLONE_CA["plone.recipe.codeanalysis"]
        FLAKE8_COMPLEX["flake8-max-complexity=30"]
        UTF8_HEADER["utf8-header=True"]
    end
    
    FLAKE8 --> LINT_ENV
    MANIFEST --> LINT_ENV
    PYROMA --> LINT_ENV
    
    LINT_ENV --> CHECK_CMD
    LINT_ENV --> PYROMA_CMD
    LINT_ENV --> FLAKE8_CMD
    
    PLONE_CA --> FLAKE8_COMPLEX
    PLONE_CA --> UTF8_HEADER
```

**Code Quality Toolchain**

The lint environment [tox.ini:37-44]() executes three quality checks:

1. **check-manifest**: Validates `MANIFEST.in` completeness
2. **pyroma**: Evaluates package metadata quality
3. **flake8**: Checks PEP 8 style compliance for `pyhwp/` directory

The buildout developer configuration [buildouts/developer.cfg:82-90]() adds `plone.recipe.codeanalysis` with custom settings for complexity analysis (max complexity 30) and UTF-8 header enforcement.

Sources: [tox.ini:37-44](), [requirements/lint.txt:1-32](), [buildouts/developer.cfg:82-90]()

## Internationalization System

```mermaid
graph TD
    subgraph "Message Domains"
        PROC["hwp5proc"]
        HTML["hwp5html"]
        ODT["hwp5odt"]
        TXT["hwp5txt"]
        VIEW["hwp5view"]
    end
    
    subgraph "Extraction (Makefile extract-messages)"
        EXTRACT_PROC["extract_messages<br/>--input-paths=pyhwp/hwp5/proc<br/>--output-file=...hwp5proc.pot"]
        EXTRACT_HTML["extract_messages<br/>--input-paths=...hwp5html.py<br/>--output-file=...hwp5html.pot"]
        EXTRACT_ODT["extract_messages<br/>--input-paths=...hwp5odt.py<br/>--output-file=...hwp5odt.pot"]
        EXTRACT_TXT["extract_messages<br/>--input-paths=...hwp5txt.py<br/>--output-file=...hwp5txt.pot"]
        EXTRACT_VIEW["extract_messages<br/>--input-paths=...hwp5view.py<br/>--output-file=...hwp5view.pot"]
    end
    
    subgraph "Translation Workflow"
        INIT["make init-catalog<br/>init_catalog --locale=ko"]
        UPDATE["make update-catalog<br/>update_catalog"]
        TRANSLATE["Edit .po files"]
        COMPILE["make compile-catalog<br/>compile_catalog → .mo"]
    end
    
    subgraph "babel Configuration"
        BABEL_DEP["babel>=2.12.1"]
        SETUP_PY["setup.py<br/>extract_messages<br/>init_catalog<br/>update_catalog<br/>compile_catalog"]
    end
    
    PROC --> EXTRACT_PROC
    HTML --> EXTRACT_HTML
    ODT --> EXTRACT_ODT
    TXT --> EXTRACT_TXT
    VIEW --> EXTRACT_VIEW
    
    EXTRACT_PROC --> INIT
    EXTRACT_HTML --> INIT
    EXTRACT_ODT --> INIT
    EXTRACT_TXT --> INIT
    EXTRACT_VIEW --> INIT
    
    INIT --> UPDATE
    UPDATE --> TRANSLATE
    TRANSLATE --> COMPILE
    
    BABEL_DEP --> SETUP_PY
    SETUP_PY --> EXTRACT_PROC
```

**Domain-Based i18n Architecture**

The project uses **babel** [requirements/dev.txt:26-30]() with five separate message domains, one per command-line tool. The `Makefile` defines targets for the complete translation workflow:

- **Extract**: `make extract-messages` [Makefile:86-92]() extracts translatable strings from Python source to `.pot` templates
- **Initialize**: `make init-catalog` [Makefile:94-100]() creates Korean locale `.po` files
- **Update**: `make update-catalog` [Makefile:102-108]() synchronizes `.po` files with `.pot` templates
- **Compile**: `make compile-catalog` [Makefile:110-116]() generates binary `.mo` files for runtime use

Each domain has its own POT file in `pyhwp/hwp5/locale/` directory, enabling modular translation of individual tools.

Sources: [Makefile:86-116](), [requirements/dev.txt:26-30]()

## Documentation Build System

```mermaid
graph TD
    subgraph "Sphinx Configuration (docs/conf.py)"
        SPHINX["Sphinx 3.0.3"]
        EXTENSIONS["Extensions:<br/>sphinx.ext.autodoc<br/>sphinx.ext.coverage<br/>sphinxarg.ext"]
        LOCALE["locale_dirs=['translated']"]
        VERSION["version from hwp5.__version__"]
    end
    
    subgraph "Multi-Language Support"
        RST["docs/*.rst<br/>ReStructuredText"]
        GETTEXT["sphinx-build -b gettext<br/>→ .pot files"]
        PO_EN["translated/en/LC_MESSAGES/*.po"]
        PO_KO["translated/ko/LC_MESSAGES/*.po"]
        MO["msgfmt → .mo files"]
    end
    
    subgraph "Build Targets (buildouts/translator.cfg)"
        UPDATE_PO["docs-update-po<br/>msgmerge --update"]
        BUILD_HTML["docs-build<br/>sphinx-build -Dlanguage=<lang>"]
        BUILD_LATEX["docs-build-latex<br/>sphinx-build -b latex"]
        UPLOAD["docs-upload<br/>upload_docs -r pypi"]
    end
    
    subgraph "Output Formats"
        HTML_EN["docs/.build/html/en/"]
        HTML_KO["docs/.build/html/ko/"]
        PDF_EN["dist/pyhwp.en.pdf"]
        PDF_KO["dist/pyhwp.ko.pdf"]
    end
    
    SPHINX --> EXTENSIONS
    SPHINX --> LOCALE
    SPHINX --> VERSION
    
    RST --> GETTEXT
    GETTEXT --> PO_EN
    GETTEXT --> PO_KO
    PO_EN --> MO
    PO_KO --> MO
    
    MO --> UPDATE_PO
    UPDATE_PO --> BUILD_HTML
    UPDATE_PO --> BUILD_LATEX
    
    BUILD_HTML --> HTML_EN
    BUILD_HTML --> HTML_KO
    BUILD_LATEX --> PDF_EN
    BUILD_LATEX --> PDF_KO
    
    HTML_EN --> UPLOAD
    HTML_KO --> UPLOAD
```

**Sphinx Documentation Pipeline**

The documentation system [docs/conf.py:1-266]() uses **Sphinx 3.0.3** with three extensions:
- `sphinx.ext.autodoc`: API documentation from docstrings
- `sphinx.ext.coverage`: Documentation coverage analysis
- `sphinxarg.ext`: Command-line argument documentation

The `buildouts/translator.cfg` [buildouts/translator.cfg:1-126]() defines three build scripts:
1. **docs-update-po** [buildouts/translator.cfg:11-40](): Extracts gettext messages and merges into PO files
2. **docs-build** [buildouts/translator.cfg:41-85](): Builds HTML for English and Korean
3. **docs-build-latex** [buildouts/translator.cfg:86-126](): Builds PDF documentation

The build process uses `msgfmt` to compile `.po` to `.mo` files, then `sphinx-build -Dlanguage=ko` for Korean output.

Sources: [docs/conf.py:1-266](), [buildouts/translator.cfg:1-126](), [requirements/docs.txt:1-76]()

## Sample Management System

```mermaid
graph TD
    subgraph "Sample Collection (buildouts/developer.cfg)"
        COLLECT["collect-samples<br/>find *.hwp | parallel save-sample"]
        SAVE["save-sample script"]
        HWPPROC_VER["hwp5proc version"]
        SHA1SUM["sha1sum -b"]
    end
    
    subgraph "Sample Repository"
        BLOB["samples.local/blob/<sha1>"]
        VERSIONED["samples.local/<version>/<sha1>.hwp"]
    end
    
    subgraph "Mass Testing"
        MASSTEST["masstest script<br/>find *.hwp | parallel masstest-worker"]
        WORKER["masstest-worker<br/>hwp5proc xml | xmllint"]
        FAILED["parts/masstest/failed/"]
        ERRORS["parts/masstest/errors/"]
    end
    
    subgraph "Expected Output Updates"
        UPDATE["expected-output-update"]
        UPDATE_WORKER["expected-output-update-worker"]
        DOCINFO["*.hwp.docinfo.json"]
        SECTION0["*.hwp.bodytext.section0.json"]
        XMLFORMAT["*.hwp.formatted.xml"]
        ODT_OUTPUT["*.hwp.odt.d/"]
        HTML_OUTPUT["*.hwp.html.d/"]
    end
    
    COLLECT --> SAVE
    SAVE --> HWPPROC_VER
    SAVE --> SHA1SUM
    SHA1SUM --> BLOB
    BLOB --> VERSIONED
    
    VERSIONED --> MASSTEST
    MASSTEST --> WORKER
    WORKER --> FAILED
    WORKER --> ERRORS
    
    VERSIONED --> UPDATE
    UPDATE --> UPDATE_WORKER
    UPDATE_WORKER --> DOCINFO
    UPDATE_WORKER --> SECTION0
    UPDATE_WORKER --> XMLFORMAT
    UPDATE_WORKER --> ODT_OUTPUT
    UPDATE_WORKER --> HTML_OUTPUT
```

**SHA1-Based Sample Organization**

The sample management system [buildouts/developer.cfg:91-338]() organizes HWP files by SHA1 hash to deduplicate and version samples:

1. **collect-samples** [buildouts/developer.cfg:91-103](): Recursively finds HWP files and processes them with `save-sample`
2. **save-sample** [buildouts/developer.cfg:104-147](): Computes SHA1, determines HWP version via `hwp5proc version`, stores in `samples.local/blob/` and creates symlinks in `samples.local/<version>/`
3. **masstest** [buildouts/developer.cfg:160-181](): Tests all samples by converting to XML and validating with `xmllint`
4. **expected-output-update** [buildouts/developer.cfg:258-338](): Regenerates test fixtures for all samples

Failed samples are tracked in `parts/masstest/failed/` with error logs in `parts/masstest/errors/`.

Sources: [buildouts/developer.cfg:91-338]()

## Release Management Overview

The project uses **zest.releaser** [requirements/dev.txt:450-451]() for release automation. The release workflow involves:

1. **Version bumping**: Update version in source
2. **Package building**: `python setup.py sdist bdist_wheel`
3. **PyPI upload**: `twine upload` to production or test PyPI
4. **Documentation upload**: `python setup.py upload_docs`

The `buildouts/maintainer.cfg` [buildouts/maintainer.cfg:1-36]() extends the tester configuration with release-specific scripts:
- **test-upload**: Upload to test PyPI
- **upload**: Upload to production PyPI
- **docs-upload** [misc/docs-upload:1-18](): Upload Sphinx documentation

The `.gitignore` [.gitignore:1-49]() excludes build artifacts (`/build`, `/dist`, `*.egg-info`, `/releases`) and test outputs (`/.tox`, `.coverage*`, `xsltcoverage.xml`).

Sources: [buildouts/maintainer.cfg:1-36](), [misc/docs-upload:1-18](), [.gitignore:1-49](), [requirements/dev.txt:450-451]()

## Key Development Files Reference

| File | Purpose | Key Entities |
|------|---------|--------------|
| `Makefile` | Build automation | `bootstrap`, `update-requirements`, `extract-messages`, `compile-catalog`, `test`, `clitest` |
| `tox.ini` | Multi-environment testing | `[testenv]`, `py27`, `py35-py38`, `pypy`, `jy27`, `[testenv:docs]`, `[testenv:lint]` |
| `buildout.cfg` | Buildout configuration | `[buildout]`, `[pyhwp]`, `[clitest]` |
| `.travis.yml` | CI configuration | Build matrix, `before_install`, `install`, `script`, `after_success` |
| `requirements/*.in` | Abstract dependencies | `requirements.in`, `dev.in`, `test.in`, `docs.in`, `lint.in` |
| `requirements/*.txt` | Locked dependencies | Auto-generated by `pip-compile` |
| `docs/conf.py` | Sphinx configuration | `project`, `extensions`, `locale_dirs`, `html_theme` |

Sources: [Makefile:1-146](), [tox.ini:1-45](), [buildout.cfg:1-20](), [.travis.yml:1-54]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document guides developers through setting up a complete development environment for pyhwp. It covers the initial bootstrap process, dependency management, and build system configuration. For information about running tests after setup, see [Testing Framework](#7.4). For documentation building, see [Documentation Build System](#7.9).

The pyhwp project uses a combination of **virtualenv**, **pip-tools**, and **zc.buildout** to manage dependencies and development environments. This multi-layered approach provides reproducible builds, isolated environments, and support for multiple Python versions.

## Prerequisites

Before beginning setup, ensure the following are installed on your system:

| Component | Purpose | Installation |
|-----------|---------|--------------|
| Python 2.7 | Primary development Python | System package manager |
| virtualenv | Python environment isolation | `pip install virtualenv` |
| make | Build automation | System package manager |
| git | Source control | System package manager |
| libxml2-utils | XML validation tools | `apt-get install libxml2-utils` |
| xsltproc | XSLT processing | `apt-get install xsltproc` |

Optional components for extended functionality:

- **Java JDK** - Required for Jython testing
- **WebKitGTK+** - Required for hwp5view

Sources: [.travis.yml:37-39](), [Makefile:59-64]()

## Quick Start: Bootstrap Process

The fastest way to set up the development environment is using the bootstrap target:

```bash
make bootstrap
```

This single command performs the complete setup sequence. However, understanding the individual steps is important for troubleshooting and customization.

### Bootstrap Workflow

```mermaid
graph TD
    START["make bootstrap"]
    CHECK_VENV{"virtualenv<br/>exists?"}
    CREATE_VENV["virtualenv -p python2.7 ."]
    UPGRADE_TOOLS["pip install -U<br/>setuptools pip wheel pip-tools"]
    UPDATE_REQS["make update-requirements"]
    COMPILE["pip-compile *.in → *.txt"]
    SYNC["pip-sync dev.txt"]
    BUILDOUT["buildout"]
    COMPLETE["Setup Complete"]
    
    START --> CHECK_VENV
    CHECK_VENV -->|No| CREATE_VENV
    CHECK_VENV -->|Yes| UPGRADE_TOOLS
    CREATE_VENV --> UPGRADE_TOOLS
    UPGRADE_TOOLS --> UPDATE_REQS
    UPDATE_REQS --> COMPILE
    COMPILE --> SYNC
    SYNC --> BUILDOUT
    BUILDOUT --> COMPLETE
```

**Diagram: Bootstrap Process Flow**

Sources: [Makefile:59-64]()

## Detailed Setup Steps

### Step 1: Create Virtual Environment

The project uses Python 2.7 as the base development environment:

```bash
virtualenv -p python2.7 .
```

This creates the virtualenv **in the project root directory**, not in a subdirectory. After creation, activate it:

```bash
source bin/activate
```

The activation script is located at `bin/activate` (not `.venv/bin/activate`), indicating the virtualenv is created directly in the project root.

Sources: [Makefile:61]()

### Step 2: Install Core Build Tools

Install the foundational tools for dependency management:

```bash
pip install -U setuptools pip wheel pip-tools
```

| Tool | Version | Purpose |
|------|---------|---------|
| setuptools | Latest | Package building and installation |
| pip | Latest | Package installer |
| wheel | Latest | Binary package format support |
| pip-tools | ≥6.13.0 | Dependency compilation and syncing |

Sources: [Makefile:62](), [requirements/dev.in:8]()

### Step 3: Compile Requirements Files

The project uses a **two-tier requirements system**:

- `.in` files contain abstract dependencies
- `.txt` files contain pinned versions with full dependency tree

```mermaid
graph LR
    subgraph "Input Files (.in)"
        BASE["requirements.in"]
        DEV_IN["requirements/dev.in"]
        TEST_IN["requirements/test.in"]
        LINT_IN["requirements/lint.in"]
        DOCS_IN["requirements/docs.in"]
    end
    
    subgraph "Compilation Process"
        COMPILE["pip-compile"]
    end
    
    subgraph "Lock Files (.txt)"
        BASE_TXT["requirements.txt"]
        DEV_TXT["requirements/dev.txt"]
        TEST_TXT["requirements/test.txt"]
        LINT_TXT["requirements/lint.txt"]
        DOCS_TXT["requirements/docs.txt"]
    end
    
    BASE --> COMPILE
    TEST_IN --> COMPILE
    LINT_IN --> COMPILE
    DOCS_IN --> COMPILE
    DEV_IN --> COMPILE
    
    COMPILE --> BASE_TXT
    COMPILE --> TEST_TXT
    COMPILE --> LINT_TXT
    COMPILE --> DOCS_TXT
    COMPILE --> DEV_TXT
```

**Diagram: Requirements Compilation Architecture**

The `pip-compile` command resolves all dependencies and pins exact versions:

```bash
pip-compile --output-file=requirements.txt requirements.in
pip-compile --output-file=requirements/test.txt requirements.in requirements/test.in
pip-compile --output-file=requirements/lint.txt requirements/lint.in
pip-compile --output-file=requirements/docs.txt requirements/docs.in
pip-compile --output-file=requirements/dev.txt requirements.in requirements/dev.in requirements/docs.in requirements/lint.in requirements/test.in
```

Sources: [Makefile:70-83](), [requirements/dev.txt:1-5]()

### Step 4: Install Dependencies

Once requirements are compiled, install them using `pip-sync`:

```bash
pip-sync requirements/dev.txt
```

The `pip-sync` command ensures the virtualenv contains **exactly** the packages listed in `dev.txt`, removing any extras. This provides a clean, reproducible environment.

Sources: [Makefile:68]()

### Step 5: Run Buildout

The final setup step runs the buildout system:

```bash
buildout
```

This reads [buildout.cfg:1-20]() and:

1. Installs the pyhwp package in development mode
2. Downloads and configures external tools (e.g., clitest)
3. Creates executable scripts in `bin/`

Sources: [Makefile:64](), [buildout.cfg:1-20]()

## Directory Structure After Setup

After successful setup, the project directory contains:

```mermaid
graph TD
    ROOT["/"]
    
    BIN["bin/<br/>Executables"]
    PARTS["parts/<br/>Build artifacts"]
    EGGS[".eggs/<br/>Installed packages"]
    VENV_DIRS["lib/, include/, local/<br/>virtualenv internals"]
    
    SRC["pyhwp/<br/>Source code"]
    TESTS["tests/<br/>Test suite"]
    DOCS["docs/<br/>Documentation"]
    
    ROOT --> BIN
    ROOT --> PARTS
    ROOT --> EGGS
    ROOT --> VENV_DIRS
    ROOT --> SRC
    ROOT --> TESTS
    ROOT --> DOCS
    
    BIN --> HWPS["hwp5proc<br/>hwp5odt<br/>hwp5html<br/>..."]
    BIN --> TOOLS["pip<br/>pip-compile<br/>pip-sync<br/>buildout<br/>tox"]
    BIN --> TEST["clitest<br/>xsltest"]
    BIN --> DOCS_TOOLS["sphinx-build<br/>sphinx-intl"]
    
    PARTS --> JYTHON["jython2.7/<br/>Jython installation"]
    PARTS --> TOX["tox/<br/>tox environments"]
    PARTS --> BUILD["Various build artifacts"]
```

**Diagram: Post-Setup Directory Structure**

Key directories and their contents:

| Directory | Purpose | Managed By | .gitignore |
|-----------|---------|------------|------------|
| `bin/` | Executable scripts | virtualenv, buildout | Yes |
| `lib/`, `include/`, `local/` | Python environment | virtualenv | Yes |
| `parts/` | Build artifacts | buildout | Yes |
| `.eggs/`, `eggs/` | Installed eggs | buildout | Yes |
| `.tox/` | Test environments | tox | Yes |
| `pyhwp/` | Source code | git | No |
| `tests/` | Test suite | git | No |
| `samples/` | Sample HWP files | git/manual | Partial |

Sources: [.gitignore:1-49]()

## Dependency Management System

### Dependency Categories

The project organizes dependencies into five categories:

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        CRYPT["cryptography ≥40.0.1<br/>(CVE-2023-0286)"]
        LXML["lxml ≥4.9.2<br/>(CVE-2022-2309)"]
        OLE["olefile ≥0.46"]
    end
    
    subgraph "Build Dependencies"
        BABEL["babel ≥2.12.1<br/>(i18n support)"]
        SETUPTOOLS["setuptools"]
        PIPTOOLS["pip-tools ≥6.13.0"]
        ZC["zc.buildout ≥3.0.1"]
    end
    
    subgraph "Test Dependencies"
        COV["coverage ≥7.2.3"]
        TOX["tox ≥4.4.11"]
    end
    
    subgraph "Documentation Dependencies"
        SPHINX["sphinx ≥3.0.3"]
        SPHINXINTL["sphinx-intl"]
        SPHINXARG["sphinx-argparse"]
    end
    
    subgraph "Lint Dependencies"
        FLAKE8["flake8"]
        PYROMA["pyroma"]
        MANIFEST["check-manifest"]
    end
```

**Diagram: Dependency Categories and Key Packages**

Sources: [requirements.txt:1-17](), [requirements/dev.txt:1-460](), [requirements/test.txt:1-19](), [requirements/lint.txt:1-32](), [requirements/docs.txt:1-76]()

### Core Requirements

The base requirements in [requirements.in]() define the minimal runtime dependencies:

```
cryptography>=40.0.1  # Security: CVE-2023-0286 fix
lxml>=4.9.2           # Security: CVE-2022-2309 fix
olefile>=0.46         # OLE file format support
```

Note the conditional platform requirements enforced via markers:
- `platform_python_implementation != "Jython"` for packages with C extensions

Sources: [requirements.txt:7-16]()

### Development Requirements

The development environment includes all categories. Key packages from [requirements/dev.in:1-16]():

| Package | Version | Purpose |
|---------|---------|---------|
| `babel` | ≥2.12.1 | Internationalization (i18n) support |
| `pip-tools` | ≥6.13.0 | Requirement compilation |
| `tox` | ≥4.4.11 | Multi-environment testing |
| `zc.buildout` | ≥3.0.1 | Build system |
| `jupyter` | Latest | Interactive development |
| `notebook` | ≥6.5.4 | Jupyter notebook interface |
| `lxml` | Latest | XML processing (dev tools) |

### Offline Mode Support

The Makefile supports offline installation using local wheel caches:

```bash
make update-requirements offline=1 FIND_LINKS=/path/to/wheels
```

When `offline=1`, the `PIP_NO_INDEX` variable is set, preventing network access.

Sources: [Makefile:46-52]()

## Buildout System Architecture

### Buildout Configuration Hierarchy

The project uses a modular buildout configuration:

```mermaid
graph TD
    BASE["buildout.cfg<br/>(minimal)"]
    USER["buildouts/user.cfg<br/>(basic usage)"]
    DEV["buildouts/developer.cfg<br/>(full dev)"]
    TRANS["buildouts/translator.cfg<br/>(i18n work)"]
    TEST["buildouts/tester.cfg<br/>(testing)"]
    MAINT["buildouts/maintainer.cfg<br/>(release)"]
    
    COMPONENTS["buildouts/components/*<br/>(shared configs)"]
    
    BASE --> USER
    USER --> TRANS
    USER --> DEV
    DEV --> TEST
    TEST --> MAINT
    
    COMPONENTS --> DEV
```

**Diagram: Buildout Configuration Hierarchy**

### Configuration Profiles

Each configuration file extends previous ones and adds specific parts:

| Configuration | Extends | Key Parts Added |
|--------------|---------|-----------------|
| `buildout.cfg` | None | pyhwp, clitest |
| `user.cfg` | None | Basic pyhwp installation |
| `developer.cfg` | user.cfg, translator.cfg | Testing, code analysis, sample tools |
| `translator.cfg` | user.cfg | Documentation building, i18n tools |
| `tester.cfg` | developer.cfg | tox configuration, wheelhouse |
| `maintainer.cfg` | tester.cfg | Release and upload tools |

Sources: [buildout.cfg:1-20](), [buildouts/user.cfg:1-8](), [buildouts/developer.cfg:1-338](), [buildouts/translator.cfg:1-126](), [buildouts/tester.cfg:1-116](), [buildouts/maintainer.cfg:1-36]()

### Buildout Parts

The base `buildout.cfg` defines two parts:

**[pyhwp] part** [buildout.cfg:8-11]():
- Recipe: `zc.recipe.egg`
- Installs the pyhwp package in development mode
- Creates console scripts in `bin/`

**[clitest] part** [buildout.cfg:14-19]():
- Recipe: `hexagonit.recipe.download`
- Downloads the clitest shell script testing tool
- Version: 0.3.0
- Sets executable mode (0700)
- Destination: `bin/clitest`

### Developer Configuration Additions

When using `buildouts/developer.cfg`, additional parts become available:

```mermaid
graph LR
    subgraph "Test Parts"
        TESTCORE["test-core<br/>Unit tests"]
        TESTCLI["test-cli<br/>CLI tests"]
        TESTXSL["test-xsl<br/>XSLT tests"]
        TESTCOV["test-coverage<br/>Coverage reports"]
    end
    
    subgraph "Sample Management"
        COLLECT["collect-samples<br/>Gather HWP files"]
        MASSTEST["masstest-failed<br/>Test failed samples"]
        EXPECTED["expected-output-update<br/>Update fixtures"]
    end
    
    subgraph "Code Quality"
        ANALYSIS["code-analysis<br/>flake8, pyroma"]
        XSLTEST["xsltest<br/>XSLT test runner"]
    end
    
    subgraph "Utilities"
        FIND["massfind-unknowntag<br/>massfind-incomplete"]
    end
```

**Diagram: Developer Configuration Parts**

Sources: [buildouts/developer.cfg:1-338]()

## Multi-Python Testing Environment

### Tox Configuration

The project uses **tox** for testing across multiple Python implementations:

```mermaid
graph TB
    TOX["tox"]
    
    PY27["py27<br/>Python 2.7"]
    PY35["py35<br/>Python 3.5"]
    PY36["py36<br/>Python 3.6"]
    PY37["py37<br/>Python 3.7"]
    PY38["py38<br/>Python 3.8"]
    PYPY["pypy<br/>PyPy"]
    PYPY3["pypy3<br/>PyPy3"]
    JY27["jy27<br/>Jython 2.7"]
    
    LINT["lint<br/>Code quality"]
    DOCS["docs<br/>Documentation"]
    
    TOX --> PY27
    TOX --> PY35
    TOX --> PY36
    TOX --> PY37
    TOX --> PY38
    TOX --> PYPY
    TOX --> PYPY3
    TOX --> JY27
    TOX --> LINT
    TOX --> DOCS
```

**Diagram: Tox Test Environments**

The tox configuration [tox.ini:1-45]() defines:

| Environment | Python | Status | Special Notes |
|-------------|--------|--------|---------------|
| py27 | 2.7 | Stable | Primary development version |
| py35 | 3.5 | Stable | |
| py36 | 3.6 | Stable | |
| py37 | 3.7 | Stable | Requires Ubuntu Xenial |
| py38 | 3.8 | Stable | Requires Ubuntu Xenial |
| pypy | PyPy | Allow failures | Alternative implementation |
| pypy3 | PyPy3 | Allow failures | Alternative implementation |
| jy27 | Jython 2.7 | Allow failures | Java platform |
| lint | 3.8 | Stable | Code quality checks |
| docs | Any | Stable | Documentation build |

Sources: [tox.ini:1-45](), [.travis.yml:1-54]()

### Jython Setup

Testing on Jython requires additional setup:

```bash
make install-jython
```

This target [Makefile:139-145]():
1. Uses `jip` to download Jython installer JAR
2. Runs installer with `-s -d parts/jython2.7`
3. Creates `parts/jython2.7/bin/jython` executable

The tox configuration then uses: `basepython = {toxinidir}/parts/jython2.7/bin/jython`

Sources: [Makefile:139-145](), [tox.ini:23-26]()

## Environment Verification

After setup, verify the environment is working correctly:

### Check Installed Commands

```bash
# Core tools
which pip-compile
which pip-sync
which buildout
which tox

# pyhwp commands
which hwp5proc
which hwp5odt
which hwp5html
which hwp5txt

# Testing tools
which clitest
```

All commands should resolve to paths in `bin/` within the project directory.

### Verify Python Environment

```python
# Activate virtualenv
source bin/activate

# Check Python version
python --version  # Should show Python 2.7.x

# Verify key packages
python -c "import hwp5; print(hwp5.__version__)"
python -c "import lxml; print(lxml.__version__)"
python -c "import cryptography; print(cryptography.__version__)"
```

### Test Basic Functionality

```bash
# List hwp5proc commands
hwp5proc --help

# Test with a sample file (if samples/ directory exists)
hwp5proc version samples/*.hwp

# Run quick test suite
make test

# Run CLI tests
make clitest
```

Sources: [Makefile:123-136]()

## Troubleshooting Common Issues

### Issue: virtualenv Creation Fails

**Symptom**: `virtualenv -p python2.7 .` fails

**Solution**: Ensure Python 2.7 is installed and in PATH:
```bash
which python2.7
python2.7 --version
```

### Issue: pip-compile Cannot Resolve Dependencies

**Symptom**: Conflicting version requirements during compilation

**Solution**: 
1. Check for outdated base requirements in `.in` files
2. Try compiling without version constraints first
3. Use `pip-compile --upgrade` to get latest compatible versions

### Issue: buildout Fails to Install Packages

**Symptom**: `buildout` command exits with errors

**Solution**:
1. Ensure all requirements are installed: `pip-sync requirements/dev.txt`
2. Clear buildout cache: `rm -rf .eggs/ eggs/`
3. Re-run: `buildout`

### Issue: External Tools Not Found

**Symptom**: Tests fail with "xsltproc not found" or "xmllint not found"

**Solution**: Install system packages:
```bash
# Ubuntu/Debian
sudo apt-get install libxml2-utils xsltproc

# macOS
brew install libxml2
```

Sources: [.travis.yml:37-39]()

### Issue: Jython Tests Fail

**Symptom**: `jy27` tox environment fails

**Solution**:
1. Install Jython: `make install-jython`
2. Verify Java is installed: `java -version`
3. Check Jython path: `parts/jython2.7/bin/jython --version`

Sources: [.travis.yml:47](), [Makefile:139-145]()

## Next Steps

After successfully setting up the development environment:

1. **Review Build System** - See [Build System](#7.2) for details on Makefile targets and buildout recipes
2. **Configure Testing** - See [Testing Framework](#7.4) for running tests
3. **Set Up i18n** - See [Internationalization (i18n)](#7.8) for translation workflow
4. **Build Documentation** - See [Documentation Build System](#7.9) for building docs

Sources: [Makefile:1-146](), [buildout.cfg:1-20](), [tox.ini:1-45]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [classifiers.txt](classifiers.txt)
- [ez_setup.py](ez_setup.py)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [setup.py](setup.py)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the build system infrastructure used in pyhwp to manage dependencies, build packages, compile message catalogs, and prepare distributions. The build system integrates multiple tools including `zc.buildout`, `pip-tools`, Make, and setuptools to provide a reproducible development environment.

For information about the testing framework that integrates with the build system, see [Testing Framework](#7.4). For CI/CD automation, see [Continuous Integration](#7.6). For the release workflow, see [Release Process](#7.10).

---

## Build System Architecture

The pyhwp build system is composed of several interconnected tools, each serving a specific purpose in the development and distribution workflow.

```mermaid
graph TD
    subgraph "Bootstrap Layer"
        VENV["virtualenv<br/>Python 2.7"]
        BOOTSTRAP["make bootstrap"]
    end
    
    subgraph "Dependency Management"
        REQIN["requirements/*.in<br/>Abstract Dependencies"]
        PIPTOOLS["pip-tools<br/>pip-compile"]
        REQTXT["requirements/*.txt<br/>Locked Dependencies"]
        PIPSYNC["pip-sync<br/>Install Dependencies"]
    end
    
    subgraph "Build Configuration"
        BUILDOUT["buildout.cfg<br/>zc.buildout"]
        SETUPPY["setup.py<br/>setuptools + babel"]
        SETUPCFG["setup.cfg<br/>babel config"]
        MANIFEST["MANIFEST.in<br/>Package files"]
    end
    
    subgraph "Build Execution"
        MAKEFILE["Makefile<br/>Common tasks"]
        BUILD["python setup.py build<br/>Custom build class"]
        CATALOG["compile_catalog<br/>Message catalogs"]
        DIST["python setup.py sdist<br/>Source distribution"]
    end
    
    subgraph "Testing & Quality"
        TOX["tox.ini<br/>Multi-env testing"]
        TRAVIS[".travis.yml<br/>CI/CD"]
    end
    
    BOOTSTRAP --> VENV
    BOOTSTRAP --> PIPTOOLS
    BOOTSTRAP --> REQIN
    PIPTOOLS --> REQTXT
    REQIN --> REQTXT
    PIPSYNC --> REQTXT
    BOOTSTRAP --> BUILDOUT
    BUILDOUT --> SETUPPY
    MAKEFILE --> PIPTOOLS
    MAKEFILE --> BUILDOUT
    MAKEFILE --> BUILD
    SETUPPY --> CATALOG
    SETUPPY --> DIST
    BUILD --> CATALOG
    MANIFEST --> DIST
    TOX --> SETUPPY
    TRAVIS --> TOX
    TRAVIS --> BUILDOUT
```

**Sources:** [buildout.cfg](), [setup.py](), [Makefile](), [tox.ini](), [.travis.yml](), [requirements/dev.txt]()

---

## Buildout Configuration

The project uses `zc.buildout` to manage the development environment and download external tools. The configuration is minimal but essential for setting up command-line testing tools.

### buildout.cfg Structure

```mermaid
graph LR
    subgraph "buildout.cfg"
        BUILDOUT["[buildout]<br/>develop = ."]
        PYHWP["[pyhwp]<br/>zc.recipe.egg"]
        CLITEST["[clitest]<br/>hexagonit.recipe.download"]
    end
    
    subgraph "Output"
        BINPYHWP["bin/hwp5proc<br/>bin/hwp5odt<br/>bin/hwp5html<br/>etc."]
        BINCLI["bin/clitest<br/>CLI test tool"]
    end
    
    BUILDOUT --> PYHWP
    BUILDOUT --> CLITEST
    PYHWP --> BINPYHWP
    CLITEST --> BINCLI
```

The buildout configuration defines two parts:

| Part | Recipe | Purpose |
|------|--------|---------|
| `pyhwp` | `zc.recipe.egg` | Installs pyhwp package and generates console script entry points |
| `clitest` | `hexagonit.recipe.download` | Downloads clitest tool from GitHub for CLI testing |

The `clitest` part downloads a specific version (0.3.0) of the clitest tool and places it in the `bin/` directory with executable permissions [buildout.cfg:14-19]().

**Sources:** [buildout.cfg:1-20]()

---

## Dependency Management with pip-tools

The project uses `pip-tools` to maintain reproducible dependency specifications through a two-tier system of abstract requirements (`.in` files) and locked requirements (`.txt` files).

### Requirements File Structure

```mermaid
graph TD
    subgraph "Abstract Requirements (.in)"
        MAIN_IN["requirements.in<br/>cryptography<br/>lxml<br/>olefile"]
        TEST_IN["requirements/test.in<br/>coverage"]
        LINT_IN["requirements/lint.in<br/>flake8<br/>pyroma<br/>check-manifest"]
        DOCS_IN["requirements/docs.in<br/>sphinx<br/>babel"]
        DEV_IN["requirements/dev.in<br/>All domains"]
    end
    
    subgraph "Locked Requirements (.txt)"
        MAIN_TXT["requirements.txt<br/>Full dependency tree"]
        TEST_TXT["requirements/test.txt"]
        LINT_TXT["requirements/lint.txt"]
        DOCS_TXT["requirements/docs.txt"]
        DEV_TXT["requirements/dev.txt"]
    end
    
    MAIN_IN -->|"pip-compile"| MAIN_TXT
    TEST_IN -->|"pip-compile"| TEST_TXT
    LINT_IN -->|"pip-compile"| LINT_TXT
    DOCS_IN -->|"pip-compile"| DOCS_TXT
    DEV_IN -->|"pip-compile"| DEV_TXT
    
    MAIN_IN --> DEV_IN
    TEST_IN --> DEV_IN
    LINT_IN --> DEV_IN
    DOCS_IN --> DEV_IN
    
    DEV_TXT -->|"pip-sync"| INSTALL["Installed Packages"]
```

### Core Runtime Dependencies

The main runtime dependencies are minimal and security-conscious:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `cryptography` | `>=40.0.1` | CVE-2023-0286 fix; encryption support |
| `lxml` | `>=4.9.2` | CVE-2022-2309 fix; XML processing |
| `olefile` | `>=0.46` | OLE2 compound file parsing |

Platform conditionals exclude dependencies on Jython where native extensions are not available [requirements.txt:9-13]().

**Sources:** [requirements.in](), [requirements.txt:1-17](), [requirements/dev.txt:1-460]()

### Compilation Workflow

The Makefile defines targets that orchestrate the pip-tools workflow:

1. **pip-compile**: Generates locked `.txt` files from `.in` files
2. **pip-sync**: Installs exact versions from locked files

```mermaid
graph LR
    VENV[".venv/bin/activate"]
    COMPILE["pip-compile"]
    SYNC["pip-sync"]
    
    VENV --> COMPILE
    COMPILE --> SYNC
    
    subgraph "Makefile Targets"
        UPDATE["make update-requirements"]
        BOOTSTRAP["make bootstrap"]
    end
    
    UPDATE --> COMPILE
    UPDATE --> SYNC
    BOOTSTRAP --> UPDATE
```

The compilation process respects offline mode and custom package indexes through variables [Makefile:46-53]():

```
offline?=0
PIP_NO_INDEX:=--no-index  # if offline=1
FIND_LINKS?=
```

**Sources:** [Makefile:66-83](), [requirements/dev.in:1-16]()

---

## Make Targets

The Makefile provides a comprehensive set of targets for common development tasks, organized into functional groups.

### Development Workflow Targets

```mermaid
graph TD
    BOOTSTRAP["make bootstrap"]
    UPDATE["make update-requirements"]
    NOTEBOOK["make notebook"]
    TEST["make test"]
    REPORT["make test-report"]
    CLITEST["make clitest"]
    
    BOOTSTRAP -->|"Setup virtualenv<br/>Install pip-tools<br/>Run buildout"| UPDATE
    UPDATE -->|"Compile requirements<br/>Sync dependencies"| READY["Development Ready"]
    
    READY --> NOTEBOOK
    READY --> TEST
    TEST --> REPORT
    READY --> CLITEST
    
    subgraph "Test Execution"
        TEST -->|"tox -e py27,py38"| TOXRUN["Multi-env tests"]
        TOXRUN --> COVERAGE["Coverage data"]
    end
    
    subgraph "Coverage Reporting"
        REPORT -->|"coverage combine"| COMBINED["Combined coverage"]
        COMBINED -->|"coverage report<br/>coverage html<br/>coverage xml"| REPORTS["Reports"]
    end
```

| Target | Command | Purpose |
|--------|---------|---------|
| `bootstrap` | Creates virtualenv, installs pip-tools, runs buildout | Initial setup |
| `update-requirements` | Compiles and syncs all requirements files | Update dependencies |
| `test` | `tox --parallel 2 -e py27,py38` | Run tests in parallel |
| `test-report` | Combines coverage and generates reports | Coverage analysis |
| `clitest` | Runs CLI integration tests | Validate command-line tools |
| `notebook` | `jupyter notebook --notebook-dir=notebooks` | Start Jupyter |

**Sources:** [Makefile:59-146]()

### Internationalization Targets

The Makefile provides targets for the complete i18n workflow across five message domains:

```mermaid
graph LR
    EXTRACT["make extract-messages"]
    INIT["make init-catalog"]
    UPDATE["make update-catalog"]
    COMPILE["make compile-catalog"]
    
    subgraph "Message Domains"
        D1["hwp5proc"]
        D2["hwp5html"]
        D3["hwp5odt"]
        D4["hwp5txt"]
        D5["hwp5view"]
    end
    
    EXTRACT -->|"Generate .pot files"| D1
    EXTRACT --> D2
    EXTRACT --> D3
    EXTRACT --> D4
    EXTRACT --> D5
    
    D1 --> INIT
    D2 --> INIT
    D3 --> INIT
    D4 --> INIT
    D5 --> INIT
    
    INIT -->|"Create locale .po"| UPDATE
    UPDATE -->|"Update from .pot"| COMPILE
    COMPILE -->|"Generate .mo files"| MO["Binary catalogs"]
```

Each target operates on all five domains sequentially using `setup.py` commands:

- `extract-messages`: Extracts translatable strings to `.pot` files [Makefile:86-92]()
- `init-catalog`: Creates new locale catalogs [Makefile:94-100]()
- `update-catalog`: Updates existing catalogs from templates [Makefile:102-108]()
- `compile-catalog`: Compiles `.po` to binary `.mo` files [Makefile:110-116]()

**Sources:** [Makefile:86-116]()

### Special Targets

| Target | Command | Purpose |
|--------|---------|---------|
| `install-jython` | Downloads and installs Jython 2.7.1 | Enable Jython testing |
| `all` | Runs `update-requirements` and `install-jython` | Complete setup |

The `install-jython` target uses `jip` (Java package manager) to download the Jython installer and performs a silent installation to `parts/jython2.7/` [Makefile:139-145]().

**Sources:** [Makefile:1-146]()

---

## Custom Setup Commands

The `setup.py` file extends the standard setuptools `build` command to automatically compile message catalogs before building packages.

### Custom Build Class

```mermaid
graph TD
    BUILD_CMD["build command"]
    CUSTOM["Custom build class"]
    COMPILE["compile_catalog<br/>for each domain"]
    NORMAL["_build.run()<br/>Normal build"]
    
    BUILD_CMD --> CUSTOM
    CUSTOM --> COMPILE
    COMPILE -->|"hwp5proc"| C1["Compile .po → .mo"]
    COMPILE -->|"hwp5html"| C2["Compile .po → .mo"]
    COMPILE -->|"hwp5odt"| C3["Compile .po → .mo"]
    COMPILE -->|"hwp5txt"| C4["Compile .po → .mo"]
    COMPILE -->|"hwp5view"| C5["Compile .po → .mo"]
    
    C1 --> NORMAL
    C2 --> NORMAL
    C3 --> NORMAL
    C4 --> NORMAL
    C5 --> NORMAL
```

The custom `build` class [setup.py:90-116]() overrides `run()` to:

1. Iterate through five message domains: `hwp5proc`, `hwp5html`, `hwp5odt`, `hwp5txt`, `hwp5view`
2. Invoke `compile_catalog` command for each domain
3. Proceed with normal build operations

This ensures that message catalogs are always compiled during package building, making the `.mo` files available in the installed package [setup.py:162-171]().

**Sources:** [setup.py:90-116]()

### Package Configuration

The setup configuration defines several critical aspects:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `package_dir` | `{'': 'src'}` | Source code location |
| `packages` | 7 packages including subpackages | Package discovery |
| `package_data` | XSLT, RNG, locale files | Non-Python resources |
| `entry_points` | 6 console scripts | Command-line tools |
| `setup_requires` | `babel` | Build-time dependency |
| `install_requires` | From `requirements.in` | Runtime dependencies |
| `zip_safe` | `False` | Prevent zip installation |

The `entry_points` configuration defines all command-line tools [setup.py:180-189]():

```python
'console_scripts': [
    'hwp5spec=hwp5.binspec:main',
    'hwp5proc=hwp5.hwp5proc:main',
    'hwp5odt=hwp5.hwp5odt:main',
    'hwp5txt=hwp5.hwp5txt:main',
    'hwp5html=hwp5.hwp5html:main',
    'hwp5view=hwp5.hwp5view:main',
]
```

**Sources:** [setup.py:119-192]()

---

## Distribution Packaging

The `MANIFEST.in` file controls which files are included in source distributions, ensuring that documentation, tests, and build configurations are properly packaged or excluded.

### Manifest Structure

```mermaid
graph TD
    subgraph "Included Files"
        DOC["Documentation<br/>README, CHANGES<br/>COPYING, LICENSE"]
        BUILD["Build Config<br/>Makefile, buildout.cfg<br/>tox.ini, setup.cfg"]
        REQ["Requirements<br/>requirements.in<br/>requirements/*.txt"]
        SRC["Source Code<br/>src/hwp5/**"]
        LOCALE["Locale Files<br/>*.po, *.pot"]
    end
    
    subgraph "Excluded Directories"
        EX1["buildouts/"]
        EX2["docs/"]
        EX3["tests/"]
        EX4["oxt/"]
        EX5["samples/"]
        EX6["notebooks/"]
    end
    
    MANIFEST["MANIFEST.in"] --> DOC
    MANIFEST --> BUILD
    MANIFEST --> REQ
    MANIFEST --> SRC
    MANIFEST --> LOCALE
    
    MANIFEST -.exclude.-> EX1
    MANIFEST -.exclude.-> EX2
    MANIFEST -.exclude.-> EX3
    MANIFEST -.exclude.-> EX4
    MANIFEST -.exclude.-> EX5
    MANIFEST -.exclude.-> EX6
```

### Key Inclusion Rules

| Pattern | Purpose |
|---------|---------|
| `include README CHANGES COPYING LICENSE` | Top-level documentation |
| `include Makefile buildout.cfg tox.ini` | Build configuration |
| `include requirements.in requirements.txt` | Dependency specs |
| `include src/hwp5/xsl/*.xsl` | XSLT stylesheets |
| `recursive-include src/hwp5/locale *.po` | Translation files |
| `include src/hwp5/odf-relaxng/*.rng` | ODF validation schemas |

### Key Exclusion Rules

| Pattern | Purpose |
|---------|---------|
| `exclude notebooks` | Development notebooks |
| `exclude samples` | Test sample files |
| `prune docs` | Documentation source (built separately) |
| `prune tests` | Test suite (not needed in distribution) |
| `prune oxt` | LibreOffice extension (separate package) |
| `prune buildouts` | Build artifacts |

The exclusions keep the source distribution lean while ensuring all necessary files for building and using the package are included [MANIFEST.in:1-47]().

**Sources:** [MANIFEST.in:1-47]()

---

## Build Process Flow

The complete build process from a clean checkout to a distributable package follows this workflow:

```mermaid
graph TD
    CLONE["git clone"]
    BOOTSTRAP["make bootstrap"]
    VENV_CREATE["virtualenv .venv"]
    PIP_TOOLS["pip install pip-tools"]
    COMPILE_REQ["pip-compile requirements"]
    SYNC["pip-sync dev.txt"]
    BUILDOUT["buildout"]
    
    DEVELOP["Development Ready"]
    
    EXTRACT["extract-messages"]
    UPDATE_CAT["update-catalog"]
    COMPILE_CAT["compile-catalog"]
    
    BUILD["python setup.py build"]
    BUILD_CUSTOM["Custom build.run()"]
    COMPILE_AUTO["Auto compile catalogs"]
    NORMAL_BUILD["Normal build steps"]
    
    SDIST["python setup.py sdist"]
    WHEEL["python setup.py bdist_wheel"]
    
    DIST["dist/pyhwp-*.tar.gz<br/>dist/pyhwp-*.whl"]
    
    CLONE --> BOOTSTRAP
    BOOTSTRAP --> VENV_CREATE
    VENV_CREATE --> PIP_TOOLS
    PIP_TOOLS --> COMPILE_REQ
    COMPILE_REQ --> SYNC
    SYNC --> BUILDOUT
    BUILDOUT --> DEVELOP
    
    DEVELOP --> EXTRACT
    EXTRACT --> UPDATE_CAT
    UPDATE_CAT --> COMPILE_CAT
    COMPILE_CAT --> BUILD
    
    BUILD --> BUILD_CUSTOM
    BUILD_CUSTOM --> COMPILE_AUTO
    COMPILE_AUTO --> NORMAL_BUILD
    NORMAL_BUILD --> SDIST
    NORMAL_BUILD --> WHEEL
    
    SDIST --> DIST
    WHEEL --> DIST
```

### Bootstrap Process

1. **Create virtualenv**: Python 2.7 environment in `.venv/` or root directory
2. **Install pip-tools**: `pip install -U setuptools pip wheel pip-tools`
3. **Compile requirements**: Generate all `.txt` files from `.in` files
4. **Sync dependencies**: Install exact versions from `requirements/dev.txt`
5. **Run buildout**: Install pyhwp in development mode and download clitest

**Sources:** [Makefile:59-64]()

### Build Process

1. **Message extraction**: Extract translatable strings to `.pot` files (manual)
2. **Catalog update**: Update `.po` files from templates (manual)
3. **Catalog compilation**: Compile `.po` to `.mo` files (automatic in build)
4. **Build execution**: setuptools processes source code and resources
5. **Distribution creation**: Package as source distribution or wheel

The custom build class ensures message catalogs are always compiled [setup.py:90-116](), making the build process robust even if developers forget to run `make compile-catalog`.

**Sources:** [setup.py:90-116](), [Makefile:110-116]()

---

## Build Artifacts and Output

The build system generates several types of artifacts in predictable locations:

### Directory Structure

| Directory | Content | Gitignored |
|-----------|---------|------------|
| `.venv/` or `bin/`, `lib/` | Virtualenv and installed packages | Yes |
| `parts/` | Buildout parts (Jython, tox workdir) | Yes |
| `build/` | Intermediate build files | Yes |
| `dist/` | Distribution packages (`.tar.gz`, `.whl`) | Yes |
| `.eggs/`, `*.egg-info/` | Egg metadata | Yes |
| `src/hwp5/locale/*/LC_MESSAGES/*.mo` | Compiled message catalogs | Yes |
| `.tox/` | Tox test environments | Yes |
| `.coverage*` | Coverage data files | Yes |

The `.gitignore` file comprehensively lists all build artifacts [.gitignore:1-49]() to prevent accidental commits of generated files.

**Sources:** [.gitignore:1-49](), [buildout.cfg:1-20]()

---

## Integration with Other Systems

The build system integrates with several other development infrastructure components:

### Tox Integration

The `tox.ini` configuration references requirements files managed by pip-tools:

```
[testenv]
deps =
    -r{toxinidir}/requirements/test.txt
```

This ensures tox test environments use the same locked dependencies as the main development environment [tox.ini:5-7]().

### Travis CI Integration

The Travis CI configuration [.travis.yml]() relies on the build system for setup:

1. Install system packages: `libxml2-utils`, `xsltproc`
2. Install Python tools: `setuptools`, `pip`, `wheel`, `jip`, `zc.buildout`, `tox`
3. Run buildout: `buildout`
4. Execute tests: `tox`

This ensures the CI environment matches the local development environment [.travis.yml:37-49]().

**Sources:** [tox.ini:1-45](), [.travis.yml:1-54]()

---

## Utility Tools

### pyhwp-unpack

The project includes a utility tool for unpacking archives with an option to strip the top-level directory:

```mermaid
graph LR
    ARCHIVE["Archive File"]
    UNPACK["pyhwp-unpack"]
    TEMP["Temp Directory"]
    CHECK["Check Single Top-Level"]
    STRIP["Strip and Move"]
    DEST["Destination"]
    
    ARCHIVE --> UNPACK
    UNPACK --> TEMP
    TEMP --> CHECK
    CHECK -->|"strip_toplevel_dir=True"| STRIP
    STRIP --> DEST
```

This tool uses `setuptools.archive_util.unpack_archive()` internally and provides the `strip_toplevel_dir` functionality [tools/unpack/pyhwp_unpack.py:14-50]().

The tool is packaged separately with its own setup.py [tools/unpack/setup.py:1-7]() and provides the `pyhwp-unpack` console script.

**Sources:** [tools/unpack/pyhwp_unpack.py:1-51](), [tools/unpack/setup.py:1-7]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.travis.yml](.travis.yml)
- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [VERSION.txt](VERSION.txt)
- [requirements.in](requirements.in)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [tox.ini](tox.ini)

</details>



This document describes pyhwp's dependency management strategy, which uses **pip-tools** to maintain reproducible builds while supporting multiple Python versions (2.7, 3.5-3.8, PyPy, Jython 2.7). The system separates abstract dependency specifications (`.in` files) from locked concrete versions (`.txt` files) to ensure both flexibility and reproducibility.

For information about the broader build system, see [Build System](#7.2). For testing across multiple Python environments, see [Multi-Environment Testing with Tox](#7.4.4).

---

## Overview and Philosophy

The pyhwp project employs a **two-tier dependency specification system**:

1. **Abstract dependencies** (`.in` files) specify minimum version constraints and direct dependencies
2. **Locked dependencies** (`.txt` files) contain complete transitive dependency graphs with exact versions

This approach provides:
- **Reproducible builds** through exact version pinning in `.txt` files
- **Security updates** by specifying minimum versions addressing CVEs
- **Modular dependency sets** for different use cases (runtime, testing, documentation, linting)
- **Offline installation support** through `--no-index` and `--find-links` options

**Sources:** [Makefile:1-146](), [requirements.in:1-4]()

---

## Requirements File Structure

The project maintains five separate dependency domains, each with an abstract `.in` specification and a locked `.txt` output:

```mermaid
graph TD
    subgraph "Abstract Dependencies (.in)"
        REQS_IN["requirements.in<br/>Runtime core"]
        TEST_IN["requirements/test.in<br/>Testing tools"]
        LINT_IN["requirements/lint.in<br/>Code quality"]
        DOCS_IN["requirements/docs.in<br/>Documentation"]
        DEV_IN["requirements/dev.in<br/>Development tools"]
    end
    
    subgraph "Locked Dependencies (.txt)"
        REQS_TXT["requirements.txt<br/>Locked runtime"]
        TEST_TXT["requirements/test.txt<br/>Locked test"]
        LINT_TXT["requirements/lint.txt<br/>Locked lint"]
        DOCS_TXT["requirements/docs.txt<br/>Locked docs"]
        DEV_TXT["requirements/dev.txt<br/>Locked dev (all)"]
    end
    
    subgraph "Dependency Resolution"
        PIP_COMPILE["pip-compile<br/>Generate locks"]
        PIP_SYNC["pip-sync<br/>Install exact versions"]
    end
    
    REQS_IN --> PIP_COMPILE
    TEST_IN --> PIP_COMPILE
    LINT_IN --> PIP_COMPILE
    DOCS_IN --> PIP_COMPILE
    DEV_IN --> PIP_COMPILE
    
    PIP_COMPILE --> REQS_TXT
    PIP_COMPILE --> TEST_TXT
    PIP_COMPILE --> LINT_TXT
    PIP_COMPILE --> DOCS_TXT
    PIP_COMPILE --> DEV_TXT
    
    DEV_TXT --> PIP_SYNC
```

**Makefile Variables for Requirements Files:**

| Variable | Files Included | Purpose |
|----------|---------------|---------|
| `REQUIREMENTS_IN` | `requirements.in` | Runtime dependencies |
| `REQUIREMENTS_IN_TEST` | `requirements/test.in`, `requirements.in` | Testing + runtime |
| `REQUIREMENTS_IN_LINT` | `requirements/lint.in` | Linting tools only |
| `REQUIREMENTS_IN_DOCS` | `requirements/docs.in` | Documentation build |
| `REQUIREMENTS_IN_DEV` | All five `.in` files | Complete development environment |

**Sources:** [Makefile:7-44](), [requirements/dev.txt:1-460]()

---

## Dependency Locking Workflow

The project uses **pip-compile** to generate locked requirements files from abstract specifications. The workflow is automated through Makefile targets:

```mermaid
graph LR
    subgraph "Developer Actions"
        EDIT["Edit *.in files<br/>Change versions"]
        UPDATE["make update-requirements<br/>Regenerate locks"]
        SYNC["pip-sync dev.txt<br/>Install to venv"]
    end
    
    subgraph "Compilation Steps"
        COMPILE_RT["pip-compile<br/>requirements.in<br/>→ requirements.txt"]
        COMPILE_TEST["pip-compile<br/>test.in + requirements.in<br/>→ test.txt"]
        COMPILE_DEV["pip-compile<br/>All .in files<br/>→ dev.txt"]
    end
    
    EDIT --> UPDATE
    UPDATE --> COMPILE_RT
    UPDATE --> COMPILE_TEST
    UPDATE --> COMPILE_DEV
    COMPILE_RT --> SYNC
    COMPILE_TEST --> SYNC
    COMPILE_DEV --> SYNC
```

### Key Makefile Targets

**`make update-requirements`** ([Makefile:66-68]()):
```
update-requirements: $(REQUIREMENTS_FILES)
	$(VENV) pip-sync $(FIND_LINKS) $(PIP_NO_INDEX) requirements/dev.txt
```
Regenerates all `.txt` files and synchronizes the virtual environment to match `dev.txt`.

**`requirements.txt`** ([Makefile:70-71]()):
```
requirements.txt: $(REQUIREMENTS_IN)
	$(VENV)	pip-compile $(FIND_LINKS) $(PIP_NO_INDEX) $(pip-compile-options) -o $@ $^
```
Compiles runtime dependencies with transitive resolution.

**`requirements/dev.txt`** ([Makefile:82-83]()):
```
requirements/dev.txt: $(REQUIREMENTS_IN_DEV)
	$(VENV) pip-compile $(FIND_LINKS) $(PIP_NO_INDEX) $(pip-compile-options) -o $@ $^
```
Compiles complete development environment including all other dependency sets.

### Offline Support

The system supports offline builds through environment variables:
- `offline=1` sets `PIP_NO_INDEX=--no-index` ([Makefile:46-50]())
- `FIND_LINKS` specifies local package directories ([Makefile:52]())

**Sources:** [Makefile:46-83](), [requirements/dev.txt:1-6]()

---

## Runtime Dependencies

The core library requires three runtime dependencies, all with security-conscious minimum versions:

```mermaid
graph TD
    PYHWP["pyhwp package"]
    
    CRYPT["cryptography >= 40.0.1<br/>CVE-2023-0286"]
    LXML["lxml >= 4.9.2<br/>CVE-2022-2309"]
    OLE["olefile >= 0.43<br/>OLE2 parsing"]
    
    CRYPT_NOTE["RSA decryption<br/>DES3 encryption<br/>Password protection"]
    LXML_NOTE["XSLT processing<br/>XML validation<br/>Tree operations"]
    OLE_NOTE["OLE compound format<br/>Stream extraction"]
    
    PYHWP --> CRYPT
    PYHWP --> LXML
    PYHWP --> OLE
    
    CRYPT -.function.-> CRYPT_NOTE
    LXML -.function.-> LXML_NOTE
    OLE -.function.-> OLE_NOTE
    
    MARKER["platform_python_implementation != 'Jython'"]
    MARKER -.applies to.-> CRYPT
    MARKER -.applies to.-> LXML
    MARKER -.applies to.-> OLE
```

### Dependency Specifications

**[requirements.in:1-4]()**:
```
cryptography >= 40.0.1 ; platform_python_implementation != "Jython"
lxml >= 4.9.2 ; platform_python_implementation != "Jython"
olefile >= 0.43 ; platform_python_implementation != "Jython"
```

All three dependencies use **platform markers** to exclude them on Jython, which lacks native C extension support. Jython installations rely on pure-Python fallbacks.

**Locked Runtime Dependencies** ([requirements.txt:7-16]()):

| Package | Version | Purpose |
|---------|---------|---------|
| `cryptography` | 40.0.1 | Document password decryption, encryption handling |
| `lxml` | 4.9.2 | XML parsing, XSLT transformation |
| `olefile` | 0.44 | OLE compound file structure access |
| `cffi` | 1.12.2 | Foreign function interface (transitive, via cryptography) |
| `pycparser` | 2.19 | C parser (transitive, via cffi) |

**Sources:** [requirements.in:1-4](), [requirements.txt:1-17](), [CHANGES:7-8]()

---

## Development Dependencies

Development dependencies are organized into domain-specific files that compose into `dev.txt`:

### Test Dependencies

**[requirements/test.in:1-2]()**:
```
coverage >= 7.2.3
```

The test environment extends runtime dependencies with code coverage tools. In the locked file ([requirements/test.txt:1-19]()), this resolves to `coverage==7.2.3` plus all runtime dependencies.

### Documentation Dependencies

**[requirements/docs.in:1-7]()**:
```
alabaster >= 0.7.10
jinja2 >= 3.1.2
repoze.sphinx.autointerface
sphinx >= 1.5
sphinx-argparse >= 0.4.0
sphinx-intl
```

The documentation toolchain includes:
- **Sphinx** for documentation generation
- **sphinx-intl** for internationalization support
- **sphinx-argparse** for CLI documentation
- **alabaster** theme
- **Jinja2** templating (with security update to >= 3.1.2)

### Linting Dependencies

Inferred from [requirements/lint.txt:1-32]():
```
check-manifest
flake8
pyroma
```

Static analysis tools for code quality:
- `flake8` for PEP 8 style checking
- `pyroma` for package quality assessment
- `check-manifest` for distribution completeness

### Complete Development Environment

**[requirements/dev.in:1-15]()**:
```
argcomplete
babel >= 2.12.1
colorlog
jip >= 0.9.16
jupyter
lxml
notebook >= 6.5.4
pip-tools >= 6.13.0
requests >= 2.28.2
restview
tox >= 4.4.11
urllib3 >= 1.26.15
wheel >= 0.40.0
zc.buildout >= 3.0.1
zest.releaser
```

Notable development tools:
- **pip-tools >= 6.13.0**: The dependency locking system itself
- **tox >= 4.4.11**: Multi-environment testing (see [7.4.4](#7.4.4))
- **babel >= 2.12.1**: Internationalization message catalog management
- **jupyter** + **notebook >= 6.5.4**: Interactive development notebooks
- **zc.buildout >= 3.0.1**: Legacy buildout system support
- **zest.releaser**: Release automation tools

**Sources:** [requirements/dev.in:1-15](), [requirements/test.in:1-2](), [requirements/docs.in:1-7](), [requirements/lint.txt:1-32]()

---

## Security and Version Pinning

The project maintains **security-conscious minimum versions** that address known CVEs:

```mermaid
graph TD
    subgraph "CVE Timeline"
        CVE1["CVE-2023-0286<br/>OpenSSL X.400"]
        CVE2["CVE-2022-2309<br/>lxml entity expansion"]
        CVE3["CVE-2013-7458<br/>PyCrypto weak PRNG"]
        CVE4["CVE-2018-6594<br/>PyCrypto AESNI"]
    end
    
    subgraph "Dependency Updates"
        U1["cryptography >= 40.0.1<br/>0.1b16"]
        U2["lxml >= 4.9.2<br/>0.1b16"]
        U3["Remove PyCrypto<br/>Add cryptography<br/>0.1b11"]
    end
    
    CVE1 --> U1
    CVE2 --> U2
    CVE3 --> U3
    CVE4 --> U3
    
    subgraph "Other Security Updates"
        J1["jinja2 >= 3.1.2<br/>Multiple CVEs"]
        N1["notebook >= 6.5.4<br/>Security fixes"]
        U2_["urllib3 >= 1.26.15<br/>Security updates"]
        B1["babel >= 2.12.1<br/>Security updates"]
    end
```

### Security Update History

**Version 0.1b16** ([CHANGES:7-8]()):
- `cryptography >= 40.0.1` addresses CVE-2023-0286 (OpenSSL X.400 address processing)
- `lxml >= 4.9.2` addresses CVE-2022-2309 (entity expansion attacks)

**Version 0.1b11** ([CHANGES:43-45]()):
- Removed `PyCrypto` dependency entirely
- Added `cryptography` as replacement
- Addresses CVE-2013-7458 (weak PRNG) and CVE-2018-6594 (AESNI timing)

### Transitive Dependency Updates

Development dependencies also enforce security-conscious minimums:
- `jinja2 >= 3.1.2` in docs ([requirements/docs.in:2]())
- `notebook >= 6.5.4` in dev ([requirements/dev.in:7]())
- `urllib3 >= 1.26.15` in dev ([requirements/dev.in:12]())
- `babel >= 2.12.1` in dev ([requirements/dev.in:2]())

**Sources:** [CHANGES:7-8](), [CHANGES:43-45](), [requirements.in:1-4](), [requirements/dev.in:1-15]()

---

## Platform-Specific Dependencies

The project uses **environment markers** to handle platform differences:

```mermaid
graph TD
    subgraph "Platform Detection"
        MARKER["platform_python_implementation"]
        CPYTHON["CPython<br/>2.7, 3.5-3.8"]
        PYPY["PyPy<br/>PyPy, PyPy3"]
        JYTHON["Jython<br/>2.7"]
    end
    
    subgraph "Dependency Behavior"
        FULL["Full Dependencies<br/>cryptography<br/>lxml<br/>olefile"]
        PARTIAL["Pure Python Fallbacks<br/>No C extensions"]
    end
    
    MARKER --> CPYTHON
    MARKER --> PYPY
    MARKER --> JYTHON
    
    CPYTHON --> FULL
    PYPY --> FULL
    JYTHON --> PARTIAL
```

### Environment Marker Syntax

**[requirements.in:1-4]()**:
```
cryptography >= 40.0.1 ; platform_python_implementation != "Jython"
lxml >= 4.9.2 ; platform_python_implementation != "Jython"
olefile >= 0.43 ; platform_python_implementation != "Jython"
```

The marker `platform_python_implementation != "Jython"` ensures:
1. **CPython** and **PyPy** get compiled C extensions
2. **Jython** runs without these dependencies, using Java-based alternatives

This approach is documented in [CHANGES:55]() for version 0.1b10:
> Declare some dependencies with environment markers: olefile, lxml, pycrypto

### Tox Environment Handling

The `tox.ini` configuration defines platform-specific test environments:

**[tox.ini:3]()**:
```
envlist = docs,lint,py27,py35,py36,py37,py38,pypy,pypy3,jy27
```

**Jython-Specific Configuration** ([tox.ini:23-26]()):
```
[testenv:jy27]
basepython = {toxinidir}/parts/jython2.7/bin/jython
deps =
	-r{toxinidir}/requirements/test.txt
```

The Jython environment uses a custom interpreter path installed via the `make install-jython` target ([Makefile:139-145]()).

**Sources:** [requirements.in:1-4](), [tox.ini:3](), [tox.ini:23-26](), [Makefile:139-145]()

---

## Integration with Build System

Dependency management integrates tightly with the broader build infrastructure:

```mermaid
graph TD
    subgraph "Bootstrap Process"
        BOOT["make bootstrap"]
        VENV["virtualenv -p python2.7"]
        PIP["pip install pip-tools"]
        UPDATE["make update-requirements"]
        BUILDOUT["buildout"]
    end
    
    subgraph "CI/CD Pipeline"
        TRAVIS[".travis.yml"]
        TOX["tox envs"]
        INSTALL["pip install dependencies"]
    end
    
    subgraph "Dependency Files"
        IN_FILES["*.in files"]
        TXT_FILES["*.txt files"]
    end
    
    BOOT --> VENV
    VENV --> PIP
    PIP --> UPDATE
    UPDATE --> IN_FILES
    IN_FILES --> TXT_FILES
    TXT_FILES --> BUILDOUT
    
    TRAVIS --> INSTALL
    INSTALL --> TXT_FILES
    TXT_FILES --> TOX
```

### Bootstrap Workflow

**[Makefile:59-64]()**:
```
bootstrap:
	[ -e bin/activate ] || virtualenv -p python2.7 .
	$(VENV) pip install -U setuptools pip wheel pip-tools
	make update-requirements
	$(VENV) buildout
```

The bootstrap process:
1. Creates a Python 2.7 virtualenv
2. Upgrades `setuptools`, `pip`, `wheel`, and installs `pip-tools`
3. Runs `update-requirements` to generate all `.txt` files
4. Executes buildout for additional setup

### Travis CI Integration

**[.travis.yml:40-47]()**:
```
install:
  - pip install -U setuptools pip wheel jip
  - pip install -U zc.buildout tox coverage python-coveralls
  - buildout
  - tox --version
  - sort --version
  - env | sort
  - if [ "$TOXENV" == "jy27" ]; then make install-jython; fi
```

Travis CI installs dependencies separately from the locked files:
- Core tools (`setuptools`, `pip`, `wheel`, `jip`) are upgraded
- Testing infrastructure (`tox`, `coverage`) is installed fresh
- Buildout executes to set up the environment
- Jython is conditionally installed for the `jy27` environment

### Tox Integration

**[tox.ini:6-7]()**:
```
deps =
	-r{toxinidir}/requirements/test.txt
```

Each tox environment installs from the locked `requirements/test.txt`, ensuring consistent test environments across Python versions. The special environments override this:

- `[testenv:docs]` uses `requirements/docs.txt` ([tox.ini:31]())
- `[testenv:lint]` uses `requirements/lint.txt` ([tox.ini:40]())

**Sources:** [Makefile:59-64](), [.travis.yml:40-47](), [tox.ini:6-7](), [tox.ini:28-44]()

---

## Dependency Update Procedure

The recommended workflow for updating dependencies:

1. **Edit abstract specifications** (`.in` files):
   ```bash
   vim requirements.in  # Update minimum versions
   ```

2. **Regenerate locked files**:
   ```bash
   make update-requirements  # Runs pip-compile on all .in files
   ```

3. **Review changes**:
   ```bash
   git diff requirements/*.txt  # Check transitive updates
   ```

4. **Test across environments**:
   ```bash
   make test  # Runs tox on py27 and py38
   ```

5. **Document security updates** in `CHANGES` if applicable

### Example: Security Update

When addressing CVE-2023-0286 in version 0.1b16:

1. Updated [requirements.in:1](): `cryptography >= 40.0.1`
2. Ran `make update-requirements`
3. Verified [requirements.txt:9](): `cryptography==40.0.1`
4. Documented in [CHANGES:7](): `[CVE-2023-0286] Depends on cryptography >= 40.0.1`
5. Tested with `tox` across all Python versions

**Sources:** [Makefile:66-83](), [CHANGES:7-8](), [requirements.in:1]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the testing infrastructure used in the pyhwp project, including the test runner configuration, coverage collection, and continuous integration setup. The testing framework uses **tox** for multi-environment testing, **unittest** for unit tests, **clitest** for command-line interface testing, and **coverage** for code coverage analysis.

For detailed information about specific test types, see:
- Unit Testing - [7.4.1](#7.4.1)
- CLI Testing - [7.4.2](#7.4.2)
- XSLT Testing - [7.4.3](#7.4.3)
- Multi-Environment Testing with Tox - [7.4.4](#7.4.4)

For the continuous integration setup, see [7.6](#7.6).

## Testing Architecture Overview

```mermaid
graph TD
    DEV["Developer"]
    
    subgraph "Local Testing"
        MAKE_TEST["make test<br/>Makefile:123-125"]
        TOX["tox<br/>tox.ini"]
        
        subgraph "Test Environments"
            PY27["py27"]
            PY35["py35"]
            PY36["py36"]
            PY37["py37"]
            PY38["py38"]
            PYPY["pypy"]
            PYPY3["pypy3"]
            JY27["jy27<br/>Jython 2.7"]
        end
        
        subgraph "Test Execution"
            UNITTEST["unittest discover<br/>tests/"]
            CLITEST["clitest<br/>tests/cli_tests/"]
            COVERAGE["coverage run<br/>--parallel"]
        end
        
        MAKE_REPORT["make test-report<br/>Makefile:127-132"]
        
        subgraph "Coverage Reports"
            COMBINE["coverage combine"]
            REPORT["coverage report"]
            HTML["coverage html"]
            XML["coverage xml"]
        end
    end
    
    subgraph "Continuous Integration"
        TRAVIS[".travis.yml"]
        
        subgraph "CI Jobs"
            LINT["lint"]
            CI_PY27["py27"]
            CI_PY35["py35"]
            CI_PY36["py36"]
            CI_PY37["py37"]
            CI_PY38["py38"]
            CI_PYPY["pypy"]
            CI_PYPY3["pypy3"]
            CI_JY27["jy27"]
        end
        
        COVERALLS["coveralls<br/>Upload Coverage"]
    end
    
    DEV --> MAKE_TEST
    MAKE_TEST --> TOX
    
    TOX --> PY27
    TOX --> PY35
    TOX --> PY36
    TOX --> PY37
    TOX --> PY38
    TOX --> PYPY
    TOX --> PYPY3
    TOX --> JY27
    
    PY27 --> UNITTEST
    PY27 --> CLITEST
    PY27 --> COVERAGE
    
    PY38 --> UNITTEST
    PY38 --> CLITEST
    PY38 --> COVERAGE
    
    DEV --> MAKE_REPORT
    MAKE_REPORT --> COMBINE
    COMBINE --> REPORT
    COMBINE --> HTML
    COMBINE --> XML
    
    TRAVIS --> LINT
    TRAVIS --> CI_PY27
    TRAVIS --> CI_PY35
    TRAVIS --> CI_PY36
    TRAVIS --> CI_PY37
    TRAVIS --> CI_PY38
    TRAVIS --> CI_PYPY
    TRAVIS --> CI_PYPY3
    TRAVIS --> CI_JY27
    
    CI_PY27 --> COVERALLS
    CI_PY38 --> COVERALLS
```

**Sources:** [tox.ini:1-45](), [Makefile:123-132](), [.travis.yml:1-54]()

## Test Runner: Tox

The project uses **tox** as the primary test automation tool, enabling testing across multiple Python versions and environments. The tox configuration is defined in [tox.ini:1-45]().

### Environment Matrix

| Environment | Python Version | Base Python | Special Notes |
|-------------|---------------|-------------|---------------|
| `py27` | Python 2.7 | python2.7 | Legacy support |
| `py35` | Python 3.5 | python3.5 | Minimum Python 3.x |
| `py36` | Python 3.6 | python3.6 | |
| `py37` | Python 3.7 | python3.7 | |
| `py38` | Python 3.8 | python3.8 | Current primary version |
| `pypy` | PyPy 2.x | pypy | Alternative interpreter |
| `pypy3` | PyPy 3.x | pypy3 | Alternative interpreter |
| `jy27` | Jython 2.7 | `parts/jython2.7/bin/jython` | Java platform support |
| `docs` | Documentation | - | Sphinx documentation build |
| `lint` | Code quality | - | flake8, pyroma, check-manifest |

**Sources:** [tox.ini:3]()

### Tox Configuration Details

```mermaid
graph LR
    subgraph "tox.ini"
        ENVLIST["envlist<br/>tox.ini:3"]
        TESTENV["testenv<br/>tox.ini:5-18"]
        PYPY_ENV["testenv:pypy<br/>tox.ini:19-21"]
        JY27_ENV["testenv:jy27<br/>tox.ini:23-26"]
        DOCS_ENV["testenv:docs<br/>tox.ini:28-35"]
        LINT_ENV["testenv:lint<br/>tox.ini:37-44"]
    end
    
    subgraph "Test Execution"
        DEPS["deps<br/>requirements/test.txt"]
        CHANGEDIR["changedir<br/>envtmpdir"]
        SETENV["setenv<br/>COLUMNS=80"]
        CMD_UNITTEST["unittest discover"]
        CMD_CLITEST["clitest"]
        ALLOWLIST["allowlist_externals<br/>env, ln"]
    end
    
    ENVLIST --> TESTENV
    ENVLIST --> PYPY_ENV
    ENVLIST --> JY27_ENV
    ENVLIST --> DOCS_ENV
    ENVLIST --> LINT_ENV
    
    TESTENV --> DEPS
    TESTENV --> CHANGEDIR
    TESTENV --> SETENV
    TESTENV --> CMD_UNITTEST
    TESTENV --> CMD_CLITEST
    TESTENV --> ALLOWLIST
```

**Sources:** [tox.ini:5-18]()

#### Standard Test Environment

Each standard test environment executes the following commands in [tox.ini:11-14]():

1. **Coverage Collection with unittest**:
   ```bash
   coverage run --rcfile={toxinidir}/.coveragerc --parallel -m unittest discover {toxinidir}/tests
   ```
   - Uses parallel mode to avoid conflicts between concurrent test runs
   - Discovers tests in the `tests/` directory
   - References configuration from `.coveragerc`

2. **Symbolic Link Setup**:
   ```bash
   ln -sf {toxinidir}/samples
   ```
   - Creates symbolic link to sample HWP files for testing

3. **CLI Tests**:
   ```bash
   env LANG=C {toxinidir}/bin/clitest --prefix 3 {toxinidir}/tests/cli_tests/hwp5proc.txt ...
   ```
   - Forces `LANG=C` for consistent output
   - Tests CLI tools: `hwp5proc`, `hwp5odt`, `hwp5html`, `hwp5txt`
   - Uses `--prefix 3` for bash-style prompt detection

**Sources:** [tox.ini:11-17]()

#### Special Environments

**Jython Environment** ([tox.ini:23-26]()):
- Uses custom basepython path: `{toxinidir}/parts/jython2.7/bin/jython`
- Installed via [Makefile:139-145]() using the `jip` Java package manager
- Requires Java runtime environment

**Documentation Environment** ([tox.ini:28-35]()):
- Runs `make -C docs html latexpdf` to build documentation
- Uses dependencies from [requirements/docs.txt:1-76]()

**Lint Environment** ([tox.ini:37-44]()):
- Runs three code quality checks:
  - `check-manifest`: Validates MANIFEST.in completeness
  - `pyroma`: Rates package quality
  - `flake8 pyhwp`: Style checking

**Sources:** [tox.ini:23-44]()

## Test Dependencies

The test dependencies are managed through pip-tools and defined in [requirements/test.in:1-2]():

| Package | Version | Purpose |
|---------|---------|---------|
| `coverage` | >= 7.2.3 | Code coverage measurement |
| `cryptography` | == 40.0.1 | Runtime dependency (security fix) |
| `lxml` | == 4.9.2 | Runtime dependency (security fix) |
| `olefile` | == 0.46 | Runtime dependency (OLE parsing) |

The compiled dependencies are locked in [requirements/test.txt:1-19](), which includes transitive dependencies like `cffi` and `pycparser`.

**Sources:** [requirements/test.in:1-2](), [requirements/test.txt:1-19]()

## Code Coverage System

```mermaid
graph TD
    subgraph "Coverage Collection"
        RUN1["coverage run --parallel<br/>tox env: py27"]
        RUN2["coverage run --parallel<br/>tox env: py38"]
        RUN3["coverage run --parallel<br/>tox env: pypy"]
        
        COV1[".coverage.*.py27"]
        COV2[".coverage.*.py38"]
        COV3[".coverage.*.pypy"]
    end
    
    subgraph "Coverage Configuration"
        COVERAGERC[".coveragerc<br/>Configuration File"]
        SOURCE["source = hwp5, hwp5_tests"]
        PARALLEL["parallel = True"]
    end
    
    subgraph "Coverage Reporting"
        COMBINE["coverage combine<br/>.tox/*/tmp"]
        COMBINED[".coverage<br/>Combined Database"]
        
        REPORT["coverage report"]
        HTML["coverage html"]
        XML["coverage xml"]
        
        STDOUT["Terminal Output"]
        HTMLDIR["htmlcov/"]
        XMLFILE["coverage.xml"]
    end
    
    RUN1 --> COV1
    RUN2 --> COV2
    RUN3 --> COV3
    
    COVERAGERC --> SOURCE
    COVERAGERC --> PARALLEL
    
    COVERAGERC -.config.-> RUN1
    COVERAGERC -.config.-> RUN2
    
    COV1 --> COMBINE
    COV2 --> COMBINE
    COV3 --> COMBINE
    
    COMBINE --> COMBINED
    
    COMBINED --> REPORT
    COMBINED --> HTML
    COMBINED --> XML
    
    REPORT --> STDOUT
    HTML --> HTMLDIR
    XML --> XMLFILE
```

**Sources:** [tox.ini:12](), [Makefile:127-132]()

### Coverage Workflow

The coverage system uses **parallel mode** to handle concurrent test execution across multiple tox environments:

1. **Collection Phase**: Each tox environment runs `coverage run --parallel` which creates a separate `.coverage.*` file with a unique suffix.

2. **Combination Phase** ([Makefile:129]()):
   ```bash
   coverage combine .tox/*/tmp
   ```
   - Merges all `.coverage.*` files from tox temporary directories
   - Creates a unified `.coverage` database

3. **Reporting Phase** ([Makefile:130-132]()):
   - **Text Report**: `coverage report` - Summary statistics to stdout
   - **HTML Report**: `coverage html` - Interactive browser-based report in `htmlcov/`
   - **XML Report**: `coverage xml` - Machine-readable format for CI tools

**Sources:** [tox.ini:12](), [Makefile:127-132]()

### Ignored Coverage Artifacts

The following coverage-related files are excluded from version control ([.gitignore:8,44-45]()):

- `.coverage*` - Coverage databases (individual and combined)
- `coverage-original.xml` - Backup XML reports
- `coverage.xml` - CI XML reports

**Sources:** [.gitignore:8,44-45]()

## Running Tests Locally

### Using Make Targets

The [Makefile:123-136]() provides convenient targets for common test operations:

```bash
# Run tests across py27 and py38 in parallel
make test

# Generate coverage reports after test run
make test-report

# Run CLI tests only
make clitest
```

**Make test target** ([Makefile:123-125]()):
- Activates virtualenv
- Runs `tox --parallel 2 -e py27,py38`
- Tests two environments concurrently for faster feedback

**Make test-report target** ([Makefile:127-132]()):
- Combines coverage from all tox environments
- Generates text, HTML, and XML reports
- Useful after `make test` completes

**Make clitest target** ([Makefile:134-136]()):
- Runs CLI tests independently
- Forces `LANG=C` for consistent output
- Uses clitest with `--prefix 3` for test file parsing

**Sources:** [Makefile:123-136]()

### Direct Tox Commands

For more control, invoke tox directly:

```bash
# Test all environments sequentially
tox

# Test specific environments
tox -e py38,lint

# Test all environments in parallel (max 4 concurrent)
tox --parallel 4

# Recreate environments and test
tox -r

# List available environments
tox -l
```

**Sources:** [tox.ini:1-45]()

## CLI Testing Infrastructure

```mermaid
graph LR
    subgraph "clitest Setup"
        BUILDOUT["buildout.cfg:14-19"]
        RECIPE["hexagonit.recipe.download"]
        URL["github.com/aureliojargas/clitest<br/>version 0.3.0"]
        DEST["bin/clitest"]
    end
    
    subgraph "Test Files"
        PROC["tests/cli_tests/<br/>hwp5proc.txt"]
        ODT["tests/cli_tests/<br/>hwp5odt.txt"]
        HTML["tests/cli_tests/<br/>hwp5html.txt"]
        TXT["tests/cli_tests/<br/>hwp5txt.txt"]
    end
    
    subgraph "Execution"
        CLITEST_BIN["bin/clitest"]
        PREFIX["--prefix 3"]
        LANG["LANG=C"]
    end
    
    BUILDOUT --> RECIPE
    RECIPE --> URL
    URL --> DEST
    
    DEST --> CLITEST_BIN
    
    PROC --> CLITEST_BIN
    ODT --> CLITEST_BIN
    HTML --> CLITEST_BIN
    TXT --> CLITEST_BIN
    
    CLITEST_BIN --> PREFIX
    CLITEST_BIN --> LANG
```

**Sources:** [buildout.cfg:14-19](), [tox.ini:14](), [Makefile:134-136]()

### clitest Installation

The `clitest` utility is not installed via pip but downloaded directly from GitHub using buildout ([buildout.cfg:14-19]()):

```ini
[clitest]
recipe = hexagonit.recipe.download
url = https://raw.githubusercontent.com/aureliojargas/clitest/0.3.0/clitest
download-only = true
mode = 0700
destination = ${buildout:bin-directory}
```

This installs version **0.3.0** as an executable script in `bin/clitest`.

**Sources:** [buildout.cfg:14-19]()

### CLI Test Execution

CLI tests are executed in [tox.ini:14]() with specific settings:

- **Environment**: `LANG=C` forces ASCII locale for predictable output formatting
- **Prefix**: `--prefix 3` tells clitest to recognize bash-style prompts (3 characters: `$ `)
- **Test Files**: Four separate test suites for each command-line tool
  - `tests/cli_tests/hwp5proc.txt`
  - `tests/cli_tests/hwp5odt.txt`
  - `tests/cli_tests/hwp5html.txt`
  - `tests/cli_tests/hwp5txt.txt`

For more details on CLI test format and content, see [7.4.2](#7.4.2).

**Sources:** [tox.ini:14](), [Makefile:136]()

## Continuous Integration Setup

```mermaid
graph TD
    subgraph "Travis CI Configuration"
        TRAVIS[".travis.yml"]
        LANGUAGE["language: python"]
        MATRIX["Build Matrix"]
    end
    
    subgraph "Build Matrix"
        M_LINT["py38 + TOXENV=lint"]
        M_PY27["py27 + TOXENV=py27"]
        M_PY35["py35 + TOXENV=py35"]
        M_PY36["py36 + TOXENV=py36"]
        M_PY37["py37 + TOXENV=py37"]
        M_PY38["py38 + TOXENV=py38"]
        M_PYPY["pypy + TOXENV=pypy"]
        M_PYPY3["pypy3 + TOXENV=pypy3"]
        M_JY27["py27 + TOXENV=jy27"]
    end
    
    subgraph "Lifecycle Stages"
        BEFORE["before_install<br/>apt-get libxml2-utils xsltproc"]
        INSTALL["install<br/>pip, buildout, tox"]
        SCRIPT["script<br/>tox"]
        AFTER["after_success<br/>coverage combine, coveralls"]
    end
    
    TRAVIS --> MATRIX
    MATRIX --> M_LINT
    MATRIX --> M_PY27
    MATRIX --> M_PY35
    MATRIX --> M_PY36
    MATRIX --> M_PY37
    MATRIX --> M_PY38
    MATRIX --> M_PYPY
    MATRIX --> M_PYPY3
    MATRIX --> M_JY27
    
    M_PY27 --> BEFORE
    BEFORE --> INSTALL
    INSTALL --> SCRIPT
    SCRIPT --> AFTER
```

**Sources:** [.travis.yml:1-54]()

### Travis CI Build Matrix

The build matrix in [.travis.yml:6-36]() defines 9 distinct build jobs:

| Job | Python | TOXENV | Special Config |
|-----|--------|--------|---------------|
| Lint | 3.8 | `lint` | Code quality checks |
| Py27 | 2.7 | `py27` | Legacy Python support |
| Py35 | 3.5 | `py35` | Minimum Python 3 |
| Py36 | 3.6 | `py36` | |
| Py37 | 3.7 | `py37` | xenial dist, sudo |
| Py38 | 3.8 | `py38` | xenial dist, sudo |
| PyPy | pypy | `pypy` | Allow failure |
| PyPy3 | pypy3 | `pypy3` | Allow failure |
| Jython | 2.7 | `jy27` | Allow failure, custom install |

**Allow Failures** ([.travis.yml:30-36]()): PyPy and Jython jobs are marked as allowed failures due to compatibility issues, meaning the overall build will pass even if these fail.

**Sources:** [.travis.yml:6-36]()

### CI Lifecycle Stages

**before_install** ([.travis.yml:37-39]()):
```bash
sudo apt-get -qq update
sudo apt-get install -y libxml2-utils xsltproc
```
- Installs system dependencies required for XSLT testing
- `libxml2-utils` provides `xmllint` for XML validation
- `xsltproc` executes XSLT transformations

**install** ([.travis.yml:40-47]()):
```bash
pip install -U setuptools pip wheel jip
pip install -U zc.buildout tox coverage python-coveralls
buildout
tox --version
if [ "$TOXENV" == "jy27" ]; then make install-jython; fi
```
- Upgrades pip and setuptools
- Installs buildout and tox
- Runs buildout to set up project
- Conditionally installs Jython for `jy27` environment

**script** ([.travis.yml:48-49]()):
```bash
tox
```
- Runs tox with the environment specified by `$TOXENV`

**after_success** ([.travis.yml:50-53]()):
```bash
coverage combine .tox/*/tmp
coverage report
coveralls
```
- Combines coverage from all test runs
- Prints coverage summary
- Uploads coverage to Coveralls.io for badge generation

**Sources:** [.travis.yml:37-53]()

## Test Artifacts

The following test artifacts are generated during testing and excluded from version control:

| Artifact Pattern | Location | Purpose |
|-----------------|----------|---------|
| `.tox/` | Project root | Tox virtual environments |
| `.coverage*` | Project root | Coverage databases |
| `coverage.xml` | Project root | Coverage XML for CI |
| `coverage-original.xml` | Project root | Backup coverage XML |
| `htmlcov/` | Project root | HTML coverage report |
| `xsltcoverage.xml` | Project root | XSLT test coverage |
| `*.pyc` | Everywhere | Compiled Python bytecode |
| `*$py.class` | Everywhere | Jython compiled classes |

**Sources:** [.gitignore:1-48]()

## Development Workflow Integration

```mermaid
graph LR
    subgraph "Development Cycle"
        EDIT["Edit Code"]
        LOCAL["make test<br/>Local Testing"]
        COMMIT["git commit"]
        PUSH["git push"]
    end
    
    subgraph "Local Validation"
        TOX_LOCAL["tox -e py27,py38"]
        COVERAGE_LOCAL["make test-report"]
        LINT_LOCAL["tox -e lint"]
    end
    
    subgraph "CI Validation"
        TRAVIS_BUILD["Travis CI Build"]
        MATRIX_JOBS["9 Parallel Jobs"]
        COVERAGE_UPLOAD["Coveralls Upload"]
    end
    
    subgraph "Results"
        BUILD_STATUS["Build Status Badge"]
        COV_STATUS["Coverage Badge"]
        PYPI["PyPI Release"]
    end
    
    EDIT --> LOCAL
    LOCAL --> TOX_LOCAL
    TOX_LOCAL --> COVERAGE_LOCAL
    COVERAGE_LOCAL --> LINT_LOCAL
    LINT_LOCAL --> COMMIT
    COMMIT --> PUSH
    
    PUSH --> TRAVIS_BUILD
    TRAVIS_BUILD --> MATRIX_JOBS
    MATRIX_JOBS --> COVERAGE_UPLOAD
    
    COVERAGE_UPLOAD --> BUILD_STATUS
    COVERAGE_UPLOAD --> COV_STATUS
    BUILD_STATUS --> PYPI
```

**Sources:** [Makefile:123-136](), [.travis.yml:1-54](), [tox.ini:1-45]()

The testing framework integrates into the development workflow at multiple points:

1. **Pre-commit**: Developers run `make test` or `tox -e py27,py38` locally to catch issues early
2. **Pre-push**: Run `tox -e lint` to ensure code quality before pushing
3. **Post-push**: Travis CI automatically runs the full test matrix across all Python versions
4. **Post-test**: Coverage reports are generated and uploaded to Coveralls for monitoring

This multi-layered approach ensures code quality while providing fast feedback during development.

---

# Page: Unit Testing

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the unit testing infrastructure for the pyhwp project, including test organization, execution with `nose`/`unittest`, test discovery, and coverage reporting. Unit tests validate individual components such as binary models, XML models, storage layers, and compression handlers.

For CLI testing with `clitest`, see [CLI Testing](#7.4.2). For XSLT stylesheet testing, see [XSLT Testing](#7.4.3). For multi-environment testing across Python versions, see [Multi-Environment Testing with Tox](#7.4.4).

---

## Test Organization

### Directory Structure

The unit tests are organized in the `pyhwp-tests` directory, separate from the main source code in `pyhwp`. This separation maintains a clean boundary between implementation and test code.

```mermaid
graph TB
    subgraph "Repository Root"
        PYHWP["pyhwp/<br/>(Source Code)"]
        TESTS["pyhwp-tests/<br/>(Test Suite)"]
        SAMPLES["samples/<br/>(Test Data)"]
        ETC["etc/<br/>(Configuration)"]
    end
    
    subgraph "Test Directory Structure"
        HWP5_TESTS["hwp5_tests/<br/>(Unit Tests)"]
        HWP5_XSL_TESTS["hwp5_xsl_tests/<br/>(XSLT Tests)"]
    end
    
    subgraph "Test Configuration"
        TESTLOG["testlog.conf<br/>(Logging Config)"]
    end
    
    TESTS --> HWP5_TESTS
    TESTS --> HWP5_XSL_TESTS
    ETC --> TESTLOG
    
    HWP5_TESTS -.tests.-> PYHWP
    SAMPLES -.fixtures.-> HWP5_TESTS
    TESTLOG -.configures.-> HWP5_TESTS
```

**Test Directory Layout**

| Directory/File | Purpose |
|----------------|---------|
| `pyhwp-tests/hwp5_tests/` | Unit tests for hwp5 package components |
| `pyhwp-tests/hwp5_xsl_tests/` | XSLT stylesheet validation tests |
| `pyhwp-tests/hwp5_tests/fixtures/` | Test fixtures and expected outputs |
| `samples/` | Sample HWP files for testing |
| `etc/testlog.conf` | Logging configuration for tests |

Sources: [tox.ini.in:17](), [.gitignore:40-43]()

---

## Test Discovery and Execution

### Test Discovery Mechanism

The test suite uses `nosetests` for test discovery and execution. Tests follow the standard Python unittest discovery conventions:

- Test modules must match the pattern `test*.py`
- Test classes must inherit from `unittest.TestCase`
- Test methods must start with `test_`

The `nosetests` runner discovers all tests within the `pyhwp-tests` directory tree automatically.

```mermaid
graph LR
    subgraph "Test Discovery Flow"
        NOSE["nosetests<br/>Test Runner"]
        DISCOVER["Test Discovery<br/>test*.py pattern"]
        COLLECT["Test Collection<br/>TestCase classes<br/>test_* methods"]
        EXECUTE["Test Execution<br/>setUp → test → tearDown"]
    end
    
    subgraph "Test Sources"
        TESTDIR["pyhwp-tests/<br/>hwp5_tests/"]
        MODULES["test_binmodel.py<br/>test_xmlmodel.py<br/>test_storage.py<br/>etc."]
    end
    
    TESTDIR --> NOSE
    NOSE --> DISCOVER
    DISCOVER --> MODULES
    MODULES --> COLLECT
    COLLECT --> EXECUTE
```

Sources: [tox.ini.in:17]()

### Running Tests with Nose

The primary method for running unit tests is through `nosetests` with coverage integration:

```bash
# Run tests with coverage
coverage run -p --source=hwp5,hwp5_tests nosetests -v -w <workdir> pyhwp-tests \
    --logging-config=etc/testlog.conf \
    --with-xunit \
    --xunit-file=nosetests.xml
```

**Command-line Options Explained**

| Option | Purpose |
|--------|---------|
| `coverage run -p` | Run tests under coverage with parallel mode |
| `--source=hwp5,hwp5_tests` | Measure coverage for hwp5 and hwp5_tests modules |
| `-v` | Verbose output showing individual test names |
| `-w <workdir>` | Working directory for test execution |
| `--logging-config=etc/testlog.conf` | Configure logging behavior during tests |
| `--with-xunit` | Generate xUnit-compatible XML report |
| `--xunit-file=nosetests.xml` | Output file for xUnit report |

Sources: [tox.ini.in:17]()

### Running Tests with unittest

Tests can also be run directly with Python's built-in unittest discovery:

```bash
# Discover and run all tests
python -m unittest discover -s pyhwp-tests -p "test*.py" -v

# Run specific test module
python -m unittest hwp5_tests.test_binmodel

# Run specific test case
python -m unittest hwp5_tests.test_binmodel.TestBinaryModel

# Run specific test method
python -m unittest hwp5_tests.test_binmodel.TestBinaryModel.test_parse_record
```

Sources: [tox.ini.in:17]()

---

## Test Execution Flow

### Pre-Test Cleanup

Before running tests, the system performs cleanup operations to ensure a clean test environment:

```mermaid
graph TD
    START["Test Execution Start"]
    CLEANUP["cleanup-pyc.py<br/>Remove *.pyc files"]
    MKDIR["mkdir.py<br/>Create temp directory"]
    INSTALL["Install Dependencies<br/>nose, coverage"]
    RUNTESTS["Execute Test Suite<br/>nosetests"]
    COVERAGE["Generate Coverage Report<br/>coverage combine"]
    
    START --> CLEANUP
    CLEANUP --> MKDIR
    MKDIR --> INSTALL
    INSTALL --> RUNTESTS
    RUNTESTS --> COVERAGE
    
    subgraph "Cleanup Targets"
        PYC1["pyhwp/*.pyc"]
        PYC2["pyhwp_uno/*.pyc"]
        PYC3["unokit/*.pyc"]
    end
    
    CLEANUP -.removes.-> PYC1
    CLEANUP -.removes.-> PYC2
    CLEANUP -.removes.-> PYC3
```

Sources: [tox.ini.in:8-9]()

### Test Execution Workflow

The complete test execution workflow integrates multiple testing phases:

```mermaid
sequenceDiagram
    participant Tox as tox
    participant Env as Test Environment
    participant Cleanup as cleanup-pyc.py
    participant Nose as nosetests
    participant Cov as coverage
    participant CLI as test-cli.py
    participant XSL as xsltest
    
    Tox->>Env: Create virtualenv
    Tox->>Cleanup: Remove .pyc files
    Cleanup-->>Tox: Clean
    Tox->>Env: Install dependencies
    Tox->>Nose: Run unit tests
    Nose->>Cov: Track coverage
    Cov-->>Nose: .coverage data
    Nose-->>Tox: Test results + xUnit XML
    Tox->>CLI: Run CLI tests
    CLI-->>Tox: CLI test results
    Tox->>XSL: Run XSLT tests
    XSL-->>Tox: XSLT test results
    Tox->>Cov: Combine coverage
    Cov-->>Tox: coverage.xml
```

Sources: [tox.ini.in:8-20]()

---

## Code Coverage

### Coverage Configuration

The test suite uses the `coverage` tool to measure code coverage with the following configuration:

**Coverage Command Structure**
```bash
coverage run -p --source=hwp5,hwp5_tests nosetests ...
```

**Coverage Options**

| Option | Purpose |
|--------|---------|
| `-p` / `--parallel-mode` | Append machine name and process ID to coverage data file, enabling parallel test execution across tox environments |
| `--source=hwp5,hwp5_tests` | Limit coverage measurement to hwp5 package and hwp5_tests to avoid measuring third-party libraries |

Sources: [tox.ini.in:17]()

### Coverage Data Files

Coverage tracking generates multiple data files that must be combined for accurate reporting:

```mermaid
graph TB
    subgraph "Coverage Data Generation"
        PY27[".coverage.py27.hostname.pid"]
        PY35[".coverage.py35.hostname.pid"]
        PY38[".coverage.py38.hostname.pid"]
        PYPY[".coverage.pypy.hostname.pid"]
    end
    
    subgraph "Coverage Combine"
        COMBINE["coverage combine"]
        MERGED[".coverage<br/>(merged data)"]
    end
    
    subgraph "Coverage Reports"
        XML["coverage.xml<br/>(Cobertura format)"]
        HTML["htmlcov/<br/>(HTML report)"]
        TERM["Terminal Report<br/>(stdout)"]
    end
    
    PY27 --> COMBINE
    PY35 --> COMBINE
    PY38 --> COMBINE
    PYPY --> COMBINE
    COMBINE --> MERGED
    MERGED --> XML
    MERGED --> HTML
    MERGED --> TERM
```

Sources: [.gitignore:8,44-45](), [tox.ini.in:17]()

### Coverage Reports

The coverage data can be reported in multiple formats:

```bash
# Generate XML report (Cobertura format for CI)
coverage xml -o coverage.xml

# Generate HTML report for local viewing
coverage html -d htmlcov

# Print terminal report
coverage report

# Show missing lines for specific module
coverage report -m hwp5.binmodel
```

Sources: [.gitignore:44-45]()

---

## Test Structure and Patterns

### Standard Test Case Structure

Unit tests follow the standard `unittest.TestCase` structure with setup and teardown hooks:

```python
import unittest
from hwp5 import <module_under_test>

class TestComponentName(unittest.TestCase):
    """Test suite for ComponentName"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Initialize test data
        pass
    
    def tearDown(self):
        """Clean up after each test method"""
        # Release resources
        pass
    
    def test_specific_functionality(self):
        """Test specific aspect of component"""
        # Arrange
        # Act
        # Assert
        pass
```

### Test Naming Conventions

| Convention | Example | Purpose |
|------------|---------|---------|
| Test module | `test_binmodel.py` | Tests for `binmodel.py` |
| Test class | `TestBinaryModel` | Tests for `BinaryModel` class |
| Test method | `test_parse_record` | Tests `parse_record()` method |
| Test fixture | `fixtures/expected_output.xml` | Expected output for comparison |

---

## Testing Different Components

### Component Test Coverage

The unit test suite covers all major components of the pyhwp library:

```mermaid
graph TB
    subgraph "Core Components"
        BINMODEL["Binary Models<br/>binmodel, bintype"]
        XMLMODEL["XML Models<br/>xmlmodel, treeop"]
        STORAGE["Storage Layer<br/>storage, filestructure"]
        COMPRESS["Compression<br/>compressed.py"]
        DATAIO["Data I/O<br/>dataio"]
        RECORDS["Record Stream<br/>recordstream, tagids"]
    end
    
    subgraph "Test Modules"
        T_BIN["test_binmodel.py<br/>test_bintype.py"]
        T_XML["test_xmlmodel.py<br/>test_treeop.py"]
        T_STOR["test_storage.py<br/>test_filestructure.py"]
        T_COMP["test_compressed.py"]
        T_IO["test_dataio.py"]
        T_REC["test_recordstream.py<br/>test_tagids.py"]
    end
    
    T_BIN -.tests.-> BINMODEL
    T_XML -.tests.-> XMLMODEL
    T_STOR -.tests.-> STORAGE
    T_COMP -.tests.-> COMPRESS
    T_IO -.tests.-> DATAIO
    T_REC -.tests.-> RECORDS
```

Sources: [tox.ini.in:17]()

### Binary Model Testing

Tests for binary model parsing validate the correct interpretation of HWP binary structures. These tests typically:

- Load sample HWP data from fixtures
- Parse records using `binmodel` parsers
- Verify parsed fields match expected values
- Test edge cases and malformed data handling

**Example Test Pattern for Binary Models**
```python
def test_parse_para_header(self):
    """Test parsing of HWPTAG_PARA_HEADER record"""
    # Load binary data from fixture
    record_data = load_fixture('para_header.bin')
    
    # Parse using binmodel
    para_header = parse_para_header(record_data)
    
    # Verify parsed fields
    self.assertEqual(para_header.level, 2)
    self.assertEqual(para_header.seqno, 196)
    self.assertEqual(para_header.tagid, 66)
```

Sources: [samples/match-field-start-end.dat:1-23]()

### XML Model Testing

XML model tests verify the construction of XML trees from HWP structures and tree manipulation operations. These tests:

- Create XML trees from binary models
- Apply tree operations (`treeop` functions)
- Validate XML structure and content
- Test XSLT transformations (see [XSLT Testing](#7.4.3))

### Storage Layer Testing

Storage layer tests validate OLE compound document access and stream handling:

- Test opening HWP files (OLE format)
- Verify stream enumeration
- Test stream reading and decompression
- Validate error handling for corrupted files

### Compression Testing

Compression tests validate the zlib decompression with raw deflate format (wbits=-15):

**Compression Module Example**

The `compressed.py` module implements incremental decompression:

```python
class ZLibIncrementalDecoder(codecs.IncrementalDecoder):
    def __init__(self, errors='strict', wbits=15):
        # wbits=-15 for raw deflate without gzip header
```

Tests verify:
- Correct decompression of compressed streams
- Incremental decompression behavior
- Handling of already-decompressed data (fallback case)
- Buffer size handling

Sources: [src/hwp5/compressed.py:29-43,46-79]()

---

## Test Fixtures and Sample Data

### Fixture Organization

Test fixtures provide known inputs and expected outputs for deterministic testing:

```mermaid
graph TB
    subgraph "Fixture Types"
        SAMPLES["samples/<br/>Real HWP files<br/>Organized by SHA1"]
        FIXTURES["hwp5_tests/fixtures/<br/>Expected outputs"]
        BINDATA["Binary test data<br/>.dat, .bin files"]
        XMLDATA["XML expected output<br/>.xml files"]
    end
    
    subgraph "Test Usage"
        TESTS["Unit Tests"]
    end
    
    SAMPLES -.input.-> TESTS
    FIXTURES -.expected.-> TESTS
    BINDATA --> FIXTURES
    XMLDATA --> FIXTURES
```

Sources: [samples/match-field-start-end.dat:1](), [tox.ini.in:19]()

### Sample Data Format

Test sample files like `match-field-start-end.dat` contain serialized Python objects representing expected record structures:

**Example Record Structure**
```python
{
    'level': 2,
    'seqno': 196,
    'tagid': 66,
    'tagname': 'HWPTAG_PARA_HEADER',
    'payload': b'...',
    'size': 22
}
```

These fixtures enable precise validation of record parsing against known-good data.

Sources: [samples/match-field-start-end.dat:1-23]()

### Fixture Preparation

XSLT test fixtures are prepared using a dedicated script:

```bash
python misc/prepare-hwp5-xsl-fixtures.py \
    --fixtures-dir=pyhwp-tests/hwp5_tests/fixtures \
    --out-dir=<tempdir>/hwp5_xsl_fixtures
```

This generates intermediate XML files from sample HWP documents for XSLT transformation testing.

Sources: [tox.ini.in:19]()

---

## Logging Configuration

### Test Logging

Tests use a dedicated logging configuration to control output verbosity and capture diagnostic information:

**Logging Configuration File**: `etc/testlog.conf`

The `--logging-config` option passed to `nosetests` loads this configuration:

```bash
nosetests --logging-config=etc/testlog.conf
```

This allows:
- Controlled log output during test execution
- Debugging failing tests without modifying code
- Separation of test output from application logs
- Consistent logging behavior across test runs

Sources: [tox.ini.in:17]()

---

## xUnit XML Output

### Test Result Reporting

The test suite generates xUnit-compatible XML reports for integration with CI systems:

```bash
nosetests --with-xunit --xunit-file=nosetests.xml
```

**xUnit Report Structure**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="nosetests" tests="..." errors="..." failures="..." skip="...">
  <testcase classname="hwp5_tests.test_binmodel.TestBinaryModel" 
            name="test_parse_record" 
            time="0.003">
  </testcase>
  <!-- ... more test cases ... -->
</testsuite>
```

The xUnit XML format enables:
- Integration with Travis CI (see [Continuous Integration](#7.6))
- Test result visualization in CI dashboards
- Historical test trend analysis
- Failure reporting and notifications

Sources: [tox.ini.in:17]()

---

## Best Practices

### Writing Effective Unit Tests

**Test Isolation**
- Each test should be independent and not rely on other tests
- Use `setUp()` and `tearDown()` for per-test initialization/cleanup
- Avoid shared mutable state between tests

**Test Clarity**
- Use descriptive test method names: `test_parse_compressed_para_text`
- Include docstrings explaining what is being tested
- Follow Arrange-Act-Assert pattern

**Fixture Management**
- Store reusable test data in fixtures directory
- Use small, focused fixtures rather than large files when possible
- Document fixture format and purpose

**Coverage Goals**
- Aim for high coverage of core parsing logic
- Test edge cases and error conditions
- Don't test third-party library functionality

### Running Tests During Development

```bash
# Quick test run (single environment)
python -m unittest discover -s pyhwp-tests

# Test with coverage
coverage run -m unittest discover -s pyhwp-tests
coverage report -m

# Test specific module during development
python -m unittest hwp5_tests.test_compressed -v

# Test single test case for debugging
python -m unittest hwp5_tests.test_compressed.TestDecompress.test_wbits -v
```

---

## Integration with Build System

### Buildout Integration

The buildout configuration includes test runner setup:

```ini
[buildout]
develop = .
parts =
    pyhwp
    clitest
```

This ensures test dependencies are available in the development environment.

Sources: [buildout.cfg:1-5]()

### Tox Integration

Unit tests are executed as part of the tox testing pipeline across multiple Python environments. See [Multi-Environment Testing with Tox](#7.4.4) for complete tox configuration details.

```bash
# Run unit tests across all Python versions
tox

# Run unit tests for specific environment
tox -e py38

# Run unit tests with coverage
tox -e py38 -- coverage report
```

Sources: [tox.ini.in:1-21]()

---

# Page: CLI Testing

# CLI Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [misc/test-cli.in](misc/test-cli.in)
- [misc/test-cli.py](misc/test-cli.py)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document covers the command-line interface (CLI) testing infrastructure in pyhwp. CLI testing validates the behavior of user-facing command-line tools such as `hwp5proc`, `hwp5odt`, `hwp5html`, and `hwp5txt` through automated shell-based test execution.

For information about testing other components, see:
- Unit testing of Python modules: [7.4.1](#7.4.1)
- XSLT stylesheet testing: [7.4.3](#7.4.3)
- Multi-environment test orchestration: [7.4.4](#7.4.4)

## CLI Testing Architecture

The CLI testing system uses the `clitest` utility to execute shell-based test scenarios defined in `hwp5_cli_tests.sh`. This approach validates the end-to-end behavior of command-line tools as users would interact with them.

```mermaid
graph TB
    subgraph "Test Orchestration"
        TOX["tox testenv"]
        TOXINI["tox.ini.in:18"]
    end
    
    subgraph "Test Execution Wrapper"
        TESTCLIPY["misc/test-cli.py"]
        SHCHECK["Check /bin/sh exists"]
        SYSTEMCALL["os.system()"]
    end
    
    subgraph "Test Definition"
        TESTSUITE["pyhwp-tests/hwp5_cli_tests.sh"]
        TESTCASES["Shell Test Cases"]
    end
    
    subgraph "CLI Testing Tool"
        CLITEST["clitest tool<br/>v0.3.0"]
        SHELLEXEC["Execute Commands"]
        VALIDATE["Validate Output"]
    end
    
    subgraph "Command-Line Tools Under Test"
        HWP5PROC["hwp5proc"]
        HWP5ODT["hwp5odt"]
        HWP5HTML["hwp5html"]
        HWP5TXT["hwp5txt"]
        OTHER["Other CLI Tools"]
    end
    
    TOX --> TOXINI
    TOXINI --> TESTCLIPY
    TESTCLIPY --> SHCHECK
    SHCHECK -->|"exists"| SYSTEMCALL
    SHCHECK -->|"missing"| SKIP["Skip Tests"]
    SYSTEMCALL --> TESTSUITE
    TESTSUITE --> CLITEST
    CLITEST --> SHELLEXEC
    SHELLEXEC --> HWP5PROC
    SHELLEXEC --> HWP5ODT
    SHELLEXEC --> HWP5HTML
    SHELLEXEC --> HWP5TXT
    SHELLEXEC --> OTHER
    SHELLEXEC --> VALIDATE
```

**Diagram: CLI Testing Execution Flow**

Sources: [tox.ini.in:18](), [misc/test-cli.py:1-31](), [buildout.cfg:14-19]()

## The clitest Tool

The pyhwp project uses `clitest` by Aurelio Jargas for CLI testing. This lightweight tool executes commands embedded in shell scripts and validates their output against expected results.

### clitest Integration

The `clitest` executable is downloaded and installed during buildout configuration:

| Component | Details |
|-----------|---------|
| **Tool** | clitest by aureliojargas |
| **Version** | 0.3.0 |
| **Source** | https://raw.githubusercontent.com/aureliojargas/clitest/0.3.0/clitest |
| **Installation Method** | hexagonit.recipe.download via buildout |
| **Destination** | `${buildout:bin-directory}` |
| **Permissions** | 0700 (executable) |
| **Download Mode** | download-only (single file) |

The buildout configuration specifies:

```
[clitest]
recipe = hexagonit.recipe.download
url = https://raw.githubusercontent.com/aureliojargas/clitest/0.3.0/clitest
download-only = true
mode = 0700
destination = ${buildout:bin-directory}
```

This ensures the `clitest` tool is available in the buildout bin directory for test execution.

Sources: [buildout.cfg:14-19]()

## Test Suite Structure

### Test Definition File

CLI test cases are defined in `pyhwp-tests/hwp5_cli_tests.sh`. This shell script contains executable test scenarios that validate command-line tool behavior through actual invocations.

### Test Case Format

The `clitest` tool interprets special comment markers in shell scripts to define test cases:
- Commands to execute
- Expected output patterns
- Exit code validation
- Error message matching

Tests validate:
- Command syntax and argument parsing
- Output format correctness
- Error handling and error messages
- File I/O operations
- Format conversion accuracy
- Metadata extraction

### Commands Under Test

The test suite validates all major command-line tools:

| Tool | Primary Functions Tested |
|------|--------------------------|
| **hwp5proc** | Metadata extraction, stream operations, record parsing |
| **hwp5odt** | ODT/FODT conversion, style handling |
| **hwp5html** | HTML/XHTML generation, CSS output |
| **hwp5txt** | Plain text extraction |

Sources: [misc/test-cli.in:1-4](), [misc/test-cli.py:17-19]()

## Test Execution

### Python Wrapper Script

The `misc/test-cli.py` script provides platform-aware test execution:

```mermaid
graph TB
    START["test-cli.py main()"]
    LOGGING["logging.basicConfig(level=INFO)"]
    CHECKSH["os.path.exists('/bin/sh')"]
    SKIPTEST["Log warning<br/>Skip tests<br/>Return 0"]
    BUILDCMD["cmd = ['/bin/sh', shscript]"]
    EXECUTE["os.system(cmd)"]
    CHECKRET["ret == 0?"]
    SUCCESS["Return 0"]
    FAILURE["Raise SystemExit(-1)"]
    
    START --> LOGGING
    LOGGING --> CHECKSH
    CHECKSH -->|"Not Found"| SKIPTEST
    CHECKSH -->|"Found"| BUILDCMD
    BUILDCMD --> EXECUTE
    EXECUTE --> CHECKRET
    CHECKRET -->|"Yes"| SUCCESS
    CHECKRET -->|"No"| FAILURE
```

**Diagram: test-cli.py Execution Logic**

Key implementation details:

**Platform Compatibility Check:**
```python
if not os.path.exists('/bin/sh'):
    logger.warning('/bin/sh: not-found')
    logger.warning('skipping test-cli')
    return 0
```

This gracefully handles platforms without POSIX shell support (e.g., Windows).

**Test Script Location:**
```python
d = 'pyhwp-tests'
shscript = os.path.join(d, 'hwp5_cli_tests.sh')
```

**Shell Invocation:**
```python
cmd = ['/bin/sh', shscript]
cmd = ' '.join(cmd)
ret = os.system(cmd)
```

**Exit Code Handling:**
```python
if ret != 0:
    raise SystemExit(-1)
```

Sources: [misc/test-cli.py:1-31]()

### Buildout Script Template

The buildout system generates a wrapper script `misc/test-cli.in` that:
- Sets `PATH` to include buildout bin directory (where `clitest` is installed)
- Sources the test suite shell script

```
#!/bin/sh
PATH=${buildout:bin-directory}:$PATH
. ${buildout:directory}/pyhwp-tests/hwp5_cli_tests.sh
```

This ensures the test environment has access to both the `clitest` tool and the pyhwp command-line utilities.

Sources: [misc/test-cli.in:1-4]()

## Integration with Tox

### Tox Configuration

CLI tests execute as part of the tox test suite for each Python environment:

```
[testenv]
commands=
    ...
    {envpython} {toxinidir}/misc/test-cli.py
    ...
```

This placement in the tox command sequence ensures:
1. CLI tests run after unit tests complete
2. All dependencies are installed (`nose`, `coverage`, etc.)
3. The Python environment is properly configured
4. Tests execute in an isolated temporary directory

### Execution Order

```mermaid
graph LR
    CLEANUP["cleanup-pyc.py"]
    MKDIR["mkdir.py"]
    INSTALLDEPS["Install Dependencies"]
    UNITTEST["Unit Tests<br/>nosetests"]
    CLITEST["CLI Tests<br/>test-cli.py"]
    XSLTTEST["XSLT Tests<br/>xsltest"]
    
    CLEANUP --> MKDIR
    MKDIR --> INSTALLDEPS
    INSTALLDEPS --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> XSLTTEST
```

**Diagram: Tox Command Execution Sequence**

Sources: [tox.ini.in:1-21]()

## Development Workflow

### Running CLI Tests Manually

Developers can execute CLI tests independently:

**Option 1: Direct Python Execution**
```bash
python misc/test-cli.py
```

**Option 2: Through Buildout Script**
```bash
./bin/test-cli
```

**Option 3: Via Tox (Recommended)**
```bash
tox -e py38
```

### Test Output

The test execution provides:
- **Info-level logging** of test invocation
- **Exit code reporting** (0 for success, non-zero for failure)
- **Platform warnings** when `/bin/sh` is unavailable
- **Command output** from the shell script execution

Logging configuration in `test-cli.py`:

```python
logger = logging.getLogger('test-cli')
logging.basicConfig(level=logging.INFO)
```

Log messages during execution:
- `logger.info('running: %s', cmd)` - Command being executed
- `logger.info('exit with %d', ret)` - Exit code
- `logger.warning('/bin/sh: not-found')` - Platform compatibility warning

Sources: [misc/test-cli.py:1-31]()

## Platform Support

### Supported Platforms

CLI tests execute on POSIX-compliant platforms:
- Linux distributions
- macOS
- BSD variants
- Other Unix-like systems with `/bin/sh`

### Unsupported Platforms

Windows and other platforms without `/bin/sh` skip CLI tests:
- Tests log a warning but don't fail the build
- Exit code 0 allows tox to continue
- Other test types (unit, XSLT) still execute

This design ensures cross-platform compatibility while maintaining comprehensive testing on POSIX systems.

Sources: [misc/test-cli.py:12-15]()

## Continuous Integration

### Travis CI Integration

CLI tests execute automatically on Travis CI for each:
- Python version in the build matrix
- Commit and pull request
- Branch push

The `.travis.yml` configuration invokes tox, which includes CLI tests in its test suite. Since Travis CI provides Linux environments, `/bin/sh` is available and tests execute normally.

### Test Result Reporting

CLI test results contribute to the overall tox exit code:
- **Success (exit 0)**: All CLI commands behave as expected
- **Failure (exit -1)**: At least one CLI test failed or returned unexpected output

This ensures CI builds fail if command-line tool behavior regresses.

Sources: [tox.ini.in:18](), [misc/test-cli.py:24-26]()

## Summary

The CLI testing infrastructure provides:

| Feature | Implementation |
|---------|----------------|
| **Test Tool** | clitest v0.3.0 |
| **Test Definition** | pyhwp-tests/hwp5_cli_tests.sh |
| **Wrapper Script** | misc/test-cli.py |
| **Integration** | Tox testenv command |
| **Platform Support** | POSIX-compliant systems |
| **CI Execution** | Automatic via Travis CI |

This architecture ensures command-line tools maintain correct behavior across supported Python versions and platforms, validating the user-facing interface that most pyhwp users interact with.

---

# Page: XSLT Testing

# XSLT Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the XSLT stylesheet testing infrastructure in pyhwp. XSLT tests validate the correctness of XSLT transformations used to convert HWP documents to OpenDocument (ODT) and HTML formats. For information about the XSLT stylesheets themselves, see [XSLT Stylesheets](#5.1). For information about external XSLT tool integration, see [External Tool Integration](#5.3).

The XSLT testing system validates transformations by:
- Converting sample HWP files to XML format
- Applying XSLT stylesheets to the XML
- Comparing results against expected outputs
- Measuring transformation coverage

---

## XSLT Test Architecture

The XSLT testing system consists of custom tooling, fixture generation, and integration with multiple XSLT processors.

```mermaid
graph TD
    subgraph "Test Input Sources"
        SAMPLES["Sample HWP Files<br/>samples/*.hwp"]
        FIXTURES_DIR["Test Fixtures<br/>pyhwp-tests/hwp5_tests/fixtures"]
        XSL_TESTS["XSL Test Suite<br/>pyhwp-tests/hwp5_xsl_tests"]
    end
    
    subgraph "Fixture Preparation"
        PREP_SCRIPT["prepare-hwp5-xsl-fixtures.py"]
        HWP5PROC["hwp5proc xml"]
        XML_FIXTURES["Generated XML Fixtures<br/>*.xml files"]
    end
    
    subgraph "XSLT Test Execution"
        XSLTEST["xsltest Tool<br/>tools/xsltest"]
        STYLESHEETS["XSLT Stylesheets<br/>pyhwp/hwp5/xsl/"]
        XSLTPROC["xsltproc<br/>External Processor"]
    end
    
    subgraph "Coverage Analysis"
        XALAN["Xalan-J 2.7.2<br/>Java XSLT Processor"]
        JXML_COV["jxml-cov-test<br/>Coverage Tool"]
        COV_REPORT["Coverage Report<br/>xsltcoverage.xml"]
    end
    
    subgraph "Test Results"
        GENERATED["Generated Output"]
        EXPECTED["Expected Output"]
        COMPARISON["Test Pass/Fail"]
    end
    
    SAMPLES --> PREP_SCRIPT
    FIXTURES_DIR --> PREP_SCRIPT
    PREP_SCRIPT --> HWP5PROC
    HWP5PROC --> XML_FIXTURES
    
    XML_FIXTURES --> XSLTEST
    XSL_TESTS --> XSLTEST
    STYLESHEETS --> XSLTEST
    XSLTEST --> XSLTPROC
    
    XSLTEST --> GENERATED
    XSL_TESTS --> EXPECTED
    GENERATED --> COMPARISON
    EXPECTED --> COMPARISON
    
    STYLESHEETS --> JXML_COV
    XML_FIXTURES --> JXML_COV
    JXML_COV --> XALAN
    XALAN --> COV_REPORT
```

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:35-47]()

---

## xsltest Tool

The `xsltest` tool is a custom test runner specifically designed for validating XSLT transformations in the pyhwp project.

### xsltest Command-Line Interface

The `xsltest` tool is invoked with the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--styles-dir` | Directory containing XSLT stylesheets | `pyhwp/hwp5/xsl` |
| `--import-dir` | Directory with generated XML fixtures | `tmp/hwp5_xsl_fixtures` |
| `--gen-dir` | Directory for generated test outputs | `tmp/hwp5_xsl_tests` |
| Test directory | Path to test suite definitions | `pyhwp-tests/hwp5_xsl_tests` |

### xsltest Integration Points

```mermaid
graph LR
    subgraph "Build Configuration"
        DEVELOPER_CFG["buildouts/developer.cfg<br/>xsltest part"]
        BUILDOUT["Buildout System"]
    end
    
    subgraph "Test Execution Contexts"
        TOX["tox.ini.in<br/>testenv commands"]
        TEST_XSL["bin/test-xsl<br/>Script"]
        TEST_COV["bin/test-xsl-cov<br/>Coverage Script"]
    end
    
    subgraph "xsltest Package"
        XSLTEST_TOOL["tools/xsltest/<br/>Python package"]
        ENTRY_POINT["console_scripts<br/>entry point"]
    end
    
    DEVELOPER_CFG --> BUILDOUT
    BUILDOUT --> XSLTEST_TOOL
    XSLTEST_TOOL --> ENTRY_POINT
    
    ENTRY_POINT --> TOX
    ENTRY_POINT --> TEST_XSL
    ENTRY_POINT --> TEST_COV
```

**Sources:** [buildouts/developer.cfg:16,78-80](), [tox.ini.in:20](), [buildouts/tester.cfg:59]()

---

## Fixture Preparation

XSLT test fixtures are XML representations of sample HWP documents, generated by the `prepare-hwp5-xsl-fixtures.py` script.

### Fixture Generation Workflow

```mermaid
graph TD
    START["Test Execution Starts"]
    PREP["prepare-hwp5-xsl-fixtures.py"]
    
    FIXTURES_IN["--fixtures-dir<br/>pyhwp-tests/hwp5_tests/fixtures"]
    OUT_DIR["--out-dir<br/>envtmpdir/hwp5_xsl_fixtures"]
    
    ITERATE["Iterate Sample HWP Files"]
    CONVERT["hwp5proc xml sample.hwp"]
    XML_OUT["sample.hwp.xml"]
    
    COPY["Copy to Output Directory"]
    READY["Fixtures Ready"]
    
    START --> PREP
    FIXTURES_IN --> PREP
    PREP --> OUT_DIR
    PREP --> ITERATE
    ITERATE --> CONVERT
    CONVERT --> XML_OUT
    XML_OUT --> COPY
    COPY --> OUT_DIR
    OUT_DIR --> READY
    READY --> XSLTEST["xsltest Execution"]
```

The fixture preparation step occurs before `xsltest` execution in the test pipeline:

1. **Source Fixtures**: Located in `pyhwp-tests/hwp5_tests/fixtures`, these are sample HWP files used across all tests
2. **XML Conversion**: `hwp5proc xml` command converts each HWP file to XML format
3. **Temporary Storage**: Generated XML files are placed in `envtmpdir/hwp5_xsl_fixtures` for test isolation
4. **Import to xsltest**: The `--import-dir` parameter references these fixtures during test execution

**Sources:** [tox.ini.in:19](), [buildouts/tester.cfg:58]()

---

## Test Execution in tox

XSLT tests are integrated into the tox multi-environment testing workflow.

### tox Test Pipeline

The XSLT testing occurs as the final stage in the tox test pipeline, after unit tests and CLI tests:

```mermaid
graph TD
    TOX_START["tox testenv"]
    
    CLEANUP["cleanup-pyc.py<br/>Remove compiled files"]
    MKDIR["Create envtmpdir"]
    DEPS["Install Dependencies<br/>wheel, nose, coverage"]
    
    UNIT["Unit Tests<br/>nosetests with coverage"]
    CLI["CLI Tests<br/>test-cli.py"]
    
    PREP_XSL["prepare-hwp5-xsl-fixtures.py<br/>Generate XML fixtures"]
    XSLTEST_RUN["xsltest<br/>Run XSLT tests"]
    
    TOX_END["Test Suite Complete"]
    
    TOX_START --> CLEANUP
    CLEANUP --> MKDIR
    MKDIR --> DEPS
    DEPS --> UNIT
    UNIT --> CLI
    CLI --> PREP_XSL
    PREP_XSL --> XSLTEST_RUN
    XSLTEST_RUN --> TOX_END
```

### tox Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `{toxinidir}` | Root project directory | `/path/to/pyhwp` |
| `{envtmpdir}` | Environment-specific temp dir | `parts/tox/py27/tmp` |
| `{envpython}` | Python interpreter for env | `parts/tox/py27/bin/python` |

**Sources:** [tox.ini.in:8-20]()

---

## XSLT Stylesheets Under Test

The XSLT tests validate transformations defined in the `pyhwp/hwp5/xsl` directory.

### Stylesheet Organization

```mermaid
graph TD
    XSL_DIR["pyhwp/hwp5/xsl/"]
    
    subgraph "OpenDocument Conversion"
        ODT_CONTENT["odt-content.xsl<br/>Document content"]
        ODT_STYLES["odt-styles.xsl<br/>Document styles"]
        ODT_COMMON["odt-*.xsl<br/>Common utilities"]
    end
    
    subgraph "HTML Conversion"
        HWP5CSS["hwp5css.xsl<br/>CSS generation"]
        HTML_XSLT["html-*.xsl<br/>HTML output"]
    end
    
    subgraph "Test Suite"
        XSL_TESTS["pyhwp-tests/hwp5_xsl_tests/<br/>Test definitions"]
        EXPECTED["Expected outputs<br/>per stylesheet"]
    end
    
    XSL_DIR --> ODT_CONTENT
    XSL_DIR --> ODT_STYLES
    XSL_DIR --> ODT_COMMON
    XSL_DIR --> HWP5CSS
    XSL_DIR --> HTML_XSLT
    
    ODT_CONTENT --> XSL_TESTS
    ODT_STYLES --> XSL_TESTS
    HWP5CSS --> XSL_TESTS
    XSL_TESTS --> EXPECTED
```

The `--styles-dir` parameter passed to `xsltest` points to the XSLT stylesheet directory, allowing the test runner to locate and apply transformations.

**Sources:** [tox.ini.in:20](), [buildouts/developer.cfg:38]()

---

## Sample HWP Files for Testing

XSLT tests use a variety of sample HWP files to validate transformation behavior across different document structures.

### Sample File Examples

The provided sample files demonstrate various HWP document features:

| Sample File | Purpose | Key Features |
|-------------|---------|--------------|
| `shaperect.hwp` | Shape with rectangle | GIF image, embedded BIN data |
| `shapecontainer-2.hwp` | Shape container | Nested shapes, complex layout |
| `shapepict-scaled.hwp` | Scaled picture | Image scaling, positioning |
| `aligns.hwp` | Text alignment | Left, center, right, justify |
| `issue30.hwp` | Regression test | Specific bug reproduction |
| `linespacing.hwp` | Line spacing | Paragraph formatting |

### Sample File Structure

Each sample HWP file follows the OLE compound document structure:

```mermaid
graph TD
    HWP["*.hwp File<br/>OLE Compound"]
    
    ROOT["Root Entry"]
    FILEHEADER["FileHeader<br/>Stream"]
    DOCINFO["DocInfo<br/>Stream"]
    BODYTEXT["BodyText<br/>Stream"]
    BINDATA["BinData/<br/>Directory"]
    
    SECTION["Section0<br/>Compressed stream"]
    BIN_FILES["BIN*.jpg<br/>Embedded images"]
    
    HWP --> ROOT
    ROOT --> FILEHEADER
    ROOT --> DOCINFO
    ROOT --> BODYTEXT
    ROOT --> BINDATA
    
    BODYTEXT --> SECTION
    BINDATA --> BIN_FILES
```

**Sources:** [samples/shaperect.hwp](), [samples/shapecontainer-2.hwp](), [samples/shapepict-scaled.hwp](), [samples/aligns.hwp](), [samples/issue30.hwp](), [samples/linespacing.hwp]()

---

## XSLT Coverage Analysis

XSLT test coverage is measured using Xalan-J with the jxml-cov-test tool.

### Coverage Collection Setup

```mermaid
graph LR
    subgraph "Coverage Infrastructure"
        XALAN_CFG["buildouts/components/<br/>xalan-j-2.7.2.cfg"]
        XALAN_DOWNLOAD["Download Xalan-J<br/>xalan-j_2_7_2-bin-2jars.tar.gz"]
        XALAN_JARS["Xalan JAR Files<br/>xalan.jar, xercesImpl.jar,<br/>serializer.jar, xml-apis.jar"]
    end
    
    subgraph "Coverage Execution"
        TEST_XSL_COV["bin/test-xsl-cov<br/>Coverage script"]
        JXML_COV["jxml-cov-test<br/>Coverage tool"]
        CLASSPATH["CLASSPATH with<br/>Xalan JARs"]
    end
    
    subgraph "Coverage Output"
        COV_XML["xsltcoverage.xml<br/>Coverage report"]
    end
    
    XALAN_CFG --> XALAN_DOWNLOAD
    XALAN_DOWNLOAD --> XALAN_JARS
    XALAN_JARS --> CLASSPATH
    
    CLASSPATH --> JXML_COV
    TEST_XSL_COV --> JXML_COV
    JXML_COV --> COV_XML
```

### Coverage Script Configuration

The `test-xsl-cov` script is generated by buildout with the following configuration:

```
CLASSPATH=${xalan-j-2.7.2:jars} ${jxml:location}/bin/jxml-cov-test $*
```

This script:
1. Sets `CLASSPATH` to include Xalan-J JARs
2. Invokes `jxml-cov-test` with Xalan as the XSLT processor
3. Generates coverage data in `xsltcoverage.xml` format

**Sources:** [buildouts/developer.cfg:41-47](), [buildouts/components/xalan-j-2.7.2.cfg:1-17](), [.gitignore:43]()

---

## Test Script Generation

The buildout system generates test execution scripts using templates.

### test-xsl Script

The `test-xsl` script is generated from a template:

```mermaid
graph TD
    INPUT["misc/test-xsl.in<br/>Template file"]
    RECIPE["collective.recipe.template"]
    OUTPUT["bin/test-xsl<br/>Executable script"]
    
    PARAMS["Substitution Parameters:<br/>buildout:directory<br/>buildout:bin-directory"]
    
    INPUT --> RECIPE
    PARAMS --> RECIPE
    RECIPE --> OUTPUT
    OUTPUT --> EXEC["Execute XSLT Tests"]
```

The generated script orchestrates:
- Fixture preparation
- XSLT test execution
- Result validation

**Sources:** [buildouts/developer.cfg:35-39]()

---

## Directory Structure for XSLT Tests

XSLT tests require specific directory organization for fixtures, outputs, and test definitions.

### XSLT Test Directory Layout

```mermaid
graph TD
    ROOT["Project Root"]
    
    subgraph "Source Directories"
        PYHWP["pyhwp/hwp5/xsl/<br/>XSLT stylesheets"]
        TESTS["pyhwp-tests/hwp5_xsl_tests/<br/>Test definitions"]
        FIXTURES["pyhwp-tests/hwp5_tests/fixtures/<br/>Sample HWP files"]
    end
    
    subgraph "Generated Directories (envtmpdir)"
        XML_FIX["hwp5_xsl_fixtures/<br/>Generated XML fixtures"]
        GEN_OUT["hwp5_xsl_tests/<br/>Generated outputs"]
    end
    
    subgraph "Build Artifacts"
        BIN["bin/<br/>xsltest, test-xsl, test-xsl-cov"]
        PARTS["parts/<br/>Downloaded tools"]
    end
    
    ROOT --> PYHWP
    ROOT --> TESTS
    ROOT --> FIXTURES
    ROOT --> XML_FIX
    ROOT --> GEN_OUT
    ROOT --> BIN
    ROOT --> PARTS
```

**Directory Purposes:**

- `pyhwp/hwp5/xsl/`: Source XSLT stylesheets to be tested (referenced by `--styles-dir`)
- `pyhwp-tests/hwp5_xsl_tests/`: Test suite definitions and expected outputs
- `pyhwp-tests/hwp5_tests/fixtures/`: Sample HWP files shared across test types
- `envtmpdir/hwp5_xsl_fixtures/`: Temporary XML fixtures generated per test run
- `envtmpdir/hwp5_xsl_tests/`: Generated transformation outputs for comparison

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:78-80]()

---

## Expected Output Management

XSLT tests compare generated transformation outputs against expected results stored in the test suite.

### Expected Output Update

The `expected-output-update` script regenerates expected outputs when XSLT transformations are intentionally modified:

```mermaid
graph TD
    UPDATE_START["expected-output-update"]
    FIND_SAMPLES["Find all samples/*.hwp"]
    PARALLEL["GNU parallel execution"]
    
    WORKER["expected-output-update-worker"]
    
    subgraph "Per-Sample Processing"
        HWP5PROC_XML["hwp5proc xml → formatted.xml"]
        HWP5ODT["hwp5odt → .odt.d/ directory"]
        HWP5HTML["hwp5html → .html.d/ directory"]
        
        UNZIP["Unzip ODT package"]
        FORMAT["xmllint --format"]
        C14N["xmllint --c14n<br/>Canonicalization"]
    end
    
    UPDATE_START --> FIND_SAMPLES
    FIND_SAMPLES --> PARALLEL
    PARALLEL --> WORKER
    
    WORKER --> HWP5PROC_XML
    WORKER --> HWP5ODT
    WORKER --> HWP5HTML
    
    HWP5ODT --> UNZIP
    HWP5HTML --> FORMAT
    HWP5PROC_XML --> C14N
    C14N --> FORMAT
```

This workflow ensures that:
1. XML outputs are canonicalized and formatted consistently
2. ODT packages are extracted for inspection
3. HTML outputs are formatted for readable diffs

**Sources:** [buildouts/developer.cfg:258-337]()

---

## Integration with Mass Testing

XSLT tests complement the mass testing infrastructure for validation across many sample files.

### Mass Testing Workflow

```mermaid
graph LR
    subgraph "Sample Collection"
        SAMPLES_LOCAL["samples.local/<br/>Organized by SHA1"]
        BLOB_DIR["blob/<br/>Deduplicated files"]
    end
    
    subgraph "Mass Test Execution"
        MASSTEST["bin/masstest"]
        MASSTEST_WORKER["bin/masstest-worker"]
        PARALLEL_EXEC["GNU parallel"]
    end
    
    subgraph "Test Operations"
        HWP5PROC_XML["hwp5proc xml"]
        XMLLINT["xmllint --format"]
        VALIDATION["XML validation"]
    end
    
    subgraph "Results"
        FAILED["parts/masstest/failed/<br/>Failed samples"]
        ERRORS["parts/masstest/errors/<br/>Error logs"]
        SUCCESS["Success: Remove from failed/"]
    end
    
    SAMPLES_LOCAL --> MASSTEST
    MASSTEST --> PARALLEL_EXEC
    PARALLEL_EXEC --> MASSTEST_WORKER
    
    MASSTEST_WORKER --> HWP5PROC_XML
    HWP5PROC_XML --> XMLLINT
    XMLLINT --> VALIDATION
    
    VALIDATION -->|Fail| FAILED
    VALIDATION -->|Fail| ERRORS
    VALIDATION -->|Pass| SUCCESS
```

The mass testing system validates that:
- All sample HWP files can be converted to valid XML
- XML output is well-formed (validated by `xmllint`)
- Regressions are detected across the entire sample corpus

**Sources:** [buildouts/developer.cfg:148-227]()

---

## clitest Integration

The `clitest` tool is downloaded and used for command-line interface testing, which complements XSLT testing.

### clitest Setup

```mermaid
graph LR
    BUILDOUT_CFG["buildout.cfg"]
    
    RECIPE["hexagonit.recipe.download"]
    DOWNLOAD["Download from GitHub<br/>aureliojargas/clitest/0.3.0"]
    
    DEST["bin/clitest<br/>Executable (mode 0700)"]
    
    CLI_TESTS["misc/test-cli.py<br/>CLI test execution"]
    
    BUILDOUT_CFG --> RECIPE
    RECIPE --> DOWNLOAD
    DOWNLOAD --> DEST
    DEST --> CLI_TESTS
```

The `clitest` tool enables testing of command-line tool behavior, including:
- `hwp5proc` subcommands
- `hwp5odt` conversion options
- `hwp5html` output validation

**Sources:** [buildout.cfg:14-19](), [tox.ini.in:18]()

---

## Test Execution Commands

Summary of commands for running XSLT tests in different contexts.

### Direct Execution

| Command | Purpose | Context |
|---------|---------|---------|
| `bin/xsltest --styles-dir=pyhwp/hwp5/xsl ...` | Run XSLT tests directly | Development |
| `bin/test-xsl` | Run XSLT tests (with setup) | Development |
| `bin/test-xsl-cov` | Run with coverage collection | Development |
| `tox` | Run all tests including XSLT | CI/Local |
| `bin/masstest` | Mass test across all samples | Validation |

### tox Environment Execution

Within a tox environment, XSLT tests are executed as:

```
python misc/prepare-hwp5-xsl-fixtures.py \
  --fixtures-dir=pyhwp-tests/hwp5_tests/fixtures \
  --out-dir=<envtmpdir>/hwp5_xsl_fixtures

bin/xsltest \
  --styles-dir=pyhwp/hwp5/xsl \
  --import-dir=<envtmpdir>/hwp5_xsl_fixtures \
  --gen-dir=<envtmpdir>/hwp5_xsl_tests \
  pyhwp-tests/hwp5_xsl_tests
```

**Sources:** [tox.ini.in:19-20](), [buildouts/developer.cfg:35-47](), [buildouts/tester.cfg:58-59]()

---

# Page: Multi-Environment Testing with Tox

# Multi-Environment Testing with Tox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the tox-based multi-environment testing infrastructure in pyhwp, which enables automated testing across multiple Python interpreters (CPython 2.7, 3.5-3.8, PyPy, PyPy3, and Jython 2.7). For information about individual test types, see [Unit Testing](#7.4.1), [CLI Testing](#7.4.2), and [XSLT Testing](#7.4.3). For CI automation details, see [Continuous Integration](#7.6).

The tox system orchestrates test execution across different Python versions, manages isolated virtual environments, collects coverage data, and validates code quality through linting and documentation builds.

Sources: [tox.ini:1-45](), [.travis.yml:1-54]()

---

## Tox Configuration Structure

The pyhwp project uses tox 4.4.11+ to manage multi-environment testing. The configuration defines environment groups for different purposes: testing across Python versions, documentation builds, and code quality checks.

```mermaid
graph TD
    TOX["tox.ini<br/>min_version=4.4.11"]
    
    subgraph "Test Environments"
        PY27["py27<br/>Python 2.7"]
        PY35["py35<br/>Python 3.5"]
        PY36["py36<br/>Python 3.6"]
        PY37["py37<br/>Python 3.7"]
        PY38["py38<br/>Python 3.8"]
        PYPY["pypy<br/>PyPy 2.x"]
        PYPY3["pypy3<br/>PyPy 3.x"]
        JY27["jy27<br/>Jython 2.7"]
    end
    
    subgraph "Special Environments"
        DOCS["docs<br/>Documentation Build"]
        LINT["lint<br/>Code Quality"]
    end
    
    subgraph "Dependencies"
        TEST_DEPS["requirements/test.txt<br/>coverage>=7.2.3"]
        DOCS_DEPS["requirements/docs.txt<br/>sphinx>=3.0"]
        LINT_DEPS["requirements/lint.txt<br/>flake8, pyroma"]
    end
    
    TOX --> PY27
    TOX --> PY35
    TOX --> PY36
    TOX --> PY37
    TOX --> PY38
    TOX --> PYPY
    TOX --> PYPY3
    TOX --> JY27
    TOX --> DOCS
    TOX --> LINT
    
    PY27 -.-> TEST_DEPS
    PY35 -.-> TEST_DEPS
    PY36 -.-> TEST_DEPS
    PY37 -.-> TEST_DEPS
    PY38 -.-> TEST_DEPS
    PYPY -.-> TEST_DEPS
    PYPY3 -.-> TEST_DEPS
    JY27 -.-> TEST_DEPS
    DOCS -.-> DOCS_DEPS
    LINT -.-> LINT_DEPS
```

**Tox Environment Matrix**

Sources: [tox.ini:1-45](), [requirements/test.txt:1-19](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32]()

---

## Environment Configuration

### Standard Test Environments

All Python test environments follow the same execution pattern defined in the `[testenv]` section:

| Configuration | Value |
|---------------|-------|
| Working Directory | `{envtmpdir}` |
| Dependencies | `requirements/test.txt` |
| Environment Variables | `COLUMNS=80` |
| Test Commands | unittest discover + clitest |

The standard test environments execute two test suites:

1. **Unit Tests**: `coverage run --rcfile={toxinidir}/.coveragerc --parallel -m unittest discover {toxinidir}/tests`
2. **CLI Tests**: `env LANG=C {toxinidir}/bin/clitest --prefix 3 {toxinidir}/tests/cli_tests/*.txt`

Sources: [tox.ini:5-17]()

### PyPy Environments

The PyPy environments (`pypy` and `pypy3`) use identical configuration to standard CPython environments but run on PyPy interpreters:

```mermaid
graph LR
    PYPY["[testenv:pypy]"]
    PYPY3_IMPLICIT["pypy3<br/>uses default config"]
    TEST_TXT["requirements/test.txt"]
    
    PYPY --> TEST_TXT
    PYPY3_IMPLICIT -.default.-> TEST_TXT
```

**PyPy Test Environment Configuration**

Sources: [tox.ini:19-21]()

### Jython Environment

The Jython 2.7 environment requires special configuration because Jython must be installed separately:

```mermaid
graph TD
    JY27_ENV["[testenv:jy27]"]
    BASEPYTHON["basepython<br/>{toxinidir}/parts/jython2.7/bin/jython"]
    JYTHON_INSTALL["Makefile: install-jython<br/>jip + java -jar installer"]
    JYTHON_BIN["/parts/jython2.7/bin/jython"]
    
    JY27_ENV --> BASEPYTHON
    BASEPYTHON -.requires.-> JYTHON_BIN
    JYTHON_INSTALL --> JYTHON_BIN
```

**Jython Installation and Configuration**

The Jython interpreter is installed via the Makefile target `install-jython`, which:
1. Downloads jython-installer-2.7.1.jar using jip
2. Runs the installer in silent mode: `java -jar jython-installer-2.7.1.jar -s -d $(PWD)/parts/jython2.7`

Sources: [tox.ini:23-26](), [Makefile:139-145]()

---

## Test Execution Workflow

The test execution workflow in tox follows a multi-stage process for each environment:

```mermaid
graph TD
    START["tox invocation"]
    ENV_CREATE["Create virtual environment<br/>python -m venv"]
    INSTALL_DEPS["Install dependencies<br/>pip install -r requirements/test.txt"]
    CHANGE_DIR["Change to {envtmpdir}"]
    SYMLINK["Create samples symlink<br/>ln -sf {toxinidir}/samples"]
    
    subgraph "Test Execution"
        UNITTEST["coverage run --parallel<br/>-m unittest discover<br/>{toxinidir}/tests"]
        CLITEST["env LANG=C clitest<br/>--prefix 3<br/>cli_tests/*.txt"]
    end
    
    COVERAGE_FILE[".coverage.{envname}<br/>in {envtmpdir}"]
    
    START --> ENV_CREATE
    ENV_CREATE --> INSTALL_DEPS
    INSTALL_DEPS --> CHANGE_DIR
    CHANGE_DIR --> SYMLINK
    SYMLINK --> UNITTEST
    UNITTEST --> CLITEST
    CLITEST --> COVERAGE_FILE
```

**Test Execution Pipeline per Environment**

### Key Execution Details

**Working Directory**: Tests run in `{envtmpdir}` (temporary directory created by tox) rather than the project root. This ensures test isolation and prevents pollution of the source tree.

**Sample Symlink**: The command `ln -sf {toxinidir}/samples` creates a symlink to the samples directory, allowing tests to access sample HWP files without copying them to each environment.

**Environment Variables**: `COLUMNS=80` is set to ensure consistent terminal width for CLI output tests.

**Coverage Parallel Mode**: The `--parallel` flag with coverage causes each environment to write to a separate `.coverage.{envname}` file, enabling coverage data to be combined later.

Sources: [tox.ini:8-17]()

---

## Special Environment Details

### Documentation Environment

The `docs` environment builds both HTML and PDF documentation:

```mermaid
graph LR
    DOCS_ENV["[testenv:docs]"]
    SPHINX["make -C docs<br/>html latexpdf"]
    HTML_OUTPUT["docs/.build/html"]
    PDF_OUTPUT["docs/.build/latex/*.pdf"]
    
    DOCS_ENV --> SPHINX
    SPHINX --> HTML_OUTPUT
    SPHINX --> PDF_OUTPUT
```

**Documentation Build Environment**

Configuration:
- **changedir**: `{toxinidir}` (stays in project root)
- **deps**: `requirements/docs.txt` (Sphinx 3.0.3, sphinx-intl, etc.)
- **whitelist_externals**: `make` (allows calling make command)

Sources: [tox.ini:28-35]()

### Lint Environment

The `lint` environment runs three code quality checks:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `check-manifest` | Verify MANIFEST.in completeness | Checks if all files are included in sdist |
| `pyroma` | Rate package quality | Analyzes setup.py and project metadata |
| `flake8` | Style and syntax checking | PEP 8 compliance on pyhwp directory |

```mermaid
graph TD
    LINT_ENV["[testenv:lint]"]
    
    subgraph "Quality Checks"
        CHECK_MANIFEST["check-manifest<br/>Verify packaging"]
        PYROMA["pyroma .<br/>Rate package quality"]
        FLAKE8["flake8 pyhwp<br/>Code style"]
    end
    
    PASS["All checks pass"]
    FAIL["Lint failures reported"]
    
    LINT_ENV --> CHECK_MANIFEST
    LINT_ENV --> PYROMA
    LINT_ENV --> FLAKE8
    
    CHECK_MANIFEST --> PASS
    PYROMA --> PASS
    FLAKE8 --> PASS
    
    CHECK_MANIFEST -.fails.-> FAIL
    PYROMA -.fails.-> FAIL
    FLAKE8 -.fails.-> FAIL
```

**Lint Environment Execution Flow**

Sources: [tox.ini:37-44]()

---

## Coverage Collection and Reporting

Coverage data is collected separately for each test environment and then combined for comprehensive reporting:

```mermaid
graph TD
    subgraph "Individual Environments"
        PY27_COV[".coverage.py27<br/>in .tox/py27/tmp"]
        PY38_COV[".coverage.py38<br/>in .tox/py38/tmp"]
        PYPY_COV[".coverage.pypy<br/>in .tox/pypy/tmp"]
        OTHER_COV["Other environment<br/>coverage files"]
    end
    
    COMBINE["coverage combine<br/>.tox/*/tmp"]
    
    subgraph "Combined Reports"
        COVERAGE_DATA[".coverage<br/>Combined data file"]
        TERM_REPORT["coverage report<br/>Terminal output"]
        HTML_REPORT["coverage html<br/>htmlcov/"]
        XML_REPORT["coverage xml<br/>coverage.xml"]
    end
    
    PY27_COV --> COMBINE
    PY38_COV --> COMBINE
    PYPY_COV --> COMBINE
    OTHER_COV --> COMBINE
    
    COMBINE --> COVERAGE_DATA
    COVERAGE_DATA --> TERM_REPORT
    COVERAGE_DATA --> HTML_REPORT
    COVERAGE_DATA --> XML_REPORT
```

**Coverage Collection and Reporting Pipeline**

### Coverage Configuration

The `.coveragerc` file (referenced by `--rcfile={toxinidir}/.coveragerc`) configures coverage behavior:

- **Parallel Mode**: Each environment writes `.coverage.{envname}` to avoid conflicts
- **Source Tracking**: Coverage tracks both `hwp5` package and `hwp5_tests` test module
- **Data Location**: Coverage files are written to `{envtmpdir}` within each tox environment

### Combining Coverage

The Makefile provides the `test-report` target for coverage aggregation:

```bash
coverage combine .tox/*/tmp
coverage report
coverage html
coverage xml
```

This command:
1. Searches all `.tox/*/tmp` directories for `.coverage.*` files
2. Combines them into a single `.coverage` database
3. Generates terminal, HTML, and XML reports

Sources: [tox.ini:12-12](), [Makefile:127-132](), [.travis.yml:51-52]()

---

## Local Development Usage

### Running All Tests

To run tests across all environments:

```bash
tox
```

This executes tests in all environments defined in `envlist`: docs, lint, py27, py35, py36, py37, py38, pypy, pypy3, jy27.

### Running Specific Environments

To test specific Python versions:

```bash
# Test only Python 2.7 and 3.8
tox -e py27,py38

# Run lint checks only
tox -e lint

# Build documentation only
tox -e docs
```

### Parallel Execution

The Makefile provides a parallel test target:

```bash
make test
```

This runs: `tox --parallel 2 -e py27,py38`, executing two environments simultaneously for faster feedback during development.

Sources: [Makefile:123-125]()

### Recreating Environments

To force recreation of virtual environments:

```bash
tox -r -e py38
```

This is useful when dependencies change or environments become corrupted.

---

## Travis CI Integration

Travis CI uses tox for matrix-based testing across platforms:

```mermaid
graph TD
    TRAVIS[".travis.yml<br/>Build Matrix"]
    
    subgraph "Matrix Jobs"
        M_LINT["python: 3.8<br/>TOXENV=lint"]
        M_PY27["python: 2.7<br/>TOXENV=py27"]
        M_PY35["python: 3.5<br/>TOXENV=py35"]
        M_PY36["python: 3.6<br/>TOXENV=py36"]
        M_PY37["python: 3.7<br/>TOXENV=py37"]
        M_PY38["python: 3.8<br/>TOXENV=py38"]
        M_PYPY["python: pypy<br/>TOXENV=pypy"]
        M_PYPY3["python: pypy3<br/>TOXENV=pypy3"]
        M_JY27["python: 2.7<br/>TOXENV=jy27"]
    end
    
    BEFORE["before_install:<br/>apt-get install<br/>libxml2-utils xsltproc"]
    INSTALL["install:<br/>pip install tox coverage<br/>buildout<br/>make install-jython"]
    SCRIPT["script:<br/>tox"]
    AFTER["after_success:<br/>coverage combine<br/>coveralls"]
    
    TRAVIS --> M_LINT
    TRAVIS --> M_PY27
    TRAVIS --> M_PY35
    TRAVIS --> M_PY36
    TRAVIS --> M_PY37
    TRAVIS --> M_PY38
    TRAVIS --> M_PYPY
    TRAVIS --> M_PYPY3
    TRAVIS --> M_JY27
    
    M_LINT --> BEFORE
    M_PY27 --> BEFORE
    BEFORE --> INSTALL
    INSTALL --> SCRIPT
    SCRIPT --> AFTER
```

**Travis CI Build Matrix with Tox**

### Matrix Configuration

The Travis build matrix creates separate jobs for each Python version, with special handling:

| Environment | Python Version | Distribution | Allow Failure |
|-------------|---------------|--------------|---------------|
| lint | 3.8 | default | No |
| py27 | 2.7 | default | No |
| py35 | 3.5 | default | No |
| py36 | 3.6 | default | No |
| py37 | 3.7 | xenial | No |
| py38 | 3.8 | xenial | No |
| pypy | pypy | default | Yes |
| pypy3 | pypy3 | default | Yes |
| jy27 | 2.7 | default | Yes |

**Allow Failures**: PyPy and Jython environments are marked as `allow_failures` because they are experimental and may have compatibility issues.

Sources: [.travis.yml:6-36]()

### Build Lifecycle

1. **before_install**: Install system dependencies (libxml2-utils, xsltproc)
2. **install**: 
   - Install Python tools: setuptools, pip, wheel, jip, tox, coverage, python-coveralls
   - Run buildout to set up project environment
   - Install Jython (if `TOXENV=jy27`)
3. **script**: Run `tox` (which automatically selects the environment based on `$TOXENV`)
4. **after_success**: 
   - Combine coverage from `.tox/*/tmp`
   - Report coverage to terminal
   - Upload to coveralls service

Sources: [.travis.yml:37-53]()

---

## Dependency Management in Tox

Each tox environment installs dependencies from requirements files:

```mermaid
graph TD
    subgraph "Requirements Files"
        TEST_TXT["requirements/test.txt<br/>coverage>=7.2.3<br/>cryptography>=40.0.1<br/>lxml>=4.9.2<br/>olefile>=0.46"]
        DOCS_TXT["requirements/docs.txt<br/>sphinx>=3.0.3<br/>sphinx-intl<br/>sphinx-argparse"]
        LINT_TXT["requirements/lint.txt<br/>flake8<br/>pyroma<br/>check-manifest"]
        BASE_TXT["requirements.txt<br/>Core runtime deps"]
    end
    
    subgraph "Environment Dependencies"
        TESTENV_DEPS["[testenv] deps"]
        DOCS_DEPS["[testenv:docs] deps"]
        LINT_DEPS["[testenv:lint] deps"]
    end
    
    TEST_TXT --> TESTENV_DEPS
    DOCS_TXT --> DOCS_DEPS
    LINT_TXT --> LINT_DEPS
    
    BASE_TXT -.included in.-> TEST_TXT
```

**Tox Dependency Resolution**

### Platform-Specific Dependencies

The requirements files use environment markers to handle platform differences:

```python
cryptography==40.0.1 ; platform_python_implementation != "Jython"
lxml==4.9.2 ; platform_python_implementation != "Jython"
olefile==0.46 ; platform_python_implementation != "Jython"
```

These dependencies are skipped on Jython because they require C extensions that don't work on the JVM.

Sources: [requirements/test.txt:11-16](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32]()

---

## Tox Environment Directories

Tox creates isolated directory structures for each environment:

| Directory | Purpose | Example |
|-----------|---------|---------|
| `parts/tox` | Tox working directory | Configured via `toxworkdir` |
| `.tox/py38` | Virtual environment root | Contains bin/, lib/, etc. |
| `.tox/py38/bin` | Environment executables | python, pip, coverage, nosetests |
| `.tox/py38/lib` | Installed packages | Site-packages with dependencies |
| `.tox/py38/tmp` | Test temporary directory | Working dir for tests, coverage files |

The `toxworkdir` setting in tox.ini specifies: `toxworkdir={toxinidir}/parts/tox`, placing all tox-managed environments under `parts/tox/` to keep them organized alongside other build artifacts.

Sources: [tox.ini:2-2](), [tox.ini:8-8]()

---

## Common Workflows

### Pre-commit Development Workflow

```bash
# Quick test on primary Python versions
make test

# Run full lint checks
tox -e lint

# View combined coverage report
make test-report
```

### Pre-release Testing

```bash
# Test all environments
tox

# Rebuild documentation
tox -e docs

# Check packaging
tox -e lint
```

### Debugging Test Failures

```bash
# Run single environment with verbose output
tox -e py38 -- -v

# Keep environment for manual inspection
tox -e py38 --notest

# Manually run commands in environment
.tox/py38/bin/python
.tox/py38/bin/coverage run -m unittest discover tests
```

### Cleaning Environments

```bash
# Remove all tox environments
rm -rf .tox

# Remove coverage files
rm -f .coverage .coverage.*
rm -rf htmlcov
```

Sources: [Makefile:123-136]()

---

## Historical Context

### Legacy Configuration

The repository contains an older tox configuration file `tox.ini.in` that reveals the evolution of the testing infrastructure:

**Old Configuration**:
- Used `envlist = py26,py27,pypy` (Python 2.6 support)
- Managed wheel files manually in `wheelhouse/`
- Used nose for test discovery
- Had complex custom installation logic

**Current Configuration**:
- Modern tox 4.4.11+ with simpler syntax
- Broader Python version support (2.7, 3.5-3.8)
- Uses pip for dependency management directly from requirements files
- Uses stdlib `unittest discover` instead of nose
- Simplified command structure

This transition reflects the project's maturation and adoption of modern Python packaging practices.

Sources: [tox.ini.in:1-21](), [tox.ini:1-45]()

---

# Page: Sample Management System

# Sample Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [samples/aligns.hwp](samples/aligns.hwp)
- [samples/issue30.hwp](samples/issue30.hwp)
- [samples/linespacing.hwp](samples/linespacing.hwp)
- [samples/paragraph-split-page.hwp](samples/paragraph-split-page.hwp)
- [samples/shapecontainer-2.hwp](samples/shapecontainer-2.hwp)
- [samples/shapepict-scaled.hwp](samples/shapepict-scaled.hwp)
- [samples/shaperect.hwp](samples/shaperect.hwp)

</details>



## Purpose and Scope

This document describes the **Sample Management System** in the pyhwp project. It covers the collection, organization, and automated testing of sample HWP files, focusing on the infrastructure and scripts that support mass regression testing and sample-driven development. This system is essential for ensuring the reliability of the HWP parser and converters across a wide variety of real-world documents.

- For information about the general testing framework, see [Testing Framework](#7.4).
- For details on the build system and environment setup, see [Build System](#7.2) and [Development Environment Setup](#7.1).

---

## Overview

The Sample Management System automates the following tasks:

- **Collection** of HWP sample files from various sources.
- **Organization** of samples by SHA1 hash and HWP version.
- **Mass testing** of all samples to detect regressions and unknown/incomplete parsing cases.
- **Management of expected outputs** for regression testing.

This system is implemented primarily through shell scripts and buildout recipes defined in `buildouts/developer.cfg`.

**Sources:**  
[buildouts/developer.cfg:91-338]()

---

## System Architecture

### Diagram: Sample Management System - Code Entity Mapping

```mermaid
graph TD
    subgraph "Sample Collection"
        CollectSamples["[collect-samples] (buildouts/developer.cfg)"]
        SaveSample["[save-sample] (buildouts/developer.cfg)"]
        SamplesDir["samples.local/blob/"]
    end

    subgraph "Sample Organization"
        SHA1Hash["SHA1 Hashing"]
        VersionDir["samples.local/<version>/<sha1>.hwp"]
    end

    subgraph "Mass Testing"
        Masstest["[masstest] (buildouts/developer.cfg)"]
        MasstestWorker["[masstest-worker] (buildouts/developer.cfg)"]
        FailedDir["masstest/failed/"]
        ErrorsDir["masstest/errors/"]
    end

    subgraph "Analysis"
        MassFindUnknownTag["[massfind-unknowntag] (buildouts/developer.cfg)"]
        MassFindIncomplete["[massfind-incomplete] (buildouts/developer.cfg)"]
    end

    subgraph "Expected Output"
        ExpectedOutputUpdate["[expected-output-update] (buildouts/developer.cfg)"]
        ExpectedOutputWorker["[expected-output-update-worker] (buildouts/developer.cfg)"]
    end

    CollectSamples --> SaveSample
    SaveSample --> SHA1Hash
    SHA1Hash --> SamplesDir
    SamplesDir --> VersionDir

    VersionDir --> Masstest
    Masstest --> MasstestWorker
    MasstestWorker --> FailedDir
    MasstestWorker --> ErrorsDir

    VersionDir --> MassFindUnknownTag
    VersionDir --> MassFindIncomplete

    VersionDir --> ExpectedOutputUpdate
    ExpectedOutputUpdate --> ExpectedOutputWorker
```

**Sources:**  
[buildouts/developer.cfg:91-338]()

---

## Sample Collection and Organization

### Collection Workflow

- The `collect-samples` script recursively finds `.hwp` files in a given directory and processes each file using the `save-sample` script.
- `save-sample` computes the SHA1 hash of each file, determines its HWP version using `hwp5proc version`, and stores the file in a content-addressed blob store (`samples.local/blob/<sha1>`).
- A symbolic link is created in `samples.local/<version>/<sha1>.hwp` pointing to the blob, organizing samples by both version and hash.

#### Table: Sample Storage Structure

| Directory/Path                        | Purpose                                      |
|---------------------------------------|----------------------------------------------|
| `samples.local/blob/<sha1>`           | Content-addressed storage of unique samples  |
| `samples.local/<version>/<sha1>.hwp`  | Version-organized symlinks to blob samples   |

**Sources:**  
[buildouts/developer.cfg:91-138]()

---

## Mass Testing Infrastructure

### Mass Test Execution

- The `masstest` script finds all `.hwp` files in the sample directory and runs `masstest-worker` on each file in parallel.
- `masstest-worker` attempts to parse each file using `hwp5proc xml` and validates the output with `xmllint`.
- Errors are logged to `masstest/errors/`, and failed samples are symlinked in `masstest/failed/`.

#### Diagram: Mass Test Execution Flow

```mermaid
flowchart TD
    A["samples.local/<version>/<sha1>.hwp"] --> B["masstest"]
    B --> C["masstest-worker"]
    C -->|Success| D["(no action)"]
    C -->|Failure| E["masstest/failed/<filename>"]
    C --> F["masstest/errors/<filename>.hwp5proc.err"]
    C --> G["masstest/errors/<filename>.xmllint.err"]
```

**Sources:**  
[buildouts/developer.cfg:160-225]()

---

## Analysis Tools: Unknown and Incomplete Tags

- `massfind-unknowntag` runs `hwp5proc find --model=UnknownTagModel` on all samples to identify unrecognized record tags.
- `massfind-incomplete` runs `hwp5proc find --incomplete` to detect incomplete parsing or unsupported features.

These tools help developers identify areas where the parser needs improvement or where the HWP specification is not fully covered.

**Sources:**  
[buildouts/developer.cfg:230-256]()

---

## Expected Output Management

### Regression Output Update

- The `expected-output-update` script processes all samples to update regression test fixtures.
- For each sample, it generates:
  - `*.docinfo.json` (document info model)
  - `*.bodytext.section0.json` (body text model)
  - `*.formatted.xml` (canonicalized and formatted XML)
  - ODT and HTML outputs for conversion regression
- The script skips password-protected files.

#### Table: Generated Regression Artifacts

| Artifact Suffix                | Description                        |
|-------------------------------|------------------------------------|
| `.docinfo.json`                | Document info model                |
| `.bodytext.section0.json`      | Body text model                    |
| `.formatted.xml`               | Canonicalized XML output           |
| `.odt` / `.odt.d/`             | ODT conversion output and unpacked |
| `.html.d/index.formatted.xhtml`| HTML conversion output             |

**Sources:**  
[buildouts/developer.cfg:258-338]()

---

## Integration with Build and Test System

The sample management scripts are integrated into the buildout configuration, allowing developers to:

- Collect new samples as part of the development workflow.
- Run mass tests and update expected outputs with a single command.
- Analyze failures and unknown tags for continuous parser improvement.

This system is essential for maintaining high parser reliability and for supporting a test-driven approach to HWP format support.

**Sources:**  
[buildouts/developer.cfg:1-338]()

---

## Summary Table: Key Scripts and Their Roles

| Script/Section Name         | Role/Functionality                                 | Code Location                        |
|----------------------------|----------------------------------------------------|--------------------------------------|
| `collect-samples`          | Collects and organizes HWP samples                 | [buildouts/developer.cfg:91-104]()   |
| `save-sample`              | Stores sample by SHA1 and version                  | [buildouts/developer.cfg:104-147]()  |
| `masstest`                 | Runs mass regression tests on all samples          | [buildouts/developer.cfg:160-181]()  |
| `masstest-worker`          | Worker for individual sample test/validation       | [buildouts/developer.cfg:182-225]()  |
| `massfind-unknowntag`      | Finds unknown tags in all samples                  | [buildouts/developer.cfg:230-242]()  |
| `massfind-incomplete`      | Finds incomplete parsing cases                     | [buildouts/developer.cfg:244-256]()  |
| `expected-output-update`   | Updates regression test fixtures                   | [buildouts/developer.cfg:258-270]()  |
| `expected-output-update-worker` | Worker for output update per sample           | [buildouts/developer.cfg:271-338]()  |

---

## Maintenance and Extensibility

- The system is designed to be extensible: new scripts or analysis tools can be added as new buildout parts.
- The use of content-addressed storage ensures deduplication and efficient management of large sample sets.
- Integration with parallel processing tools (e.g., GNU `parallel`) allows efficient scaling to hundreds or thousands of samples.

**Sources:**  
[buildouts/developer.cfg:1-338]()

---

## Related Topics

- For the overall testing framework, see [Testing Framework](#7.4).
- For details on the build and continuous integration system, see [Continuous Integration](#7.6).
- For information on the core parsing pipeline, see [Parsing Pipeline](#3.2).

---

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildout.cfg](buildout.cfg)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



This document describes the Continuous Integration (CI) system for the pyhwp project. It covers the automated build, test, and reporting pipeline, focusing on the configuration, workflow, and code-level integration of Travis CI, Tox, and related tools. The goal is to provide a clear understanding of how CI ensures code quality and reliability across multiple Python environments.

For information about the testing framework and test suite organization, see [Testing Framework](#7.4). For details on code quality and linting, see [Code Quality and Linting](#7.7).

---

## Purpose and Scope

This page documents:

- The structure and configuration of the CI pipeline (Travis CI, Tox, coverage).
- How the CI system interacts with the build, test, and reporting subsystems.
- The mapping between CI configuration and code/test execution.
- The supported Python environments and build matrix.
- How coverage and reporting are handled.

This page does **not** cover local development environment setup ([Development Environment Setup](#7.1)), dependency management ([Dependency Management](#7.3)), or the details of the test suite itself ([Testing Framework](#7.4)).

---

## Overview of the CI Pipeline

The pyhwp project uses Travis CI as its primary continuous integration service. The CI pipeline is responsible for:

- Building the project in clean environments.
- Running the test suite across multiple Python versions and interpreters.
- Running code quality checks (linting).
- Generating and uploading coverage reports.

The pipeline is defined in `.travis.yml` and is tightly integrated with Tox (`tox.ini`), which orchestrates the test environments and commands.

### Diagram: CI Pipeline and Code Entities

```mermaid
flowchart TD
    subgraph "TravisCI"
        TRAVIS[".travis.yml"]
    end
    subgraph "Tox"
        TOXINI["tox.ini"]
        TOXININ["tox.ini.in"]
    end
    subgraph "Buildout"
        BUILDOUTCFG["buildout.cfg"]
    end
    subgraph "Makefile"
        MAKEFILE["Makefile"]
    end
    subgraph "Requirements"
        REQDEV["requirements/dev.txt"]
        REQTEST["requirements/test.txt"]
        REQDOCS["requirements/docs.txt"]
        REQLINT["requirements/lint.txt"]
        REQIN["requirements/dev.in"]
    end

    TRAVIS --> TOXINI
    TRAVIS --> BUILDOUTCFG
    TRAVIS --> MAKEFILE
    TRAVIS --> REQDEV
    TOXINI --> REQTEST
    TOXINI --> REQDOCS
    TOXINI --> REQLINT
    TOXINI --> MAKEFILE
    BUILDOUTCFG --> REQDEV
    MAKEFILE --> REQDEV
    MAKEFILE --> REQTEST
    MAKEFILE --> REQDOCS
    MAKEFILE --> REQLINT
    MAKEFILE --> REQIN
```
Sources:  
[.travis.yml:1-54](), [tox.ini:1-45](), [tox.ini.in:1-21](), [buildout.cfg:1-20](), [Makefile:1-146](), [requirements/dev.txt:1-460](), [requirements/test.txt:1-19](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32](), [requirements/dev.in:1-16]()

---

## Travis CI Configuration

The `.travis.yml` file defines the CI workflow. Key features:

- **Python Matrix**: Tests are run on Python 2.7, 3.5, 3.6, 3.7, 3.8, PyPy, PyPy3, and Jython 2.7.
- **Environment Variables**: The `TOXENV` variable selects the Tox environment to run.
- **Build Matrix**: Each Python version and environment is tested independently.
- **Allow Failures**: Some environments (PyPy, PyPy3, Jython) are allowed to fail without failing the build.
- **System Dependencies**: Installs `libxml2-utils` and `xsltproc` for XML/XSLT processing.
- **Build Steps**:
  - Install Python and system dependencies.
  - Install Python build tools and Tox.
  - Run `buildout` to set up the environment.
  - Run Tox to execute the test suite.
- **Coverage Reporting**: Combines coverage data and uploads to Coveralls.

### Table: Travis CI Build Matrix

| Python Version | Tox Environment | Notes                |
|----------------|-----------------|----------------------|
| 2.7            | py27            | Default, legacy      |
| 3.5            | py35            |                      |
| 3.6            | py36            |                      |
| 3.7            | py37            | Ubuntu Xenial        |
| 3.8            | py38, lint      | Ubuntu Xenial, lint  |
| PyPy           | pypy            | Allowed to fail      |
| PyPy3          | pypy3           | Allowed to fail      |
| Jython 2.7     | jy27            | Allowed to fail      |

Sources:  
[.travis.yml:1-54]()

---

## Tox Integration

Tox is used to manage and isolate test environments. The `tox.ini` file defines:

- **Environments**: `py27`, `py35`, `py36`, `py37`, `py38`, `pypy`, `pypy3`, `jy27`, `docs`, `lint`.
- **Dependencies**: Each environment installs dependencies from the appropriate requirements file (e.g., `requirements/test.txt`).
- **Test Commands**:
  - Run unit tests with coverage.
  - Run CLI tests using `clitest`.
  - Link sample files for test access.
- **Special Environments**:
  - `docs`: Builds documentation using Sphinx.
  - `lint`: Runs code quality checks (`check-manifest`, `pyroma`, `flake8`).

### Diagram: Tox Environments and Test Execution

```mermaid
flowchart TD
    subgraph "tox.ini"
        ENV_PY27["[testenv:py27]"]
        ENV_PY35["[testenv:py35]"]
        ENV_PY36["[testenv:py36]"]
        ENV_PY37["[testenv:py37]"]
        ENV_PY38["[testenv:py38]"]
        ENV_PYPY["[testenv:pypy]"]
        ENV_PYPY3["[testenv:pypy3]"]
        ENV_JY27["[testenv:jy27]"]
        ENV_DOCS["[testenv:docs]"]
        ENV_LINT["[testenv:lint]"]
    end
    ENV_PY27 -->|deps| "requirements/test.txt"
    ENV_PY35 -->|deps| "requirements/test.txt"
    ENV_PY36 -->|deps| "requirements/test.txt"
    ENV_PY37 -->|deps| "requirements/test.txt"
    ENV_PY38 -->|deps| "requirements/test.txt"
    ENV_PYPY -->|deps| "requirements/test.txt"
    ENV_PYPY3 -->|deps| "requirements/test.txt"
    ENV_JY27 -->|deps| "requirements/test.txt"
    ENV_DOCS -->|deps| "requirements/docs.txt"
    ENV_LINT -->|deps| "requirements/lint.txt"
    ENV_PY27 -->|commands| "coverage run", "clitest"
    ENV_PY35 -->|commands| "coverage run", "clitest"
    ENV_PY36 -->|commands| "coverage run", "clitest"
    ENV_PY37 -->|commands| "coverage run", "clitest"
    ENV_PY38 -->|commands| "coverage run", "clitest"
    ENV_PYPY -->|commands| "coverage run", "clitest"
    ENV_PYPY3 -->|commands| "coverage run", "clitest"
    ENV_JY27 -->|commands| "coverage run", "clitest"
    ENV_DOCS -->|commands| "make docs"
    ENV_LINT -->|commands| "check-manifest", "pyroma", "flake8"
```
Sources:  
[tox.ini:1-45](), [requirements/test.txt:1-19](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32]()

---

## Build and Dependency Management in CI

The CI pipeline relies on a reproducible build and dependency management system:

- **Buildout**: Used to bootstrap the environment and install project dependencies ([buildout.cfg:1-20]()).
- **pip-tools**: Used to compile and lock dependencies into `requirements/*.txt` files ([requirements/dev.txt:1-460](), [Makefile:66-84]()).
- **Makefile**: Provides targets for bootstrapping, updating requirements, running tests, and generating reports ([Makefile:1-146]()).

The CI process ensures that all dependencies are installed in a clean environment, matching the locked versions in the requirements files.

---

## Test Execution and Coverage Reporting

During each CI run:

1. **Tox** executes the test suite in the selected environment.
2. **Unit tests** are run with coverage measurement enabled.
3. **CLI tests** are executed using the `clitest` utility.
4. **Coverage data** is combined and reported.
5. **Coveralls** is used to upload coverage results for visualization.

Relevant commands and configuration can be found in:

- `.travis.yml` (`script`, `after_success` sections)
- `tox.ini` (`commands` in `[testenv]`)
- `Makefile` (`test`, `test-report` targets)

---

## Supported Environments and Special Cases

- **Jython**: Special handling in `.travis.yml` and `Makefile` for installing and running tests under Jython 2.7.
- **PyPy/PyPy3**: Marked as allowed failures in Travis CI.
- **System Packages**: Installs `libxml2-utils` and `xsltproc` for XML/XSLT validation, required by some tests.

---

## Summary Table: Key CI Files and Their Roles

| File                | Role in CI Pipeline                                      |
|---------------------|---------------------------------------------------------|
| `.travis.yml`       | Defines CI workflow, build matrix, and reporting        |
| `tox.ini`           | Orchestrates test environments and commands             |
| `buildout.cfg`      | Bootstraps environment and downloads dependencies       |
| `Makefile`          | Provides build, test, and reporting targets             |
| `requirements/*.txt`| Locked dependency lists for each environment            |
| `requirements/*.in` | Abstract dependency definitions (compiled by pip-tools) |

Sources:  
[.travis.yml:1-54](), [tox.ini:1-45](), [buildout.cfg:1-20](), [Makefile:1-146](), [requirements/dev.txt:1-460](), [requirements/test.txt:1-19](), [requirements/docs.txt:1-76](), [requirements/lint.txt:1-32](), [requirements/dev.in:1-16]()

---

## CI System in the Context of the pyhwp Architecture

The CI system is a critical part of the overall development workflow, as shown in the following diagram.

### Diagram: CI in the pyhwp Development Workflow

```mermaid
flowchart TD
    DEV["Developer"]
    MAKE["Makefile"]
    BUILDOUT["buildout.cfg"]
    TOX["tox.ini"]
    TRAVIS[".travis.yml"]
    TESTS["tests/"]
    CLITESTS["tests/cli_tests/"]
    COVERAGE["coverage"]
    COVERALLS["coveralls"]

    DEV --> MAKE
    MAKE --> BUILDOUT
    MAKE --> TOX
    TRAVIS --> TOX
    TOX --> TESTS
    TOX --> CLITESTS
    TOX --> COVERAGE
    COVERAGE --> COVERALLS
```
Sources:  
[.travis.yml:1-54](), [tox.ini:1-45](), [buildout.cfg:1-20](), [Makefile:1-146]()

---

## Maintenance and Extending the CI Pipeline

- **Adding Python Versions**: Update both `.travis.yml` and `tox.ini` to add or remove Python versions.
- **Adding Test Environments**: Define new `[testenv:...]` sections in `tox.ini` and add to the `envlist`.
- **Dependency Updates**: Use `pip-tools` and the `Makefile` targets to update and lock dependencies.
- **System Dependencies**: Update the `before_install` section in `.travis.yml` as needed.

---

## References

- [.travis.yml:1-54]()
- [tox.ini:1-45]()
- [tox.ini.in:1-21]()
- [buildout.cfg:1-20]()
- [Makefile:1-146]()
- [requirements/dev.txt:1-460]()
- [requirements/test.txt:1-19]()
- [requirements/docs.txt:1-76]()
- [requirements/lint.txt:1-32]()
- [requirements/dev.in:1-16]()

---

This concludes the documentation for the Continuous Integration system in pyhwp. For related topics, see [Testing Framework](#7.4), [Code Quality and Linting](#7.7), and [Development Environment Setup](#7.1).

---

# Page: Code Quality and Linting

# Code Quality and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/conf.py](docs/conf.py)
- [misc/docs-upload](misc/docs-upload)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [tox.ini](tox.ini)

</details>



This document describes the code quality and linting infrastructure for the pyhwp project. It covers the tools, configuration, and workflows used to ensure code consistency, packaging quality, and repository hygiene. This includes static analysis, style checks, and manifest validation.

For information about the testing framework (unit, CLI, and XSLT tests), see [Testing Framework](#7.4). For details on the documentation build and style checks, see [Documentation Build System](#7.9).

---

## Purpose and Scope

The code quality and linting system in pyhwp is designed to:

- Enforce consistent code style and static analysis across the codebase.
- Validate packaging metadata and manifest completeness.
- Integrate code quality checks into the development and CI workflows.
- Provide reproducible linting environments via dependency locking.

This page documents the tools used, their configuration, and how they are invoked in both local and automated workflows.

---

## Linting and Code Quality Tools

The following tools are used for code quality and linting in pyhwp:

| Tool             | Purpose                                      | Configuration Location(s)         |
|------------------|----------------------------------------------|-----------------------------------|
| `flake8`         | Python style and static analysis (PEP8, etc) | `requirements/lint.in`, `tox.ini` |
| `pyroma`         | Python packaging metadata quality            | `requirements/lint.in`, `tox.ini` |
| `check-manifest` | Manifest and sdist completeness              | `requirements/lint.in`, `tox.ini` |

These tools are installed and version-locked via the requirements files and are run as part of the `lint` environment in `tox`.

**Sources:**  
[requirements/lint.txt:7-26](), [requirements/lint.in:1-4](), [tox.ini:37-45]()

---

### Diagram: Linting Tools and Their Configuration

```mermaid
flowchart TD
    subgraph "Linting Tools"
        FLAKE8["flake8"]
        PYROMA["pyroma"]
        CHECKMANIFEST["check-manifest"]
    end
    subgraph "Configuration Files"
        LINTIN["requirements/lint.in"]
        LINTTXT["requirements/lint.txt"]
        TOXINI["tox.ini"]
    end
    FLAKE8 -- "dependency" --> LINTIN
    PYROMA -- "dependency" --> LINTIN
    CHECKMANIFEST -- "dependency" --> LINTIN
    LINTIN -- "compiled to" --> LINTTXT
    FLAKE8 -- "invoked by" --> TOXINI
    PYROMA -- "invoked by" --> TOXINI
    CHECKMANIFEST -- "invoked by" --> TOXINI
```
**Sources:**  
[requirements/lint.in:1-4](), [requirements/lint.txt:7-26](), [tox.ini:37-45]()

---

## Linting Workflow

Linting is performed using the `tox` automation tool. The `lint` environment in `tox.ini` defines the commands to run all code quality checks in a consistent, isolated environment.

### Linting Command Sequence

The `lint` environment runs the following commands in order:

1. `check-manifest` — Validates that all necessary files are included in the source distribution.
2. `pyroma .` — Checks the quality of the package metadata.
3. `flake8 pyhwp` — Runs static analysis and style checks on the `pyhwp` codebase.

These commands are defined in the `[testenv:lint]` section of `tox.ini`.

**Sources:**  
[tox.ini:37-45]()

---

### Diagram: Linting Workflow in Tox

```mermaid
flowchart TD
    TOX["tox"]
    LINTENV["[testenv:lint]"]
    CHECKMANIFESTCMD["check-manifest"]
    PYROMACMD["pyroma ."]
    FLAKE8CMD["flake8 pyhwp"]

    TOX -- "envlist=lint" --> LINTENV
    LINTENV -- "runs" --> CHECKMANIFESTCMD
    LINTENV -- "runs" --> PYROMACMD
    LINTENV -- "runs" --> FLAKE8CMD
```
**Sources:**  
[tox.ini:3](), [tox.ini:37-45]()

---

## Dependency Management for Linting

All linting tools and their dependencies are managed through the requirements files:

- `requirements/lint.in` lists the primary linting tools.
- `requirements/lint.txt` is an auto-generated, fully resolved lock file created by `pip-compile`.
- The Makefile and tox both reference these files to ensure reproducible environments.

This approach ensures that all contributors and CI systems use the same versions of linting tools, avoiding "works on my machine" issues.

**Sources:**  
[requirements/lint.in:1-4](), [requirements/lint.txt:1-32](), [Makefile:76-78](), [tox.ini:39-40]()

---

### Table: Linting-Related Requirements Files

| File                      | Purpose                                      | How Generated/Used                |
|---------------------------|----------------------------------------------|-----------------------------------|
| `requirements/lint.in`    | Direct list of linting tool dependencies     | Edited by developers              |
| `requirements/lint.txt`   | Fully resolved, pinned dependencies for lint | Generated by `pip-compile`        |
| `Makefile`                | Automates pip-compile and pip-sync           | Invokes pip-compile for `.txt`    |
| `tox.ini`                 | Uses `lint.txt` for tox lint env             | Ensures consistent environments   |

**Sources:**  
[requirements/lint.in:1-4](), [requirements/lint.txt:1-32](), [Makefile:76-78](), [tox.ini:39-40]()

---

## Integration with Development and CI Workflows

Linting is integrated into both local development and continuous integration (CI):

- **Local Development:**  
  Developers can run `tox -e lint` to perform all linting checks locally.

- **Continuous Integration:**  
  The `.travis.yml` file includes the `lint` environment in its build matrix, ensuring that every pull request and commit is checked for code quality.

### Diagram: Linting in the CI Pipeline

```mermaid
flowchart TD
    DEV["Developer"]
    TOXLOCAL["tox -e lint"]
    TRAVIS["Travis CI"]
    TOXENVLINT["TOXENV=lint"]
    LINTCHECKS["Linting Checks (flake8, pyroma, check-manifest)"]

    DEV -- "runs" --> TOXLOCAL
    TOXLOCAL -- "executes" --> LINTCHECKS
    TRAVIS -- "runs" --> TOXENVLINT
    TOXENVLINT -- "executes" --> LINTCHECKS
```
**Sources:**  
[tox.ini:3](), [tox.ini:37-45](), [.travis.yml:8-9]()

---

## Tool-Specific Configuration

### flake8

- **Purpose:** Enforces PEP8 style and static analysis.
- **Configuration:**  
  - Version is pinned in `requirements/lint.txt`.
  - Complexity threshold can be set in buildout (see `flake8-max-complexity` in [buildouts/developer.cfg:87]()).
  - Invoked on the `pyhwp` directory.

### pyroma

- **Purpose:** Checks the quality of Python packaging metadata (e.g., `setup.py`).
- **Configuration:**  
  - No custom configuration; run as `pyroma .` in the project root.

### check-manifest

- **Purpose:** Ensures all necessary files are included in the source distribution.
- **Configuration:**  
  - No custom configuration; run as `check-manifest` in the project root.

**Sources:**  
[requirements/lint.txt:7-26](), [buildouts/developer.cfg:87](), [tox.ini:44]()

---

## Bridging System Names to Code Entities

### Diagram: Linting System and Codebase Entities

```mermaid
flowchart TD
    FLAKE8["flake8"]
    PYROMA["pyroma"]
    CHECKMANIFEST["check-manifest"]
    PYHWP["pyhwp/"]
    SETUPPY["setup.py"]
    MANIFESTIN["MANIFEST.in"]

    FLAKE8 -- "analyzes" --> PYHWP
    PYROMA -- "analyzes" --> SETUPPY
    CHECKMANIFEST -- "analyzes" --> MANIFESTIN
    CHECKMANIFEST -- "analyzes" --> SETUPPY
```
**Sources:**  
[tox.ini:44](), [requirements/lint.txt:7-26]()

---

## Summary Table: Linting Commands

| Command                | Description                                 | Where Defined         |
|------------------------|---------------------------------------------|----------------------|
| `tox -e lint`          | Run all linting checks in tox environment   | `tox.ini`            |
| `flake8 pyhwp`         | Run flake8 on the codebase                  | `tox.ini`, Makefile  |
| `pyroma .`             | Check packaging metadata quality            | `tox.ini`            |
| `check-manifest`       | Validate manifest and sdist completeness    | `tox.ini`            |

**Sources:**  
[tox.ini:41-44](), [Makefile:77-78]()

---

## Summary

The code quality and linting system in pyhwp is built on industry-standard tools (`flake8`, `pyroma`, `check-manifest`) and is tightly integrated into both local and CI workflows using `tox`. All dependencies are version-locked for reproducibility. This ensures that code style, packaging, and manifest quality are consistently enforced across all contributions.

**Sources:**  
[requirements/lint.in:1-4](), [requirements/lint.txt:1-32](), [tox.ini:37-45](), [Makefile:76-78](), [.travis.yml:8-9](), [buildouts/developer.cfg:87]()

---

# Page: Internationalization (i18n)

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [classifiers.txt](classifiers.txt)
- [docs/conf.py](docs/conf.py)
- [ez_setup.py](ez_setup.py)
- [misc/docs-upload](misc/docs-upload)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [setup.py](setup.py)
- [tox.ini](tox.ini)

</details>



This document describes the internationalization (i18n) system in the pyhwp project. It covers the architecture, workflow, message domains, tooling, and integration points for both application and documentation translation. The focus is on how natural language strings are extracted, translated, compiled, and used at runtime and build time.

For information about documentation build and translation, see [Documentation Build System](#7.9). For details on the build system and dependency management, see [Build System](#7.2) and [Dependency Management](#7.3).

---

## Purpose and Scope

The i18n system in pyhwp enables translation of:

- Application UI and CLI messages for all major tools (`hwp5proc`, `hwp5odt`, `hwp5html`, `hwp5txt`, `hwp5view`)
- Documentation (Sphinx-based) in multiple languages (notably English and Korean)

This page documents:

- The message domain structure and how it maps to code entities
- The extraction, translation, and compilation workflow
- Integration with Babel, Sphinx, and the build system
- File and directory layout for translation assets

---

## System Overview

The i18n system is based on the [Babel](https://babel.pocoo.org/) library for Python application strings and [Sphinx](https://www.sphinx-doc.org/) for documentation. It uses the standard GNU gettext workflow: `.pot` template extraction, `.po` translation, and `.mo` binary compilation.

### Diagram: i18n System Architecture and Code Entities

```mermaid
flowchart TD
    subgraph "Application Domains"
        D1["hwp5proc"]
        D2["hwp5html"]
        D3["hwp5odt"]
        D4["hwp5txt"]
        D5["hwp5view"]
    end

    subgraph "Code Entities"
        F1["src/hwp5/hwp5proc.py"]
        F2["src/hwp5/hwp5html.py"]
        F3["src/hwp5/hwp5odt.py"]
        F4["src/hwp5/hwp5txt.py"]
        F5["src/hwp5/hwp5view.py"]
    end

    subgraph "Locale Files"
        L1["src/hwp5/locale/hwp5proc.pot"]
        L2["src/hwp5/locale/hwp5html.pot"]
        L3["src/hwp5/locale/hwp5odt.pot"]
        L4["src/hwp5/locale/hwp5txt.pot"]
        L5["src/hwp5/locale/hwp5view.pot"]
        L6["src/hwp5/locale/ko/LC_MESSAGES/*.po"]
        L7["src/hwp5/locale/ko/LC_MESSAGES/*.mo"]
    end

    D1 -- "messages in" --> F1
    D2 -- "messages in" --> F2
    D3 -- "messages in" --> F3
    D4 -- "messages in" --> F4
    D5 -- "messages in" --> F5

    F1 -- "extracted to" --> L1
    F2 -- "extracted to" --> L2
    F3 -- "extracted to" --> L3
    F4 -- "extracted to" --> L4
    F5 -- "extracted to" --> L5

    L1 -- "translated to" --> L6
    L2 -- "translated to" --> L6
    L3 -- "translated to" --> L6
    L4 -- "translated to" --> L6
    L5 -- "translated to" --> L6

    L6 -- "compiled to" --> L7
```
**Sources:**  
[Makefile:86-117](), [setup.py:90-117](), [MANIFEST.in:33-34]()

---

## Message Domains and Code Mapping

pyhwp uses a **domain-based** translation architecture. Each major tool or subsystem has its own message domain, which maps directly to a Python module or CLI tool.

| Domain Name   | Code File(s)                  | Purpose                        |
|---------------|------------------------------|--------------------------------|
| hwp5proc      | `src/hwp5/hwp5proc.py`       | CLI: document analysis         |
| hwp5html      | `src/hwp5/hwp5html.py`       | CLI: HTML conversion           |
| hwp5odt       | `src/hwp5/hwp5odt.py`        | CLI: ODT conversion            |
| hwp5txt       | `src/hwp5/hwp5txt.py`        | CLI: text extraction           |
| hwp5view      | `src/hwp5/hwp5view.py`       | GUI: document viewer           |

Each domain has its own `.pot` template, `.po` translation, and `.mo` compiled catalog.

**Sources:**  
[Makefile:86-117](), [setup.py:96-102](), [setup.py:162-172]()

---

## File and Directory Layout

Translation files are organized as follows:

```
src/hwp5/locale/
    hwp5proc.pot
    hwp5html.pot
    hwp5odt.pot
    hwp5txt.pot
    hwp5view.pot
    ko/
        LC_MESSAGES/
            hwp5proc.po
            hwp5proc.mo
            hwp5html.po
            hwp5html.mo
            ...
```

- `.pot` files: Extracted message templates (per domain)
- `.po` files: Human-editable translations (per language, per domain)
- `.mo` files: Compiled binary catalogs (per language, per domain)

**Sources:**  
[MANIFEST.in:33-34](), [setup.py:170-171]()

---

## Extraction, Translation, and Compilation Workflow

The i18n workflow is fully automated via Makefile targets and setup.py commands. The process is as follows:

### Diagram: i18n Workflow and Build Integration

```mermaid
flowchart TD
    subgraph "Extraction"
        A1["make extract-messages"]
        A2["setup.py extract_messages"]
        A3[".pot files"]
    end

    subgraph "Initialization"
        B1["make init-catalog"]
        B2["setup.py init_catalog"]
        B3[".po files"]
    end

    subgraph "Update"
        C1["make update-catalog"]
        C2["setup.py update_catalog"]
        C3[".po files (updated)"]
    end

    subgraph "Translation"
        D1["Edit .po files"]
    end

    subgraph "Compilation"
        E1["make compile-catalog"]
        E2["setup.py compile_catalog"]
        E3[".mo files"]
    end

    A1 --> A2 --> A3
    A3 --> B1 --> B2 --> B3
    B3 --> C1 --> C2 --> C3
    C3 --> D1 --> E1 --> E2 --> E3
```

**Sources:**  
[Makefile:86-117](), [setup.py:90-117]()

### Step-by-Step Table

| Step                | Command(s) / Target         | Description                                      |
|---------------------|----------------------------|--------------------------------------------------|
| Extract messages    | `make extract-messages`     | Extracts translatable strings to `.pot` files    |
| Initialize catalog  | `make init-catalog`         | Creates `.po` files for new languages            |
| Update catalog      | `make update-catalog`       | Merges new strings into existing `.po` files     |
| Translate           | Edit `.po` files            | Human translators provide translations           |
| Compile catalog     | `make compile-catalog`      | Compiles `.po` to `.mo` for runtime use          |

**Sources:**  
[Makefile:86-117](), [setup.py:90-117]()

---

## Integration with Build and Packaging

- The `build` command in `setup.py` is extended to automatically compile all message catalogs for all domains before proceeding with the normal build process.  
- The `package_data` entry in `setup.py` ensures that all `.mo` files are included in the distribution.
- The `babel` package is listed as a build dependency in both `setup.py` and requirements files.

**Sources:**  
[setup.py:90-117](), [setup.py:143-145](), [setup.py:162-172](), [requirements/dev.in:2](), [requirements/dev.txt:26]()

---

## Documentation Translation (Sphinx)

Sphinx documentation is also internationalized using the gettext workflow:

- Source `.rst` files are extracted to `.pot` using `sphinx-build -b gettext`
- `.po` files are maintained in `docs/translated/<lang>/LC_MESSAGES/`
- `.mo` files are compiled and used for HTML and PDF builds in both English and Korean

### Diagram: Sphinx Documentation i18n Workflow

```mermaid
flowchart TD
    S1["docs/*.rst"]
    S2["sphinx-build -b gettext"]
    S3["docs/.build/gettext/*.pot"]
    S4["docs/translated/ko/LC_MESSAGES/*.po"]
    S5["msgmerge / msgfmt"]
    S6["docs/translated/ko/LC_MESSAGES/*.mo"]
    S7["sphinx-build -b html -Dlanguage=ko"]
    S8["docs/.build/html/ko/"]

    S1 --> S2 --> S3 --> S4
    S4 --> S5 --> S6 --> S7 --> S8
```

**Sources:**  
[buildouts/translator.cfg:11-40](), [buildouts/translator.cfg:41-85](), [docs/conf.py:38]()

---

## Runtime Usage

At runtime, the application loads the appropriate `.mo` file for the current locale and message domain. This enables translated messages to be displayed in the CLI or GUI, depending on the user's environment.

- The domain-based approach allows each tool to be translated independently.
- The system is designed to support additional languages by adding new `.po` files.

**Sources:**  
[setup.py:90-117](), [setup.py:162-172]()

---

## Summary Table: Key i18n Components

| Component         | Location / Code Entity                | Role                                 |
|-------------------|--------------------------------------|--------------------------------------|
| Message domains   | `hwp5proc`, `hwp5html`, ...          | Logical separation of translation    |
| Extraction        | `setup.py extract_messages`           | Extracts strings from code           |
| Translation files | `src/hwp5/locale/`                   | Stores `.pot`, `.po`, `.mo` files    |
| Compilation       | `setup.py compile_catalog`            | Compiles `.po` to `.mo`              |
| Sphinx i18n       | `docs/`, `buildouts/translator.cfg`   | Documentation translation            |
| Build integration | `setup.py`, `Makefile`                | Automates i18n steps                 |

**Sources:**  
[setup.py](), [Makefile](), [buildouts/translator.cfg](), [docs/conf.py]()

---

## Further Reading

- For documentation build and translation, see [Documentation Build System](#7.9).
- For build and packaging details, see [Build System](#7.2).
- For dependency management, see [Dependency Management](#7.3).

---

**End of document.**

---

# Page: Documentation Build System

# Documentation Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [docs/.gitignore](docs/.gitignore)
- [docs/conf.py](docs/conf.py)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [misc/docs-upload](misc/docs-upload)

</details>



This document describes the documentation build system for the pyhwp project. It covers the configuration, workflow, and automation for building, translating, and distributing the project's documentation in multiple languages and formats. The focus is on the Sphinx-based system, internationalization (i18n) integration, and the supporting buildout recipes and scripts.

For information about the internationalization (i18n) system and translation workflow, see [Internationalization (i18n)](#7.8). For details on the overall build system and developer environment, see [Build System](#7.2).

---

## Purpose and Scope

This page explains:

- How documentation is built, translated, and packaged in pyhwp.
- The Sphinx configuration and its integration with the buildout system.
- The automation of HTML and PDF documentation builds in both English and Korean.
- The relationship between documentation sources, translation files, and build artifacts.
- How documentation is uploaded for distribution.

This page does **not** cover the translation process in detail (see [Internationalization (i18n)](#7.8)), nor does it cover the general buildout or release process (see [Build System](#7.2) and [Release Process](#7.10)).

---

## System Overview

The documentation build system in pyhwp is based on Sphinx, with additional automation for multi-language support and integration into the project's buildout-based development workflow. The system supports:

- Building HTML and PDF documentation in English and Korean.
- Extraction and merging of translation catalogs for documentation.
- Automated conversion of `.po` files to `.mo` files for Sphinx.
- Packaging and uploading of built documentation.

### High-Level Documentation Build Workflow

```mermaid
flowchart TD
    subgraph "Source"
        A["docs/*.rst [ReStructuredText]"]
        B["docs/translated/<lang>/LC_MESSAGES/*.po [.po translation catalogs]"]
    end
    subgraph "Build Automation"
        C["bin/docs-update-po [merge .pot → .po]"]
        D["bin/docs-build [compile .po → .mo, build HTML]"]
        E["bin/docs-build-latex [compile .po → .mo, build PDF]"]
    end
    subgraph "Output"
        F["docs/.build/html/<lang>/ [HTML output]"]
        G["docs/.build/latex/<lang>/ [LaTeX/PDF output]"]
        H["build/docs/ [final HTML docs]"]
        I["dist/pyhwp.<lang>.pdf [final PDF docs]"]
    end
    subgraph "Distribution"
        J["bin/docs-upload [upload_docs]"]
    end

    A --> C
    C --> D
    C --> E
    B --> C
    D --> F
    D --> H
    E --> G
    E --> I
    H --> J
    I --> J
```
**Sources:**  
- [buildouts/translator.cfg:1-126]()
- [misc/docs-upload:1-18]()
- [docs/conf.py:1-266]()

---

## Sphinx Configuration

The Sphinx documentation system is configured in `docs/conf.py`. Key aspects include:

- **Source files:** All documentation sources are in ReStructuredText (`.rst`) format under `docs/`.
- **Localization:** The `locale_dirs` option is set to `['translated']`, enabling Sphinx to use translation catalogs from `docs/translated/`.
- **Supported languages:** English (`en`) and Korean (`ko`).
- **Output formats:** HTML and LaTeX/PDF.
- **Extensions:** Includes `sphinx.ext.autodoc`, `sphinx.ext.coverage`, and `sphinxarg.ext` for CLI documentation.

#### Relevant Configuration Snippet

```python
# docs/conf.py
locale_dirs = ['translated']
source_suffix = '.rst'
master_doc = 'index'
html_static_path = ['static']
latex_elements = {
    'papersize': 'a4paper',
    'preamble': '\\usepackage{kotex}',
    'extraclassoptions': 'english',
}
```

**Sources:**  
- [docs/conf.py:1-266]()

---

## Buildout Integration and Automation

The documentation build process is automated using buildout recipes defined in `buildouts/translator.cfg`. The main automation steps are:

### 1. Updating Translation Catalogs

- **Script:** `bin/docs-update-po`
- **Function:** Extracts new/changed translatable strings from `.rst` sources, merges them into `.po` files for each language.
- **Tools:** `sphinx-build -b gettext`, `msgmerge`, `cp`

### 2. Building HTML Documentation

- **Script:** `bin/docs-build`
- **Function:** Compiles `.po` files to `.mo`, builds HTML docs for each language, and copies them to the final build directory.
- **Tools:** `msgfmt`, `sphinx-build -b html`

### 3. Building PDF Documentation

- **Script:** `bin/docs-build-latex`
- **Function:** Compiles `.po` files to `.mo`, builds LaTeX docs for each language, runs `make` to produce PDFs, and copies PDFs to the distribution directory.
- **Tools:** `msgfmt`, `sphinx-build -b latex`, `make`

### 4. Uploading Documentation

- **Script:** `bin/docs-upload`
- **Function:** Uploads built documentation to PyPI using `python setup.py upload_docs`.

#### Buildout Section Mapping Table

| Buildout Section         | Script/Output                | Purpose                                 |
|-------------------------|------------------------------|-----------------------------------------|
| `[docs-update-po]`      | `bin/docs-update-po`         | Update translation catalogs             |
| `[docs-build]`          | `bin/docs-build`             | Build HTML docs (multi-language)        |
| `[docs-build-latex]`    | `bin/docs-build-latex`       | Build PDF docs (multi-language)         |
| `[docs-upload]`         | `bin/docs-upload`            | Upload built docs to PyPI               |

**Sources:**  
- [buildouts/translator.cfg:1-126]()
- [buildouts/maintainer.cfg:13-18]()
- [misc/docs-upload:1-18]()

---

## File and Directory Structure

The documentation system uses the following directory layout:

| Path                                      | Description                                 |
|--------------------------------------------|---------------------------------------------|
| `docs/`                                   | Documentation source files (.rst)           |
| `docs/translated/<lang>/LC_MESSAGES/`      | Translation catalogs (.po, .mo)             |
| `docs/.build/html/<lang>/`                 | HTML build output per language              |
| `docs/.build/latex/<lang>/`                | LaTeX/PDF build output per language         |
| `build/docs/`                             | Final HTML documentation (English root, Korean in `ko/`) |
| `dist/pyhwp.<lang>.pdf`                   | Final PDF documentation per language        |

**Sources:**  
- [buildouts/translator.cfg:1-126]()
- [docs/conf.py:1-266]()

---

## Code-to-Process Mapping Diagram

### Diagram: Documentation Build System Code Entities

```mermaid
flowchart TD
    subgraph "Buildout Recipes"
        A["[docs-update-po] (buildouts/translator.cfg)"]
        B["[docs-build] (buildouts/translator.cfg)"]
        C["[docs-build-latex] (buildouts/translator.cfg)"]
        D["[docs-upload] (buildouts/maintainer.cfg)"]
    end
    subgraph "Scripts"
        E["bin/docs-update-po"]
        F["bin/docs-build"]
        G["bin/docs-build-latex"]
        H["bin/docs-upload"]
    end
    subgraph "Sphinx Config"
        I["docs/conf.py"]
    end
    subgraph "Translation Files"
        J["docs/translated/<lang>/LC_MESSAGES/*.po"]
        K["docs/translated/<lang>/LC_MESSAGES/*.mo"]
    end
    subgraph "Build Artifacts"
        L["docs/.build/html/<lang>/"]
        M["docs/.build/latex/<lang>/"]
        N["build/docs/"]
        O["dist/pyhwp.<lang>.pdf"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    E --> J
    E --> K
    F --> L
    F --> N
    G --> M
    G --> O
    I --> F
    I --> G
    J --> F
    J --> G
    K --> F
    K --> G
```
**Sources:**  
- [buildouts/translator.cfg:1-126]()
- [buildouts/maintainer.cfg:13-18]()
- [docs/conf.py:1-266]()

---

## Multi-Language Documentation Workflow

The system is designed to support both English and Korean documentation. The workflow is as follows:

1. **Extract translatable strings** from `.rst` files using Sphinx's gettext builder.
2. **Merge updates** into `.po` files for each language.
3. **Compile** `.po` files into `.mo` files for Sphinx to use.
4. **Build HTML and PDF** documentation for each language.
5. **Copy and organize** the output so that English is the default, and Korean is available under a subdirectory.

### Diagram: Multi-Language Documentation Build Flow

```mermaid
flowchart LR
    A["docs/*.rst"] --> B["sphinx-build -b gettext"]
    B --> C[".pot files"]
    C --> D["msgmerge"]
    D --> E["docs/translated/en/LC_MESSAGES/*.po"]
    D --> F["docs/translated/ko/LC_MESSAGES/*.po"]
    E --> G["msgfmt"]
    F --> H["msgfmt"]
    G --> I[".mo files (en)"]
    H --> J[".mo files (ko)"]
    I --> K["sphinx-build -b html -Dlanguage=en"]
    J --> L["sphinx-build -b html -Dlanguage=ko"]
    K --> M["docs/.build/html/en/"]
    L --> N["docs/.build/html/ko/"]
    M --> O["build/docs/"]
    N --> P["build/docs/ko/"]
```
**Sources:**  
- [buildouts/translator.cfg:1-126]()

---

## Sphinx Extensions and Features

- **Autodoc:** Generates API documentation from docstrings.
- **Coverage:** Reports on documentation coverage.
- **sphinxarg.ext:** Documents command-line interfaces from argparse definitions.
- **Custom templates and static files:** Located in `docs/templates/` and `docs/static/`.

**Sources:**  
- [docs/conf.py:30-34, 37, 139]()

---

## Distribution and Upload

After building, documentation is uploaded to PyPI using the `upload_docs` command. The upload script checks for the presence of built documentation and uploads both English and Korean documentation.

**Upload Script Flow:**

```mermaid
flowchart TD
    A["build/docs/"] --> B["python setup.py upload_docs"]
    B --> C["PyPI documentation hosting"]
```
**Sources:**  
- [misc/docs-upload:1-18]()
- [buildouts/maintainer.cfg:13-18]()

---

## Summary Table: Key Code Entities

| Entity/Script                | File/Section                                 | Role                                      |
|------------------------------|----------------------------------------------|-------------------------------------------|
| Sphinx config                | `docs/conf.py`                              | Main documentation configuration          |
| Update translation catalogs  | `[docs-update-po]` in `buildouts/translator.cfg` | Extract and merge translation strings     |
| Build HTML docs              | `[docs-build]` in `buildouts/translator.cfg`      | Build HTML docs for all languages         |
| Build PDF docs               | `[docs-build-latex]` in `buildouts/translator.cfg` | Build PDF docs for all languages          |
| Upload docs                  | `[docs-upload]` in `buildouts/maintainer.cfg`     | Upload built docs to PyPI                 |
| Translation catalogs         | `docs/translated/<lang>/LC_MESSAGES/*.po`   | Language-specific translation files       |
| Compiled translations        | `docs/translated/<lang>/LC_MESSAGES/*.mo`   | Binary translation files for Sphinx       |
| HTML output                  | `docs/.build/html/<lang>/`                  | Built HTML documentation                  |
| PDF output                   | `dist/pyhwp.<lang>.pdf`                     | Built PDF documentation                   |

**Sources:**  
- [buildouts/translator.cfg:1-126]()
- [buildouts/maintainer.cfg:13-18]()
- [docs/conf.py:1-266]()
- [misc/docs-upload:1-18]()

---

## Related Topics

- For translation workflow and message catalog management, see [Internationalization (i18n)](#7.8).
- For the overall build and development environment, see [Build System](#7.2).
- For release and packaging, see [Release Process](#7.10).

---

**Sources for this page:**  
- [buildouts/translator.cfg:1-126]()
- [buildouts/maintainer.cfg:13-18]()
- [docs/conf.py:1-266]()
- [misc/docs-upload:1-18]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [buildouts/components/xalan-j-2.7.2.cfg](buildouts/components/xalan-j-2.7.2.cfg)
- [buildouts/developer.cfg](buildouts/developer.cfg)
- [buildouts/maintainer.cfg](buildouts/maintainer.cfg)
- [buildouts/tester.cfg](buildouts/tester.cfg)
- [buildouts/translator.cfg](buildouts/translator.cfg)
- [buildouts/user.cfg](buildouts/user.cfg)
- [classifiers.txt](classifiers.txt)
- [docs/conf.py](docs/conf.py)
- [ez_setup.py](ez_setup.py)
- [misc/docs-upload](misc/docs-upload)
- [setup.py](setup.py)
- [stdeb.cfg](stdeb.cfg)

</details>



This document describes the release process for the pyhwp project. It covers versioning, packaging, distribution to PyPI, and the associated automation and configuration files. The intended audience is developers and maintainers responsible for preparing and publishing new releases of pyhwp.

For information about the build system and development environment setup, see [Development Environment Setup](#7.1) and [Build System](#7.2). For documentation on dependency management, see [Dependency Management](#7.3). For continuous integration and automated testing, see [Continuous Integration](#7.6).

---

## Purpose and Scope

This page details the steps, scripts, and configuration files involved in:

- Bumping the version and updating release metadata
- Building source and binary distributions
- Uploading packages and documentation to PyPI
- Managing release artifacts and classifiers
- Automating release tasks with buildout and zest.releaser

It does **not** cover the details of the testing or documentation build systems themselves; see [Testing Framework](#7.4) and [Documentation Build System](#7.9) for those topics.

---

## Release Workflow Overview

The pyhwp release process is semi-automated and relies on a combination of Python packaging tools, buildout recipes, and shell scripts. The process ensures that all release artifacts are consistent, versioned, and include the necessary metadata and documentation.

### Diagram: Release Workflow and Code Entities

```mermaid
flowchart TD
    subgraph "Preparation"
        A["Edit VERSION.txt"]
        B["Edit CHANGES"]
        C["Edit classifiers.txt"]
    end

    subgraph "Build & Package"
        D["setup.py:main()"]
        E["python setup.py sdist bdist_wheel"]
        F["MANIFEST.in"]
    end

    subgraph "Documentation"
        G["docs/conf.py"]
        H["buildouts/translator.cfg"]
        I["buildouts/maintainer.cfg"]
        J["misc/docs-upload"]
    end

    subgraph "Upload"
        K["python setup.py upload"]
        L["python setup.py upload_docs"]
        M["bin/upload (buildout)"]
        N["bin/docs-upload (buildout)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> K
    F --> L
    G --> J
    H --> J
    I --> M
    J --> N
    M --> K
    N --> L
```

**Sources:**  
[setup.py:63-67,119-192,195-205](), [MANIFEST.in:1-47](), [classifiers.txt:1-17](), [docs/conf.py:1-266](), [buildouts/maintainer.cfg:1-36](), [buildouts/translator.cfg:1-126](), [misc/docs-upload:1-18]()

---

## Versioning and Metadata

### Version Number

- The version is stored in `VERSION.txt`.
- The `setup.py` script reads this file using the `get_version()` function to set the package version ([setup.py:63-67]()).
- Update `VERSION.txt` before each release.

### Classifiers and Metadata

- Classifiers are listed in `classifiers.txt` and loaded by `get_classifiers()` in `setup.py` ([setup.py:74-80]()).
- Update `classifiers.txt` to reflect the current status, supported Python versions, and license.

### Changelog

- The changelog is maintained in `CHANGES`.
- The long description for PyPI is built from `README` and `CHANGES` ([setup.py:69-71]()).

**Sources:**  
[setup.py:63-80](), [classifiers.txt:1-17]()

---

## Packaging

### Source and Binary Distributions

- The main packaging script is `setup.py`.
- The `main()` function in `setup.py` calls `setuptools.setup()` with all metadata and configuration ([setup.py:195-202]()).
- The `MANIFEST.in` file specifies which files are included in the source distribution ([MANIFEST.in:1-47]()).
- To build distributions, run:

  ```sh
  python setup.py sdist bdist_wheel
  ```

- The `package_data` and `package_dir` fields in `setup.py` ensure that non-code files (e.g., XSLT, locale, RNG schemas) are included ([setup.py:162-172]()).

### Entry Points

- Console scripts for command-line tools are defined in the `entry_points` section ([setup.py:180-189]()).

**Sources:**  
[setup.py:119-192,195-202](), [MANIFEST.in:1-47]()

---

## Documentation Packaging and Upload

- Sphinx configuration is in `docs/conf.py`.
- Documentation is built in multiple languages using buildout recipes in `buildouts/translator.cfg` ([buildouts/translator.cfg:1-126]()).
- The `docs-upload` buildout part in `buildouts/maintainer.cfg` wraps the `misc/docs-upload` script to upload built documentation to PyPI ([buildouts/maintainer.cfg:13-18](), [misc/docs-upload:1-18]()).
- To upload documentation:

  ```sh
  bin/docs-upload
  ```

  This runs `python setup.py upload_docs` with the appropriate directory.

**Sources:**  
[docs/conf.py:1-266](), [buildouts/translator.cfg:1-126](), [buildouts/maintainer.cfg:13-18](), [misc/docs-upload:1-18]()

---

## Automated Release Tasks

### Buildout Recipes

- The `buildouts/maintainer.cfg` file defines buildout parts for release tasks, including `upload`, `test-upload`, `test-pypi`, and `docs-upload` ([buildouts/maintainer.cfg:13-36]()).
- These parts generate shell scripts in the `bin/` directory for maintainers to run.

### Zest.releaser Integration

- The `zest.releaser` tool is included as a dependency in the maintainer buildout for automating version bumps, tagging, and uploads ([buildouts/maintainer.cfg:10-11]()).

### Debian Packaging

- The `stdeb.cfg` file provides configuration for building Debian packages ([stdeb.cfg:1-3]()).

**Sources:**  
[buildouts/maintainer.cfg:1-36](), [stdeb.cfg:1-3]()

---

## Release Checklist

| Step | Description | File/Command |
|------|-------------|--------------|
| 1 | Update `VERSION.txt`, `CHANGES`, and `classifiers.txt` | Manual edit |
| 2 | Build source and wheel distributions | `python setup.py sdist bdist_wheel` |
| 3 | Build documentation | `bin/docs-build` (via buildout) |
| 4 | Run tests and verify artifacts | See [Testing Framework](#7.4) |
| 5 | Upload package to PyPI | `python setup.py upload` or `bin/upload` |
| 6 | Upload documentation to PyPI | `bin/docs-upload` |
| 7 | Tag release in VCS | Manual or via zest.releaser |
| 8 | (Optional) Build and upload Debian package | See `stdeb.cfg` |

**Sources:**  
[setup.py:63-80,119-192,195-202](), [MANIFEST.in:1-47](), [buildouts/maintainer.cfg:1-36](), [stdeb.cfg:1-3]()

---

## Diagram: Code Entities Involved in Release

```mermaid
graph TD
    subgraph "Release Files"
        V["VERSION.txt"]
        C["CHANGES"]
        CL["classifiers.txt"]
        M["MANIFEST.in"]
        S["setup.py"]
        ST["stdeb.cfg"]
    end

    subgraph "Buildout Configs"
        BM["buildouts/maintainer.cfg"]
        BT["buildouts/translator.cfg"]
    end

    subgraph "Scripts"
        DU["misc/docs-upload"]
        BU["bin/upload"]
        BDU["bin/docs-upload"]
    end

    V --> S
    C --> S
    CL --> S
    M --> S
    S --> BU
    S --> BDU
    BM --> BU
    BM --> BDU
    BT --> BDU
    DU --> BDU
    ST --> S
```

**Sources:**  
[setup.py:63-80,119-192,195-202](), [MANIFEST.in:1-47](), [classifiers.txt:1-17](), [buildouts/maintainer.cfg:1-36](), [buildouts/translator.cfg:1-126](), [misc/docs-upload:1-18](), [stdeb.cfg:1-3]()

---

## Notes and Best Practices

- Always ensure that the version in `VERSION.txt` matches the intended release.
- Update the changelog and classifiers before building distributions.
- Use the buildout-generated scripts (`bin/upload`, `bin/docs-upload`) for consistent uploads.
- Run the full test suite before releasing (see [Testing Framework](#7.4)).
- For documentation on internationalization and translation workflow, see [Internationalization (i18n)](#7.8).
- For troubleshooting packaging or upload issues, see [Troubleshooting Guide](#9.4).

---

**Summary of Key Files and Their Roles**

| File/Script                  | Purpose                                      |
|------------------------------|----------------------------------------------|
| `setup.py`                   | Main packaging and build script              |
| `MANIFEST.in`                | Specifies files to include in sdist          |
| `VERSION.txt`                | Stores the current version                   |
| `CHANGES`                    | Changelog for releases                       |
| `classifiers.txt`            | PyPI classifiers                            |
| `buildouts/maintainer.cfg`   | Buildout config for release automation       |
| `buildouts/translator.cfg`   | Buildout config for docs/i18n                |
| `misc/docs-upload`           | Script to upload documentation               |
| `bin/upload`                 | Buildout-generated script for PyPI upload    |
| `bin/docs-upload`            | Buildout-generated script for docs upload    |
| `stdeb.cfg`                  | Debian packaging configuration               |

**Sources:**  
[setup.py:1-206](), [MANIFEST.in:1-47](), [classifiers.txt:1-17](), [buildouts/maintainer.cfg:1-36](), [buildouts/translator.cfg:1-126](), [misc/docs-upload:1-18](), [stdeb.cfg:1-3]()

---

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [classifiers.txt](classifiers.txt)
- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [ez_setup.py](ez_setup.py)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)
- [setup.py](setup.py)

</details>



This document provides a comprehensive reference to the public API of the pyhwp library, focusing on the modules, classes, and functions available for programmatic use. It is intended for developers who wish to use pyhwp as a library for parsing, analyzing, or converting HWP v5 documents.

- For architectural overviews and internal design, see [Core Library Architecture](#3).
- For command-line tool usage, see [Command-Line Tools](#4).
- For details on the binary and XML model systems, see [Binary Models](#3.3) and [XML Models and Tree Operations](#3.4).

---

## Purpose and Scope

This page documents the main modules and APIs exposed by the pyhwp library, including:

- Core modules for file structure and record parsing
- Binary and XML model APIs
- Storage and data I/O abstractions
- Utility modules and tag identifiers

It does **not** cover command-line interface usage, XSLT conversion details, or build/test infrastructure. For those, refer to the appropriate sections in the documentation.

---

## System Overview: pyhwp API Surface

The following diagram maps the main API modules to their roles in the HWP document processing pipeline.

### Diagram: "pyhwp API Modules and Their Roles"

```mermaid
flowchart TD
    subgraph "HWP File Input"
        HWPFile["HWP v5 File"]
    end

    subgraph "Core Parsing"
        filestructure["hwp5.filestructure"]
        recordstream["hwp5.recordstream"]
        tagids["hwp5.tagids"]
    end

    subgraph "Model Layers"
        binmodel["hwp5.binmodel"]
        bintype["hwp5.bintype"]
        xmlmodel["hwp5.xmlmodel"]
        xmlformat["hwp5.xmlformat"]
        treeop["hwp5.treeop"]
    end

    subgraph "Storage & I/O"
        storage["hwp5.storage"]
        dataio["hwp5.dataio"]
    end

    subgraph "Utilities"
        utils["hwp5.utils"]
    end

    HWPFile --> storage
    storage --> filestructure
    filestructure --> recordstream
    recordstream --> tagids
    recordstream --> binmodel
    binmodel --> bintype
    binmodel --> xmlmodel
    xmlmodel --> xmlformat
    xmlmodel --> treeop
    filestructure --> dataio
    dataio --> binmodel
    dataio --> xmlmodel
    filestructure --> utils
```

**Sources:**  
- [docs/hwp5.rst:1-63]()
- [setup.py:147-156]()

---

## 1. Core Modules

The core modules provide the foundational APIs for parsing and representing the structure of HWP files.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.filestructure`  | High-level file structure and document interface |
| `hwp5.recordstream`   | Record stream parsing (tag, size, payload)       |
| `hwp5.tagids`         | Tag identifier constants (HWPTAG_*)              |
| `hwp5.utils`          | General utility functions                        |

### Diagram: "Core Module Relationships"

```mermaid
flowchart LR
    filestructure["hwp5.filestructure"] --> recordstream["hwp5.recordstream"]
    recordstream --> tagids["hwp5.tagids"]
    filestructure --> utils["hwp5.utils"]
```

**Sources:**  
- [docs/hwp5.rst:4-13]()

---

## 2. Binary Model API

The binary model API provides classes and functions for representing and manipulating the binary structures found in HWP files.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.binmodel`       | Binary model classes for HWP records             |
| `hwp5.bintype`        | Type definitions for binary fields               |

- Use these modules to access low-level document structures, such as paragraphs, sections, and controls, as Python objects.

**Sources:**  
- [docs/hwp5.rst:14-18]()

---

## 3. XML Model API

The XML model API enables conversion of HWP document structures into XML trees for further processing or transformation.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.xmlmodel`       | XML model builder for HWP documents              |
| `hwp5.xmlformat`      | XML formatting utilities                        |
| `hwp5.treeop`         | Tree manipulation operations for XML             |

- These modules are used internally for format conversion (e.g., to ODT, HTML) and for exposing document structure in a standard XML form.

**Sources:**  
- [docs/hwp5.rst:19-28]()

---

## 4. Storage API

The storage API abstracts access to the OLE compound file format used by HWP v5 documents.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.storage`        | OLE storage abstraction and stream access        |

- This module provides a uniform interface for reading internal streams (e.g., `FileHeader`, `DocInfo`, `BodyText`, `BinData`) from HWP files.

**Sources:**  
- [docs/hwp5.rst:29-33]()

---

## 5. Data I/O API

The data I/O API provides functions for reading and writing HWP data structures, supporting both binary and XML models.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.dataio`         | Data input/output for HWP structures             |

- Use this module to serialize or deserialize document components.

**Sources:**  
- [docs/hwp5.rst:34-38]()

---

## 6. Tag Identifiers

The tag identifier module defines constants for all known HWP record types.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.tagids`         | HWPTAG_* constants for record identification     |

- These constants are used throughout the parsing pipeline to identify and dispatch record types.

**Sources:**  
- [docs/hwp5.rst:39-43]()

---

## 7. Platform and Import Helpers

Additional modules provide platform abstraction and import utilities.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.plat`           | Platform-specific utilities                      |
| `hwp5.importhelper`   | Import helper functions                          |

**Sources:**  
- [docs/hwp5.rst:44-53]()

---

## 8. Utility Modules

General-purpose utilities for string handling, encoding, and other common tasks.

| Module                | Description                                      |
|-----------------------|--------------------------------------------------|
| `hwp5.utils`          | Utility functions used across the codebase       |

**Sources:**  
- [docs/hwp5.rst:59-63]()

---

## 9. API Module-to-Code Mapping

The following diagram bridges the natural language system names to their corresponding code modules and main classes/functions.

### Diagram: "API System Names to Code Entities"

```mermaid
flowchart TD
    "HWPFileStructure"["hwp5.filestructure"]
    "RecordStream"["hwp5.recordstream"]
    "TagIDs"["hwp5.tagids"]
    "BinaryModel"["hwp5.binmodel"]
    "BinaryType"["hwp5.bintype"]
    "XMLModel"["hwp5.xmlmodel"]
    "XMLFormat"["hwp5.xmlformat"]
    "TreeOp"["hwp5.treeop"]
    "Storage"["hwp5.storage"]
    "DataIO"["hwp5.dataio"]
    "Utils"["hwp5.utils"]

    "HWPFileStructure" --> "RecordStream"
    "RecordStream" --> "TagIDs"
    "RecordStream" --> "BinaryModel"
    "BinaryModel" --> "BinaryType"
    "BinaryModel" --> "XMLModel"
    "XMLModel" --> "XMLFormat"
    "XMLModel" --> "TreeOp"
    "HWPFileStructure" --> "Storage"
    "HWPFileStructure" --> "DataIO"
    "HWPFileStructure" --> "Utils"
```

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## 10. Package Structure

The following table summarizes the main packages and subpackages as defined in the distribution.

| Package/Subpackage                | Purpose                                 |
|-----------------------------------|-----------------------------------------|
| `hwp5`                            | Top-level package                       |
| `hwp5.binmodel`                   | Binary model classes                    |
| `hwp5.binmodel.controls`          | Control-specific binary models          |
| `hwp5.plat`                       | Platform abstraction                    |
| `hwp5.plat._uno`                  | UNO integration (LibreOffice)           |
| `hwp5.proc`                       | Processing utilities                    |
| `hwp5.storage`                    | Storage abstraction                     |
| `hwp5.transforms`                 | Transformation utilities                |

**Sources:**  
- [setup.py:147-156]()

---

## 11. Entry Points and Usage

The following entry points are provided for command-line tools, but the underlying modules can also be imported and used directly in Python code.

| Entry Point      | Module/Function                | Description                |
|------------------|-------------------------------|----------------------------|
| `hwp5proc`       | `hwp5.hwp5proc:main`          | Document analysis CLI      |
| `hwp5odt`        | `hwp5.hwp5odt:main`           | ODT conversion CLI         |
| `hwp5txt`        | `hwp5.hwp5txt:main`           | Text extraction CLI        |
| `hwp5html`       | `hwp5.hwp5html:main`          | HTML conversion CLI        |
| `hwp5view`       | `hwp5.hwp5view:main`          | Document viewer CLI        |
| `hwp5spec`       | `hwp5.binspec:main`           | Binary spec utility        |

**Sources:**  
- [setup.py:180-189]()

---

## 12. Further Reading

- For details on the parsing pipeline and how these modules interact, see [Parsing Pipeline](#3.2).
- For binary model details, see [Binary Model API](#8.2).
- For XML model details, see [XML Model API](#8.3).
- For storage abstraction, see [Storage API](#8.4).
- For data I/O, see [Data I/O API](#8.5).

---

**End of API Reference**

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



This document provides a technical reference for the **core modules** of the `pyhwp` codebase, focusing on the foundational components that enable HWP v5 document parsing, record handling, tag identification, and utility operations. It is intended for developers and advanced users who need to understand or extend the low-level internals of the `hwp5` package.

**Scope:**  
- This page covers the following modules: `filestructure`, `recordstream`, `tagids`, `utils`, and other essential core modules.
- For details on the binary model API, see [8.2].
- For XML model APIs, see [8.3].
- For storage abstractions, see [8.4].
- For data I/O, see [8.5].

---

## Purpose of Core Modules

The core modules provide the basic building blocks for all higher-level operations in `pyhwp`. They are responsible for:

- Defining the structure of HWP files and their internal streams.
- Parsing and iterating over HWP record streams.
- Mapping and interpreting HWP tag identifiers.
- Providing platform and utility functions used throughout the codebase.

These modules are used by both the binary and XML model layers, as well as by command-line tools and converters.

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Overview Diagram: Core Module Relationships

**Diagram: "Core Module Relationships and Code Entities"**

```mermaid
graph TD
    subgraph "hwp5 Core"
        filestructure["hwp5.filestructure"]
        recordstream["hwp5.recordstream"]
        tagids["hwp5.tagids"]
        utils["hwp5.utils"]
        plat["hwp5.plat"]
        importhelper["hwp5.importhelper"]
    end

    subgraph "Model Layers"
        binmodel["hwp5.binmodel"]
        xmlmodel["hwp5.xmlmodel"]
        treeop["hwp5.treeop"]
    end

    subgraph "I/O and Storage"
        storage["hwp5.storage"]
        dataio["hwp5.dataio"]
    end

    filestructure --> recordstream
    recordstream --> tagids
    recordstream --> utils
    binmodel --> filestructure
    binmodel --> recordstream
    xmlmodel --> filestructure
    xmlmodel --> recordstream
    xmlmodel --> treeop
    storage --> filestructure
    dataio --> filestructure
    plat --> utils
    importhelper --> utils
```

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Module Summaries

The following table summarizes the main core modules and their primary responsibilities:

| Module                  | Purpose                                                                 |
|-------------------------|-------------------------------------------------------------------------|
| `hwp5.filestructure`    | Defines the structure and layout of HWP v5 files and their streams.     |
| `hwp5.recordstream`     | Provides classes and functions for parsing and iterating HWP records.   |
| `hwp5.tagids`           | Maps HWP record tag IDs to symbolic names and descriptions.             |
| `hwp5.utils`            | Utility functions for data conversion, bit manipulation, etc.           |
| `hwp5.plat`             | Platform-specific helpers and compatibility shims.                      |
| `hwp5.importhelper`     | Helpers for dynamic import and module loading.                          |

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Detailed Module Descriptions

### 1. `hwp5.filestructure`

- **Role:**  
  Defines the logical and physical structure of HWP v5 files, including the organization of OLE streams such as `FileHeader`, `DocInfo`, `BodyText`, and `BinData`.
- **Key Entities:**  
  - Data structure definitions for streams and sections.
  - Constants for stream names and offsets.

**Sources:**  
- [docs/hwp5.rst:4-8]()

---

### 2. `hwp5.recordstream`

- **Role:**  
  Implements the parsing of HWP record streams, which are sequences of tagged records (each with a tag ID, size, and payload).
- **Key Entities:**  
  - Record stream iterator classes.
  - Functions for reading, seeking, and extracting records.
  - Integration with tag ID mapping.

**Sources:**  
- [docs/hwp5.rst:9-13]()

---

### 3. `hwp5.tagids`

- **Role:**  
  Provides symbolic names and descriptions for HWP record tag IDs (e.g., `HWPTAG_PARA_TEXT`, `HWPTAG_PARA_HEADER`).
- **Key Entities:**  
  - Tag ID constants.
  - Lookup tables for tag name and description.

**Sources:**  
- [docs/hwp5.rst:39-43]()

---

### 4. `hwp5.utils`

- **Role:**  
  Supplies utility functions used throughout the codebase, such as byte/bit manipulation, encoding conversions, and miscellaneous helpers.
- **Key Entities:**  
  - Data conversion functions.
  - Bitfield extraction utilities.

**Sources:**  
- [docs/hwp5.rst:59-63]()

---

### 5. `hwp5.plat`

- **Role:**  
  Contains platform-specific compatibility code, such as handling differences between Python versions or operating systems.
- **Key Entities:**  
  - Compatibility shims.
  - Platform detection logic.

**Sources:**  
- [docs/hwp5.rst:44-48]()

---

### 6. `hwp5.importhelper`

- **Role:**  
  Provides helper functions for dynamic import and module loading, supporting plugin-like extensibility.
- **Key Entities:**  
  - Dynamic import functions.

**Sources:**  
- [docs/hwp5.rst:49-53]()

---

## Code-to-System Mapping Diagram

**Diagram: "Mapping System Functions to Code Entities"**

```mermaid
flowchart TD
    A["HWP File Parsing"]
    B["Record Stream Iteration"]
    C["Tag ID Mapping"]
    D["Utility Operations"]
    E["Platform Compatibility"]
    F["Dynamic Import"]

    filestructure["hwp5.filestructure"]
    recordstream["hwp5.recordstream"]
    tagids["hwp5.tagids"]
    utils["hwp5.utils"]
    plat["hwp5.plat"]
    importhelper["hwp5.importhelper"]

    A --> filestructure
    B --> recordstream
    C --> tagids
    D --> utils
    E --> plat
    F --> importhelper
```

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Example: Record Stream Parsing Flow

The following diagram illustrates how the core modules interact during the parsing of an HWP record stream:

**Diagram: "Record Stream Parsing Flow"**

```mermaid
sequenceDiagram
    participant Storage as "hwp5.storage"
    participant FS as "hwp5.filestructure"
    participant RS as "hwp5.recordstream"
    participant TID as "hwp5.tagids"
    participant Utils as "hwp5.utils"

    Storage->>FS: Open HWP OLE stream
    FS->>RS: Provide stream structure info
    RS->>RS: Iterate records (tag, size, payload)
    RS->>TID: Lookup tag name/description
    RS->>Utils: Use utility functions for data extraction
```

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Usage Context

The core modules are used by:

- The **binary model layer** (`hwp5.binmodel`, see [8.2]) for low-level data structure parsing.
- The **XML model layer** (`hwp5.xmlmodel`, see [8.3]) for building document trees.
- The **command-line tools** (see [4]) for document inspection and conversion.
- The **storage and I/O layers** (`hwp5.storage`, `hwp5.dataio`, see [8.4], [8.5]) for reading and writing HWP data.

---

## Summary Table: Core Module Responsibilities

| Module                | Main Responsibilities                                  | Used By                        |
|-----------------------|--------------------------------------------------------|--------------------------------|
| `filestructure`       | File/stream structure definitions                      | All parsing/model layers       |
| `recordstream`        | Record iteration and parsing                           | Models, CLI tools              |
| `tagids`              | Tag ID mapping and lookup                              | Record parsing, models         |
| `utils`               | Data conversion, bit/byte utilities                    | All modules                    |
| `plat`                | Platform compatibility                                | All modules                    |
| `importhelper`        | Dynamic import support                                 | Plugin/extensibility features  |

**Sources:**  
- [docs/hwp5.rst:1-63]()

---

## Further Reading

- For binary model API details, see [8.2].
- For XML model API, see [8.3].
- For storage and I/O, see [8.4] and [8.5].
- For the overall parsing pipeline, see [3.2].

---

**Sources for this page:**  
- [docs/hwp5.rst:1-63]()

---

# Page: Binary Model API

# Binary Model API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



This document describes the Binary Model API in pyhwp, focusing on the modules and constructs that represent and parse HWP v5 binary structures in Python. It covers the purpose, architecture, and main code entities of the binary model system, with references to the relevant modules and classes. 

**Scope:**  
- This page documents the API for working with HWP binary models, specifically the `binmodel` and `bintype` modules.
- For information about the XML modeling layer, see [XML Model API](#8.3).
- For a conceptual overview of binary models and their role in the parsing pipeline, see [Binary Models](#3.3).
- For details on the overall parsing pipeline, see [Parsing Pipeline](#3.2).

---

## Purpose and Scope

The Binary Model API provides programmatic access to the low-level binary structures of HWP v5 documents. It enables:
- Parsing of HWP records into Python objects.
- Inspection and manipulation of binary data fields.
- Mapping of HWP tag IDs to structured Python representations.

This API is primarily used by the core parsing pipeline and by tools that require direct access to the HWP binary format, such as `hwp5proc`'s `models` and `find` subcommands.

**Sources:**  
_No direct code citations for this section; see subsequent sections for details._

---

## System Overview

The binary model system is implemented mainly in the following modules:
- `hwp5.binmodel`
- `hwp5.bintype`

These modules define:
- Data structures for each HWP record type.
- Field definitions and type mappings.
- Parsing logic to convert raw record payloads into Python objects.

### Diagram: Binary Model System in pyhwp

```mermaid
flowchart TD
    "hwp5.recordstream"["hwp5/recordstream.py"]
    "hwp5.binmodel"["hwp5/binmodel.py"]
    "hwp5.bintype"["hwp5/bintype.py"]
    "HWPTAG_*"["HWPTAG_* constants"]
    "BinaryModelClass"["Binary Model Classes"]
    "ParsedModelInstance"["Parsed Model Instance"]

    "hwp5.recordstream" -->|"yields records with tagid, payload"| "hwp5.binmodel"
    "hwp5.binmodel" -->|"uses field definitions from"| "hwp5.bintype"
    "hwp5.binmodel" -->|"maps tagid to"| "BinaryModelClass"
    "BinaryModelClass" -->|"instantiated as"| "ParsedModelInstance"
    "HWPTAG_*" -->|"used for tagid dispatch"| "hwp5.binmodel"
```

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Key Concepts

### HWP Record Structure

Each HWP v5 document is composed of a sequence of records. Each record has:
- A tag ID (`tagid`), identifying the record type (e.g., `HWPTAG_PARA_HEADER`).
- A size, indicating the length of the payload.
- A binary payload, containing the record's data.

The Binary Model API provides a mapping from tag IDs to Python classes, each describing the fields and structure of a specific record type.

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Main Modules and Their Roles

| Module                | Role                                                                 |
|-----------------------|----------------------------------------------------------------------|
| `hwp5.binmodel`       | Main entry point for binary model parsing. Maps tag IDs to model classes, parses payloads, and provides model instances. |
| `hwp5.bintype`        | Defines field types, structures, and type mapping logic for binary models. Used by `binmodel` to interpret payloads.     |

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Core API Entities

### 1. Model Class Registry

The binary model system maintains a registry mapping HWP tag IDs to Python classes. Each class represents a record type and defines its fields.

- **Tag ID Constants:** Tag IDs such as `HWPTAG_PARA_HEADER`, `HWPTAG_PARA_TEXT`, etc., are used for dispatch.
- **Model Classes:** Each record type (e.g., paragraph header, text, char shape) has a corresponding class.

**Example Table: Tag ID to Model Class Mapping**

| Tag ID Constant         | Model Class Name         | Description                        |
|------------------------|-------------------------|------------------------------------|
| `HWPTAG_PARA_HEADER`   | `ParaHeader`            | Paragraph header record            |
| `HWPTAG_PARA_TEXT`     | `ParaText`              | Paragraph text record              |
| `HWPTAG_PARA_CHAR_SHAPE` | `ParaCharShape`        | Character shape record             |
| `HWPTAG_PARA_LINE_SEG` | `ParaLineSeg`           | Line segment record                |
| `HWPTAG_CTRL_HEADER`   | `CtrlHeader`            | Control header record              |
| ...                    | ...                     | ...                                |

**Sources:**  
- [hwp5/binmodel.py:1-]( )

---

### 2. Model Class Structure

Each model class defines:
- Field names and types (e.g., `level: int`, `seqno: int`).
- Parsing logic to extract fields from the binary payload.
- Optionally, methods for pretty-printing or further processing.

**Diagram: Example Model Class Structure**

```mermaid
classDiagram
    class ParaHeader {
        int level
        int seqno
        ...
        <<parses payload>>
    }
    class ParaText {
        bytes text
        ...
        <<parses payload>>
    }
    class ParaCharShape {
        ...
    }
    class ParaLineSeg {
        ...
    }
    class CtrlHeader {
        ...
    }
```

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

### 3. Field Type System

The `bintype` module provides a type system for binary fields, including:
- Primitive types (e.g., `int`, `uint32`, `bytes`).
- Composite types (e.g., arrays, structs).
- Type descriptors used by model classes to parse payloads.

**Table: Example Field Types**

| Field Type      | Description                        |
|-----------------|------------------------------------|
| `int`           | Signed integer                     |
| `uint32`        | Unsigned 32-bit integer            |
| `bytes`         | Raw byte sequence                  |
| `array`         | Repeated field of a given type     |
| `struct`        | Nested structure                   |

**Sources:**  
- [hwp5/bintype.py:1-]( )

---

## Parsing Workflow

### Diagram: Binary Model Parsing Pipeline

```mermaid
flowchart TD
    "RecordStream"["recordstream.RecordStream"]
    "Record"["record (tagid, payload)"]
    "binmodel.parse_record"["binmodel.parse_record()"]
    "ModelClass"["ModelClass (e.g., ParaHeader)"]
    "ModelInstance"["ModelInstance"]

    "RecordStream" -->|"yields"| "Record"
    "Record" -->|"input to"| "binmodel.parse_record"
    "binmodel.parse_record" -->|"dispatches by tagid"| "ModelClass"
    "ModelClass" -->|"parses payload"| "ModelInstance"
```

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Example: Model Instance Representation

A parsed model instance is typically a Python object with named fields corresponding to the record's structure. For example, a paragraph header record might be represented as:

| Field Name | Value (example) |
|------------|-----------------|
| `level`    | 2               |
| `seqno`    | 196             |
| `tagid`    | 66 (`HWPTAG_PARA_HEADER`) |
| ...        | ...             |

This structure allows for easy inspection and manipulation of HWP document internals.

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Relationship to Other Systems

- The Binary Model API is used by the record parsing layer (see [Parsing Pipeline](#3.2)) and feeds into higher-level systems such as the XML modeling layer ([XML Model API](#8.3)).
- Command-line tools such as `hwp5proc` use the binary model system for deep inspection and search operations.

### Diagram: Integration with pyhwp Core

```mermaid
flowchart LR
    "recordstream.RecordStream"["recordstream.RecordStream"]
    "binmodel"["binmodel"]
    "bintype"["bintype"]
    "xmlmodel"["xmlmodel"]
    "hwp5proc.models"["hwp5proc models/find"]

    "recordstream.RecordStream" -->|"yields records"| "binmodel"
    "binmodel" -->|"uses"| "bintype"
    "binmodel" -->|"provides models to"| "xmlmodel"
    "binmodel" -->|"used by"| "hwp5proc.models"
```

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

## Summary

The Binary Model API in pyhwp provides a structured, extensible way to parse and interact with the binary records of HWP v5 documents. It is a foundational component for both low-level inspection and higher-level document conversion workflows.

**Sources:**  
- [hwp5/binmodel.py:1-]( )
- [hwp5/bintype.py:1-]( )

---

# Page: XML Model API

# XML Model API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



This document describes the XML Model API in pyhwp, focusing on the modules and classes that represent, manipulate, and transform HWP document structures as XML trees. It covers the design, main entry points, and usage patterns for working with XML models in the context of HWP v5 document parsing and conversion.

**Scope:**  
- This page documents the `hwp5.xmlmodel`, `hwp5.xmlformat`, and `hwp5.treeop` modules, which together provide the XML modeling and tree manipulation layer in pyhwp.
- For information about the binary model API (the lower-level, non-XML representation), see [Binary Model API](#8.2).
- For details on the overall parsing pipeline and how the XML model fits into it, see [Parsing Pipeline](#3.2).
- For information about XSLT-based document conversion, see [XSLT Conversion System](#5).

---

## Purpose of the XML Model Layer

The XML Model API provides a structured, tree-based representation of HWP documents, enabling:
- High-level manipulation and inspection of document content and structure.
- Transformation to other formats (ODT, HTML, TXT) via XSLT or other XML-based tools.
- Easier integration with external XML processing libraries.

The XML model is constructed from the parsed binary records and models, and serves as the canonical intermediate representation for most conversion and analysis workflows in pyhwp.

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## System Overview and Code Entities

### Diagram: "XML Model Layer and Code Entities"

```mermaid
flowchart TD
    subgraph "HWP Parsing Pipeline"
        A["hwp5.recordstream"]
        B["hwp5.binmodel"]
        C["hwp5.xmlmodel"]
        D["hwp5.xmlformat"]
        E["hwp5.treeop"]
    end

    A --> B
    B --> C
    C --> D
    C --> E

    C["hwp5.xmlmodel"] -->|builds| F["XML ElementTree"]
    D["hwp5.xmlformat"] -->|format/serialize| F
    E["hwp5.treeop"] -->|manipulate| F
```

- `hwp5.recordstream`: Parses raw HWP records.
- `hwp5.binmodel`: Builds binary models from records.
- `hwp5.xmlmodel`: Converts binary models to XML trees.
- `hwp5.xmlformat`: Handles XML formatting and serialization.
- `hwp5.treeop`: Provides tree manipulation utilities.

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Main Modules and Their Roles

| Module              | Purpose                                                                 |
|---------------------|-------------------------------------------------------------------------|
| `hwp5.xmlmodel`     | Defines the XML model structure and conversion from binary models.       |
| `hwp5.xmlformat`    | Provides XML formatting, pretty-printing, and serialization utilities.   |
| `hwp5.treeop`       | Supplies tree traversal, search, and manipulation functions for XML.     |

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Key Classes and Functions

### 1. `hwp5.xmlmodel`

- **Purpose:**  
  Converts parsed binary models into an XML tree structure, typically using Python's `ElementTree` or similar APIs.
- **Typical Usage:**  
  - Entry point for building the XML representation of an HWP document.
  - Used by command-line tools (e.g., `hwp5proc xml`) and converters (e.g., `hwp5odt`, `hwp5html`).

**Key Entities:**
- Functions/classes for model-to-XML conversion (see [hwp5.xmlmodel]()).

### 2. `hwp5.xmlformat`

- **Purpose:**  
  Handles formatting, pretty-printing, and serialization of XML trees for output or further processing.
- **Typical Usage:**  
  - Ensures XML output is human-readable and conforms to expected standards.
  - Used in conversion pipelines and for debugging.

**Key Entities:**
- Formatting and serialization utilities (see [hwp5.xmlformat]()).

### 3. `hwp5.treeop`

- **Purpose:**  
  Provides utilities for traversing, searching, and modifying XML trees.
- **Typical Usage:**  
  - Used internally by converters and tools to manipulate document structure.
  - Supports operations like subtree extraction, node replacement, and attribute updates.

**Key Entities:**
- Tree traversal and manipulation functions (see [hwp5.treeop]()).

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Diagram: "XML Model API Usage in Conversion Pipeline"

```mermaid
flowchart TD
    subgraph "Command-Line Tool"
        PROC["hwp5proc xml"]
        ODT["hwp5odt"]
        HTML["hwp5html"]
    end

    PROC -->|calls| XMLMODEL["hwp5.xmlmodel"]
    ODT -->|calls| XMLMODEL
    HTML -->|calls| XMLMODEL

    XMLMODEL -->|builds| XMLTREE["ElementTree"]
    XMLTREE -->|formatted by| XMLFORMAT["hwp5.xmlformat"]
    XMLTREE -->|manipulated by| TREEOP["hwp5.treeop"]
    XMLTREE -->|output| XSLT["XSLT Processor"]
```

- Tools like `hwp5proc xml`, `hwp5odt`, and `hwp5html` invoke the XML model layer to obtain a structured XML tree.
- The tree is then formatted, manipulated, or transformed as needed.

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Example Workflow

1. **Parse HWP file:**  
   The document is parsed into binary models using the lower-level pipeline.
2. **Build XML model:**  
   The binary model is converted to an XML tree using `hwp5.xmlmodel`.
3. **Manipulate XML tree:**  
   The tree can be traversed or modified using `hwp5.treeop`.
4. **Format/serialize XML:**  
   The tree is formatted and serialized for output using `hwp5.xmlformat`.
5. **Transform or export:**  
   The XML can be further processed by XSLT or exported to other formats.

| Step                | Module(s) Involved         |
|---------------------|---------------------------|
| Parse HWP           | `hwp5.recordstream`, `hwp5.binmodel` |
| Build XML           | `hwp5.xmlmodel`           |
| Manipulate XML      | `hwp5.treeop`             |
| Format/Serialize    | `hwp5.xmlformat`          |
| Transform/Export    | External (XSLT, etc.)     |

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Integration Points

- **Command-Line Tools:**  
  The XML model API is used by tools such as `hwp5proc xml`, `hwp5odt`, and `hwp5html` to provide XML output or as an intermediate step in format conversion.
- **Conversion Engine:**  
  The XML tree produced by the XML model API is the input to XSLT-based transformations for ODT, HTML, and TXT output.

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Summary Table: XML Model API Components

| Component         | Code Location         | Main Responsibility                |
|-------------------|----------------------|------------------------------------|
| XML Model Builder | `hwp5/xmlmodel.py`   | Build XML tree from binary models  |
| XML Formatter     | `hwp5/xmlformat.py`  | Format and serialize XML trees     |
| Tree Operations   | `hwp5/treeop.py`     | Traverse and manipulate XML trees  |

**Sources:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

## Further Reading

- For binary model details, see [Binary Model API](#8.2).
- For the overall parsing pipeline, see [Parsing Pipeline](#3.2).
- For XSLT-based conversion, see [XSLT Conversion System](#5).

---

**Sources for this page:**  
- [docs/hwp5.rst:19-28]()
- [docs/hwp5.rst:54-57]()

---

# Page: Storage API

# Storage API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)

</details>



## Purpose and Scope

This document describes the Storage API in pyhwp, focusing on the abstraction layer for accessing HWP v5 document storage. The Storage API provides a unified interface for reading and interacting with the internal streams of HWP files, which are typically stored in OLE Compound File format. This API is essential for all higher-level parsing and conversion operations in pyhwp.

This page covers:
- The design and responsibilities of the storage abstraction.
- Key classes and functions in the `hwp5.storage` module.
- How the Storage API interacts with the rest of the parsing pipeline.

For details on the overall parsing pipeline, see [Parsing Pipeline](#3.2). For information about binary and XML model APIs, see [Binary Model API](#8.2) and [XML Model API](#8.3). For compression handling, see [Compression Handling](#3.6).

---

## Overview of the Storage Layer

The Storage API is responsible for providing access to the internal streams of an HWP v5 document. HWP files are typically OLE Compound Files, which contain multiple named streams such as `FileHeader`, `DocInfo`, `BodyText`, and `BinData`. The storage layer abstracts the details of OLE file access and exposes a consistent interface for reading these streams.

### Key Responsibilities

- Open and close HWP files (OLE containers).
- List available streams and directories.
- Read raw data from named streams.
- Provide stream metadata (size, existence, etc.).
- Abstract away the underlying storage implementation (OLE, ZIP, or others).

#### Diagram: Storage Layer in the pyhwp Pipeline

```mermaid
flowchart LR
    "HWPFile(.hwp)"["HWPFile(.hwp)"]
    "hwp5.storage.open_storage"["hwp5.storage.open_storage()"]
    "Storage"["Storage (class)"]
    "olefile.OleFileIO"["olefile.OleFileIO"]
    "Streams"["Streams: 'FileHeader', 'DocInfo', 'BodyText', ..."]
    "hwp5.recordstream.RecordStream"["hwp5.recordstream.RecordStream"]

    "HWPFile(.hwp)" -->|"open"| "hwp5.storage.open_storage"
    "hwp5.storage.open_storage" -->|"returns"| "Storage"
    "Storage" -->|"uses"| "olefile.OleFileIO"
    "Storage" -->|"provides access to"| "Streams"
    "Streams" -->|"read by"| "hwp5.recordstream.RecordStream"
```
Sources: [docs/hwp5.rst:29-32]()

---

## Main Components of the Storage API

The Storage API is implemented in the `hwp5.storage` module. The main code entities are:

| Symbol / Entity                | Description                                                      |
|------------------------------- |------------------------------------------------------------------|
| `Storage` (class)              | Main abstraction for HWP file storage.                           |
| `open_storage()` (function)    | Factory function to open a file and return a `Storage` instance. |
| `listdir()` (method)           | List streams/directories in the storage.                         |
| `exists()` (method)            | Check if a stream exists.                                        |
| `openstream()` (method)        | Open a named stream for reading.                                 |
| `close()` (method)             | Close the storage and release resources.                         |

These components provide a minimal, file-like interface for higher-level modules to access HWP document data.

Sources: [docs/hwp5.rst:29-32]()

---

## Storage API: Class and Method Reference

Below is a summary of the main class and methods in the Storage API.

| Class / Function         | Purpose                                                                 |
|--------------------------|-------------------------------------------------------------------------|
| `Storage`                | Represents an open HWP file storage.                                    |
| `open_storage(path)`     | Opens a file at `path` and returns a `Storage` object.                  |
| `Storage.listdir()`      | Returns a list of stream/directory names in the storage.                |
| `Storage.exists(name)`   | Returns `True` if a stream/directory named `name` exists.               |
| `Storage.openstream(name)` | Returns a file-like object for reading the named stream.              |
| `Storage.close()`        | Closes the storage and all open streams.                                |

**Typical Usage Pattern:**

1. Call `open_storage(path)` to open an HWP file.
2. Use `listdir()` to enumerate available streams.
3. Use `openstream(name)` to read data from a specific stream.
4. Call `close()` when done.

Sources: [docs/hwp5.rst:29-32]()

---

## Storage API in the Codebase

### Diagram: Mapping Storage API to Code Entities

```mermaid
graph TD
    "hwp5.storage"["hwp5.storage (module)"]
    "Storage"["Storage (class)"]
    "open_storage"["open_storage (function)"]
    "listdir"["Storage.listdir()"]
    "exists"["Storage.exists()"]
    "openstream"["Storage.openstream()"]
    "close"["Storage.close()"]
    "olefile.OleFileIO"["olefile.OleFileIO (external)"]

    "hwp5.storage" --> "Storage"
    "hwp5.storage" --> "open_storage"
    "Storage" --> "listdir"
    "Storage" --> "exists"
    "Storage" --> "openstream"
    "Storage" --> "close"
    "Storage" --> "olefile.OleFileIO"
```
Sources: [docs/hwp5.rst:29-32]()

---

## Interaction with Other Subsystems

The Storage API is the entry point for all data access in the HWP parsing pipeline. It is used by:

- The record stream parser (`hwp5.recordstream.RecordStream`) to read raw record data from streams.
- The binary model and XML model layers to access document content.
- Command-line tools (such as `hwp5proc`, `hwp5odt`, etc.) for document inspection and conversion.

### Diagram: Storage API Usage in the Pipeline

```mermaid
flowchart TD
    "hwp5.storage.open_storage"["hwp5.storage.open_storage()"]
    "Storage"["Storage"]
    "hwp5.recordstream.RecordStream"["hwp5.recordstream.RecordStream"]
    "hwp5.binmodel"["hwp5.binmodel"]
    "hwp5.xmlmodel"["hwp5.xmlmodel"]
    "CLI_Tools"["CLI Tools (hwp5proc, hwp5odt, ...)"]

    "hwp5.storage.open_storage" --> "Storage"
    "Storage" --> "hwp5.recordstream.RecordStream"
    "hwp5.recordstream.RecordStream" --> "hwp5.binmodel"
    "hwp5.recordstream.RecordStream" --> "hwp5.xmlmodel"
    "CLI_Tools" --> "hwp5.storage.open_storage"
```
Sources: [docs/hwp5.rst:29-32]()

---

## Implementation Notes

- The default implementation of `Storage` uses the `olefile` library to access OLE Compound Files.
- The API is designed to be extensible for alternative storage backends (e.g., ZIP-based HWP variants).
- All stream access is read-only; writing is not supported.
- The interface is intentionally minimal to allow easy integration with other modules.

Sources: [docs/hwp5.rst:29-32]()

---

## Summary

The Storage API in pyhwp provides a unified, minimal interface for accessing the internal streams of HWP v5 documents. It abstracts the details of OLE file handling and exposes methods for listing, checking, and reading named streams. This API is foundational for all higher-level parsing and conversion operations in pyhwp.

For further details on related APIs, see:
- [Binary Model API](#8.2)
- [XML Model API](#8.3)
- [Data I/O API](#8.5)

Sources: [docs/hwp5.rst:29-32]()

---

# Page: Data I/O API

# Data I/O API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.gitignore](docs/.gitignore)
- [docs/converters.rst](docs/converters.rst)
- [docs/hwp5.rst](docs/hwp5.rst)
- [docs/intro.rst](docs/intro.rst)
- [docs/static/.gitignore](docs/static/.gitignore)
- [docs/templates/.gitignore](docs/templates/.gitignore)
- [samples/tabdef.hwp](samples/tabdef.hwp)
- [samples/textbox.hwp](samples/textbox.hwp)

</details>



This document describes the Data I/O API in pyhwp, focusing on the `hwp5.dataio` module. The Data I/O API provides the core mechanisms for reading and writing HWP data structures, acting as a bridge between the storage layer and higher-level model representations.

**Scope:**  
- This page covers the API for low-level data input/output operations, including reading and writing binary HWP records and structures.
- For information about the storage abstraction (OLE file access), see [Storage API](#8.4).
- For details on binary model parsing, see [Binary Model API](#8.2).
- For XML model manipulation, see [XML Model API](#8.3).

---

## Purpose of the Data I/O API

The Data I/O API is responsible for:

- Reading raw binary data from HWP document streams.
- Writing binary data structures back to streams.
- Providing utility functions for interpreting and constructing HWP-specific data types (e.g., integers, strings, records).
- Serving as a foundational layer for higher-level parsing and serialization in the pyhwp pipeline.

**Key Use Cases:**
- Parsing HWP records from decompressed streams.
- Serializing in-memory models back to HWP binary format.
- Supporting both inspection tools and document conversion utilities.

**Sources:**  
- [docs/hwp5.rst:34-38]()

---

## System Context: Where Data I/O Fits

The Data I/O API is a core component in the HWP document processing pipeline. It operates directly above the storage and decompression layers, and below the binary and XML model layers.

### Diagram: Data I/O in the pyhwp Pipeline

```mermaid
flowchart LR
    subgraph "Layer1_Storage"
        Storage["hwp5.storage"]
    end
    subgraph "Layer2_Decompression"
        Decompress["compressed.py"]
    end
    subgraph "Layer3_DataIO"
        DataIO["hwp5.dataio"]
    end
    subgraph "Layer4_Models"
        BinModel["hwp5.binmodel"]
        XMLModel["hwp5.xmlmodel"]
    end

    Storage --> Decompress
    Decompress --> DataIO
    DataIO --> BinModel
    DataIO --> XMLModel
```

**Sources:**  
- [docs/hwp5.rst:29-38]()

---

## Main Code Entities in Data I/O

The `hwp5.dataio` module defines the primary classes and functions for binary data reading and writing. The following table summarizes the main code entities:

| Entity Name         | Type      | Description                                      |
|---------------------|-----------|--------------------------------------------------|
| `DataInput`         | Class     | Reads primitive types and structures from a stream|
| `DataOutput`        | Class     | Writes primitive types and structures to a stream |
| `read_*` functions  | Functions | Read specific HWP data types (e.g., `read_uint32`)|
| `write_*` functions | Functions | Write specific HWP data types                     |

**Note:**  
Actual class and function names may vary; refer to the module for the definitive list.

**Sources:**  
- [docs/hwp5.rst:36-37]()

---

## Diagram: Code Entities in `hwp5.dataio`

```mermaid
classDiagram
    class "hwp5.dataio.DataInput" {
        +read_uint8()
        +read_uint16()
        +read_uint32()
        +read_string()
        +read_record()
    }
    class "hwp5.dataio.DataOutput" {
        +write_uint8()
        +write_uint16()
        +write_uint32()
        +write_string()
        +write_record()
    }
    class "hwp5.dataio.read_uint32" {
        <<function>>
    }
    class "hwp5.dataio.write_uint32" {
        <<function>>
    }
    "hwp5.dataio.DataInput" <|-- "hwp5.dataio.read_uint32"
    "hwp5.dataio.DataOutput" <|-- "hwp5.dataio.write_uint32"
```

**Sources:**  
- [docs/hwp5.rst:36-37]()

---

## Data Reading: `DataInput` and Read Functions

The `DataInput` class and associated `read_*` functions provide methods to read various HWP-specific data types from a binary stream. These include:

- Unsigned integers of various sizes (8, 16, 32 bits)
- Strings (with HWP-specific encoding)
- HWP record headers and payloads

**Typical Usage Pattern:**

1. Instantiate `DataInput` with a stream (e.g., a decompressed HWP stream).
2. Call `read_*` methods to extract primitive values or records.
3. Use the extracted data to build higher-level models.

**Sources:**  
- [docs/hwp5.rst:36-37]()

---

## Data Writing: `DataOutput` and Write Functions

The `DataOutput` class and associated `write_*` functions provide methods to serialize Python data structures into HWP binary format. These are used when:

- Exporting or modifying HWP files.
- Generating new HWP records for output.

**Typical Usage Pattern:**

1. Instantiate `DataOutput` with a writable stream.
2. Call `write_*` methods to serialize primitive values or records.
3. Flush or close the stream to complete the write operation.

**Sources:**  
- [docs/hwp5.rst:36-37]()

---

## Example: Data Flow in pyhwp

The following diagram illustrates how the Data I/O API interacts with other modules during the parsing of an HWP file.

### Diagram: Data Flow from Storage to Model

```mermaid
sequenceDiagram
    participant "OLEStorage" as "hwp5.storage"
    participant "Decompressor" as "compressed.py"
    participant "DataInput" as "hwp5.dataio.DataInput"
    participant "BinModelParser" as "hwp5.binmodel"
    participant "XMLModelBuilder" as "hwp5.xmlmodel"

    "OLEStorage"->>"Decompressor": Open stream
    "Decompressor"->>"DataInput": Provide decompressed bytes
    "DataInput"->>"BinModelParser": read_record(), read_uint32(), etc.
    "DataInput"->>"XMLModelBuilder": read_string(), read_record(), etc.
```

**Sources:**  
- [docs/hwp5.rst:29-38]()

---

## Relationship to Other APIs

- The Data I/O API is **not** responsible for OLE file access or decompression. For those, see [Storage API](#8.4) and [Compression Handling](#3.6).
- It is also **not** responsible for high-level model logic. For that, see [Binary Model API](#8.2) and [XML Model API](#8.3).
- It is a foundational utility layer, used by both inspection tools (e.g., `hwp5proc`) and conversion tools (e.g., `hwp5odt`, `hwp5html`).

---

## Summary Table: Data I/O API Responsibilities

| Layer                | Responsibility                                 | Related Module      |
|----------------------|------------------------------------------------|---------------------|
| Storage              | OLE file access                                | `hwp5.storage`      |
| Decompression        | Zlib/raw deflate handling                      | `compressed.py`     |
| **Data I/O**         | Binary read/write of HWP structures            | `hwp5.dataio`       |
| Binary Model         | Parsing HWP records into Python objects         | `hwp5.binmodel`     |
| XML Model            | Building XML trees from parsed data            | `hwp5.xmlmodel`     |

**Sources:**  
- [docs/hwp5.rst:29-38]()

---

## Further Reading

- [Storage API](#8.4): For OLE file access and stream management.
- [Binary Model API](#8.2): For working with parsed HWP binary structures.
- [XML Model API](#8.3): For manipulating XML representations of HWP documents.

---

**Sources for this page:**  
- [docs/hwp5.rst:34-38]()  
- [docs/hwp5.rst:29-38]()

---

# Page: Appendices

# Appendices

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

</details>



## Purpose and Scope

This section provides supplementary reference material for the pyhwp project. It covers:

- **HWP Binary Specification References** (see [9.1](#9.1)) - Official documentation from Hancom Inc.
- **Security and CVE History** (see [9.2](#9.2)) - Security updates and vulnerability mitigations
- **Platform Support Matrix** (see [9.3](#9.3)) - Python versions and platform compatibility
- **Troubleshooting Guide** (see [9.4](#9.4)) - Common issues and their solutions

For information about development setup and testing infrastructure, see [Development Guide](#7). For API usage details, see [API Reference](#8).

---

## Version and Release Information

The current development version is specified in [VERSION.txt:1]().

### Release History Summary

The project maintains detailed version history in [CHANGES:1-125]() documenting feature additions, bug fixes, and security updates across 16 beta releases since version 0.1b2.

| Version | Release Date | Key Changes |
|---------|--------------|-------------|
| 0.1b16 | unreleased | CVE-2023-0286, CVE-2022-2309 security updates |
| 0.1b15 | 2020-05-30 | Support for undocumented Numbering.Kind value 6 |
| 0.1b14 | 2020-05-17 | Python 3.8 compatibility fix |
| 0.1b13 | 2020-05-17 | Replace docopt with argparse, BinData decompression workaround |
| 0.1b12 | 2019-04-08 | Python 3.x support added |
| 0.1b11 | 2019-03-21 | Remove PyCrypto, add cryptography |
| 0.1b10 | 2019-03-21 | Drop Python 2.5/2.6, prefer olefile |
| 0.1b9 | 2016-02-26 | hwp5html improvements, distdoc SHA1 fix |
| 0.1b8 | 2014-11-03 | hwp5view viewer, xml/models commands |
| 0.1b7 | 2014-01-31 | Distribution docs support |

**Sources:** [CHANGES:1-125]()

---

## Security and Dependency Evolution

### Dependency Timeline Diagram

```mermaid
graph TD
    subgraph "0.1b10 and Earlier (2019-03)"
        OLD_PY["Python 2.5, 2.6, 2.7"]
        OLD_PYCRYPTO["PyCrypto<br/>CVE-2013-7458<br/>CVE-2018-6594"]
        OLD_OLE["OleFileIO_PL"]
    end
    
    subgraph "0.1b11 (2019-03)"
        V11_PY["Python 2.7"]
        V11_CRYPT["cryptography<br/>(replaces PyCrypto)"]
        V11_OLE["olefile preferred"]
    end
    
    subgraph "0.1b12 (2019-04)"
        V12_PY["Python 2.7, 3.x"]
        V12_CRYPT["cryptography"]
        V12_OLE["olefile"]
        V12_NEW["Remove hypua2jamo<br/>Add colorlog optional"]
    end
    
    subgraph "0.1b13-15 (2020)"
        V13_PY["Python 2.7, 3.5-3.8"]
        V13_CRYPT["cryptography"]
        V13_OLE["olefile"]
        V13_PARSE["argparse replaces docopt"]
    end
    
    subgraph "0.1b16 (current)"
        CURR_PY["Python 2.7, 3.5-3.8"]
        CURR_CRYPT["cryptography >= 40.0.1<br/>CVE-2023-0286"]
        CURR_LXML["lxml >= 4.9.2<br/>CVE-2022-2309"]
        CURR_OLE["olefile >= 0.46"]
    end
    
    OLD_PY --> V11_PY
    V11_PY --> V12_PY
    V12_PY --> V13_PY
    V13_PY --> CURR_PY
    
    OLD_PYCRYPTO --> V11_CRYPT
    V11_CRYPT --> V12_CRYPT
    V12_CRYPT --> V13_CRYPT
    V13_CRYPT --> CURR_CRYPT
    
    OLD_OLE --> V11_OLE
    V11_OLE --> V12_OLE
    V12_OLE --> V13_OLE
    V13_OLE --> CURR_OLE
    
    CURR_LXML
```

**Sources:** [CHANGES:1-57]()

### Critical Security Updates

The following table summarizes security vulnerabilities addressed through dependency updates:

| CVE ID | Affected Dependency | Fixed In Version | Mitigation |
|--------|---------------------|------------------|------------|
| CVE-2023-0286 | cryptography | 0.1b16 | Requires `cryptography >= 40.0.1` |
| CVE-2022-2309 | lxml | 0.1b16 | Requires `lxml >= 4.9.2` |
| CVE-2013-7458 | PyCrypto | 0.1b11 | Removed PyCrypto entirely |
| CVE-2018-6594 | PyCrypto | 0.1b11 | Replaced with cryptography library |

**Important Note:** Version 0.1b16 includes explicit minimum version constraints to address these CVEs. Systems using earlier versions should upgrade immediately.

**Sources:** [CHANGES:7-8](), [CHANGES:43-45]()

---

## Platform and Python Version Support

### Current Support Matrix

As specified in [README:27](), the project currently supports:

```mermaid
graph LR
    subgraph "Python Interpreters"
        CPY27["CPython 2.7"]
        CPY35["CPython 3.5"]
        CPY36["CPython 3.6"]
        CPY37["CPython 3.7"]
        CPY38["CPython 3.8"]
    end
    
    subgraph "Core Dependencies"
        CRYPT["cryptography >= 40.0.1"]
        LXML["lxml >= 4.9.2"]
        OLE["olefile >= 0.46"]
    end
    
    subgraph "Optional Dependencies"
        COLOR["colorlog<br/>(for colored logging)"]
    end
    
    CPY27 --> CRYPT
    CPY35 --> CRYPT
    CPY36 --> CRYPT
    CPY37 --> CRYPT
    CPY38 --> CRYPT
    
    CPY27 --> LXML
    CPY35 --> LXML
    CPY36 --> LXML
    CPY37 --> LXML
    CPY38 --> LXML
    
    CPY27 --> OLE
    CPY35 --> OLE
    CPY36 --> OLE
    CPY37 --> OLE
    CPY38 --> OLE
    
    CPY27 -.optional.-> COLOR
    CPY35 -.optional.-> COLOR
    CPY36 -.optional.-> COLOR
    CPY37 -.optional.-> COLOR
    CPY38 -.optional.-> COLOR
```

**Sources:** [README:27-30]()

### Historical Platform Support

| Version Range | Python 2.x | Python 3.x | PyPy | Jython |
|---------------|------------|------------|------|--------|
| 0.1b2 - 0.1b9 | 2.5, 2.6, 2.7 | No | 2.0.2 | 2.5.3 |
| 0.1b10 - 0.1b11 | 2.7 only | No | Yes | No |
| 0.1b12 - present | 2.7 | 3.5, 3.6, 3.7, 3.8 | Yes | 2.7 |

**Sources:** [CHANGES:34-56]()

### Platform-Specific Notes

**Python 3.8:** Fixed in version 0.1b14 with changes to `xmldump_flat` function ([CHANGES:21]()).

**PyPy Support:** Added in version 0.1b2 ([CHANGES:124]()).

**Jython:** Supported in version 0.1b12 and later with Python 2.7 API compatibility.

---

## License and Legal Information

### Software License

The project is licensed under the **GNU Affero General Public License v3.0** (AGPLv3).

- Full license text: http://www.gnu.org/licenses/agpl-3.0.html
- Copyright holder: mete0r (2010-2023)
- License location: See [README:49-67]()

Key license terms:

```
This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
```

**Sources:** [README:49-67]()

### Disclosure and Specification References

The project was developed according to the **HWP Binary Specification 1.1** published by Hancom Inc.:

> "This program has been developed in accordance with a public document named 'HWP Binary Specification 1.1' published by Hancom Inc."

For detailed information about the HWP specification, see [9.1 HWP Binary Specification References](#9.1).

**Sources:** [README:72-74]()

---

## Documentation and Internationalization

### Multi-Language Support

The project provides full Korean (한국/조선어) translation in addition to English documentation, as evidenced by the extensive `.po` files in the codebase:

| Component | Translation Status |
|-----------|-------------------|
| Introduction | Complete ([intro.po](docs/translated/ko/LC_MESSAGES/intro.po)) |
| hwp5proc commands | Complete ([hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)) |
| Converters | Complete ([converters.po](docs/translated/ko/LC_MESSAGES/converters.po)) |
| Index pages | Complete ([index.po](docs/translated/ko/LC_MESSAGES/index.po)) |

### Documentation Locations

- Official Documentation: https://pyhwp.readthedocs.io
- Korean Documentation: https://pyhwp.readthedocs.io/ko/latest
- PyPI Distribution: https://pypi.org/project/pyhwp/
- Source Repository: https://github.com/mete0r/pyhwp
- Issue Tracker: https://github.com/mete0r/pyhwp/issues

**Sources:** [README:35-38](), [docs/translated/ko/LC_MESSAGES/intro.po:1-200]()

---

## Known Issues and Limitations

### Experimental Features

Several features are marked as experimental and subject to change:

1. **Document Conversion** (ODT, HTML, TXT) - Marked experimental in [README:10]()
2. **XML Output Format** - The `hwp5proc xml` command output format may change ([CHANGES:73](), [CHANGES:94]())
3. **hwp5view Viewer** - Experimental WebKitGTK+ viewer ([CHANGES:72]())

### Documented Workarounds

**BinData Decompression Issues:** Version 0.1b13 includes workarounds for BinData decompression problems (issues #175, #176) as noted in [CHANGES:28]().

**Undocumented Format Values:** Version 0.1b15 adds support for Numbering.Kind value of 6, which is not in the official specification ([CHANGES:14-15]()).

### Deprecation Notices

**Removed Dependencies:**
- `hypua2jamo` - Removed in 0.1b12, no automatic Hanyang PUA to Hangul Jamo conversion ([CHANGES:36-37]())
- `PyCrypto` - Removed in 0.1b11 due to CVE-2013-7458 and CVE-2018-6594 ([CHANGES:43-45]())
- `docopt` - Replaced with `argparse` in 0.1b13 ([CHANGES:27]())

**Sources:** [CHANGES:14-57](), [README:10]()

---

## Installation Methods

### PyPI Installation

```bash
# Install into virtualenv
virtualenv pyhwp
pyhwp/bin/pip install --pre pyhwp

# Install into user directory
pip install --user --pre pyhwp
```

**Note:** The `--pre` flag is required because all versions are currently beta releases.

### From Source

```bash
git clone https://github.com/mete0r/pyhwp
cd pyhwp
# See Development Guide (7) for detailed setup
```

**Sources:** [README:15-22]()

---

## Quick Troubleshooting Decision Tree

```mermaid
graph TD
    START["Issue with pyhwp?"]
    
    START --> INSTALL_Q["Installation problem?"]
    START --> SECURITY_Q["Security/CVE concern?"]
    START --> COMPAT_Q["Compatibility issue?"]
    START --> FEATURE_Q["Feature not working?"]
    
    INSTALL_Q -->|Yes| CHECK_PY["Check Python version<br/>2.7, 3.5-3.8?"]
    CHECK_PY -->|No| UPGRADE_PY["Upgrade Python"]
    CHECK_PY -->|Yes| CHECK_DEPS["Install dependencies<br/>cryptography, lxml, olefile"]
    
    SECURITY_Q -->|Yes| CHECK_VER["Check version:<br/>Using 0.1b16+?"]
    CHECK_VER -->|No| UPGRADE["Upgrade to latest:<br/>pip install --upgrade --pre pyhwp"]
    CHECK_VER -->|Yes| CHECK_DEPS_VER["Verify dependency versions:<br/>cryptography >= 40.0.1<br/>lxml >= 4.9.2"]
    
    COMPAT_Q -->|Yes| PY38["Python 3.8?"]
    PY38 -->|Yes| USE_B14["Use 0.1b14 or later"]
    PY38 -->|No| CHECK_PYPY["PyPy or Jython?"]
    CHECK_PYPY -->|Yes| USE_B12["Use 0.1b12 or later"]
    
    FEATURE_Q -->|Yes| EXPERIMENTAL["Is it experimental?<br/>(ODT, HTML, TXT, XML, view)"]
    EXPERIMENTAL -->|Yes| CHECK_DOCS["See Troubleshooting Guide<br/>(9.4)"]
    EXPERIMENTAL -->|No| FILE_ISSUE["File issue:<br/>github.com/mete0r/pyhwp/issues"]
    
    UPGRADE --> DONE["Try again"]
    CHECK_DEPS --> DONE
    CHECK_DEPS_VER --> DONE
    USE_B14 --> DONE
    USE_B12 --> DONE
    CHECK_DOCS --> DONE
    UPGRADE_PY --> DONE
    
    DONE["Resolved?"]
    DONE -->|No| FILE_ISSUE
```

**Sources:** [README:24-40](), [CHANGES:1-125]()

For detailed troubleshooting procedures, see [9.4 Troubleshooting Guide](#9.4).

---

## Contributors and Maintenance

**Primary Maintainer:** mete0r (https://github.com/mete0r)

**Contributing:**
- Issue Tracker: https://github.com/mete0r/pyhwp/issues
- Pull Requests: https://github.com/mete0r/pyhwp/pulls
- Feedbacks and contributions are welcome per [README:39]()

**Acknowledgments:**
- Hodong Kim: distdoc SHA1 offset fix in 0.1b9 ([CHANGES:67]())
- Changwoo Ryu: Distribution docs algorithm in 0.1b7 ([CHANGES:86]())

**Sources:** [README:42-44](), [CHANGES:67](), [CHANGES:86]()

---

# Page: HWP Binary Specification References

# HWP Binary Specification References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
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

This document provides reference information about the official **HWP Binary Specification 1.1** published by Hancom Inc., which serves as the foundational document for the pyhwp implementation. It explains where to obtain the specification, how it is structured, and how pyhwp's codebase maps to the specification's definitions.

For implementation details of specific parsing components, see [Core Library Architecture](#3). For information about the actual parsing pipeline and record processing, see [Parsing Pipeline](#3.2) and [Binary Models](#3.3).

---

## The HWP Binary Specification

The **HWP Binary Specification 1.1** is the official technical specification document published by Hancom Inc. (한글과컴퓨터) that defines the binary structure of HWP Document Format version 5 (.hwp) files. This specification is the authoritative reference for understanding the internal structure, data types, and encoding rules of HWP files.

### Key Specification Details

| Aspect | Details |
|--------|---------|
| **Document Name** | HWP Binary Specification 1.1 |
| **Publisher** | Hancom Inc. (한글과컴퓨터) |
| **Website** | http://www.hancom.co.kr |
| **Format Covered** | HWP Document Format v5 (5.0.x.x) |
| **File Extension** | .hwp |
| **Purpose** | Define binary structure for interoperability |

### Legal Disclosure

The pyhwp project explicitly acknowledges its development in accordance with this public specification document, as stated in the project README and license documentation.

**Sources:** [README:69-73]()

---

## Obtaining the Specification

The HWP Binary Specification 1.1 is a public document that can be obtained from Hancom Inc. Developers implementing HWP file parsers or converters should refer to the official specification for authoritative information on:

- File structure and organization
- Data type definitions
- Record tag identifiers
- Binary encoding formats
- Stream compression methods
- Character encoding specifications

**Note:** While pyhwp implements the specification, users should obtain the official document from Hancom Inc. for complete technical details, especially when extending the parser or implementing new features.

**Sources:** [README:69-73](), [docs/translated/ko/LC_MESSAGES/intro.po:192-199]()

---

## Specification Structure Overview

The HWP Binary Specification defines a hierarchical file format. This diagram illustrates how the specification's conceptual layers map to pyhwp's implementation modules:

```mermaid
graph TD
    subgraph "HWP Binary Specification 1.1"
        SPEC_FILE["File Container<br/>(OLE Compound Document)"]
        SPEC_STREAMS["Internal Streams<br/>(FileHeader, DocInfo, BodyText, etc.)"]
        SPEC_COMPRESS["Compression Format<br/>(Raw Deflate, wbits=-15)"]
        SPEC_RECORDS["Record Structure<br/>(Tag + Size + Payload)"]
        SPEC_TAGS["Tag Identifiers<br/>(HWPTAG_* constants)"]
        SPEC_MODELS["Binary Data Models<br/>(Structures & Types)"]
    end
    
    subgraph "pyhwp Implementation"
        CODE_STORAGE["hwp5/storage.py<br/>hwp5/filestructure.py"]
        CODE_COMPRESSED["hwp5/compressed.py"]
        CODE_RECORDSTREAM["hwp5/recordstream.py"]
        CODE_TAGIDS["hwp5/tagids.py"]
        CODE_BINMODEL["hwp5/binmodel.py<br/>hwp5/bintype.py"]
    end
    
    SPEC_FILE --> CODE_STORAGE
    SPEC_STREAMS --> CODE_STORAGE
    SPEC_COMPRESS --> CODE_COMPRESSED
    SPEC_RECORDS --> CODE_RECORDSTREAM
    SPEC_TAGS --> CODE_TAGIDS
    SPEC_MODELS --> CODE_BINMODEL
```

**Sources:** [README:1-73](), architecture diagrams

---

## File Format Version Identification

The specification defines a version numbering scheme in the format `MAJOR.MINOR.BUILD.REVISION` (e.g., 5.0.1.7). The file format version is stored in the FileHeader stream and can be inspected using the `hwp5proc version` command.

### Version Information in Code

```mermaid
graph LR
    FILEHEADER["FileHeader Stream"] --> VERSION_FIELD["version field"]
    VERSION_FIELD --> VERSION_TUPLE["(5, 0, 1, 7)"]
    VERSION_TUPLE --> PARSER_LOGIC["Parser selects<br/>appropriate models"]
```

The version information is critical because the specification has evolved over time, and different versions may have slight variations in record structures or field definitions.

**Sources:** [docs/hwp5proc.rst:13-23](), architecture diagrams

---

## Tag Identifier System (HWPTAG_*)

The specification defines a comprehensive set of **tag identifiers** that identify the type of each record in HWP streams. These tags are central to the parsing process.

### Tag ID Categories

| Tag Category | Purpose | Example Tags |
|--------------|---------|--------------|
| **Document Info** | Document-level metadata | `HWPTAG_DOCUMENT_PROPERTIES`, `HWPTAG_ID_MAPPINGS` |
| **Section/Page** | Section and page structure | `HWPTAG_PARA_HEADER`, `HWPTAG_LIST_HEADER` |
| **Paragraph** | Paragraph and text content | `HWPTAG_PARA_TEXT`, `HWPTAG_PARA_CHAR_SHAPE` |
| **Graphics** | Embedded objects and shapes | `HWPTAG_SHAPE_COMPONENT`, `HWPTAG_TABLE` |
| **Style** | Style definitions | `HWPTAG_STYLE`, `HWPTAG_CHAR_SHAPE`, `HWPTAG_PAR_SHAPE` |

### Tag ID Implementation

```mermaid
graph TD
    SPEC_TAGS["HWP Specification<br/>Tag ID Definitions"]
    
    subgraph "hwp5/tagids.py"
        HWPTAG_CONSTANTS["Tag Constants<br/>HWPTAG_PARA_TEXT = 66<br/>HWPTAG_PARA_HEADER = 67<br/>..."]
        TAGNAME_MAP["tagnames dict<br/>66 -> 'HWPTAG_PARA_TEXT'"]
    end
    
    subgraph "Usage in Parsing"
        RECORD_READ["recordstream.read()"]
        TAG_EXTRACT["Extract tag from<br/>record header"]
        TAG_LOOKUP["Look up tag name<br/>and model type"]
    end
    
    SPEC_TAGS --> HWPTAG_CONSTANTS
    HWPTAG_CONSTANTS --> TAGNAME_MAP
    RECORD_READ --> TAG_EXTRACT
    TAG_EXTRACT --> TAG_LOOKUP
    TAGNAME_MAP --> TAG_LOOKUP
```

**Example tag identifiers referenced in code:**

- `HWPTAG_PARA_TEXT` (66) - Paragraph text content
- `HWPTAG_PARA_HEADER` (67) - Paragraph header information
- `HWPTAG_LIST_HEADER` (77) - List structure header
- `HWPTAG_TABLE` (88) - Table definition

**Sources:** architecture diagrams, [docs/hwp5proc.rst:197-206](), [docs/translated/ko/LC_MESSAGES/hwp5proc.rst:196-206]()

---

## Record Structure Specification

The specification defines a **record-oriented structure** for storing data in HWP streams. Each record consists of:

1. **Tag** (4 bytes) - Identifies the record type
2. **Size** (4 bytes) - Length of the payload in bytes
3. **Payload** (variable) - The actual data content

### Record Structure Diagram

```mermaid
graph LR
    subgraph "Single Record (per Specification)"
        TAG["Tag<br/>(4 bytes)<br/>HWPTAG_*"]
        SIZE["Size<br/>(4 bytes)<br/>Payload length"]
        PAYLOAD["Payload<br/>(variable)<br/>Binary data"]
    end
    
    TAG --> SIZE
    SIZE --> PAYLOAD
    
    subgraph "hwp5/recordstream.py"
        READ_TAG["read_tag()"]
        READ_SIZE["read_size()"]
        READ_PAYLOAD["read_payload()"]
    end
    
    TAG -.implements.- READ_TAG
    SIZE -.implements.- READ_SIZE
    PAYLOAD -.implements.- READ_PAYLOAD
```

### Record Parsing in Code

The `recordstream` module implements the specification's record structure parsing:

- **hwp5/recordstream.py** - Core record reading logic
- **hwp5/dataio.py** - Low-level data I/O operations for reading binary fields

**Sources:** architecture diagrams, [docs/hwp5proc.rst:119-146]()

---

## Binary Data Models

The specification defines detailed **binary structures** for each record type. These structures specify the layout of fields, their data types, and encoding formats.

### Specification to Code Mapping

```mermaid
graph TB
    subgraph "HWP Specification"
        SPEC_STRUCT["Record Structure Definition<br/>- Field 1: UINT32<br/>- Field 2: WCHAR[]<br/>- Field 3: BYTE"]
    end
    
    subgraph "hwp5/binmodel.py"
        MODEL_CLASS["Python Model Class<br/>class ParaHeader:<br/>  field1: uint32<br/>  field2: wchar<br/>  field3: byte"]
    end
    
    subgraph "hwp5/bintype.py"
        TYPE_SYSTEM["Type System<br/>uint32, wchar, byte<br/>arrays, structs, flags"]
    end
    
    SPEC_STRUCT --> TYPE_SYSTEM
    TYPE_SYSTEM --> MODEL_CLASS
    
    subgraph "Runtime Parsing"
        RECORD_BYTES["Raw bytes from<br/>record stream"]
        PARSE_FUNC["parse_model()"]
        MODEL_INSTANCE["Model instance<br/>with parsed fields"]
    end
    
    MODEL_CLASS --> PARSE_FUNC
    RECORD_BYTES --> PARSE_FUNC
    PARSE_FUNC --> MODEL_INSTANCE
```

### Key Model Categories

| Model Type | Specification Section | Implementation |
|------------|----------------------|----------------|
| **FileHeader** | File header format | hwp5/filestructure.py |
| **DocInfo Records** | Document information records | hwp5/binmodel.py |
| **Paragraph Records** | Paragraph structure records | hwp5/binmodel.py |
| **Table Records** | Table and cell records | hwp5/binmodel.py |
| **Shape Records** | Graphics and drawing objects | hwp5/binmodel.py |

**Sources:** architecture diagrams, [docs/hwp5proc.rst:147-185]()

---

## Stream Organization per Specification

The specification defines several required and optional streams within the OLE compound document structure:

```mermaid
graph TD
    ROOT["HWP File<br/>(OLE Compound)"]
    
    subgraph "Required Streams (per Spec)"
        FILEHEADER["FileHeader<br/>Format version & flags"]
        DOCINFO["DocInfo<br/>Document-level info"]
        BODYTEXT["BodyText/Section*<br/>Content sections"]
    end
    
    subgraph "Optional Streams (per Spec)"
        BINDATA["BinData/BIN*<br/>Embedded binary data"]
        PRVTEXT["PrvText<br/>Preview text (UTF-16LE)"]
        PRVIMAGE["PrvImage<br/>Preview image"]
        SUMMARYINFO["HwpSummaryInformation<br/>Document properties"]
    end
    
    ROOT --> FILEHEADER
    ROOT --> DOCINFO
    ROOT --> BODYTEXT
    ROOT --> BINDATA
    ROOT --> PRVTEXT
    ROOT --> PRVIMAGE
    ROOT --> SUMMARYINFO
    
    subgraph "Code Access"
        LS_CMD["hwp5proc ls"]
        CAT_CMD["hwp5proc cat"]
        STORAGE_API["hwp5.storage API"]
    end
    
    ROOT -.accessed via.- STORAGE_API
    STORAGE_API --> LS_CMD
    STORAGE_API --> CAT_CMD
```

**Stream Access Examples:**

- `hwp5proc ls sample.hwp` - List all streams
- `hwp5proc cat sample.hwp FileHeader` - Extract FileHeader
- `hwp5proc cat sample.hwp DocInfo` - Extract DocInfo
- `hwp5proc cat sample.hwp BodyText/Section0` - Extract first section

**Sources:** [docs/hwp5proc.rst:48-97](), architecture diagrams

---

## Compression Specification Implementation

The HWP specification mandates the use of **raw deflate compression** (zlib with no header/trailer) for compressed streams. This is indicated by the `compressed` flag in the FileHeader.

### Compression Parameters

| Parameter | Specification Value | Code Implementation |
|-----------|-------------------|---------------------|
| **Algorithm** | Deflate (RFC 1951) | `zlib.decompressobj()` |
| **Window Bits** | -15 (raw deflate) | `wbits=-15` parameter |
| **Header** | None (raw format) | Handled in hwp5/compressed.py |
| **Trailer** | None (raw format) | Handled in hwp5/compressed.py |

### Compression Flow

```mermaid
graph LR
    OLE_STREAM["Compressed Stream<br/>from OLE storage"]
    CHECK_FLAG["Check FileHeader<br/>compressed flag"]
    DECOMPRESS["hwp5/compressed.py<br/>decompress()"]
    RAW_STREAM["Raw uncompressed<br/>record stream"]
    
    OLE_STREAM --> CHECK_FLAG
    CHECK_FLAG -->|"compressed=1"| DECOMPRESS
    CHECK_FLAG -->|"compressed=0"| RAW_STREAM
    DECOMPRESS --> RAW_STREAM
```

**Implementation Details:**

- **hwp5/compressed.py** - Implements decompression per specification
- Uses `wbits=-15` to handle raw deflate format
- Supports incremental decompression for streaming

**Sources:** architecture diagrams, [README:1-73]()

---

## Incomplete Parsing and Specification Coverage

Not all record types defined in the specification are fully parsed by pyhwp. Some complex or rarely-used record types may be read as raw binary data without detailed field-level parsing.

### Finding Incomplete Records

The `hwp5proc find` command can locate records that are parsed incompletely:

```
$ hwp5proc find --incomplete samples/*.hwp
$ hwp5proc find --tag=HWPTAG_LIST_HEADER --incomplete --dump samples/*.hwp
```

This is useful for:
- Identifying areas where specification implementation is incomplete
- Debugging parsing issues
- Contributing to parser development

**Sources:** [docs/hwp5proc.rst:203-206](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:196-206]()

---

## Specification Version History

The HWP file format has evolved over time. The specification version 1.1 covers HWP format version 5.x. Earlier versions (HWP 3.x, 4.x) use different formats not covered by this specification.

### Version Support in pyhwp

| HWP Version | Specification | pyhwp Support |
|-------------|---------------|---------------|
| **HWP 5.x** | Binary Spec 1.1 | ✓ Full support |
| **HWP 4.x** | (Different format) | ✗ Not supported |
| **HWP 3.x** | (Different format) | ✗ Not supported |

The file format version can be checked using:

```
$ hwp5proc version sample.hwp
```

**Sources:** [docs/hwp5proc.rst:13-23](), [README:4]()

---

## Key Specification Concepts Reference

### Record Tags (HWPTAG_*)

Tag identifiers are defined throughout the specification and implemented in `hwp5/tagids.py`. Common tags include:

- **HWPTAG_PARA_TEXT** - Paragraph text content
- **HWPTAG_PARA_HEADER** - Paragraph formatting information
- **HWPTAG_TABLE** - Table structure
- **HWPTAG_SHAPE_COMPONENT** - Graphics/drawing objects

### Data Types

The specification defines various data types:

- **UINT32** - 32-bit unsigned integer
- **WCHAR** - UTF-16LE character
- **BYTE** - 8-bit unsigned integer
- **Array types** - Fixed or variable-length arrays
- **Bitfield types** - Flags packed into integers

These are implemented in `hwp5/bintype.py` and `hwp5/dataio.py`.

### Character Encoding

The specification mandates **UTF-16LE** (Little-Endian UTF-16) for text content:

- Paragraph text uses UTF-16LE
- PrvText stream uses UTF-16LE
- File paths and strings use UTF-16LE

**Sources:** architecture diagrams, [docs/hwp5proc.rst:71-97]()

---

## Using the Specification with pyhwp

When working with pyhwp and referring to the HWP Binary Specification:

1. **Inspect file structure** - Use `hwp5proc ls` to see streams defined in spec
2. **Extract streams** - Use `hwp5proc cat` to extract raw stream data
3. **View records** - Use `hwp5proc records` to see record structure
4. **Parse models** - Use `hwp5proc models` to see parsed binary models
5. **Find specific tags** - Use `hwp5proc find --tag=HWPTAG_*` to locate records

### Example Workflow

```bash
# Check format version per specification
$ hwp5proc version document.hwp

# View file header (per spec structure)
$ hwp5proc cat --vstreams document.hwp FileHeader.txt

# List streams defined in specification
$ hwp5proc ls document.hwp

# View record structure (tag + size + payload)
$ hwp5proc records document.hwp DocInfo

# View parsed binary models per specification
$ hwp5proc models document.hwp DocInfo
```

**Sources:** [docs/hwp5proc.rst:1-253]()

---

## Contributing Specification Coverage

To improve pyhwp's implementation of the specification:

1. **Identify incomplete parsing** - Use `hwp5proc find --incomplete`
2. **Consult the specification** - Review the official document for record definitions
3. **Implement binary models** - Add model classes in `hwp5/binmodel.py`
4. **Define data types** - Use types from `hwp5/bintype.py`
5. **Test with samples** - Validate against sample HWP files

The sample management system (`samples/` directory) helps test specification compliance across diverse documents.

**Sources:** architecture diagrams, [docs/hwp5proc.rst:203-206]()

---

# Page: Security and CVE History

# Security and CVE History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.travis.yml](.travis.yml)
- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [VERSION.txt](VERSION.txt)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This document provides a comprehensive reference for security vulnerabilities (CVEs) that have affected the pyhwp project through its dependencies, and the mitigation strategies implemented. It covers:

- Historical CVEs in project dependencies
- Dependency migration decisions driven by security concerns
- Current dependency version requirements and their security implications
- Best practices for maintaining security in the project

For information about dependency management workflow and version locking, see [Dependency Management](#7.3). For platform-specific compatibility issues, see [Platform Support Matrix](#9.3).

## Overview

The pyhwp project has proactively addressed security vulnerabilities primarily through dependency updates and strategic migrations. All documented security issues have been resolved through either:

1. **Dependency version updates** - Upgrading to patched versions
2. **Dependency replacement** - Migrating from vulnerable libraries to secure alternatives

No security vulnerabilities have been discovered in the pyhwp codebase itself; all CVEs have originated from third-party dependencies.

## CVE History Summary

| Version | Date | CVE ID | Affected Dependency | Severity | Resolution |
|---------|------|--------|-------------------|----------|------------|
| 0.1b16 | Unreleased | CVE-2023-0286 | cryptography < 40.0.1 | High | Require cryptography >= 40.0.1 |
| 0.1b16 | Unreleased | CVE-2022-2309 | lxml < 4.9.2 | Medium | Require lxml >= 4.9.2 |
| 0.1b11 | 2019-03-21 | CVE-2018-6594 | PyCrypto | High | Remove PyCrypto, add cryptography |
| 0.1b11 | 2019-03-21 | CVE-2013-7458 | PyCrypto | Medium | Remove PyCrypto, add cryptography |

Sources: [CHANGES:1-125]()

## Dependency Security Architecture

```mermaid
graph TB
    subgraph "Core Dependencies (Security-Critical)"
        CRYPT["cryptography >= 40.0.1<br/>CVE-2023-0286 mitigation"]
        LXML["lxml >= 4.9.2<br/>CVE-2022-2309 mitigation"]
        OLE["olefile >= 0.46<br/>No known CVEs"]
    end
    
    subgraph "pyhwp Core"
        HWP5["hwp5 package"]
        CRYPTO_OPS["Cryptographic operations"]
        XML_PARSING["XML parsing"]
        OLE_ACCESS["OLE storage access"]
    end
    
    subgraph "Historical (Removed)"
        PYCRYPTO["PyCrypto<br/>CVE-2013-7458<br/>CVE-2018-6594<br/>REMOVED in 0.1b11"]
    end
    
    CRYPT --> CRYPTO_OPS
    LXML --> XML_PARSING
    OLE --> OLE_ACCESS
    
    CRYPTO_OPS --> HWP5
    XML_PARSING --> HWP5
    OLE_ACCESS --> HWP5
    
    PYCRYPTO -.replaced by.-> CRYPT
    
    style CRYPT fill:#ffe6e6
    style LXML fill:#ffe6e6
    style PYCRYPTO fill:#cccccc
    style HWP5 fill:#e6f3ff
```

**Figure 1: Security-Critical Dependency Architecture**

This diagram shows the three runtime dependencies with security implications and the historical PyCrypto migration.

Sources: [requirements.txt:1-17](), [requirements/dev.txt:67-70,180-183,223-224](), [CHANGES:7-8,43-45]()

## Detailed CVE Analysis

### CVE-2023-0286: OpenSSL X.400 Address Type Confusion

**Affected Component:** `cryptography < 40.0.1`

**Impact:** High severity vulnerability in OpenSSL's X.400 address type processing that could lead to a crash or potentially remote code execution.

**Resolution:** Updated minimum version requirement to `cryptography >= 40.0.1` in version 0.1b16.

**Files Modified:**
- [requirements.in]() - Specifies minimum cryptography version
- [requirements.txt:9]() - Locked to cryptography==40.0.1
- [requirements/dev.txt:67]() - Development environment constraint
- [requirements/test.txt:11]() - Test environment constraint

**Notes:** This vulnerability affects the underlying OpenSSL library used by the cryptography package. The pyhwp project uses cryptography for handling encrypted HWP files.

Sources: [CHANGES:7](), [requirements.txt:9]()

### CVE-2022-2309: lxml NULL Pointer Dereference

**Affected Component:** `lxml < 4.9.2`

**Impact:** Medium severity vulnerability that could cause denial of service through NULL pointer dereference when processing specially crafted XML input.

**Resolution:** Updated minimum version requirement to `lxml >= 4.9.2` in version 0.1b16.

**Files Modified:**
- [requirements.in]() - Specifies minimum lxml version  
- [requirements.txt:11]() - Locked to lxml==4.9.2
- [requirements/dev.txt:180]() - Development environment constraint
- [requirements/test.txt:13]() - Test environment constraint

**Notes:** The lxml library is critical to pyhwp's XSLT conversion pipeline. This vulnerability could potentially be exploited through maliciously crafted HWP files containing XML injection attacks.

Sources: [CHANGES:8](), [requirements.txt:11]()

### CVE-2018-6594 and CVE-2013-7458: PyCrypto Vulnerabilities

**Affected Component:** `PyCrypto` (all versions)

**Impact:** 
- **CVE-2018-6594** (High): Heap-based buffer overflow in the `Util.strxor` function
- **CVE-2013-7458** (Medium): PRNG not correctly reseeded in some situations

**Resolution:** Complete removal of PyCrypto dependency and migration to the `cryptography` library in version 0.1b11 (2019-03-21).

**Migration Details:**

```mermaid
graph LR
    subgraph "Before 0.1b11"
        OLD_DEPS["PyCrypto<br/>Vulnerable"]
        OLD_CODE["hwp5 crypto code"]
        OLD_DEPS --> OLD_CODE
    end
    
    subgraph "After 0.1b11"
        NEW_DEPS["cryptography<br/>Modern, maintained"]
        NEW_CODE["hwp5 crypto code<br/>Updated APIs"]
        NEW_DEPS --> NEW_CODE
    end
    
    OLD_CODE -.migration.-> NEW_CODE
    
    style OLD_DEPS fill:#ffcccc
    style NEW_DEPS fill:#ccffcc
```

**Figure 2: PyCrypto to cryptography Migration**

Sources: [CHANGES:43-45]()

## Dependency Version Requirements

### Current Requirements (0.1b16)

The following table shows the security-driven version constraints currently enforced:

| Dependency | Minimum Version | Reason | Affected Platforms |
|------------|----------------|--------|-------------------|
| `cryptography` | >= 40.0.1 | CVE-2023-0286 mitigation | All except Jython |
| `lxml` | >= 4.9.2 | CVE-2022-2309 mitigation | All except Jython |
| `olefile` | >= 0.46 | Stability improvements | All except Jython |

**Platform Exclusions:** Jython is excluded from cryptography and lxml requirements due to compatibility limitations (Python 2.7-based JVM implementation).

Sources: [requirements.txt:9-14](), [requirements/dev.txt:67,180,223]()

### Requirements File Structure

```mermaid
graph TD
    REQ_IN["requirements.in<br/>Abstract constraints"]
    
    subgraph "Compiled Requirements"
        REQ_TXT["requirements.txt<br/>Runtime"]
        TEST_TXT["requirements/test.txt<br/>Testing"]
        DOCS_TXT["requirements/docs.txt<br/>Documentation"]
        LINT_TXT["requirements/lint.txt<br/>Linting"]
        DEV_TXT["requirements/dev.txt<br/>Development"]
    end
    
    REQ_IN -->|pip-compile| REQ_TXT
    REQ_IN -->|pip-compile| TEST_TXT
    REQ_IN -->|pip-compile| DEV_TXT
    
    TEST_IN["requirements/test.in"] -->|pip-compile| TEST_TXT
    DOCS_IN["requirements/docs.in"] -->|pip-compile| DOCS_TXT
    LINT_IN["requirements/lint.in"] -->|pip-compile| LINT_TXT
    DEV_IN["requirements/dev.in"] -->|pip-compile| DEV_TXT
    
    style REQ_IN fill:#e6f3ff
    style REQ_TXT fill:#ffe6e6
    style TEST_TXT fill:#ffe6e6
    style DEV_TXT fill:#ffe6e6
```

**Figure 3: Requirements File Dependency Chain**

The `requirements.in` file specifies minimum versions with security constraints, which are compiled into locked versions using pip-tools. This ensures reproducible builds while maintaining security baselines.

Sources: [Makefile:7-83](), [requirements.txt:1-17]()

## Security Update Timeline

```mermaid
gantt
    title Security Updates in pyhwp Project
    dateFormat YYYY-MM-DD
    
    section PyCrypto Vulnerabilities
    CVE-2013-7458 discovered :milestone, 2013-07-01, 0d
    CVE-2018-6594 discovered :milestone, 2018-01-01, 0d
    PyCrypto removed (0.1b11) :crit, 2019-03-21, 1d
    
    section lxml Vulnerability
    CVE-2022-2309 disclosed :milestone, 2022-07-01, 0d
    lxml >= 4.9.2 required (0.1b16) :crit, 2023-01-01, 90d
    
    section cryptography Vulnerability
    CVE-2023-0286 disclosed :milestone, 2023-02-01, 0d
    cryptography >= 40.0.1 required (0.1b16) :crit, 2023-02-01, 90d
```

**Figure 4: Security Update Timeline**

Sources: [CHANGES:1-125]()

## Verification and Testing

### Security Testing in CI/CD

The Travis CI configuration includes security-related checks:

```mermaid
graph LR
    subgraph "Travis CI Pipeline"
        LINT["Lint Environment<br/>Python 3.8"]
        TEST["Test Environments<br/>py27, py35-38, pypy"]
    end
    
    subgraph "Security Checks"
        MANIFEST["check-manifest<br/>Verify package contents"]
        PYROMA["pyroma<br/>Package metadata quality"]
        FLAKE8["flake8<br/>Code quality"]
    end
    
    subgraph "Dependency Validation"
        PIP_INSTALL["pip install<br/>Verify dependencies resolve"]
        TOX_RUN["tox<br/>Multi-environment testing"]
    end
    
    LINT --> MANIFEST
    LINT --> PYROMA
    LINT --> FLAKE8
    
    TEST --> PIP_INSTALL
    PIP_INSTALL --> TOX_RUN
    
    style MANIFEST fill:#e6f3ff
    style PYROMA fill:#e6f3ff
    style PIP_INSTALL fill:#ffe6e6
```

**Figure 5: Security Validation in CI Pipeline**

Sources: [.travis.yml:1-53](), [tox.ini:37-44]()

### Dependency Version Enforcement

The project uses pip-tools to enforce exact dependency versions in all environments:

1. **Abstract constraints** defined in `.in` files with minimum security versions
2. **Locked versions** generated by `pip-compile` into `.txt` files
3. **Installation** via `pip-sync` ensures exact match across all developers

**Makefile targets:**
- `make update-requirements` - Regenerate all locked requirement files
- `make bootstrap` - Setup new development environment with correct versions

Sources: [Makefile:59-68]()

## Security Best Practices

### For Contributors

When contributing to pyhwp, follow these security practices:

1. **Never downgrade security-critical dependencies** below the versions specified in `requirements.in`
2. **Run dependency updates regularly** using `make update-requirements`
3. **Monitor CVE databases** for newly disclosed vulnerabilities in project dependencies
4. **Test with multiple Python versions** using tox to ensure compatibility

### For Users

When deploying pyhwp:

1. **Use pip with `--upgrade` flag** to ensure latest patched versions:
   ```
   pip install --upgrade pyhwp
   ```

2. **Check installed versions** match security requirements:
   ```
   pip list | grep -E "(cryptography|lxml|olefile)"
   ```

3. **Subscribe to security advisories** for Python packages via:
   - PyPI security notifications
   - GitHub security advisories for dependencies
   - CVE databases

Sources: [requirements.txt:1-17]()

## Platform-Specific Security Considerations

### Jython Exclusions

The Jython platform (Python 2.7 on JVM) has limited security dependency support:

| Dependency | Status on Jython | Reason |
|------------|------------------|--------|
| cryptography | **Not available** | Requires CPython C extensions |
| lxml | **Not available** | Requires CPython C extensions |
| olefile | **Not available** | Limited platform support |

**Impact:** Jython users cannot benefit from the security fixes in cryptography and lxml. The Jython environment is marked as `allow_failures` in Travis CI.

**Recommendation:** Use CPython (standard Python) for production deployments where security is critical.

Sources: [tox.ini:23-26](), [.travis.yml:29-36]()

### Platform Environment Markers

The requirements files use PEP 508 environment markers to conditionally install dependencies:

```
cryptography==40.0.1 ; platform_python_implementation != "Jython"
lxml==4.9.2 ; platform_python_implementation != "Jython"
olefile==0.46 ; platform_python_implementation != "Jython"
```

This ensures the package can still be installed on Jython, albeit without encrypted file support.

Sources: [requirements.txt:9-14](), [requirements/test.txt:11-16]()

## Future Security Considerations

### Monitoring and Updates

The project should continue to:

1. **Monitor dependency security advisories** through:
   - GitHub Dependabot alerts
   - PyUp.io or similar services
   - Direct monitoring of upstream projects

2. **Regular dependency updates** scheduled quarterly or when CVEs are disclosed

3. **Automated security scanning** in CI/CD pipeline using tools like:
   - `safety check` for known vulnerabilities
   - `pip-audit` for dependency auditing

### Version 1.0 Security Goals

For the 1.0 release, consider:

1. **Dependency modernization** - Migrate to Python 3 only, removing Python 2.7 compatibility constraints
2. **Stricter version pins** - Consider using `==` instead of `>=` for critical dependencies
3. **Security policy documentation** - Formal SECURITY.md file with vulnerability reporting process
4. **Signed releases** - GPG signing of PyPI releases

Sources: [VERSION.txt:1](), [CHANGES:4-9]()

## Related Resources

- **Dependency Management Workflow:** See [Dependency Management](#7.3) for pip-tools usage
- **Testing Security Fixes:** See [Multi-Environment Testing with Tox](#7.4.4)
- **CI/CD Security Checks:** See [Continuous Integration](#7.6)
- **Platform Compatibility:** See [Platform Support Matrix](#9.3)

## CVE Database Links

For detailed information about the CVEs mentioned in this document:

- **CVE-2023-0286:** OpenSSL X.400 address type confusion - cryptography library
- **CVE-2022-2309:** lxml NULL pointer dereference vulnerability  
- **CVE-2018-6594:** PyCrypto Util.strxor heap-based buffer overflow
- **CVE-2013-7458:** PyCrypto PRNG not correctly reseeded

**Note:** Visit the National Vulnerability Database (NVD) or MITRE CVE database for complete details on each vulnerability.

---

# Page: Platform Support Matrix

# Platform Support Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [CHANGES](CHANGES)
- [Makefile](Makefile)
- [VERSION.txt](VERSION.txt)
- [buildout.cfg](buildout.cfg)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini](tox.ini)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document details the Python versions, implementations, operating systems, and external dependencies supported by pyhwp. It provides a comprehensive view of platform compatibility, testing coverage, and known limitations across different environments.

For information about setting up the development environment, see [Development Environment Setup](#7.1). For CI/CD configuration details, see [Continuous Integration](#7.6).

---

## Supported Python Versions and Implementations

### Current Support Matrix

pyhwp supports multiple Python implementations and versions through a comprehensive testing strategy managed by `tox`.

| Implementation | Versions | Status | Notes |
|----------------|----------|--------|-------|
| **CPython** | 2.7 | Supported | Legacy support maintained |
| **CPython** | 3.5, 3.6, 3.7, 3.8 | Supported | Primary support targets |
| **PyPy** | PyPy (Python 2.7) | Best Effort | May have test failures |
| **PyPy** | PyPy3 (Python 3.x) | Best Effort | May have test failures |
| **Jython** | 2.7 | Best Effort | Requires manual setup |

```mermaid
graph TB
    subgraph "Fully Supported"
        CPY27["CPython 2.7<br/>py27"]
        CPY35["CPython 3.5<br/>py35"]
        CPY36["CPython 3.6<br/>py36"]
        CPY37["CPython 3.7<br/>py37"]
        CPY38["CPython 3.8<br/>py38"]
    end
    
    subgraph "Best Effort Support"
        PYPY["PyPy 2.7<br/>pypy<br/>allow_failures"]
        PYPY3["PyPy3<br/>pypy3<br/>allow_failures"]
        JY27["Jython 2.7<br/>jy27<br/>allow_failures"]
    end
    
    subgraph "Test Configuration"
        TOX["tox.ini<br/>envlist definition"]
        TRAVIS[".travis.yml<br/>build matrix"]
    end
    
    TOX --> CPY27
    TOX --> CPY35
    TOX --> CPY36
    TOX --> CPY37
    TOX --> CPY38
    TOX --> PYPY
    TOX --> PYPY3
    TOX --> JY27
    
    TRAVIS --> CPY27
    TRAVIS --> CPY35
    TRAVIS --> CPY36
    TRAVIS --> CPY37
    TRAVIS --> CPY38
    TRAVIS --> PYPY
    TRAVIS --> PYPY3
    TRAVIS --> JY27
```

**Sources:** [tox.ini:3](), [.travis.yml:1-36]()

---

## Test Environment Configuration

### Tox Environment Matrix

The project uses `tox` to test across multiple Python versions. Each environment is defined in the `envlist` configuration:

```mermaid
graph LR
    subgraph "tox.ini Configuration"
        ENVLIST["envlist<br/>tox.ini:3"]
        
        DOCS["docs<br/>Documentation Build"]
        LINT["lint<br/>Code Quality"]
        
        PY27["py27"]
        PY35["py35"]
        PY36["py36"]
        PY37["py37"]
        PY38["py38"]
        PYPY["pypy"]
        PYPY3["pypy3"]
        JY27["jy27"]
    end
    
    subgraph "Test Commands"
        UNITTEST["unittest discover<br/>tox.ini:12"]
        CLITEST["clitest<br/>CLI tests<br/>tox.ini:14"]
        COVERAGE["coverage --parallel<br/>tox.ini:12"]
    end
    
    ENVLIST --> DOCS
    ENVLIST --> LINT
    ENVLIST --> PY27
    ENVLIST --> PY35
    ENVLIST --> PY36
    ENVLIST --> PY37
    ENVLIST --> PY38
    ENVLIST --> PYPY
    ENVLIST --> PYPY3
    ENVLIST --> JY27
    
    PY27 --> UNITTEST
    PY27 --> CLITEST
    PY27 --> COVERAGE
    
    PY38 --> UNITTEST
    PY38 --> CLITEST
    PY38 --> COVERAGE
```

**Sources:** [tox.ini:1-17](), [tox.ini:23-26]()

### Travis CI Build Matrix

The Travis CI configuration defines a build matrix with explicit Python version specifications:

| Python | Environment | Distribution | Allow Failures |
|--------|-------------|--------------|----------------|
| 2.7 | py27 | default | No |
| 3.5 | py35 | default | No |
| 3.6 | py36 | default | No |
| 3.7 | py37 | xenial | No |
| 3.8 | py38 (lint) | xenial | No |
| 3.8 | py38 | xenial | No |
| pypy | pypy | default | **Yes** |
| pypy3 | pypy3 | default | **Yes** |
| 2.7 | jy27 | default | **Yes** |

**Sources:** [.travis.yml:6-36]()

---

## Platform-Specific Dependencies

### Environment Markers for Conditional Installation

Several dependencies are conditionally installed based on the Python implementation using environment markers:

```mermaid
graph TB
    subgraph "Core Dependencies"
        CRYPT["cryptography >= 40.0.1"]
        LXML["lxml >= 4.9.2"]
        OLE["olefile >= 0.46"]
    end
    
    subgraph "Platform Conditions"
        MARKER["platform_python_implementation<br/>!= 'Jython'"]
    end
    
    subgraph "Python Implementations"
        CPYTHON["CPython<br/>2.7, 3.5-3.8"]
        PYPY["PyPy<br/>PyPy, PyPy3"]
        JYTHON["Jython<br/>2.7"]
    end
    
    MARKER --> CRYPT
    MARKER --> LXML
    MARKER --> OLE
    
    CPYTHON --> CRYPT
    CPYTHON --> LXML
    CPYTHON --> OLE
    
    PYPY --> CRYPT
    PYPY --> LXML
    PYPY --> OLE
    
    JYTHON -.excluded.-> CRYPT
    JYTHON -.excluded.-> LXML
    JYTHON -.excluded.-> OLE
```

**Dependency Specifications:**

The following dependencies are **not installed on Jython** due to implementation incompatibilities:

- `cryptography>=40.0.1 ; platform_python_implementation != "Jython"`
- `lxml>=4.9.2 ; platform_python_implementation != "Jython"`
- `olefile>=0.46 ; platform_python_implementation != "Jython"`

**Sources:** [requirements.txt:9-13](), [requirements/dev.txt:67,180,223](), [requirements/test.txt:11-15]()

---

## External Tool Dependencies

### System-Level Requirements

pyhwp requires several system-level tools for full functionality:

```mermaid
graph TB
    subgraph "Required External Tools"
        XSLTPROC["xsltproc<br/>XSLT transformation"]
        XMLLINT["xmllint<br/>XML validation"]
        LIBXML2["libxml2-utils<br/>Package providing<br/>xmllint"]
    end
    
    subgraph "Installation"
        APT["apt-get install<br/>libxml2-utils xsltproc"]
    end
    
    subgraph "Used By"
        ODT["hwp5odt<br/>ODT conversion"]
        HTML["hwp5html<br/>HTML conversion"]
        XSLTEST["XSL stylesheet tests"]
    end
    
    APT --> LIBXML2
    APT --> XSLTPROC
    
    LIBXML2 --> XMLLINT
    
    XSLTPROC --> ODT
    XSLTPROC --> HTML
    XSLTPROC --> XSLTEST
    
    XMLLINT --> XSLTEST
```

**Travis CI Installation:**
```bash
sudo apt-get -qq update
sudo apt-get install -y libxml2-utils xsltproc
```

**Sources:** [.travis.yml:38-39]()

### Jython-Specific Setup

Jython requires manual installation through a Java-based installer:

```mermaid
graph LR
    subgraph "Jython Installation Process"
        JIP["jip install<br/>org.python:jython-installer:2.7.1"]
        JAR["jython-installer-2.7.1.jar"]
        INSTALL["java -jar installer<br/>-s -d parts/jython2.7"]
        JYTHON["parts/jython2.7/bin/jython"]
    end
    
    JIP --> JAR
    JAR --> INSTALL
    INSTALL --> JYTHON
    
    subgraph "Tox Configuration"
        BASEPYTHON["basepython =<br/>toxinidir/parts/jython2.7/bin/jython"]
    end
    
    JYTHON --> BASEPYTHON
```

**Makefile Target:**
```bash
make install-jython
```

**Sources:** [Makefile:139-145](), [tox.ini:23-26]()

---

## Operating System Support

### Tested Platforms

pyhwp is primarily tested on **Linux** through Travis CI:

| Platform | Support Level | CI Coverage |
|----------|--------------|-------------|
| **Linux** | Fully Supported | Yes (Travis CI) |
| **macOS** | Expected to work | No automated testing |
| **Windows** | Expected to work | No automated testing |

**Travis CI Linux Distributions:**
- **default** (trusty): Python 2.7, 3.5, 3.6, PyPy, PyPy3, Jython
- **xenial**: Python 3.7, 3.8

**Sources:** [.travis.yml:1-23]()

---

## Historical Support Changes

### Version History of Platform Support

```mermaid
timeline
    title Python Version Support Evolution
    section 0.1b10 (2019-03-21)
        : Dropped Python 2.5, 2.6 support
        : Switched from OleFileIO_PL to olefile
    section 0.1b11 (2019-03-21)
        : Removed PyCrypto dependency
        : Added cryptography dependency
    section 0.1b12 (2019-04-08)
        : Added Python 3.x support
        : Removed hypua2jamo dependency
    section 0.1b15 (2020-05-30)
        : Continued Python 2.7 & 3.x dual support
    section 0.1b16 (unreleased)
        : Updated cryptography >= 40.0.1 (CVE-2023-0286)
        : Updated lxml >= 4.9.2 (CVE-2022-2309)
```

**Key Changes:**

| Version | Date | Change |
|---------|------|--------|
| 0.1b10 | 2019-03-21 | Dropped Python 2.5, 2.6 support |
| 0.1b11 | 2019-03-21 | Removed PyCrypto, added cryptography (CVE fixes) |
| 0.1b12 | 2019-04-08 | Added Python 3.x support |
| 0.1b16 | unreleased | Security updates: cryptography ≥40.0.1, lxml ≥4.9.2 |

**Sources:** [CHANGES:7-57]()

---

## Dependency Version Requirements

### Minimum Required Versions

The following table shows minimum versions with security considerations:

| Dependency | Minimum Version | Reason |
|------------|-----------------|--------|
| `cryptography` | 40.0.1 | CVE-2023-0286 fix |
| `lxml` | 4.9.2 | CVE-2022-2309 fix |
| `olefile` | 0.46 | Modern OLE parsing |
| `babel` | 2.12.1 | i18n support |

```mermaid
graph TB
    subgraph "Security-Critical Dependencies"
        CRYPT["cryptography >= 40.0.1<br/>CVE-2023-0286"]
        LXML["lxml >= 4.9.2<br/>CVE-2022-2309"]
    end
    
    subgraph "Functional Dependencies"
        OLE["olefile >= 0.46<br/>OLE storage parsing"]
        BABEL["babel >= 2.12.1<br/>i18n message catalogs"]
    end
    
    subgraph "Test Dependencies"
        COV["coverage >= 7.2.3<br/>Code coverage"]
    end
    
    subgraph "Build Dependencies"
        TOX_PKG["tox >= 4.4.11<br/>Multi-env testing"]
        PIPTOOLS["pip-tools >= 6.13.0<br/>Dependency locking"]
    end
```

**Sources:** [CHANGES:7-8](), [requirements.txt:9-13](), [requirements/dev.txt:26,67,180,223](), [requirements/dev.in:2,8,11]()

---

## Build System Compatibility

### Python Version for Build Tools

The build system uses **Python 2.7** by default for buildout:

```bash
virtualenv -p python2.7 .
```

However, **pip-tools** and **tox** are compatible with Python 3.x and are typically run in Python 3 environments for development:

```mermaid
graph TB
    subgraph "Build Environment"
        VENV["virtualenv<br/>Python 2.7 or 3.x"]
        BUILDOUT["buildout.cfg<br/>Environment setup"]
    end
    
    subgraph "Development Tools"
        PIPTOOLS["pip-tools<br/>Python 3.9+"]
        TOX["tox >= 4.4.11<br/>Python 3.x"]
        JUPYTER["jupyter notebook<br/>Python 3.x"]
    end
    
    subgraph "Compatible With"
        PY27["Python 2.7"]
        PY3["Python 3.5-3.8"]
    end
    
    VENV --> BUILDOUT
    VENV --> PIPTOOLS
    VENV --> TOX
    
    TOX --> PY27
    TOX --> PY3
```

**Sources:** [Makefile:60-64](), [buildout.cfg:1-20]()

---

## Known Platform Limitations

### PyPy and PyPy3

- **Status:** Best effort support, tests may fail
- **Configuration:** Marked as `allow_failures` in Travis CI
- **Known Issues:** Some tests may be unstable

**Sources:** [.travis.yml:30-34]()

### Jython 2.7

- **Status:** Best effort support, tests may fail
- **Configuration:** Marked as `allow_failures` in Travis CI
- **Limitations:**
  - Cannot install `cryptography`, `lxml`, `olefile` (native extensions)
  - Requires manual installation via Java-based installer
  - Limited functionality without native dependencies

**Sources:** [.travis.yml:35-36](), [tox.ini:23-26](), [Makefile:139-145]()

### Windows Platform

- **Status:** Expected to work but not tested in CI
- **Dependency Notes:** 
  - Building `lxml` and `cryptography` may require compilers
  - Historical dependency on `pycrypto` had Windows build issues (now removed)

**Sources:** [tox.ini.in:12-13]()

---

## Testing Strategy by Platform

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Types"
        UNIT["Unit Tests<br/>unittest discover<br/>tests/"]
        CLI["CLI Tests<br/>clitest<br/>tests/cli_tests/"]
        XSL["XSL Tests<br/>xsltest<br/>tests/hwp5_xsl_tests/"]
    end
    
    subgraph "Coverage Collection"
        PARALLEL["coverage run --parallel<br/>Separate .coverage files"]
        COMBINE["coverage combine<br/>Merge from .tox/*/tmp"]
        REPORT["coverage report/html/xml"]
    end
    
    subgraph "Environments"
        PY27E["py27 environment"]
        PY38E["py38 environment"]
        PYPYE["pypy environment"]
    end
    
    PY27E --> UNIT
    PY27E --> CLI
    
    PY38E --> UNIT
    PY38E --> CLI
    
    PYPYE --> UNIT
    PYPYE --> CLI
    
    UNIT --> PARALLEL
    CLI --> PARALLEL
    
    PARALLEL --> COMBINE
    COMBINE --> REPORT
```

**Test Commands Per Environment:**

1. **Unit tests:** `coverage run --parallel -m unittest discover {toxinidir}/tests`
2. **CLI tests:** `env LANG=C clitest --prefix 3 {toxinidir}/tests/cli_tests/*.txt`
3. **Coverage merge:** `coverage combine .tox/*/tmp`

**Sources:** [tox.ini:11-14](), [Makefile:128-132]()

---

## Continuous Integration Matrix

### Travis CI Platform Coverage

```mermaid
graph TB
    subgraph "Primary CI Jobs"
        LINT38["Python 3.8<br/>TOXENV=lint<br/>check-manifest, pyroma, flake8"]
        PY27["Python 2.7<br/>TOXENV=py27"]
        PY35["Python 3.5<br/>TOXENV=py35"]
        PY36["Python 3.6<br/>TOXENV=py36"]
        PY37["Python 3.7<br/>TOXENV=py37<br/>dist: xenial"]
        PY38["Python 3.8<br/>TOXENV=py38<br/>dist: xenial"]
    end
    
    subgraph "Optional CI Jobs"
        PYPY["PyPy<br/>TOXENV=pypy<br/>allow_failures"]
        PYPY3["PyPy3<br/>TOXENV=pypy3<br/>allow_failures"]
        JY27["Jython 2.7<br/>TOXENV=jy27<br/>allow_failures"]
    end
    
    subgraph "CI Steps"
        INSTALL["apt-get install<br/>libxml2-utils xsltproc"]
        PIP["pip install setuptools pip wheel"]
        BUILDOUT["buildout"]
        TOX_RUN["tox"]
        COVERALLS["coveralls<br/>Upload coverage"]
    end
    
    INSTALL --> PIP
    PIP --> BUILDOUT
    BUILDOUT --> TOX_RUN
    
    TOX_RUN --> PY27
    TOX_RUN --> PY35
    TOX_RUN --> PY36
    TOX_RUN --> PY37
    TOX_RUN --> PY38
    TOX_RUN --> LINT38
    
    TOX_RUN --> PYPY
    TOX_RUN --> PYPY3
    TOX_RUN --> JY27
    
    TOX_RUN --> COVERALLS
```

**Sources:** [.travis.yml:37-53]()

---

## Summary Table: Full Platform Support Matrix

| Python | Implementation | Platform | Dependencies | CI Status | Test Coverage |
|--------|---------------|----------|--------------|-----------|---------------|
| 2.7 | CPython | Linux | Full | **Required** | Unit + CLI |
| 3.5 | CPython | Linux | Full | **Required** | Unit + CLI |
| 3.6 | CPython | Linux | Full | **Required** | Unit + CLI |
| 3.7 | CPython | Linux (xenial) | Full | **Required** | Unit + CLI |
| 3.8 | CPython | Linux (xenial) | Full | **Required** | Unit + CLI + Lint |
| 2.7 | PyPy | Linux | Full | Optional | Unit + CLI |
| 3.x | PyPy3 | Linux | Full | Optional | Unit + CLI |
| 2.7 | Jython | Linux | **Partial** | Optional | Unit + CLI |

**Legend:**
- **Required:** Must pass for CI to succeed
- **Optional:** Allowed to fail (best effort)
- **Full:** All dependencies installed
- **Partial:** Native extensions excluded

**Sources:** [tox.ini:3](), [.travis.yml:6-36](), [requirements.txt:9-13]()

---

# Page: Troubleshooting Guide

# Troubleshooting Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [README](README)
- [docs/hwp5proc.rst](docs/hwp5proc.rst)
- [docs/translated/en/LC_MESSAGES/converters.po](docs/translated/en/LC_MESSAGES/converters.po)
- [docs/translated/en/LC_MESSAGES/hwp5proc.po](docs/translated/en/LC_MESSAGES/hwp5proc.po)
- [docs/translated/en/LC_MESSAGES/index.po](docs/translated/en/LC_MESSAGES/index.po)
- [docs/translated/en/LC_MESSAGES/intro.po](docs/translated/en/LC_MESSAGES/intro.po)
- [docs/translated/ko/LC_MESSAGES/converters.po](docs/translated/ko/LC_MESSAGES/converters.po)
- [docs/translated/ko/LC_MESSAGES/hwp5proc.po](docs/translated/ko/LC_MESSAGES/hwp5proc.po)
- [docs/translated/ko/LC_MESSAGES/index.po](docs/translated/ko/LC_MESSAGES/index.po)
- [docs/translated/ko/LC_MESSAGES/intro.po](docs/translated/ko/LC_MESSAGES/intro.po)
- [requirements.txt](requirements.txt)
- [requirements/dev.in](requirements/dev.in)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/docs.in](requirements/docs.in)
- [requirements/docs.txt](requirements/docs.txt)
- [requirements/lint.txt](requirements/lint.txt)
- [requirements/test.in](requirements/test.in)
- [requirements/test.txt](requirements/test.txt)
- [tox.ini](tox.ini)

</details>



This document provides solutions to common problems encountered when installing, configuring, or using pyhwp. It covers dependency issues, platform-specific problems, conversion tool errors, and runtime failures. For general installation instructions, see [Installation](#2.1). For testing issues during development, see [Testing Framework](#7.4).

---

## Diagnostic Process

When encountering an issue, follow this systematic approach to identify the problem category:

```mermaid
graph TD
    Start["Issue Encountered"]
    Start --> CheckPhase{"Which phase?"}
    
    CheckPhase -->|"Installation"| InstallCheck["Check pip output<br/>and dependency logs"]
    CheckPhase -->|"Runtime"| RuntimeCheck["Check command output<br/>and error messages"]
    CheckPhase -->|"Conversion"| ConvertCheck["Check XSLT/XML tools"]
    CheckPhase -->|"Testing"| TestCheck["Check tox/unittest output"]
    
    InstallCheck --> DepIssue["See Dependency Issues"]
    InstallCheck --> PlatformIssue["See Platform Issues"]
    
    RuntimeCheck --> PythonVer["Check Python version"]
    RuntimeCheck --> FileIssue["Check input file"]
    RuntimeCheck --> ToolMissing["Check external tools"]
    
    ConvertCheck --> XSLTMissing["xsltproc not found"]
    ConvertCheck --> XMLLintMissing["xmllint not found"]
    ConvertCheck --> LxmlIssue["lxml not installed"]
    
    TestCheck --> EnvIssue["Virtual environment"]
    TestCheck --> DepMismatch["Dependency versions"]
    
    PythonVer --> VersionTable["See Python Version<br/>Compatibility Table"]
    FileIssue --> ParsingErrors["See Document<br/>Parsing Errors"]
    ToolMissing --> ExtTools["See External Tool<br/>Configuration"]
```

**Sources:** [tox.ini:1-45](), [.travis.yml:1-54](), [README:1-74]()

---

## Installation Issues

### Dependency Installation Failures

The three core dependencies (`cryptography`, `lxml`, `olefile`) often cause installation problems due to C extension compilation requirements.

| Dependency | Common Error | Platform | Solution |
|------------|--------------|----------|----------|
| `cryptography>=40.0.1` | `error: command 'gcc' failed` | Linux | Install `python3-dev`, `libffi-dev`, `libssl-dev` |
| `cryptography>=40.0.1` | `error: Microsoft Visual C++ required` | Windows | Install Microsoft C++ Build Tools |
| `lxml>=4.9.2` | `libxml/xmlversion.h: No such file` | Linux | Install `libxml2-dev`, `libxslt1-dev` |
| `lxml>=4.9.2` | `unable to find vcvarsall.bat` | Windows | Install Microsoft C++ Build Tools |
| `olefile>=0.46` | Import error on Jython | Jython | Not supported; excluded via platform marker |

**Diagnosis:** Check installation logs for compilation errors. Look for missing header files or compiler issues.

**Solutions:**

1. **Ubuntu/Debian systems:**
   ```bash
   sudo apt-get install python3-dev libffi-dev libssl-dev libxml2-dev libxslt1-dev
   pip install --pre pyhwp
   ```

2. **RHEL/CentOS systems:**
   ```bash
   sudo yum install python3-devel libffi-devel openssl-devel libxml2-devel libxslt-devel
   pip install --pre pyhwp
   ```

3. **macOS systems:**
   ```bash
   xcode-select --install
   brew install libxml2 libxslt
   pip install --pre pyhwp
   ```

4. **Windows systems:**
   - Install Microsoft C++ Build Tools from visualstudio.microsoft.com
   - Use pre-compiled wheels: `pip install --pre pyhwp --only-binary :all:`
   - Or use conda: `conda install -c conda-forge cryptography lxml`

**Sources:** [requirements.txt:1-17](), [requirements/dev.txt:67-68,180-181,223-224](), [README:24-30]()

---

### Python Version Compatibility

```mermaid
graph LR
    subgraph "Supported Versions"
        PY27["Python 2.7"]
        PY35["Python 3.5"]
        PY36["Python 3.6"]
        PY37["Python 3.7"]
        PY38["Python 3.8"]
        PYPY["PyPy"]
        PYPY3["PyPy3"]
        JYTHON["Jython 2.7"]
    end
    
    subgraph "Dependency Restrictions"
        CRYPT["cryptography"]
        LXML["lxml"]
        OLE["olefile"]
    end
    
    PY27 --> CRYPT
    PY35 --> CRYPT
    PY36 --> CRYPT
    PY37 --> CRYPT
    PY38 --> CRYPT
    
    CRYPT -.platform_python_implementation.-> JYTHON
    LXML -.platform_python_implementation.-> JYTHON
    OLE -.platform_python_implementation.-> JYTHON
    
    JYTHON -.excluded.-> CRYPT
    JYTHON -.excluded.-> LXML
    JYTHON -.excluded.-> OLE
```

**Platform-specific exclusions:** The dependencies `cryptography`, `lxml`, and `olefile` are excluded on Jython due to C extension incompatibility. This is controlled by the `platform_python_implementation != "Jython"` marker.

**Symptoms:**
- `ImportError: No module named cryptography` on Python 2.6 or earlier
- `SyntaxError` on Python 3.9+ (untested, may work)
- Missing C extension modules on Jython

**Verification:**
```bash
python --version  # Check version
python -c "import sys; print(sys.implementation.name)"  # Check implementation
```

**Sources:** [tox.ini:3](), [.travis.yml:1-36](), [README:27](), [requirements.txt:9,11,13]()

---

## External Tool Configuration

### XSLT/XML Processing Tools

The conversion tools (`hwp5odt`, `hwp5html`, `hwp5txt`) require either `lxml` or external `xsltproc`/`xmllint` programs.

```mermaid
graph TD
    Converter["hwp5odt / hwp5html / hwp5txt"]
    
    Converter --> CheckLxml{"lxml installed?"}
    
    CheckLxml -->|Yes| UseLxml["Use lxml for<br/>XSLT processing"]
    CheckLxml -->|No| CheckExternal{"External tools<br/>available?"}
    
    CheckExternal -->|Yes| FindXsltproc["Search for xsltproc<br/>in PATH or env vars"]
    CheckExternal -->|No| Error["Error: No XSLT<br/>processor available"]
    
    FindXsltproc --> CheckEnvVar{"PYHWP_XSLTPROC<br/>set?"}
    CheckEnvVar -->|Yes| UseEnvPath["Use specified path"]
    CheckEnvVar -->|No| UseSystemPath["Search in PATH"]
    
    UseSystemPath --> Found{"Found?"}
    Found -->|No| Error
    Found -->|Yes| UseExternal["Use xsltproc/xmllint"]
```

**Error Message:** `Command 'xsltproc' not found` or `No XSLT processor available`

**Solutions:**

1. **Install lxml (recommended):**
   ```bash
   pip install lxml>=4.9.2
   ```

2. **Install system tools (Ubuntu/Debian):**
   ```bash
   sudo apt-get install libxml2-utils xsltproc
   ```

3. **Configure environment variables:**
   ```bash
   export PYHWP_XSLTPROC=/usr/local/bin/xsltproc
   export PYHWP_XMLLINT=/usr/local/bin/xmllint
   ```

4. **Verify installation:**
   ```bash
   which xsltproc
   which xmllint
   xsltproc --version
   ```

**Sources:** [.travis.yml:38-39](), [docs/translated/ko/LC_MESSAGES/converters.po:83-92]()

---

## Build and Development Issues

### Bootstrap Failures

```mermaid
graph TD
    Bootstrap["make bootstrap"]
    Bootstrap --> VenvCheck{"virtualenv<br/>available?"}
    
    VenvCheck -->|No| InstallVenv["Install virtualenv:<br/>pip install virtualenv"]
    VenvCheck -->|Yes| CreateVenv["Create .venv with<br/>Python 2.7"]
    
    CreateVenv --> InstallPipTools["Install pip-tools"]
    InstallPipTools --> CompileReqs["Compile requirements<br/>files from *.in"]
    CompileReqs --> SyncDeps["pip-sync dev.txt"]
    SyncDeps --> Buildout["Run buildout"]
    
    Buildout --> Success["Bootstrap complete"]
    
    InstallVenv --> CreateVenv
```

**Common Errors:**

| Error | Cause | Solution |
|-------|-------|----------|
| `make: command not found` | Make not installed | Install build-essential (Linux) or Xcode (macOS) |
| `virtualenv: command not found` | virtualenv not installed | `pip install virtualenv` |
| `pip-compile: command not found` | pip-tools not in virtualenv | Re-run bootstrap from beginning |
| `buildout: command not found` | zc.buildout not installed | Check requirements/dev.txt installation |

**Workflow:**
1. [Makefile:59-64]() defines the bootstrap target
2. Creates virtualenv with Python 2.7 at project root
3. Installs pip-tools for dependency management
4. Runs [Makefile:66-68]() to update requirements
5. Runs buildout for additional setup

**Recovery steps:**
```bash
# Clean start
rm -rf .venv bin eggs develop-eggs parts
make bootstrap
```

**Sources:** [Makefile:59-64](), [requirements/dev.in:8,14]()

---

### Dependency Lock File Issues

The project uses `pip-tools` to maintain reproducible dependency versions across multiple requirements files.

```mermaid
graph LR
    subgraph "Input Files (.in)"
        REQ_IN["requirements.in"]
        TEST_IN["requirements/test.in"]
        LINT_IN["requirements/lint.in"]
        DOCS_IN["requirements/docs.in"]
        DEV_IN["requirements/dev.in"]
    end
    
    subgraph "pip-compile"
        COMPILE["pip-compile<br/>--output-file"]
    end
    
    subgraph "Output Files (.txt)"
        REQ_TXT["requirements.txt"]
        TEST_TXT["requirements/test.txt"]
        LINT_TXT["requirements/lint.txt"]
        DOCS_TXT["requirements/docs.txt"]
        DEV_TXT["requirements/dev.txt"]
    end
    
    REQ_IN --> COMPILE
    COMPILE --> REQ_TXT
    
    TEST_IN --> COMPILE
    REQ_IN --> COMPILE
    COMPILE --> TEST_TXT
    
    LINT_IN --> COMPILE
    COMPILE --> LINT_TXT
    
    DOCS_IN --> COMPILE
    COMPILE --> DOCS_TXT
    
    DEV_IN --> COMPILE
    TEST_IN --> COMPILE
    LINT_IN --> COMPILE
    DOCS_IN --> COMPILE
    REQ_IN --> COMPILE
    COMPILE --> DEV_TXT
```

**Symptoms:**
- `pip-sync` fails with version conflicts
- Tests pass locally but fail in CI
- Dependencies installed but imports fail

**Solutions:**

1. **Regenerate lock files:**
   ```bash
   make update-requirements
   ```
   This runs [Makefile:66-68]() which calls pip-compile for each requirements file.

2. **Offline mode (for environments without internet):**
   ```bash
   make update-requirements offline=1
   ```
   Uses `--no-index` flag as defined in [Makefile:48-50]().

3. **Use pre-built wheels:**
   ```bash
   make update-requirements FIND_LINKS="file:///path/to/wheels"
   ```
   Sets `FIND_LINKS` variable from [Makefile:52]().

**Sources:** [Makefile:66-83](), [requirements/dev.txt:1-6]()

---

## Testing Failures

### Tox Environment Issues

```mermaid
graph TD
    ToxCmd["tox"]
    ToxCmd --> ParseConfig["Read tox.ini"]
    ParseConfig --> CreateEnvs["Create virtual<br/>environments"]
    
    CreateEnvs --> Py27["py27 env"]
    CreateEnvs --> Py35["py35 env"]
    CreateEnvs --> Py36["py36 env"]
    CreateEnvs --> Py37["py37 env"]
    CreateEnvs --> Py38["py38 env"]
    CreateEnvs --> PyPy["pypy env"]
    CreateEnvs --> PyPy3["pypy3 env"]
    CreateEnvs --> Jy27["jy27 env"]
    CreateEnvs --> Docs["docs env"]
    CreateEnvs --> Lint["lint env"]
    
    Jy27 --> CheckJython{"Jython installed<br/>at parts/jython2.7?"}
    CheckJython -->|No| InstallJython["Run:<br/>make install-jython"]
    CheckJython -->|Yes| RunTests["Run tests"]
    
    Py27 --> InstallDeps["Install deps from<br/>requirements/test.txt"]
    InstallDeps --> RunTests
    
    RunTests --> UnitTests["unittest discover"]
    RunTests --> CliTests["clitest CLI tests"]
    
    UnitTests --> Coverage["Generate coverage"]
    CliTests --> Coverage
```

**Common Errors:**

1. **`InterpreterNotFound: py27`**
   - **Cause:** Python 2.7 not installed or not in PATH
   - **Solution:** Install Python 2.7 or skip: `tox -e py38,lint`

2. **`ERROR: InterpreterNotFound: jy27`**
   - **Cause:** Jython not installed at [tox.ini:24]() path
   - **Solution:** Run `make install-jython` from [Makefile:139-145]()

3. **CLI test failures with encoding errors**
   - **Cause:** Terminal locale not set to C/UTF-8
   - **Solution:** Tests explicitly set `LANG=C` at [tox.ini:14]()

4. **Coverage combine fails**
   - **Cause:** Coverage data files not in expected location
   - **Solution:** Run from project root: `coverage combine .tox/*/tmp`

**Debug steps:**
```bash
# Run single environment with verbose output
tox -e py38 -v

# Recreate environments (clean state)
tox -r -e py38

# Run specific test file
tox -e py38 -- tests/test_specific.py

# Check environment details
tox --showconfig
```

**Sources:** [tox.ini:1-45](), [Makefile:123-136](), [.travis.yml:48-53]()

---

### CLI Test Failures

The CLI tests use the `clitest` utility to verify command-line behavior with expected output.

**Error:** `clitest: command not found`
- **Solution:** Install via pip: `pip install clitest` (not in standard requirements)
- **Location:** Custom script at [Makefile:135-136]() references `bin/clitest`

**Test Structure:**
- Test files: `tests/cli_tests/*.txt` 
- Sample files: `samples/*.hwp` (must be present)
- Execution requires `LANG=C` environment [tox.ini:14]()

**Common Issues:**

| Issue | Symptom | Solution |
|-------|---------|----------|
| Sample files missing | `FileNotFoundError: samples/sample-5017.hwp` | Run from project root or create symlink: `ln -sf {toxinidir}/samples` |
| Encoding mismatch | Output differs in unicode | Verify `LANG=C` is set |
| Sort order differences | Output order inconsistent | Check `sort --version` - GNU vs BSD sort differ |

**Manual test execution:**
```bash
env LANG=C bin/clitest --prefix 3 \
  tests/cli_tests/hwp5proc.txt \
  tests/cli_tests/hwp5odt.txt \
  tests/cli_tests/hwp5html.txt \
  tests/cli_tests/hwp5txt.txt
```

**Sources:** [tox.ini:14](), [Makefile:135-136](), [docs/hwp5proc.rst:1-253]()

---

## Runtime Errors

### Document Parsing Failures

```mermaid
graph TD
    OpenFile["Open HWP file"]
    OpenFile --> CheckOLE{"Valid OLE2<br/>structure?"}
    
    CheckOLE -->|No| NotHWP["Error: Not a valid<br/>HWP document"]
    CheckOLE -->|Yes| CheckVersion{"Check FileHeader<br/>signature"}
    
    CheckVersion -->|"!= 'HWP Document File'"| InvalidSig["Error: Invalid<br/>signature"]
    CheckVersion -->|OK| ReadVersion["Read version field"]
    
    ReadVersion --> CheckV5{"Version >= 5.0?"}
    CheckV5 -->|No| OldFormat["Error: HWP 3.0/4.0<br/>not supported"]
    CheckV5 -->|Yes| DecompressStreams["Decompress streams<br/>with zlib wbits=-15"]
    
    DecompressStreams --> ParseRecords["Parse record structure"]
    ParseRecords --> CheckErrors{"Parsing errors?"}
    
    CheckErrors -->|"Incomplete model"| PartialData["Warning: Some records<br/>parsed incompletely"]
    CheckErrors -->|"Unknown tag"| UnknownRecord["Warning: Unknown<br/>record type"]
    CheckErrors -->|OK| Success["Successfully parsed"]
```

**Error Messages and Solutions:**

1. **`Error: Not a HWP Document`**
   - **Diagnosis:** Check file signature with `hwp5proc header file.hwp`
   - **Cause:** File is corrupted or not HWP format
   - **Solution:** Verify file opens in Hancom Office

2. **`Error: Invalid HWP version (got 4.0)`**
   - **Cause:** HWP 3.0 or 4.0 format (not supported)
   - **Solution:** No workaround - only HWP 5.x supported
   - **Verification:** `hwp5proc version file.hwp`

3. **`zlib.error: Error -3 while decompressing data`**
   - **Cause:** Corrupted compressed stream or wrong decompression settings
   - **Expected:** Uses raw deflate with `wbits=-15` (headerless)
   - **Solution:** File may be corrupted; try `hwp5proc rawunz` on extracted stream

4. **`Warning: Incomplete model for HWPTAG_*`**
   - **Cause:** Binary specification incomplete or proprietary extension
   - **Impact:** Record partially parsed; some data may be missing
   - **Workaround:** Use `hwp5proc records --raw` to dump raw bytes

5. **`UnicodeDecodeError: 'utf-16-le' codec can't decode`**
   - **Cause:** Text encoding mismatch (expected UTF-16LE for text streams)
   - **Solution:** Check with `hwp5proc cat --vstreams file.hwp PrvText`

**Debugging commands:**

```bash
# Check file version and structure
hwp5proc version file.hwp
hwp5proc header file.hwp

# List internal streams
hwp5proc ls file.hwp

# Examine specific stream
hwp5proc cat file.hwp DocInfo | xxd | head

# Find problematic records
hwp5proc find --incomplete file.hwp

# Extract for external analysis
hwp5proc unpack file.hwp
```

**Sources:** [docs/hwp5proc.rst:1-253](), [docs/translated/ko/LC_MESSAGES/hwp5proc.po:1-241]()

---

### Conversion Errors

| Command | Error | Cause | Solution |
|---------|-------|-------|----------|
| `hwp5odt` | `No XSLT processor available` | Neither lxml nor xsltproc installed | Install lxml: `pip install lxml>=4.9.2` |
| `hwp5odt` | `RelaxNG validation failed` | Generated ODT doesn't conform to ODF schema | Use `--no-validation` flag (output may still work) |
| `hwp5html` | `CSS stylesheet not found` | XSLT can't find hwp5css.xsl | Check package installation: `pip install --force-reinstall pyhwp` |
| `hwp5txt` | `Output is garbled` | Encoding issue with output | Redirect through iconv: `hwp5txt file.hwp \| iconv -f utf-8` |
| `hwp5odt` | `BinData images missing` | Binary data not embedded | Use `hwp5proc xml --embedbin` first |

**Validation bypass:**
```bash
# Skip RelaxNG validation if it fails but output looks correct
hwp5odt --no-validation input.hwp output.odt
```

**Custom XSLT processing:**
```bash
# Use external xsltproc for debugging
hwp5proc xml input.hwp > temp.xml
xsltproc -o output.fodt /path/to/odt-content.xsl temp.xml
```

**Sources:** [docs/translated/ko/LC_MESSAGES/converters.po:1-141]()

---

## Platform-Specific Issues

### Windows

**Path separators:** Use forward slashes or escape backslashes:
```bash
hwp5proc cat file.hwp "BodyText/Section0"  # Correct
hwp5proc cat file.hwp BodyText\Section0     # May fail
```

**Console encoding:** Windows console uses CP949 or CP932 by default, causing Korean text issues:
```bash
chcp 65001  # Set to UTF-8
set PYTHONIOENCODING=utf-8
```

**Long paths:** Enable long path support in Windows 10+ if extraction fails with path errors.

### macOS

**XML tools:** May need to install via Homebrew:
```bash
brew install libxml2
brew link libxml2 --force
```

**Locale issues:** Ensure UTF-8 locale:
```bash
export LC_ALL=en_US.UTF-8
export LANG=en_US.UTF-8
```

### Linux

**Missing libraries:** Install development packages before pip install:
```bash
# Debian/Ubuntu
sudo apt-get install build-essential python3-dev libffi-dev libssl-dev libxml2-dev libxslt1-dev

# RHEL/CentOS
sudo yum groupinstall "Development Tools"
sudo yum install python3-devel libffi-devel openssl-devel libxml2-devel libxslt-devel
```

**Permission errors:** Use `--user` flag:
```bash
pip install --user --pre pyhwp
```

**Sources:** [.travis.yml:37-39](), [README:15-23]()

---

## Internationalization Issues

### Korean Text Display

The project has full Korean localization support but may encounter encoding issues:

```mermaid
graph LR
    HWPFile["HWP Document<br/>(UTF-16LE internally)"]
    
    HWPFile --> ParseText["Parse text streams"]
    ParseText --> PrvText["PrvText stream<br/>(UTF-16LE)"]
    
    PrvText --> ConvertUTF8["Convert to UTF-8<br/>for display"]
    ConvertUTF8 --> OutputCheck{"Output encoding<br/>correct?"}
    
    OutputCheck -->|No| EncodingError["Garbled Korean text"]
    OutputCheck -->|Yes| CorrectOutput["Correct display"]
    
    EncodingError --> SetLocale["Set LANG=ko_KR.UTF-8<br/>or LANG=C.UTF-8"]
    EncodingError --> UseVStreams["Use --vstreams for<br/>pre-converted UTF-8"]
```

**Symptoms:**
- Korean characters display as `?` or boxes
- Error: `UnicodeEncodeError: 'ascii' codec can't encode`

**Solutions:**

1. **Environment variables:**
   ```bash
   export LANG=ko_KR.UTF-8
   export LC_ALL=ko_KR.UTF-8
   ```

2. **Use virtual streams (pre-converted):**
   ```bash
   hwp5proc cat --vstreams file.hwp PrvText.utf8
   ```

3. **Manual conversion:**
   ```bash
   hwp5proc cat file.hwp PrvText | iconv -f utf-16le -t utf-8
   ```

**Message catalog location:** Korean translations are in `pyhwp/hwp5/locale/ko/LC_MESSAGES/*.mo` files, compiled from `.po` files via [Makefile:110-116]().

**Sources:** [docs/translated/ko/LC_MESSAGES/intro.po:1-207](), [Makefile:86-116]()

---

## Getting Help

### Diagnostic Information to Collect

When reporting issues, include:

1. **Version information:**
   ```bash
   python --version
   pip show pyhwp
   hwp5proc version file.hwp  # if file-specific
   ```

2. **Environment details:**
   ```bash
   uname -a  # or 'systeminfo' on Windows
   pip freeze | grep -E "(cryptography|lxml|olefile)"
   which xsltproc xmllint  # if conversion issue
   ```

3. **Minimal reproduction:**
   - Exact command that fails
   - Full error message and traceback
   - Sample file (if possible to share)

4. **Installation method:**
   - pip, conda, or from source?
   - Virtual environment or system-wide?

### Issue Tracker

Submit bugs to: `https://github.com/mete0r/pyhwp/issues`

Include diagnostic information above and specify:
- Expected behavior
- Actual behavior
- Steps to reproduce

**Sources:** [README:38]()