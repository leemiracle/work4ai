<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 9 Tutorials and Use Cases · fetched 2026-11-17 -->

# Tutorials and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/evaluation.rst](docs/evaluation.rst)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [docs/tutorial-dwds.rst](docs/tutorial-dwds.rst)
- [docs/tutorial0.rst](docs/tutorial0.rst)
- [docs/tutorial1.rst](docs/tutorial1.rst)
- [docs/tutorial2.rst](docs/tutorial2.rst)
- [docs/tutorials.rst](docs/tutorials.rst)
- [docs/usage-cli.rst](docs/usage-cli.rst)
- [docs/usage-python.rst](docs/usage-python.rst)
- [docs/usage-r.rst](docs/usage-r.rst)
- [docs/usage.rst](docs/usage.rst)
- [docs/used-by.rst](docs/used-by.rst)

</details>



This page provides practical tutorials and real-world examples demonstrating how to use Trafilatura for common tasks. The tutorials cover the complete workflow from discovering web content to extracting and analyzing text data. Each section includes code examples, workflow diagrams, and references to relevant functions and modules.

For detailed step-by-step instructions on web corpus construction, see [Web Corpus Gathering](#9.1). For specific text extraction techniques and output processing, see [Text Extraction Examples](#9.2).

## Overview of Common Use Cases

Trafilatura supports a wide range of use cases across research, data science, and web analytics domains:

| Use Case | Key Components | Primary Functions |
|----------|---------------|-------------------|
| Building web corpora | Content discovery, download, extraction | `sitemap_search`, `focused_crawler`, `extract` |
| Text analytics | Extraction, tokenization, frequency analysis | `extract`, `bare_extraction` |
| Data mining | Batch processing, parallel downloads | `buffered_downloads`, CLI batch mode |
| TEI-encoded corpora | XML-TEI output, validation | `extract` with `output_format='xmltei'`, `validate_tei` |
| Vector embeddings | Text extraction for NLP pipelines | `extract`, integration with embedding models |
| Metadata extraction | Author, date, title identification | `extract_metadata`, `extract` with `with_metadata=True` |
| Language-specific corpora | Language filtering, detection | `is_target_language`, `--target-language` CLI flag |

Sources: [docs/index.rst:38-73](), [docs/usage-python.rst:34-49](), [docs/used-by.rst:9-34]()

## Tutorial Workflow Patterns

The following diagram illustrates the typical workflow patterns used across tutorials:

```mermaid
graph TD
    Start["Tutorial Start"] --> Discovery["URL Discovery Phase"]
    Discovery --> Sitemap["sitemap_search()<br/>sitemaps.py"]
    Discovery --> Feed["find_feed_urls()<br/>feeds.py"]
    Discovery --> Crawl["focused_crawler()<br/>spider.py"]
    
    Sitemap --> URLList["URL List"]
    Feed --> URLList
    Crawl --> URLList
    
    URLList --> Filter["URL Filtering Phase"]
    Filter --> CheckURL["check_url()<br/>courlan"]
    Filter --> Sample["sample_urls()<br/>courlan"]
    CheckURL --> FilteredList["Filtered URL List"]
    Sample --> FilteredList
    
    FilteredList --> Download["Download Phase"]
    Download --> FetchSingle["fetch_url()<br/>downloads.py"]
    Download --> FetchBatch["buffered_downloads()<br/>downloads.py"]
    FetchSingle --> HTML["HTML Content"]
    FetchBatch --> HTML
    
    HTML --> Extract["Extraction Phase"]
    Extract --> ExtractFunc["extract()<br/>core.py"]
    ExtractFunc --> Output["Extracted Content"]
    
    Output --> PostProcess["Post-Processing Phase"]
    PostProcess --> TokenizeOpt["Tokenization<br/>external tools"]
    PostProcess --> ValidateOpt["validate_tei()<br/>xml.py"]
    PostProcess --> EmbedOpt["Embeddings<br/>external tools"]
    
    TokenizeOpt --> FinalOutput["Final Output"]
    ValidateOpt --> FinalOutput
    EmbedOpt --> FinalOutput
```

**Tutorial Workflow Patterns**: This diagram maps the typical progression through Trafilatura tutorials. The URL Discovery Phase uses `sitemap_search` [trafilatura/sitemaps.py:167-216](), `find_feed_urls` [trafilatura/feeds.py:257-291](), and `focused_crawler` [trafilatura/spider.py:220-287](). The Download Phase retrieves HTML using `fetch_url()` [trafilatura/downloads.py:201-230]() or `buffered_downloads()` [trafilatura/downloads.py:421-460](). The Extraction Phase applies `extract()` [trafilatura/core.py:264-459]().

Sources: [docs/tutorial0.rst:39-112](), [docs/quickstart.rst:14-36](), [docs/usage-python.rst:34-49]()

## Use Case to Function Mapping

```mermaid
graph LR
    subgraph "Use Cases"
        UC1["Build Web Corpus"]
        UC2["Extract Single Page"]
        UC3["Batch Processing"]
        UC4["TEI Corpus Creation"]
        UC5["Frequency Analysis"]
    end
    
    subgraph "Core Functions"
        sitemap_search["sitemap_search<br/>sitemaps.py:167-216"]
        focused_crawler["focused_crawler<br/>spider.py:220-287"]
        fetch_url["fetch_url<br/>downloads.py:201-230"]
        extract["extract<br/>core.py:264-459"]
        bare_extraction["bare_extraction<br/>core.py:100-261"]
        validate_tei["validate_tei<br/>xml.py:426-447"]
    end
    
    UC1 --> sitemap_search
    UC1 --> focused_crawler
    
    UC2 --> fetch_url
    UC2 --> extract
    
    UC3 --> extract
    
    UC4 --> extract
    UC4 --> validate_tei
    
    UC5 --> bare_extraction
```

**Use Case to Function Mapping**: This diagram connects real-world use cases to specific Trafilatura functions. Building a web corpus primarily uses `sitemap_search()` [trafilatura/sitemaps.py:167-216]() and `focused_crawler()` [trafilatura/spider.py:220-287](). Metadata-rich extraction for frequency analysis often utilizes `bare_extraction()` [trafilatura/core.py:100-261]() to return a `Document` object.

Sources: [docs/tutorial0.rst:1-112](), [docs/usage-python.rst:34-49](), [docs/quickstart.rst:1-92]()

## Quick Start Scenarios

### Scenario 1: Extract Text from a Single URL
The most basic use case involves fetching and extracting content from a single web page.
- **Python**: Uses `fetch_url` [trafilatura/downloads.py:201-230]() and `extract` [trafilatura/core.py:264-459]().
- **CLI**: Uses the `-u` flag [docs/usage-cli.rst:26-39]().

### Scenario 2: Process a List of URLs
Processing multiple URLs efficiently using batch mode.
- **CLI**: `trafilatura -i list.txt -o output/` [docs/usage-cli.rst:140-167]().
- **Throttling**: The system waits a few seconds between requests by default [docs/usage-cli.rst:143-148]().

### Scenario 3: Discover URLs via Sitemap
Automatically discover URLs from a website's sitemap.
- **Python**: `sitemap_search()` [trafilatura/sitemaps.py:167-216]().
- **CLI**: `trafilatura --sitemap "URL" --list` [docs/tutorial0.rst:97-103]().

### Scenario 4: Extract with Metadata in Multiple Formats
Extract content with metadata and convert to formats like JSON or XML-TEI.
- **Formats**: Supports `csv`, `json`, `html`, `markdown`, `txt`, `xml`, `xmltei` [docs/usage-python.rst:53-61]().
- **Metadata**: Enabled via `with_metadata=True` in `extract()` [docs/usage-python.rst:65-66]().

## Tutorial Categories

### Content Discovery Tutorials
Content discovery involves finding URLs to process via sitemaps, feeds, or focused crawling [docs/tutorial0.rst:39-48]().
- **Sitemap**: XML-based discovery [docs/tutorial0.rst:53-62]().
- **Feeds**: Atom and RSS support [docs/tutorial0.rst:63-72]().
- **Crawling**: Discovering internal links by hopping from page to page [docs/tutorial0.rst:108-109]().

### URL Management Tutorials
URL filtering using the `courlan` library to remove unwanted or redundant content [docs/tutorial0.rst:115-127]().
- **Link Filtering**: Checking content adequacy before systematic download [docs/tutorial0.rst:119-124]().

### Text Extraction Tutorials
Demonstrates different extraction strategies such as precision vs. recall presets [docs/usage-python.rst:132-157]().
- **Presets**: `favor_precision` for less noise and `favor_recall` for more comprehensive output [docs/usage-python.rst:135-157]().
- **Fallback**: Using `baseline()` or `html2txt()` when primary extraction is insufficient [docs/usage-python.rst:159-188]().

### Post-Processing Tutorials
Covers operations after extraction, such as tokenization with SoMaJo or TEI validation [docs/tutorials.rst:23-24]().
- **Validation**: `validate_tei()` checks the structure of TEI-XML output [trafilatura/xml.py:426-447]().

## Integration Examples

### Working with R
Trafilatura can be used from R via the `reticulate` package, allowing R users to call `fetch_url` and `extract` directly within an R session [docs/usage-r.rst:14-18]().
- **Syntax**: `trafilatura$extract(downloaded)` [docs/usage-r.rst:82-97]().

### Vector Embeddings and Search
Integrating extraction with vector databases like Epsilla for LLM and RAG applications [docs/tutorials.rst:14](), [docs/used-by.rst:20-34]().

## See Also

- [Web Corpus Gathering](#9.1): Detailed step-by-step tutorial on building web corpora.
- [Text Extraction Examples](#9.2): Specific examples of extraction techniques and output processing.
- [Command Line Interface](#3): Complete CLI reference and usage patterns.
- [Output Formats](#6): Available output formats and their use cases.

Sources: [docs/tutorials.rst:1-16](), [docs/usage.rst:1-20]()

---

