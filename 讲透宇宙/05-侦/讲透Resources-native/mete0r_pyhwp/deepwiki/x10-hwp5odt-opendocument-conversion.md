<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page hwp5odt - OpenDocument Conversion · fetched 2026-11-16 -->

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

