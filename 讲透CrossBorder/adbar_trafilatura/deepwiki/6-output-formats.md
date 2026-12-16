<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 6 Output Formats · fetched 2026-11-17 -->

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page provides a high-level overview of all output formats supported by Trafilatura and the way extracted content is serialized into these formats. As output formatting is an important final step after content extraction, this page bridges the gap between the core extraction system and the various ways users can consume the extracted data. Technical details and format-specific implementations are covered in dedicated child pages:

- [XML and XML-TEI Output](#6.1)
- [JSON, CSV, and Other Formats](#6.2)

---

## Supported Output Formats

Trafilatura supports a comprehensive set of output formats, designed to cover a broad range of use cases including plain text processing, structured data exchange, and scholarly text encoding.

The supported formats include:

- **Plain Text (TXT)** – simple unformatted text output
- **Markdown** – lightweight markup format for text formatting
- **XML** – custom XML structure preserving document hierarchy and formatting
- **XML-TEI** – TEI-compliant XML specialized for scholarly text encoding
- **JSON** – structured machine-readable format including metadata and text
- **CSV** – tabular format for spreadsheet-style processing
- **HTML** – reconstructed HTML sections for web display
- **Python** – internal `Document` object, available only for some API usage (`bare_extraction()`)

These formats are explicitly maintained in the settings as both CLI-usable and internal API options:

```mermaid
graph TD
    subgraph Format_Definition_in_Code
        CLI_Formats["formats supported in CLI:<br>csv, json, html, markdown, txt, xml, xmltei"]
        Python_Formats["formats supported in Python API:<br>csv, json, html, markdown, txt, xml, xmltei, python"]
    end
```

Sources: [trafilatura/settings.py:25-27](), [trafilatura/core.py:78-132]()

---

## How Format Selection Works

Format selection occurs through parameters either in the Python API or CLI interface.

- **Python API** – specify one of the supported formats using the `output_format` parameter in extraction functions; e.g. `output_format="json"`.
- **CLI** – choose format via flags such as `--json`, `--csv`, `--xml`, `--xmltei`, or specify with `--output-format` option.

The core conversion logic lives in the function `determine_returnstring(document: Document, options: Extractor)`, which dispatches output serialization based on the chosen format.

Conversion steps typically include:

1. Final pruning of empty or superfluous XML elements (for XML-based formats).
2. Calling format-specific serialization functions which transform the in-memory `Document` tree or data into the desired string representation.
3. Normalizing Unicode in the final string output before delivery.

```mermaid
flowchart TD
    Document["Extracted Document Object<br>(metadata + body + comments)"]
    FormatChoice["determine_returnstring()"]
    
    Document --> FormatChoice
    
    FormatChoice --> |"xml/xmltei"| XMLSerializer["control_xml_output()"]
    FormatChoice --> |"csv"| CSVSerializer["xmltocsv()"]
    FormatChoice --> |"json"| JSONSerializer["build_json_output()"]
    FormatChoice --> |"html"| HTMLSerializer["build_html_output()"]
    FormatChoice --> |"txt / markdown"| TXTSerializer["xmltotxt() + YAML headers"]
    
    XMLSerializer --> FinalOutput["Normalized Unicode Output"]
    CSVSerializer --> FinalOutput
    JSONSerializer --> FinalOutput
    HTMLSerializer --> FinalOutput
    TXTSerializer --> FinalOutput
```

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-176](), [trafilatura/htmlprocessing.py:465-476]()

---

## Overview of Each Format

### Plain Text (TXT) and Markdown

- **Use Case**: Simple readable text or lightly formatted text.
- **Serialization**: The main textual content is serialized by `xmltotxt()`, which strips XML tags and converts them into either plain paragraphs or markdown markup depending on options.
- **Metadata**: When enabled, metadata is serialized as a YAML-like header prepended to the text.
- **Formatting**: Markdown output preserves basic inline styles by mapping `<hi rend='#b'>` tags to `**bold**` and similar syntax.
- **Options**: The `include_formatting`, `include_links`, and `include_images` parameters control the richness of formatting and embedded content.
  
This format is ideal for pipelines expecting plain text or markdown documents without complex structure or metadata.

---

### XML and XML-TEI

- **XML**: Trafilatura produces a custom XML that encodes document structure (`<p>`, `<list>`, `<item>`, `<head>`, etc.) and preserves inline formatting (`<hi rend='#b'>` for bold, `<ref>` for links, `<graphic>` for images). This format is mainly intended for downstream processing in tailored XML workflows.

- **XML-TEI**: This is a specialized variant conforming to the TEI (Text Encoding Initiative) standard, which is a scholarly XML format used widely in digital humanities. Trafilatura builds a TEI header including bibliographic metadata such as publication statements and source descriptions, and serializes the content accordingly.

- **Validation**: TEI output can be validated against the TEI DTD (`tei_corpus.dtd`), optionally enabled via the `tei_validation` option.

- **Processing Path**: XML-TEI serialization happens through `build_tei_output()`, which assembles the `<teiHeader>`, the body, and comments sections with detailed element mappings. The validation and clean-up involve `validate_tei()` and use of XSLT transformations for performance.

More detailed information on the TEI format specifics, header construction, and validation are available on the child page [XML and XML-TEI Output](#6.1).

---

### JSON, CSV, HTML

- **JSON**: Converts the structured Document metadata and text content into a key-value JSON object. It serializes main text and comments separately. The `Document.as_dict()`-like structure is used internally.

- **CSV**: Generates tabulated textual summaries designed for spreadsheet and bulk processing workflows, mapping metadata fields and text content into columns.

- **HTML**: Reconstructs HTML output preserving document structure and markup. Useful for web publishing or further HTML-based transformations.

The function `determine_returnstring()` routes to appropriate serializers like `build_json_output()` and `xmltocsv()` (CSV) depending on the format parameter.

The handling of formatting tags mapping to Markdown markers, inclusion of links and images, and metadata serialization logic are documented in detail on the child page [JSON, CSV, and Other Formats](#6.2).

---

## Metadata Integration in Output

Trafilatura uses its `Document` class to encapsulate all content and metadata fields, including:

- Title, author, URL, hostname, description, sitename
- Date, categories, tags, license, fingerprint, id
- Body content and comments as XML elements

Depending on the output format, metadata is serialized differently:

| Format    | Metadata Handling                                         |
|-----------|----------------------------------------------------------|
| TXT/MD    | YAML-style header with key-value pairs                   |
| XML       | Attributes on root `<doc>` element                        |
| XML-TEI   | Rich TEI header with `<publicationStmt>`, `<sourceDesc>` |
| JSON      | Fields as JSON key-value pairs                            |
| CSV       | Columns dedicated to metadata fields                      |
| HTML      | `<meta>` tags in `<head>` optionally                     |

Metadata inclusion can be toggled with the `with_metadata` option. Formats like `xmltei` have it enabled by default due to the nature of the format.

---

## Summary: Format Feature Support

| Feature                   | TXT | Markdown | XML | XML-TEI | JSON | CSV | HTML |
|---------------------------|-----|----------|-----|---------|------|-----|------|
| Plain text extraction     | ✓   | ✓        | ✓   | ✓       | ✓    | ✓   | ✓    |
| Paragraphs / structure    | Newlines | Newlines / `#` syntax | `<p>`, `<list>` | TEI structural elements | No | No | HTML tags |
| Headings                  | No  | `#` syntax | `<head>` | `<ab type="header">` | No   | No  | `<h1>-<h6>` |
| Bold / Italic             | No  | `**` / `*` | `<hi rend>` | `<hi rend>` | No | No | `<b>`, `<i>` |
| Links                     | No  | `[text](url)` | `<ref>` | `<ref>` | No | No | `<a>` |
| Images                    | No  | `![](url)` | `<graphic>` | `<graphic>` | No | No | `<img>` |
| Tables                    | No  | Limited    | `<table>` | `<table>` | No | No | `<table>` |
| Comments                  | Text appended | Text appended | `<comments>` | `<div type="comments">` | `comments` field | Comments column | HTML comments or sections |
| Metadata                  | YAML header | YAML header | XML attributes | TEI header | JSON keys | CSV columns | `<meta>` tags |

---

# Child Pages for Format Details

- **6.1 XML and XML-TEI Output**  
  This page explains how Trafilatura implements XML and TEI-XML serialization. It covers the `build_tei_output()` function, TEI header construction elements like `publicationStmt` and `sourceDesc`, the TEI validation process using `validate_tei()` and the `tei_corpus.dtd` file, and how the serialization traverses XML with `xmltotxt()` and `process_element()`. It also discusses the TEI encoding guidelines, the use of the `tei_validation` parameter, and optimizations applied with XSLT.

- **6.2 JSON, CSV, and Other Formats**  
  This page documents the creation of JSON, CSV, HTML, Markdown, and plain text formats. It details the routing logic inside `determine_returnstring()`, how formatting and inline tags map to Markdown syntax (e.g., the mapping of `<hi rend='#b'>` to `**bold**`), and options like `include_formatting`, `include_links`, and `include_images`. The `Document.as_dict()` method and related serialization for JSON output is also described.

---

# Internal Processing Workflow from Extraction to Output

The following diagram links the natural language concepts related to output formats with the main code entities that implement them:

```mermaid
graph LR
    ExtractionOutput["Document Object<br>(from extraction)"] --> FormattingDecision["determine_returnstring()"]
    
    FormattingDecision -->|XML / XML-TEI| XMLProcessor["control_xml_output()"]
    FormattingDecision -->|JSON| JSONProcessor["build_json_output()"]
    FormattingDecision -->|CSV| CSVProcessor["xmltocsv()"]
    FormattingDecision -->|HTML| HTMLProcessor["build_html_output()"]
    FormattingDecision -->|TXT / Markdown| TextProcessor["xmltotxt() with header"]

    subgraph XML_Processing
        XMLProcessor --> BuildXMLOutput["build_xml_output() / build_tei_output()"]
        BuildXMLOutput --> CleanAttributes["clean_attributes()"]
        CleanAttributes --> SanitizeTree["sanitize_tree()"]
        SanitizeTree --> XMLProcessor
    end

    subgraph JSON_CSV_HTML_Processing
        JSONProcessor --> JSONOutput["json.dumps() string"]
        CSVProcessor --> CSVOutput["tabular text output"]
        HTMLProcessor --> HTMLOutput["HTML text output"]
    end

    subgraph TXT_Markdown_Processing
        TextProcessor --> YAMLHeader["metadata YAML header (if enabled)"]
        YAMLHeader --> TextContent["plain/markdown text content"]
    end
```

This bridges the user's conceptual understanding of output formats to the concrete functions in the codebase responsible for serialization.

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-210](), [trafilatura/htmlprocessing.py:465-476]()

---

# Summary

Trafilatura provides flexible and modular support for multiple output formats. Output generation starts from a unified `Document` data structure carrying extracted text and metadata, then routes content through format-specific functions to produce usable outputs optimized for textual analysis, academic work, or integration in data pipelines.

To dive into technical detail on specific formats and implementation internals, consult the child pages on:

- [XML and XML-TEI Output](#6.1)
- [JSON, CSV, and Other Formats](#6.2)

---

**Sources:**  
- [trafilatura/core.py:61-132](), [trafilatura/xml.py:30-238](), [trafilatura/settings.py:25-27, 70-174](), [trafilatura/htmlprocessing.py:461-476]()

---

