<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · extra page Searching · fetched 2026-11-19 -->

# Searching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/retriever/searching/__init__.py](model/retriever/searching/__init__.py)
- [model/retriever/searching/bing_search.py](model/retriever/searching/bing_search.py)
- [model/retriever/searching/searcher.py](model/retriever/searching/searcher.py)
- [model/retriever/searching/serpapi.py](model/retriever/searching/serpapi.py)

</details>



This page documents the searching functionality within WebGLM's retrieval system. Searching is the first step in the retrieval pipeline, responsible for finding relevant web content to answer user questions. It provides the URLs that will be processed in subsequent stages: [Fetching](#2.1.2), [Extracting](#2.1.3), and [Filtering](#2.1.4).

## Purpose and Scope

The search component provides a unified interface for interacting with different search engines to find information relevant to a user's query. It abstracts the differences between search providers and returns standardized search results that can be processed by the rest of the system.

## Architecture

The search functionality is built around an interface-based design pattern that allows for multiple search engine implementations:

```mermaid
classDiagram
    class SearcherInterface {
        <<interface>>
        +search(query): List~SearchResult~
    }
    
    class SearchResult {
        +title: String
        +url: String
        +snip: String
        +dump(): Dict
        +__str__(): String
    }
    
    class SerpAPISearcher {
        -SERPAPI_KEY: String
        +search(query): List~SearchResult~
    }
    
    class BingSearcher {
        +search(query): List~SearchResult~
    }
    
    SearcherInterface <|.. SerpAPISearcher
    SearcherInterface <|.. BingSearcher
    SerpAPISearcher --> SearchResult : creates
    BingSearcher --> SearchResult : creates
```

Sources: [model/retriever/searching/searcher.py:20-22](), [model/retriever/searching/serpapi.py:31-47](), [model/retriever/searching/bing_search.py:58-71]()

## Factory Pattern Implementation

WebGLM uses the factory pattern to create the appropriate searcher based on configuration:

```mermaid
flowchart TD
    A["Client Code"] -->|"create_searcher('serpapi')"| B["Factory"]
    A -->|"create_searcher('bing')"| B
    B -->|"name == 'serpapi'"| C["SerpAPISearcher"]
    B -->|"name == 'bing'"| D["BingSearcher"]
    C --> E["Return SearcherInterface instance"]
    D --> E
```

The factory function is defined in `__init__.py`:

Sources: [model/retriever/searching/__init__.py:5-11]()

## SearchResult Class

The `SearchResult` class encapsulates a search result with three main properties:

| Property | Description |
|----------|-------------|
| `title`  | The title of the search result |
| `url`    | The URL where the content can be found |
| `snip`   | A short snippet or excerpt from the content |

It also provides methods to convert the result to different formats:
- `dump()`: Returns a dictionary representation
- `__str__()`: Returns a JSON string representation

Sources: [model/retriever/searching/searcher.py:4-18]()

## Supported Search Engines

### SerpAPI (Google)

SerpAPI provides access to Google search results through a REST API:

```mermaid
flowchart TD
    A["Query"] --> B["SerpAPISearcher.search()"]
    B --> C["serp_api(query, API_KEY)"]
    C --> D["HTTP GET to serpapi.com/search"]
    D --> E["Parse JSON response"]
    E --> F["Extract organic_results"]
    F --> G["Create SearchResult objects"]
    G --> H["Return List<SearchResult>"]
```

Configuration requirements:
- Requires the `SERPAPI_KEY` environment variable to be set
- Automatically extracts title, link, and snippet from results

Sources: [model/retriever/searching/serpapi.py:8-23](), [model/retriever/searching/serpapi.py:31-47]()

### Bing Search

Bing search is implemented using browser automation with Playwright:

```mermaid
flowchart TD
    A["Query"] --> B["BingSearcher.search()"]
    B --> C["_parse(query_bing(query))"]
    C --> D["query_bing(query)"]
    D --> E["Launch headless Chrome browser"]
    E --> F["Navigate to bing.com/search"]
    F --> G["Extract search results with CSS selectors"]
    G --> H["Create result dictionaries with title and URL"]
    H --> I["_parse() converts to SearchResult objects"]
    I --> J["Return List<SearchResult>"]
```

Key implementation details:
- Uses Playwright to automate a Chrome browser
- Extracts search results from the Bing search page
- No API key required, but slower than API-based solutions
- Does not extract snippets (sets `snip` to `None`)

Sources: [model/retriever/searching/bing_search.py:7-47](), [model/retriever/searching/bing_search.py:58-71]()

## Usage Flow

The typical usage flow for the search component:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "create_searcher()"
    participant Searcher as "SearcherInterface"
    participant Engine as "Search Engine"
    
    Client->>Factory: create_searcher("serpapi")
    Factory-->>Client: searcher (SerpAPISearcher)
    Client->>Searcher: search("what is the capital of France?")
    Searcher->>Engine: Request search results
    Engine-->>Searcher: Return raw search data
    Searcher->>Searcher: Parse into SearchResult objects
    Searcher-->>Client: List<SearchResult>
```

Sources: [model/retriever/searching/__init__.py:5-11](), [model/retriever/searching/serpapi.py:46-47](), [model/retriever/searching/bing_search.py:70-71]()

## Integration with the Retrieval Pipeline

The search component is the first step in WebGLM's retrieval pipeline:

```mermaid
graph LR
    A["User Question"] --> B["Searcher.search()"]
    B --> C["List<SearchResult>"]
    C --> D["Fetcher<br>(URLs from SearchResults)"]
    D --> E["Extractor<br>(HTML → Text)"]
    E --> F["ReferenceFilter<br>(Relevance Scoring)"]
    F --> G["Filtered References"]
```

Sources: [model/retriever/searching/searcher.py:21-22]()

## Comparison of Search Engines

| Feature | SerpAPI | Bing |
|---------|---------|------|
| Implementation | REST API | Browser automation |
| Speed | Faster | Slower |
| API Key | Required | Not required |
| Result Completeness | Title, URL, snippet | Title, URL only |
| Reliability | More reliable | Depends on page structure |
| Results per Query | Multiple (configurable) | Multiple (page dependent) |

## Example Code

Creating and using a searcher:

```python
# Import the factory function
from model.retriever.searching import create_searcher

# Create a SerpAPI searcher (requires SERPAPI_KEY environment variable)
searcher = create_searcher("serpapi")

# Or create a Bing searcher
# searcher = create_searcher("bing")

# Perform a search
results = searcher.search("what is the capital of France?")

# Process the results
for result in results:
    print(f"Title: {result.title}")
    print(f"URL: {result.url}")
    print(f"Snippet: {result.snip}")
    print("---")
```

## Limitations and Considerations

- **API Keys**: SerpAPI requires an API key, which must be set as an environment variable.
- **Rate Limits**: Both search engines may have rate limits that need to be respected.
- **Browser Automation**: The Bing searcher uses browser automation, which:
  - Is slower than API-based solutions
  - May break if Bing changes its page structure
  - Requires additional dependencies (Playwright)
- **Result Consistency**: Different search engines may return different results for the same query.
- **Error Handling**: SerpAPI implementation exits the program if the API key is not set.

By providing a unified interface for different search engines, WebGLM can flexibly source information from the web while abstracting the details of each search provider from the rest of the system.

---

