<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · extra page Extracting · fetched 2026-11-19 -->

# Extracting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/extracting/__init__.py](model/retriever/extracting/__init__.py)
- [model/retriever/extracting/extracting_by_bs4.py](model/retriever/extracting/extracting_by_bs4.py)

</details>



## Purpose and Scope

This document describes the Extracting component of WebGLM's Retriever system. The Extractor processes HTML content obtained from web pages (see [Fetching](#2.1.2)) and extracts relevant text paragraphs that can be used for answering user queries. It serves as the bridge between raw HTML content and structured text that can be filtered and processed further by the [Filtering](#2.1.4) component.

## Overview of the Extraction Process

The Extraction process converts raw HTML documents into clean text paragraphs by removing HTML markup, formatting, and irrelevant content. WebGLM implements this functionality through the `Extractor` class which provides multiple extraction methods.

```mermaid
graph TD
    HTML["HTML Content"] --> Extractor["Extractor"]
    Extractor --> |"extract_by_bs4()"| BS4["BeautifulSoup Extraction"]
    Extractor --> |"extract_by_html2text()"| H2T["html2text Extraction"]
    BS4 --> PreFilter["_pre_filter()"]
    H2T --> PreFilter
    PreFilter --> CleanParagraphs["Clean Text Paragraphs"]
```

Sources: [model/retriever/extracting/__init__.py:7-30]()

## Extractor Class

The `Extractor` class serves as the main interface for text extraction operations in WebGLM. It provides two extraction methods using different underlying libraries, with a common filtering mechanism.

```mermaid
classDiagram
    class Extractor {
        +__init__()
        -_pre_filter(paragraphs) List~str~
        +extract_by_bs4(html) List~str~
        +extract_by_html2text(html) List~str~
    }
    
    class bs4_function {
        <<function>>
        +extracting(html) List~str~
    }
    
    class html2text_function {
        <<function>>
        +html2text(html) str
    }
    
    Extractor --> bs4_function : uses
    Extractor --> html2text_function : uses
```

Sources: [model/retriever/extracting/__init__.py:7-30]()

### Extraction Methods

The `Extractor` class provides two primary extraction methods:

1. **BeautifulSoup-based extraction** (`extract_by_bs4`): Uses the BeautifulSoup library for HTML parsing and text extraction.
2. **html2text-based extraction** (`extract_by_html2text`): Uses the html2text library which converts HTML to markdown and then extracts text.

Both methods ultimately apply the same `_pre_filter` function to clean and standardize the extracted text paragraphs.

Sources: [model/retriever/extracting/__init__.py:26-30]()

## BeautifulSoup Extraction

The BeautifulSoup-based extraction is implemented in the `extracting` function in the `extracting_by_bs4.py` file. This function:

1. Replaces newlines with spaces in the HTML to normalize whitespace
2. Uses BeautifulSoup to parse the HTML
3. Attempts to extract text from the `<body>` element if available
4. Falls back to extracting text from the entire document if `<body>` is not found
5. Splits the text by newlines and filters out empty lines

```mermaid
flowchart TD
    Input["HTML Input"] --> ReplaceNewlines["Replace \n with spaces"]
    ReplaceNewlines --> ParseHTML["Parse with BeautifulSoup"]
    ParseHTML --> BodyCheck{"Find <body>?"}
    BodyCheck -->|"Yes"| BodyText["Extract text from body"]
    BodyCheck -->|"No"| FullText["Extract text from full document"]
    BodyText --> SplitText["Split by newlines"]
    FullText --> SplitText
    SplitText --> FilterEmpty["Filter empty lines"]
    FilterEmpty --> Output["Return paragraphs list"]
```

Sources: [model/retriever/extracting/extracting_by_bs4.py:9-23]()

## Text Pre-filtering

After extraction, all text paragraphs go through a pre-filtering process implemented in the `_pre_filter` method. This process ensures that the extracted text is clean and of appropriate length for further processing:

| Filter Step | Description |
|-------------|-------------|
| Strip whitespace | Removes leading and trailing whitespace |
| Remove citations | Removes citation markers in the format `[n]` using regex |
| Length filtering | Discards paragraphs shorter than 50 characters |
| Length truncation | Truncates paragraphs longer than 1200 characters and adds "..." |

```mermaid
flowchart TD
    Input["Raw Paragraphs"] --> ForEach["For each paragraph"]
    
    subgraph ForEach
        Strip["Strip whitespace"] --> RemoveCitations["Remove [n] citations"]
        RemoveCitations --> LengthCheck{"Length < 50?"}
        LengthCheck -->|"Yes"| Skip["Skip paragraph"]
        LengthCheck -->|"No"| LongCheck{"Length > 1200?"}
        LongCheck -->|"Yes"| Truncate["Truncate to 1200 chars + '...'"]
        LongCheck -->|"No"| Keep["Keep paragraph as is"]
        Truncate --> AddToList["Add to result list"]
        Keep --> AddToList
    end
    
    ForEach --> Output["Filtered Paragraphs"]
```

Sources: [model/retriever/extracting/__init__.py:11-24]()

## Integration in the Retrieval Pipeline

The Extractor is a key component in the WebGLM retrieval pipeline, processing HTML content into clean text paragraphs that can be used for relevance filtering and answer generation.

```mermaid
graph LR
    Question["User Question"] --> Searcher["Searcher"]
    Searcher --> |"Search Results (URLs)"| Fetcher["Fetcher"]
    Fetcher --> |"HTML Content"| Extractor["Extractor"]
    Extractor --> |"Text Paragraphs"| Filter["Reference Filter"]
    Filter --> |"Relevant References"| Generator["Generator"]
```

The extraction phase transforms raw HTML content into processed text that is more suitable for:
1. Filtering based on relevance to the question
2. Computing embeddings for vector-based similarity scoring
3. Including in prompts for the language model

Sources: [model/retriever/extracting/__init__.py:7-30](), [model/retriever/extracting/extracting_by_bs4.py:9-23]()

## Summary

The Extracting component in WebGLM serves the critical role of transforming raw HTML content into clean, well-structured text paragraphs. It provides multiple extraction methods with a unified filtering process to ensure consistency in the output format. This component bridges the gap between web content retrieval and semantic processing, preparing text for the subsequent filtering and generation stages.

---

