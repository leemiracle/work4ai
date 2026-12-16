<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page hwp5html - HTML Conversion · fetched 2026-11-16 -->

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

