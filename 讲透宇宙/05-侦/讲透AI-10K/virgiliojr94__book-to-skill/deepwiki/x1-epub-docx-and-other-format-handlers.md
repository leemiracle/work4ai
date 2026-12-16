<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · extra page EPUB, DOCX, and Other Format Handlers · fetched 2026-11-19 -->

# EPUB, DOCX, and Other Format Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book_to_skill/parsers/calibre.py](book_to_skill/parsers/calibre.py)
- [book_to_skill/parsers/docx.py](book_to_skill/parsers/docx.py)
- [book_to_skill/parsers/epub.py](book_to_skill/parsers/epub.py)
- [book_to_skill/parsers/html.py](book_to_skill/parsers/html.py)
- [book_to_skill/parsers/rtf.py](book_to_skill/parsers/rtf.py)
- [book_to_skill/parsers/text.py](book_to_skill/parsers/text.py)
- [tests/test_book_to_skill.py](tests/test_book_to_skill.py)
- [tests/test_html_block_boundaries.py](tests/test_html_block_boundaries.py)
- [tests/test_rtf_destination_groups.py](tests/test_rtf_destination_groups.py)

</details>



The `book-to-skill` extractor implements a resilient, multi-tiered extraction strategy for non-PDF documents. It prioritizes high-fidelity libraries (like `ebooklib` and `python-docx`) but maintains zero-dependency fallbacks using the Python standard library (`zipfile`, `html.parser`, and `xml.etree`) to ensure functionality even in restricted environments.

## EPUB Extraction Pipeline

The EPUB handler follows a two-stage fallback logic. It first attempts to use `ebooklib` for structured parsing. If unavailable, it falls back to a manual ZIP/XML parsing routine.

### ebooklib + BeautifulSoup4 (Primary)
The primary method, `extract_with_ebooklib`, treats the EPUB as a structured collection of items. It filters for `ITEM_DOCUMENT` types and uses `BeautifulSoup` to strip HTML tags while preserving text flow.
*   **Key Function**: `extract_with_ebooklib(epub_path)` [book_to_skill/parsers/epub.py:10-26]()
*   **Logic**: Iterates through `book.get_items_of_type(ebooklib.ITEM_DOCUMENT)`, extracting text from each part using `soup.get_text(separator="\n")` [book_to_skill/parsers/epub.py:18-21]().

### ZIP/HTML Fallback (Secondary)
The `extract_with_zipfile` function serves as the stdlib-only alternative. It manually navigates the EPUB structure to locate the spine and content files.
*   **Key Function**: `extract_with_zipfile(epub_path)` [book_to_skill/parsers/epub.py:49-111]()
*   **Process**:
    1.  Opens the EPUB as a `zipfile.ZipFile` [book_to_skill/parsers/epub.py:52]().
    2.  Locates the `.opf` file via `_find_opf_path` to determine the reading order [book_to_skill/parsers/epub.py:56-57]().
    3.  Parses the `<manifest>` to map item IDs to resolved file paths, handling relative paths via `posixpath.join(opf_dir, href)` [book_to_skill/parsers/epub.py:70-78]().
    4.  Follows the `<spine>` order of `<itemref>` tags to build the `spine_order` [book_to_skill/parsers/epub.py:80-84]().
    5.  Passes raw HTML content through `_HTMLTextExtractor` [book_to_skill/parsers/epub.py:103-105]().

### The _HTMLTextExtractor Class
A specialized subclass of `html.parser.HTMLParser` used to convert HTML to plain text without external dependencies.
*   **Class**: `_HTMLTextExtractor` [book_to_skill/parsers/html.py:8-86]()
*   **Filtering**: It explicitly ignores content inside `<script>`, `<style>`, and `<head>` tags [book_to_skill/parsers/html.py:11]().
*   **Boundary Management**: To prevent chapter detection failure (e.g., "Chapter 1Introduction"), it injects `\n` on both opening and closing of `BLOCK_TAGS` [book_to_skill/parsers/html.py:13-24]().
*   **Table Handling**: Uses `\t` for `CELL_TAGS` (`td`, `th`) so table rows remain on a single line for easier parsing [book_to_skill/parsers/html.py:25-29]().
*   **Deferred Boundaries**: Implements a `_pending` separator system to collapse nested block separators (e.g., `<div><p>`) and avoid leading blank lines [book_to_skill/parsers/html.py:35-45]().

**Sources**: [book_to_skill/parsers/epub.py:1-125](), [book_to_skill/parsers/html.py:1-106](), [tests/test_html_block_boundaries.py:1-14]()

---

## DOCX, RTF, and HTML Handlers

### DOCX Extraction & Security Hardening
The DOCX parser includes mandatory security validation to prevent XML-based attacks.
*   **Security Validation**: `validate_docx_xml_safety` scans all XML parts in the archive for `<!DOCTYPE` or `<!ENTITY` declarations to block XML External Entity (XXE) and Billion Laughs attacks [book_to_skill/parsers/docx.py:71-92]().
*   **Primary**: `extract_docx_with_python_docx` uses the `docx` library to iterate through document paragraphs and tables, joining table cells with tabs [book_to_skill/parsers/docx.py:8-24]().
*   **Fallback**: `extract_docx_with_zipfile` manually reads `word/document.xml` and uses `xml.etree.ElementTree` to iterate through `w:p` (paragraphs) and `w:tbl` (tables) in document order [book_to_skill/parsers/docx.py:26-68]().

