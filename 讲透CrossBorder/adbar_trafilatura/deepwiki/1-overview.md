<!-- source: DeepWiki mcp.deepwiki.com · repo adbar/trafilatura · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [docs/crawls.rst](docs/crawls.rst)
- [docs/docs_tests.py](docs/docs_tests.py)
- [docs/downloads.rst](docs/downloads.rst)
- [docs/evaluation.rst](docs/evaluation.rst)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [docs/tests.rst](docs/tests.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [docs/tutorials.rst](docs/tutorials.rst)
- [docs/url-management.rst](docs/url-management.rst)
- [docs/usage-cli.rst](docs/usage-cli.rst)
- [docs/usage-python.rst](docs/usage-python.rst)
- [docs/usage-r.rst](docs/usage-r.rst)
- [docs/used-by.rst](docs/used-by.rst)
- [pyproject.toml](pyproject.toml)
- [trafilatura/__init__.py](trafilatura/__init__.py)

</details>



Trafilatura is a **Python package and command-line tool** designed to gather text on the Web and simplify the process of turning raw HTML into structured, meaningful data. It performs **web crawling, downloads, scraping, and extraction** of main texts, metadata, and comments from web pages.

The tool is widely used by companies like HuggingFace, IBM, and Microsoft Research, as well as academic institutions including the Allen Institute, Stanford, and the University of Munich. It is integrated into thousands of projects and consistently outperforms other open-source libraries in text extraction benchmarks.

Sources: [README.md:23-44](), [docs/index.rst:1-46](), [trafilatura/__init__.py:1-10]()

## What Trafilatura Does

Trafilatura focuses on extracting the **essential content** from web pages while removing **noise** caused by recurring elements like navigation bars, headers, footers, and advertisements. Its extraction approach balances between **precision** (limiting noise and irrelevant parts) and **recall** (including all valid content parts), making it suitable for a variety of text collection tasks such as corpus building, data mining, and content analysis.

Key capabilities include:
- **Text extraction**: Extraction of main content, user comments, and rich metadata (title, author, date, sitename, categories, tags, license, images)
- **URL discovery**: Automated discovery via sitemaps, feeds (RSS, ATOM, JSON), and a focused crawling mechanism
- **Robust extraction**: Implements a multi-stage modular architecture with fallback extraction algorithms (like Readability and jusText) to increase recall when the main extractor fails
- **Multiple output formats**: Supports plain text (TXT), Markdown, CSV, JSON, HTML, XML, and XML-TEI (Text Encoding Initiative)
- **Parallel processing and politeness**: Handles large-scale downloads with domain-aware throttling respecting site politeness rules including robots.txt
- **No database required**: Entirely modular and file-based; designed to run without the need for dedicated databases or complex infrastructure

Sources: [README.md:23-75](), [docs/index.rst:40-73](), [trafilatura/__init__.py:15-33]()

## Primary Use Cases

| Use Case               | Description                                      | Key Modules / Functions                  |
|------------------------|------------------------------------------------|-----------------------------------------|
| **Corpus Building**     | Gather web texts for linguistic research or NLP training | `spider.py` (focused_crawler), `sitemaps.py` (sitemap_search), `feeds.py` (find_feed_urls) |
| **Content Extraction**  | Extract clean main text, metadata, and comments from HTML documents | `core.py` (extract, bare_extraction), `metadata.py` (extract_metadata), `htmlprocessing.py` (tree_cleaning) |
| **Web Archiving**       | Preserve and process HTML sources with metadata and backup options | `downloads.py` (fetch_url, fetch_response), file processing |
| **Data Mining**         | Automated, large-scale data collection with filtering and deduplication | CLI batch processing, deduplication module |
| **News Monitoring**     | Track and extract information from frequently updated news sources | `feeds.py`, `spider.py`, URL filtering via `courlan` |
| **Research and Development** | Use as a robust base to build web-text extraction pipelines and customize extraction parameters | `core.py`, `settings.py` (Extractor class and configuration) |

Sources: [docs/index.rst:45-46](), [docs/used-by.rst:9-11]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["trafilatura CLI<br/>cli.py, cli_utils.py"]
        PythonAPI["Python API<br/>extract(), fetch_url()"]
        RAPI["R Interface<br/>via reticulate"]
    end
    
    subgraph "Core Processing Engine"
        CoreExtract["Core Extraction<br/>core.py<br/>extract(), bare_extraction()"]
        Metadata["Metadata Extraction<br/>metadata.py<br/>extract_metadata()"]
        HTMLProc["HTML Processing<br/>htmlprocessing.py<br/>tree_cleaning()"]
        Baseline["Baseline Extraction<br/>baseline.py<br/>baseline()"]
        External["External Algorithms<br/>external.py<br/>Readability, JusText"]
    end
    
    subgraph "Content Discovery"
        Sitemaps["Sitemap Discovery<br/>sitemaps.py<br/>sitemap_search()"]
        Feeds["Feed Discovery<br/>feeds.py<br/>find_feed_urls()"]
        Spider["Focused Crawler<br/>spider.py<br/>focused_crawler()"]
    end
    
    subgraph "Download Management"
        Downloads["Download System<br/>downloads.py<br/>fetch_url(), fetch_response()"]
        URLMgmt["URL Management<br/>courlan integration<br/>UrlStore"]
        Throttle["Politeness Layer<br/>robots.txt, delays"]
    end
    
    subgraph "Data Quality"
        Dedup["Deduplication<br/>deduplication.py<br/>duplicate_test()"]
        Filters["Content Filters<br/>filters.py<br/>language_filter()"]
        Validation["Output Validation<br/>TEI validation"]
    end
    
    subgraph "Output & Storage"
        Formats["Multiple Formats<br/>TXT, XML, TEI, JSON<br/>CSV, MD, HTML"]
        XMLProc["XML Processing<br/>xml.py<br/>build_xml_output()"]
    end
    
    subgraph "Configuration"
        Settings["Settings Management<br/>settings.py<br/>Extractor class"]
        Config["Configuration Files<br/>settings.cfg"]
    end
    
    CLI --> CoreExtract
    PythonAPI --> CoreExtract
    RAPI --> PythonAPI
    
    CLI --> Sitemaps
    CLI --> Feeds
    CLI --> Spider
    
    Sitemaps --> URLMgmt
    Feeds --> URLMgmt
    Spider --> URLMgmt
    
    URLMgmt --> Downloads
    Downloads --> Throttle
    Throttle --> CoreExtract
    
    CoreExtract --> Metadata
    CoreExtract --> HTMLProc
    CoreExtract --> Baseline
    CoreExtract --> External
    
    CoreExtract --> Dedup
    CoreExtract --> Filters
    
    CoreExtract --> XMLProc
    XMLProc --> Formats
    XMLProc --> Validation
    
    Settings --> CoreExtract
    Settings --> Downloads
    Settings --> Dedup
    Config --> Settings
```

Trafilatura's modular architecture has distinct layers:

- **User Interfaces**, including the CLI, Python API, and R integration.
- **Core Processing Engine**, which handles the extraction of main content, metadata, and comments and integrates fallback methods for robustness.
- **Content Discovery mechanisms** like sitemaps, feeds, and focused crawling to identify relevant URLs.
- **Download Management** which respects web politeness and filters URLs through courlan integrations.
- **Data Quality assurance** with SimHash-based deduplication and language filtering.
- **Output and Storage** supporting multiple serialization formats including XML-TEI, JSON, Markdown, and plain text.
- **Configuration management** allowing runtime customization with the Extractor class and configuration files.

Sources: [trafilatura/__init__.py:13-33](), [docs/index.rst:38-73](), [trafilatura/core.py:1-100](), [trafilatura/metadata.py:1-80](), [trafilatura/sitemaps.py:1-50](), [trafilatura/downloads.py:1-60](), [trafilatura/deduplication.py:1-70]()

---

## End-to-End Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        URL["Single URL<br/>-u flag"]
        URLList["URL List<br/>-i file.txt"]
        Sitemap["Sitemap Discovery<br/>--sitemap"]
        Feed["Feed Discovery<br/>--feed"]
        Crawl["Web Crawling<br/>--crawl"]
        LocalHTML["Local HTML Files<br/>--input-dir"]
    end
    
    subgraph "URL Management"
        URLFilter["courlan.check_url()<br/>URL Filtering"]
        URLClean["courlan.clean_url()<br/>URL Cleaning"]
        URLDedup["UrlStore<br/>Deduplication"]
    end
    
    subgraph "Acquisition"
        Fetch["fetch_url()<br/>fetch_response()<br/>Download HTML"]
        Archive["Internet Archive<br/>Fallback"]
        RobotsCheck["robots.txt<br/>Compliance"]
        RateLimit["Rate Limiting<br/>Domain throttling"]
    end
    
    subgraph "Extraction Pipeline"
        LoadHTML["load_html()<br/>Parse HTML"]
        ExtractMeta["extract_metadata()<br/>Title, author, date"]
        CleanHTML["tree_cleaning()<br/>Remove scripts, styles"]
        ConvertTags["convert_tags()<br/>Normalize to XML"]
        ExtractMain["extract_content()<br/>Main content"]
        ExtractComments["extract_comments()<br/>Comments"]
    end
    
    subgraph "Quality Control"
        LangFilter["language_filter()<br/>Language check"]
        SizeCheck["Size Validation<br/>MIN_OUTPUT_SIZE"]
        DedupCheck["duplicate_test()<br/>SimHash/LRU cache"]
    end
    
    subgraph "Output Processing"
        FormatSelect{"Output Format"}
        XMLOut["build_xml_output()<br/>XML/TEI Output"]
        JSONOut["build_json_output()<br/>JSON Output"]
        TXTOut["xmltotxt()<br/>Text Output"]
    end
    
    subgraph "Storage"
        FileOut["Output Files<br/>-o directory"]
        StdOut["Standard Output"]
    end
    
    URL --> URLFilter
    URLList --> URLFilter
    Sitemap --> URLFilter
    Feed --> URLFilter
    Crawl --> URLFilter
    LocalHTML --> LoadHTML
    
    URLFilter --> URLClean
    URLClean --> URLDedup
    URLDedup --> Fetch
    
    Fetch --> RobotsCheck
    Fetch --> Archive
    RobotsCheck --> RateLimit
    Archive --> LoadHTML
    RateLimit --> LoadHTML
    
    LoadHTML --> ExtractMeta
    LoadHTML --> CleanHTML
    CleanHTML --> ConvertTags
    ConvertTags --> ExtractMain
    ConvertTags --> ExtractComments
    
    ExtractMain --> LangFilter
    LangFilter --> SizeCheck
    SizeCheck --> DedupCheck
    DedupCheck --> FormatSelect
    
    FormatSelect --> XMLOut
    FormatSelect --> JSONOut
    FormatSelect --> TXTOut
    
    XMLOut --> FileOut
    JSONOut --> FileOut
    TXTOut --> FileOut
    
    XMLOut --> StdOut
    TXTOut --> StdOut
    
    Fetch --> FileOut
```

This diagram outlines the full lifecycle of data within Trafilatura:

1. **Input Sources** provide various ways to supply HTML content or URLs, including live web, sitemaps, feeds, crawling, or local HTML files.
2. **URL Management** applies filtering and deduplication to control what URLs are fetched and processed.
3. **Acquisition** downloads HTML with respect to politeness constraints and fallback to the Internet Archive when necessary.
4. **Extraction Pipeline** transforms raw HTML into clean, structured output by parsing, cleaning, converting tags, extracting main content, comments and metadata.
5. **Quality Control** applies language detection, size checks, and duplicate detection to ensure usable text output.
6. **Output Processing** formats extracted data into one of multiple supported text or structured data formats.
7. **Storage** persists output to files or streams it to standard output.

Sources: [trafilatura/core.py:10-110](), [trafilatura/cli_utils.py:5-70](), [trafilatura/downloads.py:1-55](), [trafilatura/sitemaps.py:10-40](), [trafilatura/metadata.py:20-95](), [trafilatura/htmlprocessing.py:1-90](), [trafilatura/xml.py:1-50]()

---

## Key Components

| Component           | Module(s)                  | Primary Functions              | Role and Purpose                                  |
|---------------------|----------------------------|-------------------------------|--------------------------------------------------|
| **Core Extraction**  | `core.py`                  | `extract()`, `bare_extraction()` | Implements the main cascade extraction engine with optional fallback support |
| **Metadata Extraction** | `metadata.py`, `json_metadata.py` | `extract_metadata()`           | Extracts structured metadata: title, author, date, categories, license, images |
| **HTML Processing**   | `htmlprocessing.py`        | `tree_cleaning()`, `convert_tags()` | Cleans raw HTML trees, removes scripts/styles, normalizes tags for extraction |
| **Content Identification** | `main_extractor.py` (part of core) | `extract_content()`, `extract_comments()` | Identifies main textual nodes and comment sections using XPath rules and heuristics |
| **Baseline Extraction** | `baseline.py`             | `baseline()`, `html2txt()`    | Fast fallback extraction for quick or less precise text extraction |
| **External Algorithms** | `external.py`              | `try_readability()`, `try_justext()` | Integrates third-party extraction algorithms for robustness |
| **Sitemap Processing** | `sitemaps.py`              | `sitemap_search()`             | Discovers and parses XML and TXT sitemaps for URLs |
| **Feed Processing**   | `feeds.py`                 | `find_feed_urls()`             | Detects RSS/ATOM/JSON feeds and extracts URLs |
| **Web Crawling**      | `spider.py`                | `focused_crawler()`            | Implements a focused crawler with navigation detection and politeness |
| **Downloads**         | `downloads.py`             | `fetch_url()`, `fetch_response()` | Handles HTTP connections, compression, and download caching |
| **Deduplication**     | `deduplication.py`         | `duplicate_test()`, SimHash-based checks | Detects and filters near-duplicate documents to reduce redundancy |
| **Output Formatting** | `xml.py`                   | `build_xml_output()`, `build_json_output()` | Serializes extracted content into multiple formats including TEI |
| **URL Filtering & Management** | external `courlan` library | `check_url()`, `clean_url()`, `UrlStore` | Filters, cleans, and stores URLs for crawling and deduplication |
| **Settings & Configuration** | `settings.py`              | `Extractor` class and `settings.cfg` | Enables detailed configuration of extractor behavior and resource limits |

Sources: [trafilatura/__init__.py:23-33](), [trafilatura/core.py:5-100](), [trafilatura/metadata.py:10-90](), [trafilatura/sitemaps.py:10-40](), [trafilatura/spider.py:10-70](), [trafilatura/downloads.py:1-45](), [trafilatura/deduplication.py:1-70]()

---

## Installation and Usage

### Installation

Trafilatura is distributed via PyPI and can be installed easily using `pip`:

```bash
pip install trafilatura
```

For extended and optional features such as language detection, faster encoding detection, and additional compression support, the optional extras can be installed:

```bash
pip install trafilatura[all]
```

These optional dependencies include `lxml`, `courlan`, `htmldate`, `justext`, `readability-lxml`, `py3langid`, `faust-cchardet`, `brotli`, `zstandard`, and `pycurl`. The tool is designed to work even if some optional dependencies are missing, adapting automatically to the available components.

Sources: [docs/installation.rst:35-80](), [README.md:99-106]()

### Quick Start Examples

#### Python API Example

```python
from trafilatura import fetch_url, extract

# Download web page
downloaded = fetch_url('https://github.blog/2019-03-29-leader-spotlight-erin-spiceland/')

# Extract main content as plain text
result = extract(downloaded)

# Extract content with metadata in JSON format
result_with_meta = extract(downloaded, output_format="json", with_metadata=True)
```

#### Command-Line Interface Example

```bash
# Extract main content from a single URL
trafilatura -u "https://github.blog/2019-03-29-leader-spotlight-erin-spiceland/"

# Process multiple URLs from input file with XML output
trafilatura -i urls.txt -o output_dir --xml

# Discover URLs from a sitemap and save to list
trafilatura --sitemap "https://example.com" --list > urls.txt
```

For comprehensive examples and parameter details, consult the child pages on [Installation and Requirements](#1.1) and [Key Features and Capabilities](#1.2).

Sources: [docs/quickstart.rst:14-52](), [docs/usage-cli.rst:26-52](), [README.md:99-106]()

---

## Conclusion

Trafilatura provides a modular, configurable, and robust solution for web content extraction. It balances precision and recall in extracting meaningful text while minimizing noise from web page clutter. The architecture supports multiple input methods, includes fallback extraction strategies, and features integrated URL discovery, politeness, and deduplication layers. Its no-database design and support for various output formats make it flexible and suitable for diverse applications, from academic research to industrial data mining.

For detailed technical instructions, installation steps, and feature explanations, refer to the dedicated child pages:

- [Installation and Requirements](#1.1)
- [Key Features and Capabilities](#1.2)

Sources: [README.md:23-76](), [docs/index.rst:38-80]()

---

