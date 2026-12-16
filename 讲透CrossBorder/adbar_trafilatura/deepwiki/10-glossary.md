<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [tests/feeds_tests.py](tests/feeds_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [tests/resources/newsettings.cfg](tests/resources/newsettings.cfg)
- [tests/resources/zerolength.cfg](tests/resources/zerolength.cfg)
- [tests/sitemaps_tests.py](tests/sitemaps_tests.py)
- [tests/spider_tests.py](tests/spider_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/deduplication.py](trafilatura/deduplication.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/feeds.py](trafilatura/feeds.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.cfg](trafilatura/settings.cfg)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/sitemaps.py](trafilatura/sitemaps.py)
- [trafilatura/spider.py](trafilatura/spider.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page provides definitions for codebase-specific terms, technical jargon, and domain concepts used throughout the **trafilatura** project. It serves as a reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementation strategies.

## Core Extraction Terminology

### Cascade (Extraction Sequence)
The "Cascade" refers to the multi-stage fallback mechanism used to extract the main text from an HTML document. Trafilatura does not rely on a single algorithm; instead, it attempts increasingly aggressive methods if the previous stage fails to produce sufficient content.
*   **Implementation**: Managed by the `trafilatura_sequence()` logic within the core extraction flow [trafilatura/core.py:165-170]().
*   **Stages**: 
    1.  **Stage 1**: Rule-based extraction using `BODY_XPATH` patterns [trafilatura/xpaths.py:62-107]().
    2.  **Stage 2**: Refined extraction targeting specific article structures.
    3.  **Stage 3**: Baseline extraction using `baseline()` [trafilatura/baseline.py:1-20]().
    4.  **Stage 4**: Recall escalation (Stage-4 retry) which re-runs stages in "recall" mode [trafilatura/core.py:165-170]().

### Recall Escalation
A mechanism triggered when the initial "balanced" extraction yields too little text compared to the total page size. It adjusts parameters to be less restrictive about what is considered "boilerplate."
*   **Parameters**: Controlled by `ESCALATION_MAX_LENGTH` (3000 chars), `ESCALATION_PAGE_SHARE` (0.2), and `ESCALATION_ACCEPT_RATIO` (1.5x) [trafilatura/core.py:45-51]().

### Fingerprint
A unique hash generated from the extracted text to identify the content. It is used for document-level deduplication.
*   **Implementation**: `content_fingerprint` function [trafilatura/deduplication.py:1-20]().
*   **Code Pointer**: [trafilatura/core.py:19]().

### Link Density
A heuristic used to identify "link farms" or navigation blocks that should be stripped. It calculates the ratio of text within `<a>` tags (mapped to `<ref>` in the internal tree) to the total text of an element.
*   **Threshold**: Defined by `LINK_FARM_RATIO` (0.9) [trafilatura/utils.py:104]().
*   **Function**: `link_density_test()` [trafilatura/htmlprocessing.py:126-172]().

---

## Data Structures and Configuration

### Document Class
The primary data container for extracted content and metadata. It uses `__slots__` for memory efficiency.
*   **Fields**: Includes `title`, `author`, `url`, `body`, `commentsbody`, `fingerprint`, etc. [trafilatura/metadata.py:40]().
*   **Serialization**: Supports conversion to dict via `as_dict()` for JSON output [trafilatura/xml.py:154-175]().

### Extractor Class
A configuration object that encapsulates all runtime options for a single extraction task, such as format, fast mode, and focus (precision/recall).
*   **Definition**: `class Extractor` [trafilatura/settings.py:70-174]().
*   **Mapping**: Uses `CONFIG_MAPPING` to bridge `settings.cfg` keys to class attributes [trafilatura/settings.py:51-60]().

### XPath Catalogs
Pre-compiled XPath expressions used for identifying content, comments, and metadata.
*   **BODY_XPATH**: Patterns for main content areas [trafilatura/xpaths.py:62-107]().
*   **COMMENTS_XPATH**: Patterns for user comments [trafilatura/xpaths.py:119-149]().
*   **OVERALL_DISCARD_XPATH**: Patterns for boilerplate (ads, sidebars, footers) [trafilatura/xpaths.py:166-206]().

---

## System Architecture Diagrams

### From Natural Language to Code Entities (Extraction)
This diagram bridges the conceptual "Extraction Request" to the specific classes and functions that handle it.

Title: Extraction Pipeline Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Extract this web page'"]
        B["'Favor more text'"]
        C["'Remove ads/sidebars'"]
    end

    subgraph "Code Entity Space"
        A --> D["core.extract()"]
        D --> E["settings.Extractor(recall=True)"]
        B --> E
        E --> F["main_extractor.extract_content()"]
        C --> G["htmlprocessing.tree_cleaning()"]
        G --> H["xpaths.OVERALL_DISCARD_XPATH"]
    end
```
**Sources**: [trafilatura/core.py:25-30](), [trafilatura/settings.py:120-140](), [trafilatura/htmlprocessing.py:47-82]().

### Metadata and Serialization Flow
How raw HTML metadata becomes structured output.

Title: Metadata Extraction and Serialization
```mermaid
graph LR
    subgraph "Input Processing"
        HTML["Raw HTML"] -->|lxml| Tree["HtmlElement Tree"]
    end

    subgraph "Metadata Space"
        Tree --> EM["metadata.extract_metadata()"]
        EM --> OG["extract_opengraph()"]
        EM --> LD["extract_meta_json()"]
        EM --> MD["metadata.Document"]
    end

    subgraph "Output Space"
        MD --> DRS["core.determine_returnstring()"]
        DRS --> JSON["xml.build_json_output()"]
        DRS --> TEI["xml.build_tei_output()"]
    end
```
**Sources**: [trafilatura/metadata.py:169-209](), [trafilatura/core.py:78-100](), [trafilatura/xml.py:154-206]().

---

## Domain Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Boilerplate** | Non-content elements like navigation, ads, and footers. | `trafilatura/xpaths.py` |
| **TEI** | Text Encoding Initiative. An XML standard for representing texts. | `trafilatura/xml.py:34-58` |
| **JSON-LD** | JSON for Linked Data, used in `<script>` tags for metadata. | `trafilatura/metadata.py:170-182` |
| **SimHash** | A locality-sensitive hashing algorithm used for deduplication. | `trafilatura/deduplication.py` |
| **Precision** | Extraction mode focusing on high accuracy (less noise). | `Extractor(precision=True)` |
| **Recall** | Extraction mode focusing on completeness (more text). | `Extractor(recall=True)` |

**Sources**: [trafilatura/settings.py:154](), [trafilatura/xml.py:34-58](), [trafilatura/metadata.py:170-182]().

## External Library Integrations

*   **lxml**: The primary engine for HTML parsing and XPath execution [trafilatura/utils.py:59-60]().
*   **courlan**: Used for URL validation, normalization, and domain extraction [trafilatura/metadata.py:12-18]().
*   **htmldate**: The core engine for extracting publication dates from HTML [trafilatura/metadata.py:19]().
*   **py3langid**: Optional dependency for language detection [trafilatura/utils.py:46-50]().
*   **charset_normalizer / cchardet**: Used for robust encoding detection of raw bytes [trafilatura/utils.py:53-58]().

**Sources**: [trafilatura/utils.py:30-60](), [trafilatura/metadata.py:12-20]().