### RTF (Rich Text Format)
*   **Primary**: Uses the `striprtf` library [book_to_skill/parsers/rtf.py:136-140]().
*   **Fallback**: `strip_rtf_fallback` implements a robust regex-based cleaner:
    1.  **Group Stripping**: `_strip_destination_groups` tracks brace depth to remove non-content groups like `\fonttbl`, `\colortbl`, and `\info` [book_to_skill/parsers/rtf.py:44-104]().
    2.  **Unicode Decoding**: Decodes `\uN` signed 16-bit escapes into proper characters [book_to_skill/parsers/rtf.py:8-19]().
    3.  **Literal Preservation**: Protects escaped literals (`\{`, `\}`, `\\`) using temporary placeholders during control-word stripping [book_to_skill/parsers/rtf.py:120-127]().

### HTML
*   **Primary**: Uses `BeautifulSoup` with `separator="\n"` [book_to_skill/parsers/html.py:88-94]().
*   **Fallback**: Uses the internal `_HTMLTextExtractor` [book_to_skill/parsers/html.py:95-98]().

**Sources**: [book_to_skill/parsers/docx.py:1-116](), [book_to_skill/parsers/rtf.py:1-147](), [tests/test_rtf_destination_groups.py:1-12]()

---

## MOBI and AZW via Calibre

For proprietary Amazon formats (`.mobi`, `.azw`, `.azw3`), the system relies on the external `ebook-convert` utility from the **Calibre** suite.
*   **Function**: `extract_with_ebook_convert(input_path)` [book_to_skill/parsers/calibre.py:10-26]()
*   **Mechanism**: Invokes `subprocess.run` to convert the file into a temporary `ebook-convert-output.txt` file in the `OUTPUT_DIR` [book_to_skill/parsers/calibre.py:13-19]().
*   **Hardening**: File paths are absolutized before being passed to the subprocess to prevent command-line option injection [book_to_skill/parsers/calibre.py:15]().

**Sources**: [book_to_skill/parsers/calibre.py:1-27]()

---

## System Architecture: Format Handling

The following diagram illustrates how the extraction layer routes different file extensions to their respective handlers and fallback chains.

### Format Routing Logic
```mermaid
graph TD
    START["extract_single_file"] --> EXT{File Extension?}
    
    EXT -- ".epub" --> EPUB_P["extract_with_ebooklib"]
    EPUB_P -- "ImportError" --> EPUB_F["extract_with_zipfile"]
    
    EXT -- ".docx" --> DOCX_S["validate_docx_xml_safety"]
    DOCX_S --> DOCX_P["extract_docx_with_python_docx"]
    DOCX_P -- "ImportError" --> DOCX_F["extract_docx_with_zipfile"]
    
    EXT -- ".rtf" --> RTF_P["extract_rtf (striprtf)"]
    RTF_P -- "ImportError" --> RTF_F["strip_rtf_fallback (regex)"]
    
    EXT -- ".mobi/.azw" --> CALIBRE["extract_with_ebook_convert"]
    
    EPUB_F --> HTML_EXT["_HTMLTextExtractor"]
    EXT -- ".html" --> HTML_EXT
    
    EPUB_P --> FINAL["full_text.txt"]
    EPUB_F --> FINAL
    DOCX_P --> FINAL
    DOCX_F --> FINAL
    RTF_F --> FINAL
    CALIBRE --> FINAL
```
**Sources**: [book_to_skill/parsers/epub.py:10-88](), [book_to_skill/parsers/docx.py:95-116](), [book_to_skill/parsers/rtf.py:131-147](), [book_to_skill/parsers/calibre.py:10-26]()

---

## Code Entity to Dependency Mapping

This diagram bridges the code implementation to the external dependencies required for high-fidelity extraction.

### Dependency and Entity Association
```mermaid
graph LR
    subgraph "Python Packages (Extras)"
        P1["ebooklib"]
        P2["beautifulsoup4"]
        P3["python-docx"]
        P4["striprtf"]
    end

    subgraph "Code Entities (book_to_skill/parsers/)"
        E1["extract_with_ebooklib"]
        E2["_HTMLTextExtractor"]
        E3["extract_docx_with_python_docx"]
        E4["extract_rtf"]
        E5["extract_html_content"]
    end

    E1 -.-> P1
    E1 -.-> P2
    E2 -.-> P2
    E3 -.-> P3
    E4 -.-> P4
    E5 -.-> P2

    subgraph "External Binaries"
        B1["ebook-convert (Calibre)"]
    end

    E6["extract_with_ebook_convert"] --> B1
```
**Sources**: [book_to_skill/parsers/epub.py:12-14](), [book_to_skill/parsers/docx.py:10](), [book_to_skill/parsers/rtf.py:137](), [book_to_skill/parsers/html.py:90](), [book_to_skill/parsers/calibre.py:11]()

## Plain Text and Markup Handlers
For text-based formats (`.txt`, `.md`, `.rst`, `.adoc`), the extractor uses `read_text_file`. It attempts decoding using Byte Order Marks (BOM) for `utf-8-sig`, `utf-16`, and `utf-32` [book_to_skill/parsers/text.py:7-13](). If no BOM is present, it falls back to a sequence of `utf-8`, `cp1252`, and `latin-1` [book_to_skill/parsers/text.py:33-37]().

**Sources**: [book_to_skill/parsers/text.py:1-39]()

---

