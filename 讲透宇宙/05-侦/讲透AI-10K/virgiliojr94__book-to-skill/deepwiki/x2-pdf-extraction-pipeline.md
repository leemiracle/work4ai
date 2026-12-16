<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · extra page PDF Extraction Pipeline · fetched 2026-11-19 -->

# PDF Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book_to_skill/parsers/pdf.py](book_to_skill/parsers/pdf.py)
- [docs/performance.md](docs/performance.md)

</details>



The PDF extraction pipeline is a multi-stage system designed to handle the structural complexity of PDF documents. It provides two primary operational paths: **Technical Mode** (layout-aware) and **Text Mode** (high-speed fallback chain).

## Pipeline Overview

The pipeline is managed by the `book_to_skill` package, specifically through `book_to_skill/parsers/pdf.py` [book_to_skill/parsers/pdf.py:1-143](). When a PDF file is processed, the system determines the extraction strategy based on user configuration and environment availability.

### Extraction Strategies

| Mode | Primary Engine | Characteristics | Use Case |
| :--- | :--- | :--- | :--- |
| **Technical** | `docling` | Layout-aware, handles tables, headers, and code blocks as Markdown. | Textbooks, whitepapers, documentation. |
| **Text** | `pdftotext` | High-speed, preserves basic layout via `poppler-utils`. | Standard novels, prose-heavy reports. |

Sources: [book_to_skill/parsers/pdf.py:50-120](), [docs/performance.md:27-35]()

---

## Technical Mode (Docling)

Technical mode leverages the `Docling` library to perform high-fidelity extraction. This mode is specifically optimized for technical content where structural elements like tables and code blocks are critical for the generated skill's quality.

### Implementation Detail
The `extract_with_docling` function configures a `PdfPipelineOptions` object with `do_table_structure = True` and `do_ocr = False` [book_to_skill/parsers/pdf.py:105-107](). It then uses a `DocumentConverter` to transform the PDF into a Markdown representation via `result.document.export_to_markdown()` [book_to_skill/parsers/pdf.py:109-115]().

Sources: [book_to_skill/parsers/pdf.py:97-120]()

---

## Text Mode (The Fallback Chain)

Text mode uses a prioritized fallback chain to ensure extraction succeeds even if specific system dependencies are missing.

### The Chain of Command

1.  **pdftotext**: A system-level utility from `poppler-utils`. It is preferred for its `-layout` mode which preserves the visual positioning of text [book_to_skill/parsers/pdf.py:51-57](). Output is passed through `clean_pdftotext` to remove headers, footers, and page numbers [book_to_skill/parsers/pdf.py:14-47]().
2.  **pypdf**: A pure-python library used if `pdftotext` is unavailable. It iterates through `reader.pages` and calls `page.extract_text()` [book_to_skill/parsers/pdf.py:67-78]().
3.  **pdfminer.six**: The final fallback, known for thoroughness in handling complex PDF encodings [book_to_skill/parsers/pdf.py:86-94]().

### PDF Extraction Logic Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User provides PDF file"]
    end

    subgraph "Code Entity Space: book_to_skill/parsers/pdf.py"
        Start["PDF Processing"] --> ModeCheck{"Strategy Selection"}
        
        ModeCheck -- "Technical" --> Docling["extract_with_docling()"]
        ModeCheck -- "Text" --> PDFChain["PDF Fallback Chain"]
        
        PDFChain --> PTT{"shutil.which('pdftotext')"}
        PTT -- "Yes" --> ExecPTT["extract_with_pdftotext()"]
        ExecPTT --> Clean["clean_pdftotext()"]
        PTT -- "No" --> PyPDF["extract_with_pypdf()"]
        
        PyPDF -- "Failure/Missing" --> PDFMiner["extract_with_pdfminer()"]
        
        Docling --> Result["Markdown/Text String"]
        Clean --> Result
        PDFMiner --> Result
    end

    User --> Start
```

Sources: [book_to_skill/parsers/pdf.py:14-94](), [book_to_skill/parsers/pdf.py:97-120]()

---

## Page Counting Utility

The pipeline uses `count_pages` to estimate document length for token budgeting and progress tracking. It attempts a fast system-level check before falling back to Python libraries.

1.  **pdfinfo**: Checks the `Pages:` metadata field via `subprocess.run(["pdfinfo", pdf_path])` [book_to_skill/parsers/pdf.py:125-133]().
2.  **pypdf fallback**: Opens the file in binary mode and calculates `len(pypdf.PdfReader(f).pages)` [book_to_skill/parsers/pdf.py:137-140]().

Sources: [book_to_skill/parsers/pdf.py:123-143]()

---

## Performance and Selection Benchmarks

Performance varies significantly between modes. On a standard 103-page technical PDF, the benchmarks are as follows:

| Method | Time | Tables Preserved | Code Blocks Preserved |
| :--- | :--- | :--- | :--- |
| **pdftotext** | 0.1s | 0 | 0 |
| **Docling** | 164s | 48 | 36 |

### Performance Comparison Architecture

```mermaid
graph LR
    subgraph "Speed vs Structure Trade-off"
        A["pdftotext"] -- "0.1s (Fast)" --> B["Flat Text"]
        C["Docling"] -- "1.5s/page (Slow)" --> D["Markdown + Tables + Code"]
    end

    subgraph "Code Entities: book_to_skill/parsers/pdf.py"
        B --- F["extract_with_pdftotext"]
        D --- G["extract_with_docling"]
    end
```

### Selection Criteria
*   **Choose Technical Mode** when the document contains complex tables or code examples that must remain formatted in the `chapters/` output files [docs/performance.md:34-35]().
*   **Choose Text Mode** for standard prose, novels, or when running in resource-constrained environments where the 1.5s/page overhead of Docling is prohibitive [docs/performance.md:34-35]().

Sources: [docs/performance.md:27-35](), [book_to_skill/parsers/pdf.py:50-120]()

---

