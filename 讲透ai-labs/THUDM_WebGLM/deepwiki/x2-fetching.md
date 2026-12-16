<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · extra page Fetching · fetched 2026-11-19 -->

# Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/fetching/__init__.py](model/retriever/fetching/__init__.py)

</details>



This document describes the Fetching component of WebGLM's ReferenceRetriever system. The Fetcher is responsible for retrieving web page content from URLs that were identified by the Searcher component.

## Purpose and Scope

The Fetcher serves as the bridge between the search results (URLs) and the content extraction process in the WebGLM pipeline. It performs three main functions:

1. Normalizing URLs (adding proper HTTP prefixes, removing duplicates)
2. Asynchronously retrieving web page content using Playwright
3. Processing responses and constructing a content dictionary for downstream components

For information about how search results are obtained, see [Searching](#2.1.1). For details on how the fetched content is processed, see [Extracting](#2.1.3).

Sources: [model/retriever/fetching/__init__.py]()

## Architecture

The Fetcher implements a straightforward architecture using asynchronous I/O to efficiently fetch multiple web pages concurrently.

### Fetcher Component Diagram

```mermaid
classDiagram
    class Fetcher {
        -loop: AsyncioEventLoop
        +__init__()
        +_pre_handle_urls(urls: List[str]): List[str]
        +fetch(urls: List[str]): Dict[str, List[str]]
    }
    
    class playwright_based_crawl_new {
        +get_raw_pages(urls: List[str], close_browser: bool)
        +results: Dict[str, Tuple]
    }
    
    Fetcher --> playwright_based_crawl_new: "uses"
```

The design follows a delegation model where:
- `Fetcher` manages the overall fetching process and URL normalization
- `playwright_based_crawl_new` handles the actual web page retrieval using Playwright (a browser automation library)

Sources: [model/retriever/fetching/__init__.py:1-38]()

## Implementation Details

### Fetcher Class

The `Fetcher` class is defined in [model/retriever/fetching/__init__.py:8-38]() and consists of three key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__` | Initializes an asyncio event loop | [model/retriever/fetching/__init__.py:8-11]() |
| `_pre_handle_urls` | Normalizes URLs | [model/retriever/fetching/__init__.py:14-22]() |
| `fetch` | Retrieves content from URLs | [model/retriever/fetching/__init__.py:24-38]() |

Sources: [model/retriever/fetching/__init__.py:8-38]()

### URL Normalization

The URL normalization process in the `_pre_handle_urls` method performs two key operations:

1. Deduplication: Ensures each URL appears only once in the processing list
2. Protocol addition: Adds "http://" prefix to URLs that don't specify a protocol

The method iterates through the input URLs, checks for duplicates (considering both HTTP and HTTPS variants), and ensures each URL starts with "http".

Sources: [model/retriever/fetching/__init__.py:14-22]()

### Fetching Process

The complete fetching workflow can be visualized as:

### Fetching Workflow

```mermaid
flowchart TD
    A["Input: List[str] URLs"] --> B["URL Normalization"]
    B --> C["Asynchronous Fetch"]
    C --> D["Response Processing"]
    D --> E["Output: Dict[str, List[str]]"]
    
    subgraph "URL Normalization"
        B1["_pre_handle_urls()"]
        B2["Add http:// prefix if missing"]
        B3["Remove duplicates"]
        B1 --> B2
        B2 --> B3
    end
    
    subgraph "Asynchronous Fetch"
        C1["asyncio event loop"]
        C2["get_raw_pages()"]
        C3["Playwright browser automation"]
        C1 --> C2
        C2 --> C3
    end
    
    subgraph "Response Processing"
        D1["Extract content from responses"]
        D2["Filter failed fetches"]
        D3["Build result dictionary"]
        D1 --> D2
        D2 --> D3
    end
    
    B --> B1
    C --> C1
    D --> D1
```

The `fetch` method first normalizes URLs, then uses the asyncio event loop to run the `get_raw_pages` function, which fetches web content using Playwright. After fetching, it processes the responses and returns a dictionary mapping URLs to their content.

Key points:
1. The method runs `get_raw_pages` with `close_browser=True` to ensure browser resources are released
2. Responses are retrieved from `playwright_based_crawl_new.results`
3. Only successful fetches (where `resp[1]` is truthy) are included in the result dictionary

Sources: [model/retriever/fetching/__init__.py:24-38]()

## Integration with Playwright

The actual web crawling is delegated to the `playwright_based_crawl_new` module:

```python
from .playwright_based_crawl_new import get_raw_pages
from .import playwright_based_crawl_new
```

The integration involves:
1. Calling `get_raw_pages` asynchronously with the normalized URLs
2. Setting `close_browser=True` to ensure proper resource cleanup
3. Accessing results through the `playwright_based_crawl_new.results` dictionary

The use of Playwright enables the Fetcher to handle JavaScript-rendered content, which is critical for accurately retrieving content from modern web pages.

Sources: [model/retriever/fetching/__init__.py:1-2](), [model/retriever/fetching/__init__.py:28-29]()

## Position in the WebGLM Pipeline

### WebGLM Retrieval Pipeline

```mermaid
graph TD
    Question["User Question"] --> Searcher
    
    subgraph "ReferenceRetriever"
        Searcher["Searcher<br>(SerpAPI/Bing)"] --> |"URLs"| Fetcher["Fetcher"]
        Fetcher --> |"HTML Content"| Extractor["Extractor"]
        Extractor --> |"Text Paragraphs"| Filter["ReferenceFilter"]
    end
    
    Filter --> |"Relevant References"| Generator["Generator"]
```

The Fetcher occupies a critical position in the WebGLM retrieval pipeline:
1. It receives URLs from the Searcher component
2. It retrieves the raw HTML content from those URLs
3. It passes the content to the Extractor component for text extraction
4. The extracted text is then filtered for relevance before being sent to the Generator

Sources: System architecture diagrams

## Error Handling

The Fetcher implements a pragmatic error handling approach:

1. URLs that fail to fetch (where `resp[1]` is falsy) are silently excluded from the results
2. Processing continues for other URLs even if some fail
3. A partial result dictionary is returned containing only successful fetches

This approach ensures resilience by allowing the system to continue with whatever content was successfully retrieved, rather than failing completely if some URLs are inaccessible.

Sources: [model/retriever/fetching/__init__.py:31-36]()

## Usage Example

A typical usage pattern for the Fetcher:

```python
from model.retriever.fetching import Fetcher

# Create a Fetcher instance
fetcher = Fetcher()

# Fetch content from URLs
urls = ["example.com", "wikipedia.org"]
content_dict = fetcher.fetch(urls)

# Process the fetched content
for url, content in content_dict.items():
    # Process content...
    pass
```

Note that the returned dictionary only contains entries for successfully fetched URLs, which makes it important for downstream components to work with potentially incomplete results.

Sources: [model/retriever/fetching/__init__.py:8-38]()

---

