<!-- source: DeepWiki mcp.deepwiki.com · repo virgiliojr94/book-to-skill · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [book_to_skill/sanitize.py](book_to_skill/sanitize.py)
- [book_to_skill/utils.py](book_to_skill/utils.py)
- [scripts/banner.txt](scripts/banner.txt)
- [scripts/extract.py](scripts/extract.py)
- [tests/test_metadata_encoding.py](tests/test_metadata_encoding.py)
- [tests/test_sanitize_bidi_controls.py](tests/test_sanitize_bidi_controls.py)
- [tests/test_sanitize_extracted_text.py](tests/test_sanitize_extracted_text.py)
- [tests/test_scan_generated_skill.py](tests/test_scan_generated_skill.py)
- [tools/scan_generated_skill.py](tools/scan_generated_skill.py)
- [tools/validate_skill.py](tools/validate_skill.py)

</details>



This page provides a comprehensive technical reference for the domain-specific terms, jargon, and architectural concepts used within the `book-to-skill` codebase. It defines the vocabulary used in the extraction pipeline, the structural components of a generated skill, and the design paradigms that govern how books are transformed into agent-executable knowledge.

## Core Concepts

### 1. Skill
In the context of this repository, a **Skill** is a structured directory of Markdown files designed to be consumed by an AI agent (like Claude Code, Amp, or GitHub Copilot CLI). Unlike a raw document, a skill is optimized for "compile-time" extraction, where frameworks and mental models are pre-processed so the agent can load specific context on demand.
*   **Implementation:** The skill is defined by a `SKILL.md` file and a `chapters/` subdirectory.
*   **Sources:** [SKILL.md:2-16](), [README.md:68-82]()

### 2. Extraction Mode
A setting that determines the technical pipeline used to convert a document into text. The system branches logic based on whether a book is "Technical" or "Text-heavy".
*   **Technical Mode:** Uses `Docling` to perform layout-aware extraction, preserving tables, formulas, and code blocks as Markdown. [SKILL.md:119-121]()
*   **Text Mode:** Uses a faster, "text-only" chain (e.g., `pdftotext`, `pypdf`, or `pdfminer.six`) for prose-heavy content. [SKILL.md:122-124]()
*   **Sources:** [SKILL.md:104-125](), [book_to_skill/utils.py:36-42]()

### 3. Discovery Loop Tax
A metric used to quantify the efficiency of the `book-to-skill` approach compared to standard RAG or context-dumping. It measures the tokens an agent must consume to find an answer.
*   **Implementation:** Modeled in `tools/discovery_tax.py` using `tiktoken` or a 0.75 words-per-token heuristic.
*   **Sources:** [README.md:98-103](), [book_to_skill/config.py:18-19]()

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Adaptive Depth** | Scaling chapter token budgets based on `BOOK_TYPE` and `DEPTH` settings. | [SKILL.md:114-118]() |
| **ATX Heading** | Markdown/AsciiDoc style headings (`#` or `=`) used for chapter detection. | [book_to_skill/utils.py:103-107]() |
| **Docling** | A high-fidelity PDF parser used for Technical Mode to preserve complex layouts. | [book_to_skill/parsers/pdf.py:37-37](), [book_to_skill/utils.py:37-37]() |
| **Front-loading** | The principle of placing the most critical mental models in the first 4,000 tokens of `SKILL.md`. | [README.md:74-74](), [SKILL.md:35-36]() |
| **On-demand Chapters** | Files in `chapters/` that are only read by the agent when the user asks about a specific topic. | [README.md:80-80](), [SKILL.md:75-75]() |
| **Practitioner Voice** | A design rule: content must be written as actionable advice ("Use X when Y") rather than summary. | [SKILL.md:26-31]() |
| **Update / Fold-in** | A workflow to merge new source documents into an existing skill directory. | [SKILL.md:58-62]() |
| **Words Per Token** | A constant (0.75) used for token estimation for Latin-based text. | [book_to_skill/config.py:18-18](), [book_to_skill/utils.py:74-74]() |
| **CJK Tokens** | Token estimation logic specifically for Chinese, Japanese, and Korean characters. | [book_to_skill/utils.py:51-57](), [book_to_skill/utils.py:72-76]() |
| **Invisible Scrub** | Security process that removes zero-width and Bidi characters used for prompt injection. | [book_to_skill/sanitize.py:9-64](), [book_to_skill/sanitize.py:85-96]() |

---

