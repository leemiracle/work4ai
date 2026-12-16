<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page XML and Transformation Commands · fetched 2026-11-16 -->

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

