<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 4 Metadata Extraction · fetched 2026-11-17 -->

# Metadata Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)

</details>



This document provides a high-level overview of the metadata extraction system in Trafilatura. Metadata consists of contextual information such as titles, authors, publication dates, URLs, descriptions, site names, categories, tags, licenses, and images extracted from web pages. This system is complementary to the text extraction pipeline and is designed to robustly gather structured metadata from various sources embedded in web pages.

For an in-depth understanding of the metadata extraction workflow and data structures, see the child pages:
- [Metadata Extraction Pipeline](#4.1)
- [Document Class and Data Structures](#4.2)

---

## Overview of Metadata Extraction System

The metadata extraction system in Trafilatura operates by combining multiple extraction strategies to gather structured information from HTML pages. It primarily focuses on standardized and well-established metadata representations such as:

- **Open Graph tags** embedded in HTML meta elements
- **JSON-LD** structured data scripts containing schema.org information
- **Standard HTML meta tags** less structured but commonly used

Fallback or heuristic extraction methods complement these to extract information like authorship and categories when explicit metadata is missing.

The combined extracted metadata populates a central `Document` object representing all gathered metadata about the page.

```mermaid
flowchart TD
    A["HTML Document"] --> B["extract_metadata()"]
    B --> C["examine_meta()"]
    B --> D["extract_meta_json()"]
    B --> E["XPath-based extraction"]
    
    C --> F["OpenGraph and standard meta tags"]
    D --> G["JSON-LD (schema.org) data"]
    E --> H["Specific element extraction (e.g., title, author)"]
    
    F --> I[Document]
    G --> I
    H --> I
    
    I --> J["title"]
    I --> K["author"]
    I --> L["date"]
    I --> M["url"]
    I --> N["description"]
    I --> O["categories/tags/license/image"]
```
*Metadata is unified into a `Document` object by combining data from various extraction strategies.*

Sources: [trafilatura/metadata.py:169-223](), [trafilatura/metadata.py:185-234](), [trafilatura/metadata.py:482-589](), [trafilatura/json_metadata.py:102-211]()

---

## The Document Class: Central Metadata Container

The `Document` class (defined in `settings.py`) serves as the main container for all extracted metadata fields plus the content body. It provides a structured representation that includes textual metadata as well as complex fields like DOM elements for the main body and comments.

Key fields include:

| Field          | Description                              |
|----------------|------------------------------------------|
| `title`        | Page title                              |
| `author`       | Author(s) of the page content           |
| `url`          | Canonical or detected URL                |
| `hostname`     | Hostname extracted from URL              |
| `description`  | Descriptive summary or abstract          |
| `sitename`     | Name of the website or publisher         |
| `date`         | Publication or modification date         |
| `categories`   | List of category labels                   |
| `tags`         | List of tags or keywords                  |
| `license`      | License information                      |
| `image`        | Representative image URL                  |
| `pagetype`     | Page type classification (e.g., article) |
| `fingerprint`  | Content hash fingerprint                  |
| `body`         | Extracted main content as an HTML element |
| `commentsbody` | Extracted comments content                 |

The class offers convenient methods such as `from_dict()` to populate data, and `as_dict()` to serialize metadata. It ensures cleanup and trimming of text fields for consistency.

```mermaid
classDiagram
    class Document {
        +title: str
        +author: str
        +url: str
        +hostname: str
        +description: str
        +sitename: str
        +date: str
        +categories: List[str]
        +tags: List[str]
        +license: str
        +image: str
        +pagetype: str
        +fingerprint: str
        +body: HtmlElement
        +commentsbody: HtmlElement
        +from_dict(dict) 
        +as_dict() Dict
        +clean_and_trim()
    }
```
*Document is the structured data object holding all extracted metadata and page content.*

Sources: [trafilatura/settings.py:210-344](), [trafilatura/metadata.py:482-589]()

---

## Metadata Extraction Workflow Overview

The primary entrypoint for metadata extraction is the function `extract_metadata()`. This function coordinates multiple strategies to accumulate metadata from the raw HTML `tree` or string, prioritizing structured metadata (OpenGraph, JSON-LD) and falling back to heuristic XPath-based and textual extraction.

### High-Level Workflow

```mermaid
flowchart TB
    HTML["HTML Document"] --> ExtractMetadata["extract_metadata(tree, author_blacklist)"]

    ExtractMetadata --> ExamineMeta["examine_meta(tree)"]
    ExtractMetadata --> ExtractMetaJSON["extract_meta_json(tree, Document)"]

    ExamineMeta --> OpenGraphTags["OpenGraph meta tags"]
    ExamineMeta --> StandardMetaTags["Standard HTML meta tags"]

    ExtractMetaJSON --> JSONLD["Process JSON-LD scripts"]

    ExtractMetadata --> ProcessSpecific["Process specific fields"]
    ProcessSpecific --> TitleExtraction["extract_title(tree, Document, ...)"]
    ProcessSpecific --> AuthorExtraction["extract_author(tree, Document, ...)"]
    ProcessSpecific --> DateExtraction["extract_date(tree, Document, ...)"]
    ProcessSpecific --> URExtraction["extract_url(tree, Document, ...)"]
    ProcessSpecific --> SiteNameExtraction["extract_sitename(tree, Document, ...)"]
    ProcessSpecific --> CatTagsExtraction["extract_catstags(tree, Document, ...)"]
    ProcessSpecific --> LicenseExtraction["extract_license(tree, Document, ...)"]
    ProcessSpecific --> ImageExtraction["extract_image(tree, Document, ...)"]

    AllData --> DocumentObj["Updated Document object with metadata"]

    style ExtractMetadata fill:#f9f,stroke:#333,stroke-width:2px
```

*`extract_metadata()` synthesizes metadata from meta tags, JSON-LD data, and XPath-based extraction into a unified `Document`.*

Sources: [trafilatura/metadata.py:480-589](), [trafilatura/json_metadata.py:180-220]()

---

### Sources and Priority of Metadata

Trafilatura uses a priority-driven system for metadata extraction:

1. **OpenGraph tags** (via `extract_opengraph()`): Extracts canonical metadata following the OpenGraph protocol (e.g. `og:title`, `og:author`, `og:image`).

2. **JSON-LD structured data** (via `extract_meta_json()` and `extract_json()`): Parses `<script type="application/ld+json">` elements containing rich schema.org metadata.

3. **Standard HTML meta tags** (via `examine_meta()`): Falls back to common meta elements for properties like author, description, and publisher.

4. **XPath and heuristic extraction**: Extracts metadata from visible page content such as H1 titles, author bylines, or category links if structured metadata is incomplete.

5. **URL and domain extraction**: Extracts canonical URL and site name heuristically if unavailable from metadata.

Each source is merged into the `Document` instance with normalized fields. `author_blacklist` can be passed to filter undesired author values after extraction.

Sources: [trafilatura/metadata.py:185-230](), [trafilatura/metadata.py:482-540]()

---

### Key Metadata Elements Extracted

| Element      | Extraction Sources and Notes                                      |
|--------------|------------------------------------------------------------------|
| **Title**    | OpenGraph `og:title`, meta tags, JSON-LD `headline`, page titles, first non-empty `<h1>`. Handles fallback parsing of head `<title>` for site versus page title parts. |
| **Author**   | Meta tags (`author`, `citation_author`, etc.), JSON-LD `author` and `Person` entities, XPath extraction from class/id names, body markup with rel attributes. Normalization removes noise and applies blacklist filtering. |
| **Date**     | Extracted mainly via the `htmldate` library with fallback to metadata and URL parsing. |
| **URL**      | Canonical URL from `<link rel="canonical">`, OpenGraph `og:url`, or passed URL parameter. Normalized and validated. |
| **Site Name**| From OpenGraph `og:site_name`, JSON-LD `publisher` or `organization`, or parsed from title or domain. |
| **Categories/Tags** | Parsed from meta tags (e.g., `keywords`) and XPath selection of category/tag elements. |
| **License**  | Recognized by matching license patterns in metadata content (`Creative Commons`, `CC BY`, etc.). |
| **Image**    | Extracted from OpenGraph `og:image` tags, JSON-LD images, or standard meta tags for images. |

Sources: [trafilatura/metadata.py:351-420](), [trafilatura/json_metadata.py:120-190](), [trafilatura/xpaths.py:200-400]()

---

## Bridging Natural Language System Concepts to Code Entities

The following diagram maps natural language components of the metadata extraction system to key code functions and classes responsible for those parts in the codebase:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        NL1["OpenGraph Tags"]
        NL2["JSON-LD Metadata"]
        NL3["HTML Meta Tags"]
        NL4["Title Extraction"]
        NL5["Author Extraction"]
        NL6["Date Extraction"]
        NL7["URL/Site Name Extraction"]
        NL8["Categories and Tags"]
        NL9["License Extraction"]
    end

    subgraph "Code Entity Space"
        CE1["extract_opengraph()"]
        CE2["extract_meta_json()"]
        CE3["examine_meta()"]
        CE4["extract_title()"]
        CE5["extract_author()"]
        CE6["extract_date()"]
        CE7["extract_url() / extract_sitename()"]
        CE8["extract_catstags()"]
        CE9["extract_license()"]
        CE10["Document class"]
        CE11["extract_metadata()"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
    NL7 --> CE7
    NL8 --> CE8
    NL9 --> CE9

    CE1 --> CE11
    CE2 --> CE11
    CE3 --> CE11
    CE4 --> CE11
    CE5 --> CE11
    CE6 --> CE11
    CE7 --> CE11
    CE8 --> CE11
    CE9 --> CE11

    CE11 --> CE10
```

*The core function `extract_metadata()` acts as the integration point combining outputs from extraction helpers into a `Document` instance.*

Sources: [trafilatura/metadata.py:180-590](), [trafilatura/json_metadata.py:110-200](), [trafilatura/settings.py:208-344]()

---

## Linkages within the Codebase

Metadata extraction is closely integrated with core text extraction workflows and configuration:

- Functions like `extract_with_metadata()` and `bare_extraction()` in `core.py` invoke `extract_metadata()` to include metadata as part of extracted results.

- The `Extractor` class configuration allows enabling metadata extraction and specifying options such as author blacklists and date extraction parameters.

- The `Document` data structure produced by metadata extraction underpins serialization to output formats like JSON, XML-TEI, and CSV.

```mermaid
flowchart TB
    Core["core.py: extract_with_metadata(), bare_extraction()"]
    MetaExtraction["metadata.py: extract_metadata()"]
    DocClass["settings.py: Document class"]
    Config["settings.py: Extractor config class"]

    Core --> MetaExtraction
    MetaExtraction --> DocClass
    Core --> Config
    MetaExtraction --> Config
```

*Metadata extraction is a modular subsystem integrated via `extract_metadata()` and the `Document` data structure for output formatting.*

Sources: [trafilatura/core.py:130-347](), [trafilatura/metadata.py:480-590](), [trafilatura/settings.py:200-345]()

---

## Summary

Trafilatura's metadata extraction system is engineered to harvest rich contextual metadata from web pages by combining structured data extraction (OpenGraph, JSON-LD) with classical HTML meta tag and heuristic XPath-based methods. The system yields a unified `Document` object encompassing all relevant metadata fields, supporting accurate and flexible content analysis.

This modular and layered approach allows robust metadata extraction across diverse web markup styles and informs downstream processing stages with essential page context.

For specific implementation details:
- See [Metadata Extraction Pipeline](#4.1) for the extraction workflow details.
- See [Document Class and Data Structures](#4.2) for the metadata container model.

---

**Sources:**  
[trafilatura/metadata.py:169-234, 480-589](),  
[trafilatura/json_metadata.py:102-211](),  
[trafilatura/settings.py:200-345](),  
[trafilatura/core.py:130-347]()

---