## Data Flow & Entity Mapping

The following diagrams bridge the gap between high-level concepts and the actual implementation files and functions within the repository.

### Document Extraction Pipeline
This diagram tracks how a raw file (Natural Language Space) is transformed into a standardized text artifact (Code Entity Space) via the `book_to_skill` package.

```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Document (.pdf, .epub, .docx, .rtf)"]
    end

    subgraph "book_to_skill Package"
        B["prepare_dependencies()"]
        C["resolve_input_files()"]
        D{"Extension/Mode Matcher"}
        
        E["extract_with_pdftotext()"]
        F["extract_with_docling()"]
        G["extract_with_ebooklib()"]
        H["extract_rtf()"]
        J["extract_docx()"]
        S["sanitize_extracted_text()"]
    end

    subgraph "Output Artifacts"
        K["full_text.txt"]
        L["metadata.json"]
    end

    A --> B
    B --> C
    C --> D
    D -- "pdf + text" --> E
    D -- "pdf + technical" --> F
    D -- ".epub" --> G
    D -- ".rtf" --> H
    D -- ".docx" --> J
    E & F & G & H & J --> S
    S --> K
    K --> L
```
**Sources:** [book_to_skill/utils.py:31-48](), [book_to_skill/sanitize.py:85-96](), [book_to_skill/config.py:20-25]()

### Skill Structure & Discovery Loop
This diagram illustrates the relationship between the generated code entities and the agent's runtime discovery logic as modeled in the `discovery_tax` tool.

```mermaid
graph LR
    subgraph "Code Entity Space (Generated Skill)"
        SKILL["SKILL.md (Core)"]
        CH["chapters/chNN-slug.md"]
        GLOSS["glossary.md"]
        PATT["patterns.md"]
    end

    subgraph "tools/discovery_tax.py"
        STC["split_chapters()"]
        BC["best_chapter()"]
        ETOC["extract_toc()"]
        CT["count_tokens()"]
    end

    subgraph "Logic Flow"
        Query["User Query"] --> SKILL
        SKILL -- "Topic Index" --> STC
        STC -- "Segment" --> BC
        BC -- "Load" --> CH
    end

    SKILL -- "Reference" --> GLOSS
    SKILL -- "Reference" --> PATT
    CH -- "Token Count" --> CT
```
**Sources:** [tools/discovery_tax.py:3-25](), [SKILL.md:72-79](), [README.md:68-82]()

---

## File Registry

### `SKILL.md` (Root)
The primary entry point for the converter. It contains the "System Prompt" for the agent, defining the steps of the conversion pipeline and the rules for content synthesis.
*   **Key Sections:** `Philosophy` [SKILL.md:22-36](), `Modes of Operation` [SKILL.md:39-62](), and `Steps 0-9` [SKILL.md:82-154]().

### `book_to_skill/utils.py`
The utility layer for structure detection and token estimation.
*   **`estimate_tokens`**: Heuristic for token counts, handling both Latin words and CJK codepoints. [book_to_skill/utils.py:60-76]()
*   **`_EXPLICIT_CHAPTER`**: Regex for detecting standard Western chapter headings. [book_to_skill/utils.py:84-87]()
*   **`_CN_CHAPTER` / `_KO_CHAPTER` / `_TH_CHAPTER`**: Multi-lingual chapter detection logic. [book_to_skill/utils.py:108-154]()

### `book_to_skill/sanitize.py`
Implements security hardening against document-borne prompt injection.
*   **`_INVISIBLE_CODEPOINTS`**: Collection of zero-width, Bidi, and filler characters to strip. [book_to_skill/sanitize.py:60-64]()
*   **`sanitize_extracted_text`**: Function that scrubs text and returns the count of removed characters. [book_to_skill/sanitize.py:85-96]()

### `tools/scan_generated_skill.py`
Advisory scanner for checking generated output for unsafe authority or injection markers.
*   **`_CONTENT_RULES`**: Regex rules flagging instruction-override phrases like "ignore previous instructions". [tools/scan_generated_skill.py:26-66]()
*   **`scan_generated_skill`**: Main entry point for auditing the generated Markdown directory. [tools/scan_generated_skill.py:199-224]()

---
**Sources:**
- `SKILL.md`
- `README.md`
- `book_to_skill/config.py`
- `book_to_skill/utils.py`
- `book_to_skill/sanitize.py`
- `tools/scan_generated_skill.py`
- `CHANGELOG.md`