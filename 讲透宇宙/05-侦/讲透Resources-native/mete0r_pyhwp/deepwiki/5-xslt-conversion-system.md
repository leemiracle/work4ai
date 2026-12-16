<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 5 XSLT Conversion System · fetched 2026-11-16 -->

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

