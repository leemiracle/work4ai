<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · extra page DOCX Converter · fetched 2026-11-19 -->

# DOCX Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py](packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py)
- [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py](packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py)
- [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py](packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py)
- [packages/markitdown/src/markitdown/converters/_docx_converter.py](packages/markitdown/src/markitdown/converters/_docx_converter.py)

</details>



## Purpose and Scope

The `DocxConverter` handles the conversion of Microsoft Word DOCX files to Markdown format. This converter preserves document structure including headings, tables, and formatting. A key feature of this implementation is its specialized handling of mathematical equations, converting Office Math Markup Language (OMML) into LaTeX during a pre-processing phase.

It is part of the Office Document Converters subsystem and leverages the `mammoth` library for initial DOCX-to-HTML conversion, followed by an HTML-to-Markdown transformation via `HtmlConverter`.

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-34](), [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:118-131]()

## Class Architecture

The `DocxConverter` class inherits from `HtmlConverter`, utilizing its string conversion capabilities. It maintains an internal instance of `HtmlConverter` to process the intermediate HTML generated from the DOCX source.

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    class HtmlConverter {
        +convert_string(html_string) DocumentConverterResult
    }
    
    class DocxConverter {
        -HtmlConverter _html_converter
        +__init__()
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    DocumentConverter <|-- HtmlConverter
    HtmlConverter <|-- DocxConverter
    DocxConverter --> HtmlConverter : "delegates to _html_converter"
```

**Diagram: DocxConverter Class Hierarchy**

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-38]()

## File Acceptance Criteria

The `accepts()` method validates DOCX files based on specific MIME types and the `.docx` extension.

| Criteria Type | Values |
|--------------|--------|
| MIME Type Prefix | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| File Extension | `.docx` |

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:24-28](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:40-56]()

## Conversion Pipeline

The conversion process is a multi-stage pipeline that ensures complex elements like math are preserved before the final Markdown generation.

```mermaid
flowchart TD
    Input["DOCX BinaryIO"] --> PreProcess["pre_process_docx()"]
    subgraph "Pre-processing (Math Extraction)"
        PreProcess --> Unzip["Unzip DOCX in-memory"]
        Unzip --> XML["Extract document.xml, footnotes.xml, endnotes.xml"]
        XML --> OMML["_pre_process_math()"]
        OMML --> LaTeX["_convert_omath_to_latex()"]
        LaTeX --> Rezip["Re-zip into temporary DOCX stream"]
    end
    Rezip --> Mammoth["mammoth.convert_to_html()"]
    Mammoth --> HTML["HTML String"]
    HTML --> HtmlConv["_html_converter.convert_string()"]
    HtmlConv --> Result["Markdown Output"]
```

**Diagram: DOCX Technical Conversion Pipeline**

### 1. Pre-processing and Math Conversion
The `pre_process_docx` function [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:118-156]() unzips the DOCX file (which is a ZIP archive of XMLs) and targets `word/document.xml`, `word/footnotes.xml`, and `word/endnotes.xml`.

Within these files, `_pre_process_math` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:99-115]() uses BeautifulSoup to find:
- `<m:oMathPara>`: Converted to block LaTeX (`$$...$$`) via `_replace_equations` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:84-91]().
- `<m:oMath>`: Converted to inline LaTeX (`$...$`) via `_replace_equations` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:92-94]().

The actual transformation from OMML to LaTeX is handled by `_convert_omath_to_latex` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:33-49](), which uses `oMath2Latex` [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:170-180]().

### 2. HTML Generation
The modified DOCX stream is passed to `mammoth.convert_to_html` [packages/markitdown/src/markitdown/converters/_docx_converter.py:81](). Users can provide a custom `style_map` via `kwargs` to control how Word styles are mapped to HTML tags [packages/markitdown/src/markitdown/converters/_docx_converter.py:78-81]().

### 3. Markdown Finalization
The resulting HTML is converted to Markdown using the internal `HtmlConverter` instance's `convert_string` method [packages/markitdown/src/markitdown/converters/_docx_converter.py:80-83]().

**Sources:** [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:33-115](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:78-83]()

## OMML Math Conversion Utilities

The mathematical conversion logic is adapted from the `dwml` project [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:5-7]().

### Key Components:
- **`omml.py`**: Contains the `oMath2Latex` class which iterates through OMML elements and uses `Tag2Method` [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:75-85]() to call specific handlers like `do_f` for fractions [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:248-255]() or `do_d` for delimiters [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:219-232]().
- **`latex_dict.py`**: A large mapping of Unicode characters and OMML structures to LaTeX equivalents. It includes definitions for Greek letters [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:83-115](), fractions [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:241-247](), and accents [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:16-63]().

**Sources:** [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:1-272](), [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:1-272]()

## Dependency Management

The converter requires `mammoth`. It uses a lazy-loading pattern to prevent import errors if the dependency is missing, only raising an exception when a DOCX conversion is actually attempted.

```mermaid
flowchart TD
    Import["Module Import"] --> Try["Try 'import mammoth'"]
    Try -- "ImportError" --> StoreExc["Store sys.exc_info() in _dependency_exc_info"]
    Try -- "Success" --> Ready["Converter Ready"]
    
    ConvertCall["DocxConverter.convert() called"] --> CheckExc{"_dependency_exc_info is not None?"}
    CheckExc -- "True" --> Raise["Raise MissingDependencyException"]
    CheckExc -- "False" --> Proceed["Proceed with pre_process_docx and mammoth"]
```

**Diagram: DOCX Dependency Resolution**

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:15-21](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:64-76]()

---

