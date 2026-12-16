<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page hwp5txt - Text Extraction · fetched 2026-11-16 -->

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

