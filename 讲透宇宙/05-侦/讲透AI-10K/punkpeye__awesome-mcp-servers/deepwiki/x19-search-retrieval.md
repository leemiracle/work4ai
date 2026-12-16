<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Search & Retrieval · fetched 2026-11-19 -->

# Search & Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-th.md](README-th.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



This document covers MCP servers that provide search and information retrieval capabilities. These servers enable AI models to access real-time web data, academic publications, news articles, and specialized search engines through standardized interfaces. For knowledge management and persistent storage, see [Knowledge & Memory](#3.5.1). For monitoring and observability tools, see [Monitoring & Observability](#3.5.3).

## Overview

Search & Retrieval servers fall into four primary categories:

1. **Web Search**: General-purpose internet search through engines like Brave, Tavily, Exa, and DuckDuckGo
2. **Academic Search**: Access to research papers via ArXiv, PubMed, Google Scholar
3. **News Search**: Real-time news aggregation from NYTimes, Google News, and other sources
4. **Specialized Search**: Domain-specific search including talent search, image search, and technical documentation

These servers abstract the complexity of various search APIs, providing AI models with consistent tool interfaces for information retrieval.

## Architecture Patterns

### Search Server Architecture

```mermaid
graph TB
    subgraph "MCP Client Layer"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        Custom["Custom MCP Client"]
    end
    
    subgraph "MCP Server Layer"
        BraveServer["brave-search-mcp-server<br/>(TypeScript)"]
        TavilyServer["mcp-server-tavily<br/>(Python)"]
        ExaServer["exa-mcp-server<br/>(TypeScript)"]
        ArxivServer["arxiv-mcp-server<br/>(Python)"]
        PubMedServer["mcp-simple-pubmed<br/>(Python)"]
    end
    
    subgraph "Search API Layer"
        BraveAPI["Brave Search API<br/>(brave.com/search/api)"]
        TavilyAPI["Tavily AI API<br/>(tavily.com)"]
        ExaAPI["Exa AI API<br/>(exa.ai)"]
        ArxivAPI["ArXiv API<br/>(arxiv.org/api)"]
        PubMedAPI["PubMed E-utilities<br/>(ncbi.nlm.nih.gov/entrez)"]
    end
    
    Claude --> BraveServer
    Cursor --> TavilyServer
    Custom --> ExaServer
    Claude --> ArxivServer
    Cursor --> PubMedServer
    
    BraveServer --> BraveAPI
    TavilyServer --> TavilyAPI
    ExaServer --> ExaAPI
    ArxivServer --> ArxivAPI
    PubMedServer --> PubMedAPI
```

Sources: [README.md:483-511]()

### Search Tool Interface Pattern

```mermaid
graph LR
    subgraph "AI Model Request"
        Query["Natural Language Query"]
    end
    
    subgraph "MCP Tool Call"
        SearchTool["search_web()<br/>search_academic()<br/>search_news()"]
        Parameters["Parameters:<br/>- query: string<br/>- limit: int<br/>- filters: object"]
    end
    
    subgraph "Search Execution"
        APIRequest["HTTP Request<br/>to Search API"]
        Processing["Result Processing:<br/>- Parse JSON<br/>- Extract metadata<br/>- Format for LLM"]
    end
    
    subgraph "Response"
        Results["Structured Results:<br/>- title<br/>- snippet<br/>- url<br/>- metadata"]
    end
    
    Query --> SearchTool
    SearchTool --> Parameters
    Parameters --> APIRequest
    APIRequest --> Processing
    Processing --> Results
```

Sources: [README.md:480-511]()

## Web Search Servers

Web search servers provide general-purpose internet search capabilities through various search engines and APIs.

### Server Implementations

| Server | Language | Transport | API Provider | Key Features |
|--------|----------|-----------|--------------|--------------|
| brave-search-mcp-server | TypeScript | Cloud | Brave Search API | Web search, privacy-focused |
| mcp-server-tavily | Python | Cloud | Tavily AI | AI-optimized search results |
| exa-mcp-server | TypeScript | Cloud | Exa AI | Semantic search, content extraction |
| mcp-servers-kagi | TypeScript | Cloud | Kagi Search | Privacy-first search |
| search1api-mcp | TypeScript | Cloud | Search1API | Multi-engine aggregation |
| Crawleo-MCP | Python | Cloud | Crawleo | Search & crawl API |
| duckduckgo-mcp-server | Python | Cloud | DuckDuckGo | Privacy-focused, no API key |
| MCP-searxng | Python | Local | SearXNG | Self-hosted metasearch |
| mcp-webresearch | Multiple | Cloud | Google | Deep research capabilities |

Sources: [README.md:483-507]()

### Common Tool Patterns

```mermaid
graph TB
    subgraph "Search Tools"
        WebSearch["web_search"]
        DeepResearch["deep_research"]
        CrawlURL["crawl_url"]
        ExtractContent["extract_content"]
    end
    
    subgraph "Parameters"
        QueryParam["query: string"]
        LimitParam["limit: number"]
        FiltersParam["filters: object"]
        FormatParam["format: 'markdown' | 'html'"]
    end
    
    subgraph "Return Types"
        SearchResults["SearchResult[]:<br/>- title<br/>- url<br/>- snippet<br/>- publishedDate"]
        CrawlData["CrawledContent:<br/>- markdown<br/>- html<br/>- metadata"]
    end
    
    WebSearch --> QueryParam
    WebSearch --> LimitParam
    WebSearch --> SearchResults
    
    DeepResearch --> QueryParam
    DeepResearch --> FiltersParam
    DeepResearch --> SearchResults
    
    CrawlURL --> FormatParam
    CrawlURL --> CrawlData
```

Sources: [README.md:483-511]()

### Integration Example: Brave Search

The `brave-search-mcp-server` exposes Brave's Search API through MCP tools. A typical implementation provides:

**Tools:**
- `brave_web_search` - General web search with pagination
- `brave_news_search` - News-specific search
- `brave_image_search` - Image search capabilities

**Configuration:**
Requires `BRAVE_API_KEY` environment variable for authentication.

Sources: [README.md:483]()

### Integration Example: Tavily AI

The `mcp-server-tavily` provides AI-optimized search designed for LLM consumption:

**Tools:**
- `tavily_search` - Returns structured, LLM-friendly results
- `tavily_extract` - Extracts specific content from URLs

**Key Features:**
- Pre-processed results optimized for AI context windows
- Automatic source credibility scoring
- Deduplication and relevance ranking

Sources: [README.md:492]()

## Academic & Research Search Servers

Academic search servers provide access to scholarly publications and research databases.

### Research Database Integrations

| Server | Target Database | Language | Key Capabilities |
|--------|----------------|----------|-----------------|
| arxiv-mcp-server | ArXiv | Python | Paper search, abstract retrieval |
| mcp-simple-arxiv | ArXiv | Python | Simplified ArXiv interface |
| mcp-simple-pubmed | PubMed | Python | Medical/life sciences papers |

Sources: [README.md:494-497]()

### ArXiv Search Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "arxiv-mcp-server"
    participant API as "ArXiv API"
    
    Client->>Server: search_arxiv(query, max_results)
    Server->>API: GET /api/query?search_query=...
    API-->>Server: Atom XML Feed
    Server->>Server: Parse XML to JSON
    Server->>Server: Extract metadata:<br/>- title<br/>- authors<br/>- abstract<br/>- categories<br/>- pdf_url
    Server-->>Client: Structured results array
    
    Client->>Server: get_arxiv_paper(paper_id)
    Server->>API: GET /abs/{paper_id}
    API-->>Server: Paper HTML page
    Server->>Server: Extract full metadata
    Server-->>Client: Complete paper details
```

Sources: [README.md:494-497]()

### PubMed Integration

The `mcp-simple-pubmed` server provides access to biomedical literature:

**Tools:**
- `pubmed_search` - Search medical/life sciences papers
- `pubmed_fetch` - Retrieve full paper metadata
- `pubmed_citations` - Get citation information

**Search Parameters:**
- Query string (supports PubMed query syntax)
- Date ranges
- Publication types
- MeSH term filters

Sources: [README.md:497]()

## News Search Servers

News search servers aggregate real-time news content from various sources.

### News Source Implementations

| Server | News Source | Language | Features |
|--------|-------------|----------|----------|
| nyt | NYTimes API | TypeScript | Article search, metadata |
| google-news-mcp-server | Google News (SerpAPI) | TypeScript | Topic categorization, multi-language |

Sources: [README.md:486, 503]()

### Google News Integration

The `google-news-mcp-server` provides comprehensive news search through SerpAPI:

**Features:**
- Automatic topic categorization
- Multi-language support
- Headline aggregation
- Related topics discovery

**Tools:**
- `search_google_news` - Search news articles
- `get_top_headlines` - Retrieve trending stories
- `get_related_topics` - Find related news topics

Sources: [README.md:503]()

## Specialized Search Servers

Specialized search servers target specific domains or data types.

### Specialized Server Types

```mermaid
graph TB
    subgraph "Document Conversion"
        DumplingAI["mcp-server-dumplingai<br/>Web scraping & doc conversion"]
        Fetcher["fetcher-mcp<br/>Playwright-based fetching"]
        ServerFetch["server-fetch<br/>Web content processing"]
    end
    
    subgraph "Knowledge Retrieval"
        Trieve["trieve<br/>Crawl, embed, chunk, search"]
        Vectorize["vectorize-mcp-server<br/>Advanced retrieval & RAG"]
        RAGBrowser["mcp-server-rag-web-browser<br/>Apify RAG browser"]
    end
    
    subgraph "Domain Specific"
        Pearch["mcp_pearch<br/>Talent search engine"]
        Unsplash["unsplash-mcp-server<br/>Image search"]
        Clojars["Clojars-MCP-Server<br/>Clojure libraries"]
        HackerNews["mcp-hn<br/>Hacker News search"]
        Baseline["baseline-mcp-server<br/>Web platform APIs"]
    end
    
    subgraph "Metasearch"
        SearXNG["MCP-searxng<br/>Self-hosted metasearch"]
        Scrapeless["scrapeless-mcp-server<br/>Google SERP proxy"]
    end
```

Sources: [README.md:483-511]()

### RAG-Optimized Search: Trieve

The `trieve` MCP server provides comprehensive RAG (Retrieval Augmented Generation) capabilities:

**Tools:**
- `crawl_and_index` - Crawl websites and index content
- `embed_documents` - Create vector embeddings
- `chunk_content` - Split documents into semantic chunks
- `semantic_search` - Search indexed content
- `retrieve_context` - Get relevant context for queries

**Architecture:**
- Hosted HTTP endpoint or local CLI
- Vector database integration
- Automatic chunking strategies
- Semantic search with re-ranking

Sources: [README.md:505]()

### Image Search: Unsplash

The `unsplash-mcp-server` integrates Unsplash's image database:

**Tools:**
- `search_photos` - Search for images by keyword
- `get_photo_details` - Retrieve photo metadata
- `get_random_photo` - Random image selection

**Metadata Returned:**
- Image URLs (various sizes)
- Photographer information
- License details
- Color schemes
- EXIF data

Sources: [README.md:504]()

## Integration Patterns

### Pattern 1: Direct API Wrapper

Most search servers follow a direct API wrapper pattern:

```mermaid
graph LR
    MCPTool["MCP Tool Definition"] --> Validation["Parameter Validation"]
    Validation --> APICall["API Request Builder"]
    APICall --> HTTP["HTTP Client"]
    HTTP --> API["External Search API"]
    API --> Parse["Response Parser"]
    Parse --> Transform["Transform to MCP Response"]
    Transform --> Return["Return to Client"]
```

**Implementation Steps:**
1. Define MCP tool with schema
2. Validate input parameters
3. Build API request with authentication
4. Execute HTTP request
5. Parse API response (JSON/XML)
6. Transform to MCP-compatible format
7. Return structured results

Sources: [README.md:480-511]()

### Pattern 2: Aggregation & Enhancement

Some servers aggregate multiple sources or enhance results:

```mermaid
graph TB
    Query["User Query"] --> Router["Query Router"]
    
    Router --> Source1["Search API 1"]
    Router --> Source2["Search API 2"]
    Router --> Source3["Search API 3"]
    
    Source1 --> Aggregator["Result Aggregator"]
    Source2 --> Aggregator
    Source3 --> Aggregator
    
    Aggregator --> Dedup["Deduplication"]
    Dedup --> Rank["Relevance Ranking"]
    Rank --> Enhance["Content Enhancement:<br/>- Extract snippets<br/>- Score credibility<br/>- Add metadata"]
    Enhance --> Format["Format for LLM"]
```

**Examples:**
- `search1api-mcp` - Aggregates multiple search engines
- `mcp-webresearch` - Combines search with deep research
- `MCP-searxng` - Metasearch across multiple engines

Sources: [README.md:490, 495, 499]()

### Pattern 3: Browser-Based Extraction

Some servers use headless browsers for JavaScript-rendered content:

```mermaid
graph TB
    Request["fetch_content(url)"] --> Browser["Launch Headless Browser<br/>(Playwright/Puppeteer)"]
    Browser --> Load["Load Page<br/>Execute JavaScript"]
    Load --> Wait["Wait for Content<br/>Handle Dynamic Loading"]
    Wait --> Extract["Extract Content:<br/>- Text<br/>- Links<br/>- Metadata"]
    Extract --> Convert["Convert to Markdown/HTML"]
    Convert --> Return["Return Structured Content"]
```

**Implementations:**
- `fetcher-mcp` - Playwright-based fetching with smart content extraction
- `mcp-server-rag-web-browser` - Apify Actor integration
- `server-fetch` - Efficient web content processing

Sources: [README.md:487, 498, 509]()

## Authentication & Configuration

### Authentication Methods

| Method | Servers Using It | Configuration |
|--------|------------------|---------------|
| API Key in Header | brave-search, tavily, exa, kagi | `X-API-KEY` or `Authorization: Bearer` |
| No Authentication | duckduckgo, searxng (self-hosted) | None required |
| OAuth | NYTimes | OAuth 2.0 flow |
| Service Account | SerpAPI-based servers | API key in query params |

Sources: [README.md:483-511]()

### Configuration Pattern

Most search servers use environment variables for API keys:

**Common Variables:**
- `BRAVE_API_KEY` - Brave Search
- `TAVILY_API_KEY` - Tavily AI
- `EXA_API_KEY` - Exa AI
- `SERPAPI_KEY` - SerpAPI-based servers
- `NYT_API_KEY` - New York Times

**Server Configuration Example:**
```
{
  "mcpServers": {
    "brave-search": {
      "command": "npx",
      "args": ["-y", "brave-search-mcp-server"],
      "env": {
        "BRAVE_API_KEY": "your-api-key"
      }
    }
  }
}
```

Sources: [README.md:483-511]()

## Transport Mechanisms

### Cloud vs Local Deployment

```mermaid
graph TB
    subgraph "Cloud Search Servers"
        CloudServers["Most Search APIs:<br/>- brave-search<br/>- tavily<br/>- exa<br/>- pubmed"]
        CloudAPI["External APIs"]
        CloudServers --> CloudAPI
        Note1["Requires API keys<br/>Depends on external services"]
    end
    
    subgraph "Local Search Servers"
        LocalServers["Self-Hosted:<br/>- MCP-searxng<br/>- baseline-mcp-server"]
        LocalEngine["Local Search Engine<br/>(SearXNG instance)"]
        LocalServers --> LocalEngine
        Note2["No API keys required<br/>Full control & privacy"]
    end
    
    subgraph "Hybrid"
        HybridServers["Hybrid Approach:<br/>- mcp-webresearch<br/>- fetcher-mcp"]
        HybridMix["Local processing +<br/>External APIs"]
        HybridServers --> HybridMix
    end
```

Sources: [README.md:499-510]()

### Transport Protocol Usage

**Cloud Servers (☁️):**
- Use SSE or HTTP for MCP communication
- Connect to external search APIs via HTTPS
- Require network access for functionality

**Local Servers (🏠):**
- Use stdio for MCP communication
- May connect to self-hosted services
- Can operate offline (with local indices)

Sources: [README.md:480-511]()

## Common Tool Interfaces

### Standard Search Tool Schema

```mermaid
graph TB
    subgraph "Input Schema"
        Query["query: string (required)"]
        Limit["limit: number (optional, default: 10)"]
        Offset["offset: number (optional, default: 0)"]
        Filters["filters: object (optional)"]
    end
    
    subgraph "Output Schema"
        Results["results: SearchResult[]"]
        Total["total: number"]
        NextPage["next_page: string | null"]
    end
    
    subgraph "SearchResult Object"
        Title["title: string"]
        URL["url: string"]
        Snippet["snippet: string"]
        Date["published_date: string"]
        Score["relevance_score: number"]
        Metadata["metadata: object"]
    end
    
    Query --> Results
    Limit --> Results
    Offset --> NextPage
    Filters --> Results
    
    Results --> Title
    Results --> URL
    Results --> Snippet
    Results --> Date
    Results --> Score
    Results --> Metadata
```

**Common Tool Names:**
- `search` / `search_web` - General web search
- `search_academic` - Academic paper search
- `search_news` - News article search
- `fetch_content` - Retrieve full content
- `extract_metadata` - Get page metadata

Sources: [README.md:480-511]()

## Error Handling Patterns

### Common Error Scenarios

| Error Type | Cause | Typical Response |
|------------|-------|------------------|
| API Rate Limit | Too many requests | 429 status, retry-after header |
| Invalid API Key | Missing/wrong credentials | 401/403 status |
| Query Too Long | Exceeds API limits | 400 status with message |
| No Results | No matches found | Empty results array |
| API Timeout | Slow network/API | 504 status |

**Error Response Structure:**
```json
{
  "error": "rate_limit_exceeded",
  "message": "API rate limit exceeded. Please try again in 60 seconds.",
  "retry_after": 60,
  "documentation": "https://api.example.com/docs/rate-limits"
}
```

Sources: [README.md:480-511]()

## Performance Considerations

### Caching Strategies

Search servers may implement caching at multiple levels:

1. **Query Result Caching** - Cache search results for identical queries
2. **Content Caching** - Store fetched web content temporarily
3. **Metadata Caching** - Cache extracted metadata

**Cache Duration Recommendations:**
- Web search results: 5-15 minutes
- Academic papers: 24 hours (metadata changes infrequently)
- News articles: 1-5 minutes (rapidly changing)

Sources: [README.md:480-511]()

### Pagination Best Practices

```mermaid
graph LR
    InitialQuery["Initial Query<br/>limit=10, offset=0"] --> FirstPage["First 10 Results"]
    FirstPage --> CheckMore{"More Results?"}
    CheckMore -->|Yes| NextQuery["Next Query<br/>limit=10, offset=10"]
    CheckMore -->|No| Done["Complete"]
    NextQuery --> NextPage["Next 10 Results"]
    NextPage --> CheckMore
```

**Implementation Notes:**
- Most APIs support `limit` and `offset` parameters
- Some use cursor-based pagination (e.g., `next_page_token`)
- Limit should typically be 10-50 to avoid context window issues

Sources: [README.md:480-511]()

---

