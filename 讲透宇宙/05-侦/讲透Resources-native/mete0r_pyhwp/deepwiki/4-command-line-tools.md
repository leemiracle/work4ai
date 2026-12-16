<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · page 4 Command-Line Tools · fetched 2026-11-16 -->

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

