<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 3 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/analyzer.py](pyseoanalyzer/analyzer.py)
- [pyseoanalyzer/http.py](pyseoanalyzer/http.py)
- [pyseoanalyzer/page.py](pyseoanalyzer/page.py)
- [pyseoanalyzer/website.py](pyseoanalyzer/website.py)

</details>



This document provides a comprehensive overview of the core architectural components that form the foundation of the pyseoanalyzer system. These components work together to provide website crawling, content analysis, and SEO evaluation capabilities.

For specific usage examples and API details, see [Python API](#4.1) and [Command Line Interface](#4.2). For information about output formats and reporting, see [Output and Reporting](#5).

## Architecture Overview

The pyseoanalyzer system is built around four primary components that handle the complete SEO analysis workflow. The system follows a layered architecture where each component has distinct responsibilities while maintaining clear interfaces between layers.

### Core Component Structure

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Interface"]
        API["analyze() Function"]
    end
    
    subgraph "Orchestration Layer" 
        AnalyzeFunc["analyzer.analyze()"]
    end
    
    subgraph "Domain Logic Layer"
        Website["Website Class"]
        Page["Page Class"] 
        LLMEnhancer["LLMSEOEnhancer Class"]
    end
    
    subgraph "Infrastructure Layer"
        Http["Http Class"]
        Trafilatura["trafilatura"]
        BeautifulSoup["BeautifulSoup"]
        LangChain["LangChain + Anthropic"]
    end
    
    CLI --> AnalyzeFunc
    API --> AnalyzeFunc
    AnalyzeFunc --> Website
    Website --> Page
    Page --> Http
    Page --> Trafilatura
    Page --> BeautifulSoup
    Page --> LLMEnhancer
    LLMEnhancer --> LangChain
    
    Website -.->|"creates multiple"| Page
    Page -.->|"uses for HTTP requests"| Http
```

Sources: [pyseoanalyzer/analyzer.py:10-87](), [pyseoanalyzer/website.py:10-103](), [pyseoanalyzer/page.py:59-507](), [pyseoanalyzer/http.py:6-21]()

### Component Interaction Flow

The following diagram illustrates the complete data flow and method invocations between core components during a typical SEO analysis session:

```mermaid
sequenceDiagram
    participant User
    participant AnalyzeFunc as "analyzer.analyze()"
    participant WebsiteClass as "Website"
    participant PageClass as "Page" 
    participant HttpClass as "Http"
    participant LLMEnhancer as "LLMSEOEnhancer"
    
    User->>AnalyzeFunc: "analyze(url, sitemap_url, ...)"
    AnalyzeFunc->>WebsiteClass: "Website(base_url, sitemap, ...)"
    AnalyzeFunc->>WebsiteClass: "site.crawl()"
    
    WebsiteClass->>HttpClass: "http.get(sitemap)"
    HttpClass-->>WebsiteClass: "sitemap content"
    
    loop "for each URL in queue"
        WebsiteClass->>PageClass: "Page(url, base_domain, ...)"
        WebsiteClass->>PageClass: "page.analyze()"
        
        PageClass->>HttpClass: "http.get(url)"
        HttpClass-->>PageClass: "HTML content"
        
        alt "if run_llm_analysis"
            PageClass->>LLMEnhancer: "enhance_seo_analysis(content)"
            LLMEnhancer-->>PageClass: "AI analysis results"
        end
        
        PageClass-->>WebsiteClass: "analysis_successful"
        WebsiteClass->>WebsiteClass: "update counters and hashes"
    end
    
    WebsiteClass-->>AnalyzeFunc: "crawled_pages"
    AnalyzeFunc->>AnalyzeFunc: "process keywords and duplicates"
    AnalyzeFunc-->>User: "analysis output dict"
```

Sources: [pyseoanalyzer/analyzer.py:17-87](), [pyseoanalyzer/website.py:50-103](), [pyseoanalyzer/page.py:173-285]()

## Analysis Engine

The central orchestration component is the `analyze()` function in [pyseoanalyzer/analyzer.py:10-87](). This function serves as the primary entry point for all SEO analysis operations and coordinates the workflow between other components.

### Key Responsibilities

| Function | Description | Code Reference |
|----------|-------------|----------------|
| **Website Instantiation** | Creates `Website` objects with analysis configuration | [analyzer.py:27-34]() |
| **Crawling Orchestration** | Initiates the crawling process via `site.crawl()` | [analyzer.py:36]() |
| **Data Aggregation** | Collects page analysis results and processes keywords | [analyzer.py:38-46]() |
| **Duplicate Detection** | Identifies pages with identical content hashes | [analyzer.py:41-45]() |
| **Keyword Processing** | Sorts and filters word counts, bigrams, and trigrams | [analyzer.py:47-83]() |

The function accepts configuration parameters for analysis behavior:

```python
def analyze(
    url,
    sitemap_url=None,
    analyze_headings=False,
    analyze_extra_tags=False,
    follow_links=True,
    run_llm_analysis=False,
):
```

Sources: [pyseoanalyzer/analyzer.py:10-17]()

## Website Crawling System

The `Website` class in [pyseoanalyzer/website.py:10-103]() manages the crawling process, sitemap processing, and URL discovery. It maintains state for the entire crawling session and coordinates page analysis.

### Core Data Structures

The `Website` class maintains several key data structures for tracking crawling state:

| Attribute | Type | Purpose | Code Reference |
|-----------|------|---------|----------------|
| `crawled_pages` | `list` | Stores successfully analyzed `Page` objects | [website.py:26]() |
| `crawled_urls` | `set` | Prevents duplicate URL processing | [website.py:27]() |
| `page_queue` | `list` | URLs pending analysis | [website.py:28]() |
| `wordcount` | `Counter` | Aggregated word frequency across all pages | [website.py:29]() |
| `content_hashes` | `defaultdict(set)` | Groups URLs by content similarity | [website.py:32]() |

### Sitemap Processing

The `crawl()` method implements sitemap discovery and parsing logic:

```mermaid
flowchart TD
    Start["crawl() method starts"]
    CheckSitemap{"sitemap URL provided?"}
    GetSitemap["http.get(sitemap)"]
    CheckFormat{"sitemap format?"}
    ParseXML["minidom.parseString()"]
    ParseTXT["split by newlines"]
    ExtractURLs["extract URLs to page_queue"]
    AddBaseURL["append base_url to queue"]
    ProcessQueue["process each URL in queue"]
    
    Start --> CheckSitemap
    CheckSitemap -->|Yes| GetSitemap
    CheckSitemap -->|No| AddBaseURL
    GetSitemap --> CheckFormat
    CheckFormat -->|XML| ParseXML
    CheckFormat -->|TXT| ParseTXT
    ParseXML --> ExtractURLs
    ParseTXT --> ExtractURLs
    ExtractURLs --> AddBaseURL
    AddBaseURL --> ProcessQueue
```

Sources: [pyseoanalyzer/website.py:50-103]()

## Page Analysis Engine

The `Page` class in [pyseoanalyzer/page.py:59-507]() performs detailed analysis of individual web pages. It integrates multiple content extraction and analysis libraries to provide comprehensive SEO metrics.

### Content Extraction Pipeline

The page analysis follows a multi-stage processing pipeline:

```mermaid
flowchart LR
    subgraph "Input Processing"
        RawHTML["Raw HTML"]
        URLValidation["URL validation"]
        HTTPFetch["HTTP request via http.get()"]
    end
    
    subgraph "Content Extraction"
        Trafilatura["trafilatura.extract_metadata()"]
        TrafilaturaContent["trafilatura.extract()"]
        BeautifulSoup["BeautifulSoup parsing"]
        CommentRemoval["Comment removal"]
    end
    
    subgraph "Analysis Stages"
        TextProcessing["process_text()"]
        TitleAnalysis["analyze_title()"]
        DescAnalysis["analyze_description()"]
        OGAnalysis["analyze_og()"]
        ImageAnalysis["analyze_img_tags()"]
        LinkAnalysis["analyze_a_tags()"]
    end
    
    subgraph "Optional Analysis"
        HeadingAnalysis["analyze_heading_tags()"]
        ExtraTagAnalysis["analyze_additional_tags()"]
        LLMAnalysis["use_llm_analyzer()"]
    end
    
    RawHTML --> URLValidation
    URLValidation --> HTTPFetch
    HTTPFetch --> Trafilatura
    HTTPFetch --> TrafilaturaContent
    HTTPFetch --> BeautifulSoup
    BeautifulSoup --> CommentRemoval
    
    Trafilatura --> TextProcessing
    TrafilaturaContent --> TextProcessing
    CommentRemoval --> TitleAnalysis
    CommentRemoval --> DescAnalysis
    CommentRemoval --> OGAnalysis
    CommentRemoval --> ImageAnalysis  
    CommentRemoval --> LinkAnalysis
    
    CommentRemoval --> HeadingAnalysis
    CommentRemoval --> ExtraTagAnalysis
    TrafilaturaContent --> LLMAnalysis
```

Sources: [pyseoanalyzer/page.py:173-285]()

### Text Processing and N-gram Generation

The `Page` class implements sophisticated text processing for keyword analysis:

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `process_text()` | Main text processing orchestrator | [page.py:322-356]() |
| `tokenize()` | Removes stop words and punctuation | [page.py:312-317]() |
| `raw_tokenize()` | Basic tokenization without filtering | [page.py:309-310]() |
| `getngrams()` | Generates bigrams and trigrams | [page.py:319-320]() |

The text processing generates frequency distributions stored in `Counter` objects:

- `self.wordcount`: Individual word frequencies
- `self.bigrams`: Two-word phrase frequencies  
- `self.trigrams`: Three-word phrase frequencies

Sources: [pyseoanalyzer/page.py:309-356]()

## HTTP Client Infrastructure

The `Http` class in [pyseoanalyzer/http.py:6-21]() provides a centralized HTTP client with appropriate timeout and security configurations for web crawling.

### HTTP Client Configuration

The HTTP client is configured with production-ready settings:

| Configuration | Value | Purpose | Code Reference |
|---------------|-------|---------|----------------|
| **Connect Timeout** | 2.0 seconds | Prevents hanging on unresponsive servers | [http.py:11]() |
| **Read Timeout** | 7.0 seconds | Allows sufficient time for content download | [http.py:11]() |
| **Certificate Validation** | Required | Ensures secure HTTPS connections | [http.py:12]() |
| **User Agent** | Mozilla/5.0 | Provides standard browser identification | [http.py:8]() |

The singleton pattern is implemented via the global `http` instance at [http.py:21](), ensuring consistent HTTP behavior across all components.

Sources: [pyseoanalyzer/http.py:6-21]()

## Integration Patterns

The core components integrate through well-defined interfaces and dependency injection patterns:

### Component Dependencies

```mermaid
graph TD
    subgraph "analyzer.py"
        AnalyzerFunc["analyze() function"]
    end
    
    subgraph "website.py" 
        WebsiteClass["Website.__init__()"]
        WebsiteCrawl["Website.crawl()"]
    end
    
    subgraph "page.py"
        PageInit["Page.__init__()"]
        PageAnalyze["Page.analyze()"]
        PageLLM["Page.use_llm_analyzer()"]
    end
    
    subgraph "http.py"
        HttpGet["Http.get()"]
    end
    
    AnalyzerFunc --> WebsiteClass
    AnalyzerFunc --> WebsiteCrawl
    WebsiteCrawl --> PageInit
    WebsiteCrawl --> PageAnalyze
    PageAnalyze --> HttpGet
    PageAnalyze --> PageLLM
    WebsiteCrawl --> HttpGet
```

### Data Flow Contracts

Each component maintains clear contracts for data exchange:

- **Website → Page**: Passes configuration flags and base domain context
- **Page → Http**: Requests HTML content via standardized `get()` interface  
- **Page → Website**: Returns boolean success status and populates analysis results
- **Website → Analyzer**: Provides aggregated crawling results and metrics

Sources: [pyseoanalyzer/analyzer.py:27-39](), [pyseoanalyzer/website.py:70-96](), [pyseoanalyzer/page.py:173-285]()

---

