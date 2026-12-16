# Page: Overview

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

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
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
- [pyproject.toml](pyproject.toml)
- [trafilatura/__init__.py](trafilatura/__init__.py)

</details>



This page documents how to install Trafilatura and details its system requirements. For information about using the installed package, see [Key Features and Capabilities](#1.2).

## Overview

Trafilatura is a Python package for web scraping and text extraction with a command-line interface. It focuses on robust extraction of main text, metadata, and comments from web pages, balancing precision and recall without requiring any databases. The core design emphasizes modularity, ease of use, and high configurability.

Multiple installation methods and optional extras enable customization of functionality and performance based on user needs.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pip["pip install trafilatura"]
        pip_upgrade["pip install --upgrade trafilatura"]
        git["pip install git+https://github.com/adbar/trafilatura"]
        brew["brew install trafilatura (macOS)"]
    end
    
    subgraph "Optional Components"
        extra["trafilatura[all]"]
        comp["Compression Support<br>brotli, zstandard"]
        enc["Better Encoding Detection<br>cchardet/faust-cchardet"]
        lang["Language Detection<br>py3langid"]
        date["Faster Date Detection<br>htmldate[speed]"]
        down["Enhanced Downloads<br>pycurl, urllib3[socks]"]
    end
    
    Python --> pip
    Python --> pip_upgrade
    Python --> git
    Python --> brew
    
    pip --> basic["Basic Functionality"]
    pip_upgrade --> basic
    git --> basic
    brew --> basic
    
    extra --> comp
    extra --> enc
    extra --> lang
    extra --> date
    extra --> down
    
    basic --> "Core Features"
    comp --> "Enhanced Features"
    enc --> "Enhanced Features"
    lang --> "Enhanced Features"
    date --> "Enhanced Features"
    down --> "Enhanced Features"
```

Sources: [docs/installation.rst:32-66](), [pyproject.toml:58-113]()

## System Requirements

### Python Version Requirements

Trafilatura requires **Python 3.8 or higher**. Support for older Python versions is limited to specific older Trafilatura releases:

| Python Version | Maximum Trafilatura Version |
|----------------|-----------------------------|
| Python 3.8+    | Current Version (2.1.0)     |
| Python 3.6–3.7 | 1.12.2                      |
| Python 3.5     | 0.9.3                       |
| Python 3.4     | 0.8.2                       |

Sources: [docs/installation.rst:68-78](), [HISTORY.md:4-8](), [pyproject.toml:12]()

### Supported Platforms

Trafilatura is tested and supported on:

- Linux (Ubuntu and other major distributions)
- macOS
- Windows

The official GitHub continuous integration (CI) workflows validate functionality across these platforms and Python versions, ensuring stability.

Sources: [.github/workflows/tests.yml:15-38](), [pyproject.toml:37-39]()

## Basic Installation

### Standard Installation

Install Trafilatura via pip, the official Python package manager:

```bash
pip install trafilatura
```

If multiple Python versions coexist, `pip3` may be required:

```bash
pip3 install trafilatura
```

This installs Trafilatura along with its core required dependencies.

Sources: [docs/installation.rst:46-53](), [docs/index.rst:86]()

### Keeping Trafilatura Up-to-Date

To update to the latest stable version and receive bug fixes:

```bash
pip install --upgrade trafilatura
```

To install the latest development version from GitHub:

```bash
pip install --force-reinstall -U git+https://github.com/adbar/trafilatura
```

Sources: [docs/installation.rst:57-62]()

### Alternative Installation Methods on macOS

Using Homebrew provides a simplified method for installing Trafilatura on macOS:

```bash
brew install trafilatura
```

This alternative handles dependencies and paths more automatically in OSX environments.

Sources: [docs/installation.rst:64-66]()

## Core and Optional Dependencies

```mermaid
graph TD
    subgraph "Core Dependencies"
        certifi["certifi<br>SSL/TLS certification"]
        charset["charset_normalizer<br>Encoding detection"]
        courlan["courlan<br>URL handling"]
        htmldate["htmldate<br>Date extraction"]
        justext["justext<br>Fallback text extraction"]
        lxml["lxml<br>HTML/XML parsing"]
        urllib3["urllib3<br>HTTP client"]
    end
    
    subgraph "Optional Dependencies"
        brotli["brotli<br>Compression algorithm"]
        cchardet["cchardet/faust-cchardet<br>Faster encoding detection"]
        htmldate_all["htmldate[speed]<br>Faster date extraction"]
        py3langid["py3langid<br>Language detection"]
        pycurl["pycurl<br>Faster downloads"]
        socks["urllib3[socks]<br>SOCKS proxy support"]
        zstandard["zstandard<br>Compression algorithm"]
    end
    
    Trafilatura --> certifi
    Trafilatura --> charset
    Trafilatura --> courlan
    Trafilatura --> htmldate
    Trafilatura --> justext
    Trafilatura --> lxml
    Trafilatura --> urllib3
    
    Trafilatura -.-> brotli
    Trafilatura -.-> cchardet
    Trafilatura -.-> htmldate_all
    Trafilatura -.-> py3langid
    Trafilatura -.-> pycurl
    Trafilatura -.-> socks
    Trafilatura -.-> zstandard
```

### Required Dependencies

These core packages are installed automatically with Trafilatura to ensure basic functionality:

| Package          | Role                                  |
|------------------|-------------------------------------|
| `certifi`        | Provides SSL/TLS certificates       |
| `charset_normalizer` | Detects text encoding              |
| `courlan`        | URL handling and normalization      |
| `htmldate`       | Extracting publication dates        |
| `justext`        | Fallback main text extraction        |
| `lxml`           | Parsing and processing HTML/XML     |
| `urllib3`        | HTTP requests                       |

Sources: [pyproject.toml:58-68]()

### Optional Enhanced Functionality via Extras

To install all optional extensions for best performance and advanced use:

```bash
pip install trafilatura[all]
```

This includes:

| Package              | Functionality                                                    |
|----------------------|-----------------------------------------------------------------|
| `brotli`             | Compression support for downloads                               |
| `cchardet` / `faust-cchardet` | Faster and more accurate encoding detection           |
| `htmldate[speed]`    | Faster and more precise date extraction                         |
| `py3langid`          | Language detection on extracted main text                      |
| `pycurl`             | Faster downloads, especially where `urllib3` fails             |
| `urllib3[socks]`     | SOCKS proxy support for HTTP requests                           |
| `zstandard`          | Additional compression algorithm support                        |

Individual optional packages can be installed separately, e.g.:

```bash
pip install faust-cchardet
```

Sources: [docs/installation.rst:92-131](), [pyproject.toml:104-113]()

## Platform-Specific Notes

### macOS

- Homebrew installation (`brew install trafilatura`) is the easiest way to get started.
- For Python 3.8 on macOS, lxml version 4.9.2 is required due to compatibility.
- Newer Python versions on macOS use standard lxml packages.

### Linux and Windows

- Standard installation procedures apply.
- Optional dependencies that require compilation (e.g., pycurl depends on system libcurl) may require installing system-level libraries first.
- The GitHub workflow includes testing on Ubuntu, macOS, and Windows, ensuring cross-platform compatibility.

Sources: [docs/installation.rst:64-66](), [pyproject.toml:64-67](), [.github/workflows/tests.yml:60-94]()

## Command-Line Tool Setup

Trafilatura installs a command-line interface (CLI) tool named `trafilatura` alongside the Python package.

### Path Configuration for CLI Access

If the `trafilatura` command is not found after installation, especially with local or user installs, you may need to add the user-level executables directory to your `PATH`.

For Unix-like systems (Linux/macOS), add this to your shell profile:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

You may also run the tool directly using Python:

```bash
python -m trafilatura ...
```

### Further Troubleshooting

Refer to official Python documentation for site-packages and executable locations if problems persist:

- [Locating executables in user installations](https://docs.python.org/3/library/site.html#cmdoption-site-user-base)

Sources: [docs/installation.rst:80-87]()

## Verifying the Installation

After installation, verify Trafilatura works:

```bash
# Check version installed
trafilatura --version

# Test extraction from a URL
trafilatura -u "https://example.org"
```

If these succeed without errors and output extractable content, installation is successful.

Sources: [docs/usage-cli.rst:30-38]()

---

# Summary

Trafilatura installs cleanly via pip with Python 3.8+ on Linux, macOS, and Windows. Core dependencies ensure baseline functionality. Optional extras expand features like language detection, faster encoding, advanced date parsing, and enhanced downloads. Setup of the CLI tool requires minimal configuration but may need a PATH update in some cases. Homebrew on macOS provides an easy alternative install.

This infrastructure supports a modular and extensible extraction framework while maintaining ease of installation and use.

---

Sources:  
[docs/installation.rst:12-131](),  
[pyproject.toml:12-113](),  
[HISTORY.md:4-42](),  
[.github/workflows/tests.yml:14-98](),  
[docs/index.rst:30-95](),  
[docs/usage-cli.rst:1-50]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/background.rst](docs/background.rst)
- [docs/compendium.rst](docs/compendium.rst)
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

</details>



This page provides a comprehensive overview of Trafilatura's main features and capabilities, covering the extraction modes, crawling and URL discovery mechanisms, supported output formats, metadata extraction, deduplication and language filtering, as well as integration options including the Python API, CLI, and R interface. It explains key functions and class structures and illustrates the data flows with detailed diagrams.

---

## Extraction Modes Overview

Trafilatura offers three primary extraction modes to adjust the balance between precision (minimizing noise) and recall (maximizing content):

| Mode               | Parameters                          | Intent                                                 | Use Case                          |
|--------------------|-----------------------------------|--------------------------------------------------------|----------------------------------|
| **Balanced**        | Default (no flags)                 | Balanced extraction optimizing both precision and recall | General use                      |
| **Precision-focused** | `favor_precision=True`              | Prioritize highly relevant content, less noise           | Clean corpus creation            |
| **Recall-focused**   | `favor_recall=True`                 | Capture more of the document including borderline parts  | Maximal content extraction      |

These modes influence the heuristics during content identification, affecting pruning of HTML elements and fallbacks to simpler extraction if content is insufficient. The flags propagate from the main extraction function `extract()` into internal cascade functions and affect strategies such as wild text recovery, XPath pruning, and fallback usage [trafilatura/core.py:100-274]().

### Primary Extraction Functions

| Function           | Description                                          | Trade-off          | Reference Location                |
|--------------------|------------------------------------------------------|--------------------|---------------------------------|
| `extract()`        | Wrapper for full extraction with presets and formats | High Precision/Recall | [trafilatura/core.py:100-274]() |
| `bare_extraction()`| Returns a `Document` object including text and metadata | High Precision/Recall | [trafilatura/core.py:277-459]() |
| `baseline()`       | Faster, heuristic approach for paragraph extraction    | Medium               | [trafilatura/baseline.py:13-136]()  |
| `html2txt()`       | Extract all text maximizing recall                     | Maximum Recall       | [trafilatura/baseline.py:139-207]() |

```mermaid
graph TB
    subgraph "Extraction API"
        Extract["extract()"]
        BareExtract["bare_extraction()"]
        Baseline["baseline()"]
        Html2Txt["html2txt()"]
    end

    subgraph "Extraction Pipeline"
        LoadHTML["load_html() <br> Parse HTML string to tree"]
        TreeClean["tree_cleaning()"]
        TagConv["convert_tags()"]
        MainAlgo["Main extraction algorithm <br> extract_content()"]

        FallbackRead["Readability fallback <br> try_readability()"]
        FallbackJust["JusText fallback <br> try_justext()"]
    end

    subgraph "Output Serialization"
        DocumentClass["Document class <br> settings.Document"]
        OutputFormats["Output formatters <br> xmltotxt(), json, xml, markdown"]
    end

    Extract --> BareExtract
    BareExtract --> LoadHTML
    LoadHTML --> TreeClean --> TagConv --> MainAlgo
    MainAlgo --> DocumentClass
    DocumentClass --> OutputFormats

    MainAlgo -->|low quality| FallbackRead -->|still low| FallbackJust --> DocumentClass
    Baseline --> LoadHTML
    Html2Txt --> LoadHTML
```

**Sources:** [trafilatura/core.py:100-459](), [trafilatura/baseline.py](), [trafilatura/main_extractor.py](), [trafilatura/external.py]()

---

## Crawling and URL Discovery Features

Trafilatura supports advanced web crawling and URL discovery through sitemaps, feeds, and focused crawling. This enables scalable discovery of relevant URLs prior to extraction.

### URL Discovery Strategies

| Strategy          | Function Name                | Description                                             | File Reference                  |
|-------------------|-----------------------------|---------------------------------------------------------|--------------------------------|
| Sitemaps          | `sitemap_search()`           | Finds and parses XML/TXT sitemaps and robots.txt for sitemap URLs | [trafilatura/sitemaps.py:269-314]() |
| Feeds             | `find_feed_urls()`            | Discovers Atom, RSS, JSON feeds from URLs                | [trafilatura/feeds.py:218-282]()  |
| Focused Crawling  | `focused_crawler()`           | Focused intra-domain crawler with URL filtering and politeness | [trafilatura/spider.py:295-405]() |

### Crawling Workflow

```mermaid
graph TB
    Sitemap["Sitemap Search <br> sitemap_search()"]
    Feed["Feed Discovery <br> find_feed_urls()"]
    Crawl["Focused Crawler <br> focused_crawler()"]

    Sitemap -->|returns URLs| UrlStore[/"UrlStore (courlan)/"]
    Feed --> UrlStore
    Crawl --> UrlStore

    subgraph Sitemap Parsing
        RobotsTxt["find_robots_sitemaps()"]
        SMapFetch["fetch_url()"]
        SMapParse["parse_sitemap_links()"]
    end

    Sitemap --> RobotsTxt --> SMapFetch --> SMapParse

    subgraph Feed Parsing
        FeedProbe["determine_feed()"]
        FeedFetch["fetch_url()"]
        FeedParse["extract_links()"]
    end

    Feed --> FeedProbe --> FeedFetch --> FeedParse

    subgraph Crawler Components
        CrawlParams["CrawlParameters"]
        LinkProc["process_links()"]
        NavCheck["is_still_navigation()"]
    end

    Crawl --> CrawlParams --> LinkProc --> NavCheck

    style Sitemap fill:#f9f9f9
    style Feed fill:#f9f9f9
    style Crawl fill:#f9f9f9
```

**Sources:** [trafilatura/sitemaps.py](), [trafilatura/feeds.py](), [trafilatura/spider.py](), [docs/crawls.rst]()

---

## Output Formats

Trafilatura supports flexible output serialization to suit various user demands, preserving structure, metadata, and formatting as needed. The most commonly used formats are:

| Format        | Description                            | Metadata Support | Comments | Formatting | Supported By                    |
|---------------|------------------------------------|------------------|----------|------------|--------------------------------|
| Plain Text    | Clean text only                      | Optional         | Optional | No         | `xmltotxt()`                   |
| Markdown      | Plain text with basic formatting and links | Optional         | Optional | Yes        | `convert_to_markdown()`         |
| CSV           | Tabular data with metadata           | Yes              | Optional | No         | `xmltocsv()`                   |
| JSON          | Nested data with full metadata       | Yes              | Yes      | Yes        | `build_json_output()`           |
| XML           | Full XML with structure and metadata | Yes              | Yes      | Yes        | `build_xml_output()`            |
| XML-TEI       | TEI-compliant XML suitable for linguistic corpora | Yes     | Yes      | Yes        | `build_tei_output()`, `validate_tei()` |

### Output Data Flow

```mermaid
graph TB
    DocumentObj["Document object <br> settings.Document"]
    ConvertToXML["build_xml_output()"]
    ConvertToTEI["build_tei_output()"]
    ValidateTEI["validate_tei() <br> TEI validation"]
    ConvertToJSON["build_json_output()"]
    ToTxt["xmltotxt()"]
    ToCSV["xmltocsv()"]
    ToMarkdown["convert_to_markdown() <br> (not in xml.py)"]
    ToHTML["convert_to_html() <br> (not in xml.py)"]

    DocumentObj --> ConvertToXML --> ToTxt
    DocumentObj --> ConvertToXML --> ToCSV
    DocumentObj --> ConvertToXML --> ToMarkdown
    DocumentObj --> ConvertToXML --> ToHTML
    DocumentObj --> ConvertToTEI --> ValidateTEI
    DocumentObj --> ConvertToJSON
```

### TEI Validation

TEI output can be validated against the TEI schema to ensure compliance:

```python
validate_tei(tei_string, schema_type='relaxng')  # returns bool
```

This ensures that the produced XML meets standards required for academic and linguistic corpora [trafilatura/xml.py]()

**Sources:** [trafilatura/xml.py](), [docs/usage-python.rst:50-79](), [docs/usage-cli.rst:81-93]()

---

## Metadata Extraction

Trafilatura collects extensive metadata alongside main content, improving the semantic value of extracted data.

### Metadata Extraction Pipeline

```mermaid
graph TB
    HTMLMeta["HTML <meta> and OpenGraph tags <br> metadata.py"]
    JSONLD["JSON-LD structured data <br> json_metadata.py"]
    URLComponents["URL path and domain analysis"]
    ContentMeta["Content heuristics for title, author, date <br> htmldate library"]
    
    ExtractMetadata["extract_metadata() <br> trafilatura/metadata.py:357-489"]
    MetaXPaths["Metadata XPath patterns <br> metaxpaths.py"]
    JSONParse["parse JSON metadata errors <br> json_metadata.py"]
    HtmldateCall["Date extraction (htmldate)"]

    DocumentClass["Document Class <br> settings.Document"]

    HTMLMeta --> ExtractMetadata
    JSONLD --> JSONParse --> ExtractMetadata
    URLComponents --> ExtractMetadata
    ContentMeta --> ExtractMetadata
    ExtractMetadata --> MetaXPaths
    ExtractMetadata --> HtmldateCall
    ExtractMetadata --> DocumentClass
```

### Document Class Attributes

The `Document` data class holds extracted content and metadata with key fields such as:

| Field         | Type            | Description                    |
|---------------|-----------------|--------------------------------|
| `title`       | string          | Page or article title          |
| `author`      | string or list  | Content author(s)              |
| `url`         | string          | Source URL                    |
| `hostname`    | string          | Domain name                   |
| `date`        | string (ISO)    | Publication date              |
| `sitename`    | string          | Website or publication name   |
| `categories`  | list            | Categories or content sections|
| `tags`        | list            | Keywords or tags              |
| `description` | string          | Description or abstract       |
| `body`        | string          | Extracted main text content   |
| `commentsbody`| lxml Element    | Parsed comment sections       |
| `fingerprint` | string          | Content fingerprint for deduplication |

The `as_dict()` method allows easy serialization to JSON [trafilatura/settings.py]()

**Sources:** [trafilatura/metadata.py:357-489](), [trafilatura/settings.py](), [docs/usage-python.rst:266-311]()

---

## Deduplication and Language Filtering

Trafilatura integrates deduplication and optional language filtering to improve corpus quality.

### Deduplication System

Uses a SimHash-based fingerprinting of document content and LRU caching to efficiently identify duplicate documents or segments:

| Component         | Purpose                            | Notes                                 |
|-------------------|----------------------------------|-------------------------------------|
| `content_fingerprint()` | Compute SimHash of extracted text for document-level matching | [trafilatura/deduplication.py:44-58]() |
| `duplicate_test()` | Detect duplicates at segment level using SimHash | [trafilatura/deduplication.py:94-122]() |
| `LRUCache`         | Cache recent hashes to avoid recalculations | [trafilatura/deduplication.py:16-41]() |
| `reset_caches()`  | Clear memory caches during long runs | [trafilatura/meta.py:404-436]() |

### Language Detection and Filtering

The language filtering mechanism works at two stages:

| Method             | Description                              | Requirements                        |
|--------------------|----------------------------------------|-----------------------------------|
| HTML Metadata       | Reads `lang` attributes and meta tags  | Built-in                          |
| Content-based       | Uses `py3langid` to identify language on extracted text | Requires installing `trafilatura[all]`, supports filtering by `target_language` |

Integration is done during extraction and crawling, enabling filtering of irrelevant languages before output [trafilatura/filters.py]()

**Sources:** [trafilatura/deduplication.py](), [trafilatura/filters.py](), [docs/usage-python.rst:200-212]()

---

## Integration Capabilities

Trafilatura caters to multiple user environments and use cases via three primary interfaces.

### Python API

Core extraction functions, metadata, download, and crawling features are exposed as Python functions and classes in the package namespace:

```python
from trafilatura import fetch_url, extract

# Download and extract main text
downloaded = fetch_url('https://example.com')
text = extract(downloaded, output_format="json", with_metadata=True)
```

Users can further configure extraction using the `Extractor` class settings object for advanced control [trafilatura/__init__.py](), [trafilatura/core.py]()

### Command-Line Interface (CLI)

The CLI provides convenient access to extraction, crawling, and batch processing features without programming:

| Feature                | CLI Option(s)                       | Description                                            |
|------------------------|-----------------------------------|--------------------------------------------------------|
| Single URL extraction  | `-u URL`, `--URL URL`              | Download and extract a single webpage                  |
| Bulk URL list processing | `-i FILE`, `--input-file FILE`   | Process URLs from file, parallel execution supported   |
| Local File Extraction  | `--input-dir DIR`                  | Extract text from stored HTML files                     |
| Sitemap Discovery      | `--sitemap [URL]`                 | Discover URLs from sitemaps and extract their content  |
| Feed Discovery         | `--feed [URL]`                    | Discover URLs from RSS/Atom feeds                        |
| Website Crawling       | `--crawl [URL]`, `--explore`     | Focused crawl within website domains                    |
| Output Format          | `--json`, `--csv`, `--xml`, `--markdown`, `--xmltei` | Select output format                                    |
| Format Elements        | `--no-comments`, `--formatting` etc. | Configure included elements                             |
| Parallel Downloads     | `--parallel N`                    | Number of parallel threads for downloads                |
| Language Filtering     | `--target-language LANG`          | Filter extracted content by language                    |
| Deduplication          | `--deduplicate`                   | Enable deduplication during extraction                  |

```mermaid
graph TB
    CLI["Command-Line Interface <br> cli.py parse_args()"]
    Utils["CLI utilities <br> cli_utils.py"]
    Examine["examine(args) <br> cli_utils.py:458-565"]
    Core["Extraction Core <br> core.py"]
    Download["Downloading <br> downloads.py"]
    Sitemap["Sitemap <br> sitemaps.py"]
    Feeds["Feed handling <br> feeds.py"]
    Spider["Crawler <br> spider.py"]

    CLI --> Utils --> Examine --> Core
    Examine --> Download
    Examine --> Sitemap
    Examine --> Feeds
    Examine --> Spider
```

### R Interface via Reticulate

Trafilatura is seamlessly usable from R via the `reticulate` package, enabling R users to call Python functions as if they were native:

```r
library(reticulate)
trafilatura <- import("trafilatura")

url <- "https://example.org"
downloaded <- trafilatura$fetch_url(url)
text <- trafilatura$extract(downloaded)

# With parameters:
result <- trafilatura$extract(downloaded, output_format="xml", url=url)
```

This approach enables integration into R workflows with minimal overhead [docs/usage-r.rst]()

**Sources:** [trafilatura/cli.py](), [trafilatura/cli_utils.py](), [trafilatura/__init__.py](), [docs/usage-python.rst](), [docs/usage-cli.rst](), [docs/usage-r.rst]()

---

## Summary

| Feature                | Description                                                   | Key Code Locations                                   |
|------------------------|---------------------------------------------------------------|-----------------------------------------------------|
| Extraction Modes       | Balanced, precision, recall-focused multi-algorithm engine     | [core.py], [baseline.py], [external.py]             |
| Crawling and URL Discovery | Sitemap, feed, and focused crawlers                          | [sitemaps.py], [feeds.py], [spider.py]              |
| Output Format Support  | TXT, Markdown, CSV, JSON, XML, XML-TEI                        | [xml.py], [core.py]                                  |
| Metadata Extraction    | Multi-source, priority-based extraction of title, author, date | [metadata.py], [json_metadata.py]                    |
| Deduplication          | SimHash and LRU caching for removing duplicate content         | [deduplication.py]                                   |
| Language Filtering     | HTML meta and py3langid content-based detection                | [filters.py]                                         |
| Integration Interfaces | Python API, CLI tool, R via reticulate                         | [cli.py], [__init__.py], docs/usage-r.rst           |

This modular design, combined with configurable presets, makes Trafilatura a flexible and high-performance tool for building clean corpora and processing web content at scale.

---

**Sources:**  
[trafilatura/core.py:100-459](), [trafilatura/baseline.py](), [trafilatura/main_extractor.py](), [trafilatura/external.py](),  
[trafilatura/sitemaps.py](), [trafilatura/feeds.py](), [trafilatura/spider.py](),  
[trafilatura/xml.py](), [trafilatura/settings.py](), [trafilatura/metadata.py:357-489](), [trafilatura/json_metadata.py](),  
[trafilatura/deduplication.py](), [trafilatura/filters.py](), [trafilatura/cli.py](), [trafilatura/cli_utils.py](),  
[trafilatura/__init__.py](), [docs/usage-python.rst](), [docs/usage-cli.rst](), [docs/usage-r.rst](), [docs/crawls.rst]()

---

# Page: Core Extraction System

# Core Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



The Core Extraction System constitutes the foundational engine of Trafilatura. Its purpose is to transform raw HTML content into well-structured, cleaned, and formatted extracted text, optionally including metadata and comments. This system implements a robust and configurable pipeline that balances precision and recall in content extraction through a staged cascade architecture.

It manages the entire lifecycle of extraction: from loading and parsing HTML, through tree cleaning and normalization, main content identification, fallback mechanisms, metadata handling, to final output serialization in various formats.

This page provides a high-level overview of the core extraction engine’s design and workflow. More detailed aspects of the main pipeline, HTML processing, and fallback extraction methods are documented in the respective child pages.

- For complete details of the main workflow, see [Main Extraction Pipeline](#2.1).
- For tree cleaning and HTML preparatory processing, see [HTML Processing and Cleaning](#2.2).
- For fallback and default extraction algorithms used when primary extraction yields insufficient content, see [Fallback Extraction Methods](#2.3).

---

## Core Engine Workflow Overview

The extraction process follows a cascade of steps carefully orchestrated for reliability and configurability:

```mermaid
flowchart TD
    rawInput["Raw Input: HTML"] --> load["Load and Parse HTML (`load_html`)"]
    load --> clean["Clean HTML Tree (`tree_cleaning`, `convert_tags`)"]
    clean --> meta["Extract Metadata (`extract_metadata`) (optional)"]
    meta --> extract["Main Content Extraction Cascade (`trafilatura_sequence`)"]
    extract --> fallback["Fallback Extraction (if needed)"]
    fallback --> format["Format Final Content (`determine_returnstring`)"]
    format --> output["Return Output (string or Document)"]
```

1. **Load and Parse HTML**: Accepts various input types—raw HTML string, byte content, or parsed lxml tree—and produces a normalized and reparsed HTML tree. Encoding detection and repair of malformed HTML is performed during this stage.

2. **Tree Cleaning**: Unwanted nodes like ads, navigation, and share buttons are pruned. Elements may be stripped or deleted based on rules and configuration parameters (e.g. preserving tables or images). Tags are converted or normalized for downstream processing.

3. **Metadata Extraction**: Optionally, metadata such as title, author, date, etc, are extracted early for use in filtering or enriching content outputs.

4. **Main Extraction Cascade**: The core content extraction uses a multi-stage cascade:
   - Trafilatura’s own main extractor attempts to find and extract meaningful textual content from the cleaned tree.
   - If configured and needed, external extractors such as Readability (via `readability_lxml`) and JusText act as secondary methods to rescue or improve extraction.
   - For very poor or small extractions, the baseline extraction method is run on the original, uncleaned tree as a fallback.

5. **Output Formatting**: The raw extracted content (and metadata if enabled) is serialized to the chosen output format: plaintext, markdown, JSON, CSV, XML, or XML-TEI. The output strings are normalized for encoding and cleanliness.

This architecture allows Trafilatura to adapt to a wide range of HTML structures and site designs, achieving a balance between precision (avoiding noise and boilerplate) and recall (maximizing content recovered).

Sources: [trafilatura/core.py:100-130](), [trafilatura/core.py:131-347](), [trafilatura/htmlprocessing.py:47-82](), [trafilatura/xpaths.py:60-110]()

---

## Extraction Configuration via `Extractor`

All extraction parameters are encapsulated into the `Extractor` class, a centralized configuration object controlling algorithmic choices and filters. This class supports a modular interface to:

- Choose output format (`txt`, `markdown`, `json`, `xml`, `xmltei`, etc.)
- Select extraction focus mode:
  - **precision**: favor strict filtering to reduce noise
  - **recall**: favor including more content, less filtering
  - **balanced**: default moderation between the two
- Enable/disable extraction of comments, links, formatting, images, tables, and deduplication
- Provide language filters to select content by language
- Set custom thresholds for minimum extracted size, deduplication limits, and others
- Pass URL and source identification for logging and blacklisting

| Configuration Param | Description                                            | Typical Default       |
|---------------------|--------------------------------------------------------|-----------------------|
| `format`            | Output format                                          | `"txt"`               |
| `fast`              | Enable fast heuristics, skip backup recall extraction | `False`               |
| `focus`             | Extraction focus mode: `"precision"`, `"recall"`, or `"balanced"` | `"balanced"`          |
| `comments`          | Whether to extract comments                            | `True`                |
| `formatting`        | Include inline formatting (e.g., markdown)             | `False` unless markdown format |
| `links`             | Preserve links                                         | `False`               |
| `images`            | Preserve images                                       | `False`               |
| `tables`            | Preserve tables                                       | `True`                |
| `dedup`             | Perform deduplication checks                           | `False`               |
| `lang`              | Target language for filtered extraction               | `None`                |

The class loads default values from the included `settings.cfg` file but allows for overriding with user configs or function parameters.

Sources: [trafilatura/settings.py:69-187](), [trafilatura/core.py:131-191]()

---

## Main Extraction Cascade Architecture

The centerpiece of Trafilatura’s system is the cascade implemented in `trafilatura_sequence()`. This function attempts extraction in staged passes:

```mermaid
flowchart TD
    cleanedTree["Cleaned Tree"]
    cleanedTree --> mainExt["Trafilatura Main Extractor (`extract_content`)"]
    mainExt -->|extraction| checkExt["Compare External Extractors (`compare_extraction`)"]
    checkExt --> decision{"Extraction Length Suitable?"}
    decision -->|Yes| done["Extraction Result"]
    decision -->|No| baseline["Baseline Extraction (`baseline`) On Original Tree"]
    baseline --> done
```

- Stage 1 uses the primary extractor based on internal heuristics, content scoring, and pruning. 
- Stage 2, optionally, tries external algorithms such as Readability and JusText to check if they provide better extractions.
- Stage 3 acts as a fallback: if the extracted text is too short and the extraction mode is not `"precision"`, it runs a baseline method on the uncleaned original tree to rescue additional content.

This staged logic improves robustness, allowing Trafilatura to handle a diverse spectrum of web pages with varying cleanliness and structure.

The cascade also implements a recall escalation retry for short extractions by rerunning the early stages in recall mode, increasing coverage for complex or unusual pages.

Sources: [trafilatura/core.py:102-128](), [trafilatura/core.py:165-190](), [trafilatura/main_extractor.py:1-1026]()

---

## HTML Processing and Tree Cleaning

Before extraction, raw input HTML is processed to prepare a clean and consistent document tree:

```mermaid
flowchart TD
    rawTree["Raw HTML Tree"]
    rawTree --> cleaning["Tree Cleaning (`tree_cleaning`)"]
    cleaning --> pruning["Prune Empty and Unwanted Elements (`prune_html`)"]
    pruning --> conversion["Convert Tags and Repair Tree (`convert_tags`)"]
    conversion --> cleanTree["Cleaned and Converted HTML Tree"]
```

The cleaning step removes elements unlikely to contain main content, such as:

- Social media sharing buttons
- Navigation panels
- Newsletters and cookie notices
- Advertisements and paywalls

These node removals are controlled by XPath expressions and manual lists customizable via settings.

Pruning removes empty elements or those that fail heuristics such as the link-density test, which detects link farms and boilerplate sidebars.

Tag conversion consolidates styling tags to standard `<hi rend='#b'>`-style markup for structured formatting preservation.

This preprocessing stage reduces noise and normalizes input for the subsequent content extraction cascade.

Sources: [trafilatura/htmlprocessing.py:47-82](), [trafilatura/htmlprocessing.py:190-283](), [trafilatura/xpaths.py:150-160]()

---

## Fallback and External Extraction

When Trafilatura’s main extractor produces too small or unsatisfactory output, fallback methods activate:

- The external extraction method `compare_extraction()` evaluates extraction candidates from:
  - Trafilatura’s main extractor
  - The Readability algorithm (via `readability_lxml`)
  - JusText fallback extraction
- It compares output lengths and structural clues to select the best candidate.
- When these external methods fail or are insufficient, the fallback baseline extractor attempts extraction on the raw, uncleaned document.

For challenging pages, this multi-algorithm fallback rescue system improves recall at the cost of some precision.

```mermaid
flowchart TD
    mainExt["Main Extractor Output"]
    externalCompare["External extractors (Readability, JusText)"]
    baselineFallback["Baseline extractor on raw HTML"]
    
    mainExt --> externalCompare
    externalCompare --> baselineFallback
    baselineFallback --> final["Best extraction output"]
```

Additionally, a forum thread detector recognizes pages where comments are primary content, which alters comment pruning behavior accordingly.

Sources: [trafilatura/external.py:35-122](), [trafilatura/core.py:135-156](), [trafilatura/core.py:102-131]()

---

## Output Serialization and Formatting

Once extracted, the system converts the content and metadata into the user-specified output format:

| Output Format | Serialization Method          | Notes                              |
|---------------|------------------------------|----------------------------------|
| `txt`/`markdown` | `xmltotxt()` with optional Markdown syntax | Plain or formatted text output |
| `json`        | `build_json_output()`           | JSON with content and metadata   |
| `csv`         | `xmltocsv()`                   | Tabular with selected fields     |
| `html`        | `build_html_output()`           | Simplified HTML                   |
| `xml`         | `build_xml_output()`            | XML including metadata and body  |
| `xmltei`      | `build_tei_output()`            | TEI-XML format with optional validation |

Metadata (title, author, date, etc.) may be prepended as YAML front-matter in text formats or embedded in XML/JSON outputs.

Final Unicode normalization (default NFC) ensures consistent encoding.

```mermaid
flowchart LR
    document["Document with body and metadata"]
    document --> serializer{"Format choice? (Extractor.format)"}
    serializer -->|txt/markdown| textOut["Text output with formatting"]
    serializer -->|json| jsonOut["JSON output"]
    serializer -->|csv| csvOut["CSV output"]
    serializer -->|html| htmlOut["HTML output"]
    serializer -->|xml| xmlOut["XML output"]
    serializer -->|xmltei| teiOut["XML-TEI output"]
    outputs --> normalize["Unicode normalization"]
    normalize --> finalOut["Ready output string"]
```

Sources: [trafilatura/core.py:75-133](), [trafilatura/xml.py:154-210]()

---

## Linking Terminology with Code Entities

### Cascade Architecture: Natural Language to Code Links

```mermaid
graph LR
    LoadHTML["Load HTML - `load_html()` (utils.py)"]
    CleanTree["Tree Cleaning - `tree_cleaning()` (htmlprocessing.py)"]
    ConvertTags["Tag Conversion - `convert_tags()` (htmlprocessing.py)"]
    ExtractMain["Main Extractor - `extract_content()` (main_extractor.py)"]
    CompareExt["Compare Extraction - `compare_extraction()` (external.py)"]
    BaselineExtract["Baseline Extraction - `baseline()` (baseline.py)"]
    FormatOut["Output Formatting - `determine_returnstring()` (core.py)"]

    LoadHTML --> CleanTree --> ConvertTags --> ExtractMain --> CompareExt --> BaselineExtract --> FormatOut
```

### Trafilatura `core.py` Extraction Interface Flow

```mermaid
graph TD
    Extract["`extract()` (core.py:350-443)"]
    BareExtract["`bare_extraction()` (core.py:131-347)"]
    ExtractMeta["`extract_with_metadata()` (core.py:446-529)"]
    Sequence["`trafilatura_sequence()` (core.py:102-128)"]
    DetermineReturn["`determine_returnstring()` (core.py:78-133)"]

    Extract --> BareExtract
    ExtractMeta --> BareExtract
    BareExtract --> Sequence
    Sequence --> DetermineReturn
```

---

## Summary

The Core Extraction System is the robust engine at the heart of Trafilatura, designed for reliable extraction of the main textual content from diverse HTML documents. Its multi-stage cascade architecture effectively blends its own heuristics with external rescues and fallbacks to maximize content recovery while filtering noise.

Configurability via the `Extractor` class allows fine-tuning to favor precision, recall, or a balanced approach, controlling inclusion of comments, formatting, media, and language filtering.

The modular cleaning and processing pipeline prepares the document tree for extraction, ensuring input complexity is handled with systematic pruning and normalization steps.

Finally, flexible output formatting supports various serialization needs, from plain text to rich XML-TEI documents.

For detailed technical coverage, consult these child pages:

- [Main Extraction Pipeline](#2.1)
- [HTML Processing and Cleaning](#2.2)
- [Fallback Extraction Methods](#2.3)

---

**Sources:**  
- [trafilatura/core.py:1-190,131-347,350-443,446-529]()  
- [trafilatura/htmlprocessing.py:40-82]()  
- [trafilatura/xpaths.py:60-115]()  
- [trafilatura/settings.py:69-187]()  
- [trafilatura/main_extractor.py:1-1026]()  
- [trafilatura/external.py:30-122]()  
- [trafilatura/utils.py:220-263]()  
- [trafilatura/xml.py:154-210]()

---

# Page: Main Extraction Pipeline

# Main Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/corefunctions.rst](docs/corefunctions.rst)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



The Main Extraction Pipeline is the core processing system of Trafilatura that transforms raw HTML into structured text and metadata. This wiki page details the primary extraction workflow, beginning with HTML loading/parsing, proceeding through content identification and extraction stages, and concluding with output serialization. Key functions such as `extract()`, `bare_extraction()`, and `extract_with_metadata()` are explained, as well as internal helpers like `trafilatura_sequence()`. Concepts of the four-stage cascade, BODY_XPATH patterns, wild text recovery, and final formatting are covered in technical detail.

For complementary documentation of related topics, see the child pages on [HTML Processing and Cleaning (2.2)](#) and [Fallback Extraction Methods (2.3)](#).

---

## Pipeline Overview

The main extraction pipeline operates by transforming HTML input into a structured content representation. The process is implemented mainly in the `trafilatura/core.py` module, leveraging helper modules such as `main_extractor.py` and `external.py`. The pipeline balances precision and recall through several cascading fallback mechanisms.

### High-level Pipeline Flow and Data Entities

```mermaid
flowchart TB
    Input["Input\n(HTML string/bytes/tree)"] --> load_html["load_html()\nutils.py:221-263"]
    load_html --> bare_extraction["bare_extraction()\ncore.py:131-348"]
    
    bare_extraction --> check_lang["check_html_lang()\nQuick language check"]
    check_lang -->|"lang mismatch"| Return1["return None"]
    check_lang -->|"pass"| extract_metadata_opt{"with_metadata?"}
    
    extract_metadata_opt -->|"Yes"| extract_metadata["extract_metadata()\nmetadata.py"]
    extract_metadata --> check_blacklist{"URL in\nurl_blacklist?"}
    check_blacklist -->|"Yes"| Return2["return None"]
    check_blacklist -->|"No"| check_required{"only_with_metadata\n&& missing date/title/url?"}
    
    extract_metadata_opt -->|"No"| prune_xpath
    check_required -->|"Yes"| Return3["return None"]
    check_required -->|"No"| prune_xpath
    
    prune_xpath["prune_unwanted_nodes()\nif prune_xpath specified"] --> tree_cleaning["tree_cleaning()\nhtmlprocessing.py:50-82"]
    tree_cleaning --> convert_tags["convert_tags()\nhtmlprocessing.py:387-423"]
    
    convert_tags --> extract_comments_opt{"options.comments?"}
    extract_comments_opt -->|"Yes"| extract_comments["extract_comments()\nmain_extractor.py:676-707"]
    extract_comments_opt -->|"No"| trafilatura_sequence
    extract_comments --> trafilatura_sequence
    
    trafilatura_sequence["trafilatura_sequence()\ncore.py:102-128"] --> check_tree_size{"tree size >\nmax_tree_size?"}
    check_tree_size -->|"Yes"| Return4["return None"]
    check_tree_size -->|"No"| check_size{"len_text >\nmin_output_size?"}
    
    check_size -->|"No"| Return5["return None"]
    check_size -->|"Yes"| duplicate_test_opt{"dedup enabled?"}
    duplicate_test_opt -->|"Yes"| duplicate_test["duplicate_test()\ndeduplication.py"]
    duplicate_test -->|"duplicate"| Return6["return None"]
    duplicate_test -->|"unique"| language_filter_opt
    duplicate_test_opt -->|"No"| language_filter_opt
    
    language_filter_opt{"target_language\nspecified?"} -->|"Yes"| language_filter["language_filter()\nutils.py:428-442"]
    language_filter -->|"wrong language"| Return7["return None"]
    language_filter -->|"pass"| build_document
    language_filter_opt -->|"No"| build_document
    
    build_document["Build Document object\nwith body + metadata"] --> Success["return Document"]
```

This pipeline first loads the HTML and creates a parsed tree, performs language checks, optionally extracts metadata, cleans and converts tags, extracts comments if enabled, then runs the main extraction cascade through `trafilatura_sequence()`. This cascade identifies the main content and may apply fallbacks if needed. After extraction, size and deduplication filters are applied, followed by target language filtering. The final `Document` object contains structured XML elements and metadata.

Sources: [trafilatura/core.py:102-128](), [trafilatura/core.py:131-348](), [trafilatura/utils.py:221-263](), [trafilatura/htmlprocessing.py:50-82]()

---

## Entry Points and API

Extraction is exposed via several public functions that differ primarily in their returned data type and metadata inclusion.

### Function Call Hierarchy

```mermaid
flowchart TB
    subgraph "Public API"
        extract["extract()\ncore.py:351-444\nReturns: Optional[str]"]
        extract_with_metadata["extract_with_metadata()\ncore.py:447-530\nReturns: Optional[Document]"]
    end
    
    subgraph "Internal API"
        _internal_extraction["_internal_extraction()\ncore.py:553-636\nReturns: Optional[Document]"]
        bare_extraction["bare_extraction()\ncore.py:131-348\nReturns: Optional[Document]"]
    end
    
    extract --> _internal_extraction
    extract_with_metadata --> _internal_extraction
    _internal_extraction --> bare_extraction
    
    bare_extraction --> document["Document object\nwith body, metadata"]
    _internal_extraction --> add_fingerprint["Add fingerprint\nif format != 'python'"]
    add_fingerprint --> determine_returnstring["determine_returnstring()\ncore.py:44-99"]
    determine_returnstring --> formatted_doc["Document with\nformatted text"]
    
    extract --> extract_text["Extract .text field\nfrom Document"]
    extract_text --> return_str["return Optional[str]"]
    extract_with_metadata --> return_doc["return Optional[Document]"]
```

### API Function Details

| Function                | Signature & Location                  | Return Type          | Description                                                |
|-------------------------|------------------------------------|---------------------|------------------------------------------------------------|
| `extract()`             | `extract(filecontent, url=None, ..., output_format='txt')` [core.py:351-444] | Optional[str]       | Extracts main text as a formatted string.                   |
| `extract_with_metadata()`| `extract_with_metadata(filecontent, ...)` [core.py:447-530]       | Optional[Document]  | Returns `Document` with text body plus metadata.            |
| `bare_extraction()`     | `bare_extraction(filecontent, ..., output_format='python')` [core.py:131-348] | Optional[Document]  | Returns raw `Document` object after extraction.             |
| `_internal_extraction()`| Internal wrapper called by above [core.py:553-636]               | Optional[Document]  | Wraps `bare_extraction()`, adds fingerprint and formatting. |

- `extract()` is a high-level convenience that returns simple strings.
- `extract_with_metadata()` supplies richer Document objects including date, URL, etc.
- Internally, `_internal_extraction()` handles fingerprint calculation and decides output format.
- `bare_extraction()` is the core raw content extractor returning XML trees and metadata.

Sources: [trafilatura/core.py:131-636]()

---

## Detailed Pipeline Stages

### Stage 1: HTML Loading and Parsing

Input (bytes, string, or tree) is normalized to an `HtmlElement` tree using `load_html()`.

```python
tree = load_html(filecontent)
```

It involves:
- Encoding detection and decoding with fallback [utils.py:221-263]()
- Repairing faulty HTML, removing illegal XML chars
- Parsing using lxml HTMLParser (configured to remove comments and processing instructions)

If loading fails, extraction terminates early.

Sources: [trafilatura/utils.py:221-263](), [trafilatura/core.py:224-227]()

---

### Stage 2: Tree Cleaning

The parsed tree undergoes pruning via `tree_cleaning()` which removes unwanted tags and elements:

```python
cleaned_tree = tree_cleaning(copy(tree), options)
```

- Removes scripts, forms, ads, footers, social media, newsletters, and other boilerplate
- Strips unwanted tags (`strip_tags`)
- Deletes empty elements based on pruning strategy
- Preserves certain elements like `<img>` if `options.images=True`

This stage ensures minimal noise before extraction and varies by extraction focus (precision/recall/balanced).

Sources: [trafilatura/htmlprocessing.py:50-82](), [trafilatura/core.py:268-273]()

---

### Stage 3: Metadata Extraction (Optional)

If requested, metadata is collected with `extract_metadata()`:

```python
document = extract_metadata(tree, options.url, options.date_params, options.fast, options.author_blacklist)
```

This extracts structured info such as:
- Title
- Author(s)
- Publication date (normalized ISO format)
- URL and hostname
- Description, categories, and tags

Metadata extraction supports blacklists and fallback parameters.

Sources: [trafilatura/core.py:237-259]()

---

### Stage 4: HTML Tag Conversion

After cleaning, tags are converted to a normalized intermediate representation using `convert_tags()`:

```python
cleaned_tree = convert_tags(cleaned_tree, options, options.url or document.url)
```

- Converts HTML tags like `<b>`, `<i>`, `<a>`, `<img>`, `<p>`, `<table>`, `<quote>` into a simplified XML schema used by Trafilatura
- Normalizes URLs and image source attributes with `urljoin`
- Converts links to `<ref>` with `target` attributes
- Simplifies formatting tags to `<hi>` elements with rend attributes
- Adjusts for comments preservation if enabled

This step greatly simplifies extraction logic via uniform element handling.

Sources: [trafilatura/htmlprocessing.py:393-429](), [trafilatura/core.py:273-276]()

---

### Stage 5: Content Extraction

The core extraction logic is implemented by `trafilatura_sequence()`. It invokes `extract_content()` and manages fallbacks:

```python
postbody, temp_text, len_text = trafilatura_sequence(cleaned_tree, tree_backup, options)
```

#### Internal Cascade of `trafilatura_sequence`

```mermaid
flowchart TB
    Start["trafilatura_sequence()\ncore.py:102-128"] --> extract_content["extract_content(cleaned_tree, options)\nmain_extractor.py:639-659"]
    extract_content --> check_fast{"options.fast?"}
    check_fast -->|"False"| compare_extraction["compare_extraction(cleaned_tree, raw_tree, body, text, len_text, options)\nexternal.py:45-108"]
    compare_extraction --> try_readability["try_readability(raw_tree)"]
    compare_extraction --> choose_best["Select best extraction result"]
    choose_best --> check_justext{"Still insufficient extraction?"}
    check_justext -->|"Yes"| justext_rescue["justext_rescue(cleaned_tree, options)\nexternal.py:167-181"]
    check_justext -->|"No"| proceed
    
    check_fast -->|"True"| baseline_check{"len_text < min_extracted_size & focus != 'precision'?"}
    baseline_check -->|"Yes"| baseline_extraction["baseline(deepcopy(tree_backup))\nbaseline.py: line range"]
    baseline_check -->|"No"| proceed
    
    proceed --> Return["Return final (postbody, temp_text, len_text)"]
```

- `extract_content()` uses multiple XPath expressions (BODY_XPATH) to locate candidate main content nodes.
- Evaluates tree and text length to decide fallback needs.
- Integrates with external algorithms: Readability and JusText rescue.
- Baseline extraction is a last resort fallback on the original dirty HTML.
- Each fallback is chosen with heuristics balancing recall and quality.

Sources: [trafilatura/core.py:102-128](), [trafilatura/main_extractor.py:639-659](), [trafilatura/external.py:45-108]()

---

### Stage 6: Fallback Mechanisms

Fallback is triggered if extracted content is too short or unsatisfactory.

- **Baseline extraction** (`baseline()`) on original HTML if length below threshold and focus is not precision.
- **Readability** fallback offers generic extraction.
- **JusText** fallback particularly rescues from rich-boilerplate or commentary-heavy pages.

These attempts ensure balanced extraction coverage across diverse page types.

Sources: [trafilatura/core.py:101-128]()

---

### Stage 7: Output Formatting and Serialization

The function `determine_returnstring()` handles conversion of the internal Document representation (XML tree) to the user's desired output format:

```python
returnstring = determine_returnstring(document, options)
```

#### Serialization Decision Tree

```mermaid
flowchart TB
    start["determine_returnstring(document, options)"] --> check_format{"options.format"}
    
    check_format -->|#"xml" or "xmltei"| xml_cleanup["Remove empty elements & clean XML"]
    xml_cleanup --> build_xml["build_xml_output() or build_tei_output()"]
    build_xml --> sanitize["sanitize_tree()"]
    sanitize --> reparse["Reparse for control parsing"]
    reparse --> check_validation["Options.tei_validation?"]
    check_validation -->|"Yes"| validate["validate_tei()"]
    validate --> tostring_xml["Serialize XML to string"]
    check_validation -->|"No"| tostring_xml

    check_format -->|#"csv"| csv_output["xmltocsv(document)"]
    csv_output --> normalize

    check_format -->|#"json"| json_output["build_json_output(document)"]
    json_output --> normalize

    check_format -->|#"html"| html_output["build_html_output(document)"]
    html_output --> normalize

    check_format -->|#"txt" or "markdown"| metadata_header{"With metadata?"}
    metadata_header -->|"Yes"| add_frontmatter["Add YAML frontmatter"]
    metadata_header -->|"No"| plain_text
    add_frontmatter --> convert_to_text["xmltotxt(document.body)"]
    plain_text --> convert_to_text
    
    convert_to_text --> add_comments{"Include comments body?"}
    add_comments -->|"Yes"| append_comments
    add_comments -->|"No"| normalize

    append_comments --> normalize["normalize_unicode()"]
    tostring_xml --> normalize

    normalize --> return_output["Return formatted string"]
```

Supported formats and highlights:

- `txt`/`markdown`: Converts XML body to plaintext with optional Markdown formatting and frontmatter metadata.
- `xml`: Outputs XML format with `<doc>` root element including body and comments.
- `xmltei`: Outputs TEI-XML standard with schema validation option.
- `json`: Outputs JSON-serialized dictionary of document fields.
- `csv`: Tab-separated values compatible with CSV tools.
- `html`: Outputs HTML representation with metadata in header.

Unicode normalization ensures consistent output encoding.

Sources: [trafilatura/core.py:44-99](), [trafilatura/xml.py:116-177](), [trafilatura/xml.py:379-415]()

---

## Extraction Options and Configuration

Extraction behavior is configured via an `Extractor` instance representing all options.

### Extractor Class Structure

```mermaid
classDiagram
    class Extractor {
        +Config config
        +str format
        +bool fast
        +str focus
        +bool comments
        +bool formatting
        +bool links
        +bool images
        +bool tables
        +bool dedup
        +Optional[str] lang
        +Optional[str] url
        +bool with_metadata
        +bool only_with_metadata
        +bool tei_validation
        +Set[str] author_blacklist
        +Set[str] url_blacklist
        +Optional[Dict] date_params
        +int min_extracted_size
        +int min_output_size
        +int min_extracted_comm_size
        +int min_output_comm_size
        +Optional[int] max_tree_size
        +str source
    }
    
    class Config {
        +sections
        +get()
        +getint()
        +getboolean()
    }
    
    Extractor --> Config
```

### Key Configuration Parameters

| Parameter               | Type           | Default      | Purpose                                                   | Set via Function Args or Config |
|-------------------------|----------------|--------------|-----------------------------------------------------------|---------------------------------|
| `format`                | str            | `"txt"`      | Output format: txt, xml, xmltei, json, csv, html, markdown | Function arg                    |
| `fast`                  | bool           | `False`      | Skip fallback with external extractors                     | Function arg                    |
| `focus`                 | str            | `"balanced"` | Extraction strategy: `"precision"`, `"recall"`, or `"balanced"` | Function arg                |
| `comments`              | bool           | `True`       | Extract comments blocks                                   | Function arg                    |
| `formatting`            | Optional[bool] | Varies       | Preserve formatting like bold, italics                    | Function arg                    |
| `links`                 | bool           | `False`      | Preserve hyperlinks with targets                           | Function arg                    |
| `images`                | bool           | `False`      | Extract image elements                                     | Function arg                    |
| `tables`                | bool           | `True`       | Include table elements in extraction                       | Function arg                    |
| `dedup`                 | bool           | `False`      | Enable content deduplication                               | Function arg                    |
| `lang`                  | Optional[str]  | `None`       | Target language ISO code for filtering                     | Function arg                    |
| `with_metadata`         | bool           | `False`      | Extract metadata                                           | Function arg                    |
| `only_with_metadata`    | bool           | `False`      | Return only if date, title, and URL metadata present      | Function arg                    |
| `tei_validation`        | bool           | `False`      | Enable XML-TEI schema validation                           | Function arg                    |
| `author_blacklist`      | Set[str]       | `set()`      | Filter out contents by blacklisted author names           | Function arg                    |
| `url_blacklist`         | Set[str]       | `set()`      | Filter out contents by blacklisted URLs                    | Function arg                    |
| `date_params`           | Optional[dict] | `None`       | Parameters for date extraction                             | Function arg                    |
| `min_extracted_size`    | int            | `200`        | Minimum text length to accept fallback extraction         | Config file                    |
| `min_output_size`       | int            | `10`         | Minimum length to accept output                            | Config file                    |
| `max_tree_size`         | Optional[int]  | `None`       | Maximum size of processed tree before aborting            | Config file                    |

An `Extractor` instance is created automatically when calling extraction functions if not provided explicitly.

Sources: [trafilatura/core.py:201-221](), [trafilatura/core.py:585-606](), [trafilatura/settings.py:63-173]()

---

## Content Extraction Process Detail

The main text extraction algorithm resides in the `extract_content()` function.

### extract_content() Pipeline

```mermaid
flowchart TB
    Start["extract_content(cleaned_tree, options)"] --> _extract["_extract(tree, options)\nmain_extractor.py:586-636"]
    
    _extract --> init_tags["Initialize potential_tags\nfrom TAG_CATALOG + options"]
    init_tags --> init_body["result_body = Element('body')"]
    
    init_body --> iterate["Iterate BODY_XPATH\nexpressions"]
    iterate --> find_subtree{"Find matching\nsubtree?"}
    find_subtree -->|"No match"| iterate
    find_subtree -->|"Match found"| prune["prune_unwanted_sections()\nmain_extractor.py:552-583"]
    
    prune --> check_empty{"len(subtree) == 0?"}
    check_empty -->|"Yes"| iterate
    check_empty -->|"No"| check_paragraphs{"Has p//text()?"}
    
    check_paragraphs -->|"Insufficient"| add_div["Add 'div' to potential_tags"]
    check_paragraphs -->|"Sufficient"| process_elements
    add_div --> process_elements
    
    process_elements["Process all elements\nvia handle_textelem()"] --> build_body["Extend result_body\nwith processed elements"]
    build_body --> remove_trailing["Remove trailing\nhead/ref elements"]
    
    remove_trailing --> check_result{"len(result_body) > 1?"}
    check_result -->|"Yes"| done["Break iteration"]
    check_result -->|"No"| iterate
    
    done --> check_length{"Content length\nsufficient?"}
    check_length -->|"No"| recover["recover_wild_text()\nmain_extractor.py:528-549"]
    check_length -->|"Yes"| cleanup
    recover --> cleanup
    
    cleanup["strip_elements(result_body, 'done')\nstrip_tags(result_body, 'div')"] --> Return["return result_body,\ntemp_text, len(temp_text)"]
```

- The function tries multiple candidate content subtrees through BODY_XPATH queries.
- Each candidate is pruned of unwanted elements.
- Checks that the subtree contains paragraphs and text before processing.
- Elements are processed via `handle_textelem()` handlers.
- Trailing formatting elements are removed.
- If no candidate meets length thresholds, wild text (the whole body or backup) is used as fallback.
- Returns XML `<body>` element, the extracted text string, and text length.

Sources: [trafilatura/main_extractor.py:639-659](), [trafilatura/main_extractor.py:586-636]()

---

### Element Handler Dispatch in `handle_textelem()`

Each element within the candidate subtree is dispatched to specialized handlers based on tag:

| Handler Function     | Element Tags                              | Description                                          |
|----------------------|-----------------------------------------|-----------------------------------------------------|
| `handle_lists()`      | `list`, `item`                          | Recursive processing of lists                        |
| `handle_quotes()`     | `code`, `quote`                        | Handles blockquote and code elements                 |
| `handle_titles()`     | `head`                                 | Extracts headings and titles                         |
| `handle_paragraphs()` | `p`                                    | Handles paragraphs with inline text                  |
| `handle_formatting()` | `hi`, `ref`, `span`                    | Inline text formatting and hyperlinks                |
| `handle_table()`      | `table`                                | Extracts tabular data                                |
| `handle_image()`      | `graphic`                              | Processes images                                    |
| `handle_other_elements()` | Others                             | Fall-back for miscellaneous elements                 |

Handlers mark processed elements by renaming tag to `"done"` to avoid reprocessing.

Sources: [trafilatura/main_extractor.py:498-525](), [trafilatura/main_extractor.py:44-495]()

---

## Document Structure

The extractors return a `Document` object that holds both the extracted XML body and metadata.

```mermaid
classDiagram
    class Document {
        <<dataclass>>
        +Optional[str] title
        +Optional[str] author
        +Optional[str] url
        +Optional[str] hostname
        +Optional[str] description
        +Optional[str] sitename
        +Optional[str] date
        +Optional[List[str]] categories
        +Optional[List[str]] tags
        +Optional[str] fingerprint
        +Optional[str] id
        +Optional[str] license
        +Optional[_Element] body
        +Optional[_Element] commentsbody
        +Optional[str] raw_text
        +Optional[str] text
        +Optional[str] language
        +Optional[str] image
        +Optional[str] pagetype
        +Optional[str] filedate
        +as_dict() Dict
    }
```

### Description of Key Fields

| Field                | Type         | Population Source                | Description                              |
|----------------------|--------------|--------------------------------|------------------------------------------|
| `title`              | Optional[str]| `extract_metadata()`            | Article/page title                       |
| `author`             | Optional[str]| `extract_metadata()`            | Author or authors                       |
| `date`               | Optional[str]| `extract_metadata()` (htmldate)| Publication date in ISO 8601 format     |
| `url`                | Optional[str]| User or extracted metadata      | Canonical URL                           |
| `hostname`           | Optional[str)| `extract_metadata()`            | Site hostname                          |
| `description`        | Optional[str)| `extract_metadata()`            | Meta description                       |
| `categories`, `tags` | Optional[List[str]] | `extract_metadata()`      | Content classification                 |
| `fingerprint`        | Optional[str)| Calculated via SimHash           | Deduplication fingerprint              |
| `body`               | Optional[_Element] | `extract_content()`          | Extracted main content as XML tree     |
| `commentsbody`       | Optional[_Element] | `extract_comments()`          | Comment content as XML                  |
| `raw_text`           | Optional[str)| `bare_extraction()` raw text    | Raw text content without formatting    |
| `text`               | Optional[str)| `determine_returnstring()`      | Formatted output string                 |

The object allows serialization to multiple output formats, metadata inclusion, and filtering.

Sources: [trafilatura/settings.py:207-303](), [trafilatura/core.py:237-346]()

---

## Performance and Quality Tuning

### Extraction Strategy Parameters

Extraction modes can be configured for speed or completeness:

| Parameter         | Effect                                                                                  | Location               |
|-------------------|-----------------------------------------------------------------------------------------|------------------------|
| `fast`            | Skips expensive fallback comparisons (Readability, JusText)                           | [core.py:113-121]()    |
| `focus`           | Controls pruning and fallback behavior: `"precision"` (strict), `"balanced"`, `"recall"` (lenient) | [main_extractor.py:554-583]() |
| `min_extracted_size` | Threshold text length to trigger fallback or accept extraction                        | [core.py:124]()       |
| `min_output_size`  | Minimum length accepted for final output                                              | [core.py:308]()       |

### Behavior Differences by Focus

- **Precision Mode**: More aggressive pruning; disables baseline fallback; stricter link density tests; removes trailing titles.

- **Recall Mode**: Less pruning; adds `"div"` and `"lb"` tags to potential tags; allows list extraction inside table cells; keeps backup tree if pruning removes content; bypasses some fallback if content sufficient.

- **Balanced Mode**: Medium pruning and fallback strategy (default).

### Speed vs. Quality Tradeoff

```mermaid
flowchart LR
    A["Fast Extraction\nfast=True, focus='precision'"] --> B["Medium Speed\nfast=False, focus='balanced'"]
    B --> C["Thorough Extraction\nfast=False, focus='recall'"]
    
    A -.->|"Faster"| ProcessingSpeed["Processing Speed"]
    C -.->|"Slower"| ProcessingSpeed
    
    A -.->|"Less"| ContentRecall["Content Recall"]
    C -.->|"More"| ContentRecall
    
    A -.->|"Higher"| ContentPrecision["Content Precision"]
    C -.->|"Lower"| ContentPrecision
```

Benchmarks indicate `fast=True, focus='precision'` is ~2-3x faster but slightly lower recall compared to slower recall mode.

Sources: [trafilatura/core.py:113-126](), [trafilatura/main_extractor.py:552-583](), [trafilatura/external.py:45-108]()

---

## Summary

The Main Extraction Pipeline of Trafilatura orchestrates a sophisticated multi-stage approach starting from raw HTML loading, cleaning, and metadata extraction, through multiple content identification passes using XPath patterns (BODY_XPATH), pruning unwanted markup, and leveraging fallback extraction methods where needed. It balances performance with extraction fidelity via configurable modes (`precision`, `balanced`, `recall`) and fallback cascading.

Final output serialization into various formats is flexibly handled by `determine_returnstring()`. The pipeline's modular design enables extension or substitution at multiple points, without reliance on external databases.

---

# Appendix: BODY_XPATH Element Patterns

The stages in extraction rely on XPath expressions defined in `BODY_XPATH`, a prioritized list of XPath queries matching typical main content containers in HTML pages.

They match elements such as:

- `<article>`, `<div>`, `<main>`, or `<section>` tags with classes or ids like:
  - `article-content`, `post-body`, `body-text`
  - `story-body`, `main-column`
  - `content-main`, `content-body`
  - `main` or elements with role=`main`

The first matching subtree with sufficient content is selected as candidate for detailed extraction.

These patterns come from `trafilatura/xpaths.py`, lines 62-107.

Sources: [trafilatura/xpaths.py:62-107]()

---

# Appendix: Wild Text Recovery

When the extractor finds insufficient content via the main BODY_XPATH queries, the `recover_wild_text()` function attempts to extract content from the raw tree by:

- Extracting paragraphs `<p>` from the entire `<body>`
- Combining and cleaning text nodes
- Filtering short or empty paragraphs away

This helps in pathological cases or pages with unconventional markup.

---

# References and Sources

- Core extraction logic: `trafilatura/core.py` [lines 1-350]()
- Extraction entry points: `trafilatura/core.py` [lines 351-636]()
- Tag conversions & cleaning: `trafilatura/htmlprocessing.py` [lines 47-82, 388-429]()
- Main extractor element handling: `trafilatura/main_extractor.py` [lines 498-659]()
- External fallback algorithms: `trafilatura/external.py` [lines 35-121]()
- Output serialization: `trafilatura/core.py` [lines 44-132](), `trafilatura/xml.py` [lines 116-177, 379-415]()
- Configuration and Extractor class: `trafilatura/settings.py` [lines 70-173]()
- XPath patterns: `trafilatura/xpaths.py` [lines 62-107]()

This completes the full technical documentation on the Main Extraction Pipeline for Trafilatura.

---

# Page: HTML Processing and Cleaning

# HTML Processing and Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



## Overview

This section documents the procedures and code entities responsible for preparing HTML content for extraction in Trafilatura. The HTML processing and cleaning pipeline involves tree pruning, tag normalization, removal of boilerplate content, link density heuristics, URL fixing, sanitization, and conversion of HTML to a simplified internal XML representation suitable for precise text extraction.

Key responsibilities include:

- Removing unwanted HTML tags and elements (ads, scripts, navigation, comments, etc.) from the document tree.
- Converting heterogeneous HTML markup into a stable XML-like format (e.g., `<b>` → `<hi rend="#b">`, `<a>` → `<ref>`).
- Applying heuristic link density tests to identify and remove navigation or link farm sections.
- Fixing relative URLs to absolute forms within `<a>` elements.
- Sanitizing text content and the tree to ensure correctness and XML validity.

This HTML processing pipeline occurs prior to the main content extraction core functionality. It is invoked primarily through the `tree_cleaning()` and `convert_tags()` functions, both defined in the `htmlprocessing.py` module, and is integrated early in the main extraction flow in `core.py`.

---

## Core Module: `htmlprocessing.py`

This module encapsulates the main cleaning and content tree transformation logic. Important exported functions and constants are:

| Function / Variable            | Purpose |
|-------------------------------|---------|
| `tree_cleaning(tree, options)` | Removes nodes based on configurable tag lists and conditional logic |
| `prune_html(tree, focus)`      | Removes empty or trivial elements post-cleaning for efficiency |
| `prune_unwanted_nodes(tree, nodelist, with_backup)` | Removes subtrees matching configured XPath expressions; optionally preserves backup to prevent over-pruning |
| `convert_tags(tree, options, url)` | Transforms HTML tags into normalized XML tags suitable for extraction |
| `handle_textnode(elem, options, comments_fix, preserve_spaces)` | Processes text nodes with trimming, dedup checks, and filtering |
| `process_node(elem, options)` | Simplified text node processing for certain subtree nodes |
| `delete_by_link_density(subtree, tagname, backtracking, favor_precision)` | Removes elements rich in links which are likely boilerplate sections |
| `link_density_test(element, text, favor_precision)` | Checks if element link text forms an excessive fraction of total text, marking link farms |

---

## Integration in Extraction Pipeline

The HTML processing and cleaning steps integrate into the extraction pipeline as follows (simplified from `bare_extraction()` in `core.py`):

```mermaid
graph TB
    BE["bare_extraction()"] --> LH["load_html(filecontent)"]
    LH --> Tree["HtmlElement Tree"]
    Tree --> Clean["tree_cleaning(tree, options)"]
    Clean --> Backup["copy(cleaned_tree)"]
    Clean --> Conv["convert_tags(cleaned_tree, options, url)"]
    Conv --> Extract["extract_content()"]
    Extract --> Result["document body, text, length"]
```

- `tree_cleaning()` is responsible for pruning unwanted nodes using preconfigured lists (`MANUALLY_CLEANED`, `MANUALLY_STRIPPED` etc.) and conditions like presence of tables or images.
- A backup copy is created to allow fallback if needed.
- `convert_tags()` normalizes tags and converts links and formatting.
- The cleaned and converted tree is then passed to the main extraction functions (`extract_content()` etc.)

Sources: [trafilatura/core.py:224-288](), [trafilatura/htmlprocessing.py:47-82]()

---

## Tree Cleaning Operations

### `tree_cleaning()` Function

The core cleaning function prunes unwanted nodes based on predefined tag lists from settings and runtime options. Its flow:

```mermaid
graph TD
    TC["tree_cleaning(tree, options)"] --> Determine["Build cleaning_list and stripping_list from MANUALLY_CLEANED and MANUALLY_STRIPPED"]
    Determine --> TablesCheck{"options.tables == True?"}
    TablesCheck -->|No| AddTables["Add 'table', 'td', 'th', 'tr' to cleaning_list"]
    TablesCheck -->|Yes| ConvertFigures["Convert 'figure' with nested tables to 'div'"]
    AddTables --> ImagesCheck
    ConvertFigures --> ImagesCheck
    ImagesCheck{"options.images == True?"}
    ImagesCheck -->|Yes| RemoveFigures["Remove figure, picture, source from cleaning_list; remove 'img' from stripping_list"]
    ImagesCheck -->|No| DefaultLists
    RemoveFigures --> StripTags["strip_tags(tree, stripping_list)"]
    DefaultLists --> StripTags
    StripTags --> FocusCheck{"options.focus == 'recall' AND tree has <p> tags?"}
    FocusCheck -->|Yes| BackupCopy["backup = deepcopy(tree)"]
    BackupCopy --> CleanupDelete["Delete elements in cleaning_list from current tree"]
    CleanupDelete --> PCheck{"tree still has <p> tags?"}
    PCheck -->|No| UseBackup["tree = backup"]
    PCheck -->|Yes| ContinueCleanup
    FocusCheck -->|No| DirectCleanup["Delete elements in cleaning_list from tree"]
    DirectCleanup --> ContinueCleanup
    ContinueCleanup --> PruneHTML["prune_html(tree, options.focus)"]
    PruneHTML --> Return["Return cleaned tree"]
```

This function uses the two main lists loaded from settings:

- `MANUALLY_CLEANED` — elements fully removed with all content.
- `MANUALLY_STRIPPED` — elements stripped of tags but whose content is preserved.

When the `tables` option is disabled, table-related elements are aggressively cleaned. If tables are enabled, `<figure>` with nested tables and presentation tables (`role="presentation"`) are converted to `<div>` to avoid unwanted removal.

If the `images` option is enabled, elements relevant to image containers (`figure`, `picture`, `source`) are excluded from cleaning.

For "recall" focus mode, a backup copy allows fallback if the cleaning removes all paragraphs `<p>` tags.

Sources: [trafilatura/htmlprocessing.py:47-82](), [trafilatura/settings.py:316-404]()

### Element Removal Lists

These lists are defined in `settings.py` and guide node pruning:

| List Name           | Description                             | Example Tags Removed               |
|---------------------|---------------------------------------|----------------------------------|
| `MANUALLY_CLEANED`   | Elements fully deleted with content   | `aside`, `embed`, `footer`, `form`, `iframe`, `nav`, `script`, `style` |
| `MANUALLY_STRIPPED`  | Tag stripped, text content preserved  | `abbr`, `acronym`, `bdi`, `bdo`, `font`, `small`, `span`               |
| `CUT_EMPTY_ELEMS`    | Empty or trivial elements removed      | Empty `div`, `head`, `hi`, `item`, `list`, `p`, `quote`                |

The functions use `delete_element()` (removes element and optionally preserves tail text) for cleaning, and `lxml.etree.strip_tags()` for stripping tags.

Sources: [trafilatura/htmlprocessing.py:50-80](), [trafilatura/settings.py:316-404]()

### `prune_html()` Function

After the main cleaning, `prune_html()` removes empty elements from the tree. The `CUT_EMPTY_ELEMS` list is used here.

In focus mode `"precision"`, tail text of deleted elements is discarded (`keep_tail=False`), while in `"balanced"` or `"recall"` tail text is preserved.

Sources: [trafilatura/htmlprocessing.py:85-92]()

### `prune_unwanted_nodes()` Function

This function removes subtrees matching a given list of XPath expressions, which typically represent social/sharing sections, paywalls, ads, and similar boilerplate.

If the `with_backup` flag is set, a deep copy of the tree is kept, and if too much content is removed (less than ~14% remains), the backup is restored.

This is used during cleaning when XPath sets are configured to remove overall boilerplate, besides manual tag pruning.

Sources: [trafilatura/htmlprocessing.py:95-114](), [trafilatura/core.py:262-267]()

---

## Link Density Filtering

A vital heuristic for pruning non-content sections is the *link density test*, which measures the ratio of link text length to total text length.

### `link_density_test()` Function

This function checks whether an element contains disproportionately many or long links indicating navigational menus or link farms, requiring removal. The logic involves:

- Gathering all `<ref>` elements (converted links).
- If a single link's text length exceeds a threshold (10 for precision, 100 default) and covers >90% of the element's text, remove.
- Thresholds for element text length vary by tag and sibling presence:
  - `<p>` tags use 30 or 60 characters as limits.
  - Others use 100 or 300.
- If link text occupies >80% of total text or most links are short strings, the element is marked for removal.
- For elements with many links (>4), a link farm is detected if combined link length >80%/50% of total depending on size.

```mermaid
graph TD
  ldt["link_density_test(element, text, favor_precision)"]
  ldt --> find_links["Find all <ref> children"]
  find_links --> no_links{"No links?"}
  no_links -- Yes --> keep["Return False, []"]
  no_links -- No --> single_link{"Is there only one link?"}
  single_link -- Yes --> check_single["Check if link text > threshold & covers 90% text"]
  check_single -- Yes --> remove["Return True, []"]
  check_single -- No --> full_test["Perform full density test"]
  single_link -- No --> full_test
  full_test --> set_limit["Set limitlen based on tag & sibling"]
  set_limit --> length_check{"element text length < limitlen?"}
  length_check -- No --> keep2["Return False, []"]
  length_check -- Yes --> collect_info["Calculate link length stats"]
  collect_info --> condition{"linklen > 0.8 * elemlen or short elems ratio > 0.8?"}
  condition -- Yes --> remove2["Return True, list of link texts"]
  condition -- No --> keep3["Return False, list of link texts"]
```

Sources: [trafilatura/htmlprocessing.py:126-172]()

### `delete_by_link_density()` Function

This function repeatedly scans elements of a given tag (usually `'div'`, `'list'`, `'p'`) to delete those failing `link_density_test()`.

It applies optional backtracking logic to remove overly nested or short link-farm like elements.

In the main extractor (`main_extractor.py`), calls to this function prune the HTML tree post-initial cleaning.

Sources: [trafilatura/htmlprocessing.py:187-215](), [trafilatura/main_extractor.py:565-582]()

### Link Density Test on Tables

Tables are filtered via `link_density_test_tables()` which applies different thresholds suitable for tables:

- For tables < 1000 characters total text, remove if `linklen > 0.8 * elemlen`.
- For larger tables, remove if `linklen > 0.5 * elemlen`.

Sources: [trafilatura/htmlprocessing.py:175-190]()

---

## Tag Conversion and Normalization

### `convert_tags()` Function

This function standardizes diverse HTML tags into a clean, uniform XML subset ready for extraction:

- Converts `<a>` and `<ref>` tags according to link handling options:
  - If `options.links` is False, `<a>` tags are stripped.
  - Otherwise, links are converted to `<ref>` with `target` attribute containing absolute URLs.
- Formatting tags (e.g., `<b>`, `<strong>`, `<i>`, `<em>`, `<u>`, `<tt>` etc.) are converted to `<hi rend="#x">`.
- Calls specialized converters for lists, quotes, headings, line breaks, deletions, details, and tables:
  - Lists become `<list rend="ol|ul|dl">` with `<item>` children.
  - Heads (`h1` to `h6`) become `<head rend="hx">`.
  - `<br>` and `<hr>` become `<lb>`.
  - Quotes become `<quote>`; code blocks become `<code>`.
  - Deleted text becomes `<del rend="overstrike">`.
  - `<details>` become `<div>` with nested `<head>`.
  - `<tr>`, `<td>`, and `<th>` become `<row>` and `<cell>`.
- Images (`<img>`) are converted to `<graphic>` if `options.images` is True.

#### Call Flow

```mermaid
graph TD
  CT["convert_tags(tree, options, url)"] --> LinksCheck{"options.links?"}
  LinksCheck -- No --> MarkA["Mark some <a> tags as <ref> (e.g. div//a, li//a)"]
  MarkA --> StripA["strip_tags(tree, 'a')"]
  LinksCheck -- Yes --> BaseURL["base_url = get_base_url(url)"]
  BaseURL --> ConvertLink["for elem in tree.iter('a', 'ref'): convert_link(elem, base_url)"]
  StripA --> FormattingCheck["options.formatting?"]
  ConvertLink --> FormattingCheck
  FormattingCheck -- Yes --> ConvertFmt["Convert formatting tags to <hi rend='#x'>"]
  FormattingCheck -- No --> StripFmt["strip_tags(tree, formatting_tags)"]
  ConvertFmt --> OtherConversions["Apply tag converters (lists, quotes, headings, etc.)"]
  StripFmt --> OtherConversions
  OtherConversions --> ImageCheck{"options.images?"}
  ImageCheck -- Yes --> ImgConv["Convert <img> to <graphic>"]
  ImageCheck -- No --> Return
  ImgConv --> Return["Return converted tree"]
```

Sources: [trafilatura/htmlprocessing.py:387-423](), [trafilatura/htmlprocessing.py:26-41](), [trafilatura/htmlprocessing.py:283-372]()

### Tag Mappings and Converters

- **Formatting tags** normalized into `<hi rend="x">`:
  - `b`, `strong` → `#b`
  - `i`, `em` → `#i`
  - `u` → `#u`
  - `kbd`, `samp`, `tt`, `var` → `#t`
  - `sub` → `#sub`
  - `sup` → `#sup`

- **Converters for complex structures**:
  - Lists: `<ul>`, `<ol>`, `<dl>` → `<list rend=...>` and children to `<item>`
  - Headings: `<h1>–<h6>` → `<head rend="hX">`
  - Quotes and code blocks: `<blockquote>`, `<pre>`, `<q>` → `<quote>` or `<code>` with heuristics for code detection
  - Line breaks: `<br>`, `<hr>` → `<lb>`
  - Deletions: `<del>`, `<s>`, `<strike>` → `<del rend="overstrike">`
  - Details: `<details>` → `<div>` with child `<head>` for summary
  - Tables: `<tr>`, `<td>`, and `<th>` → `<row>`, `<cell>` elements for XML output

Sources: [trafilatura/htmlprocessing.py:26-41](), [trafilatura/htmlprocessing.py:283-372]()

### URL Fixing in Links

The helper `convert_link()` uses `courlan.urlutils.fix_relative_urls()` to convert relative link URLs in `<a>` to absolute URLs with the provided base URL from the original page.

It changes tag to `<ref>`, and sets the `target` attribute with the resolved absolute URL.

Sources: [trafilatura/htmlprocessing.py:375-384](), [trafilatura/utils.py:9-12]()

---

## Text Node Processing

### `handle_textnode()` Function

This function processes individual text or formatting elements:

```mermaid
graph TD
  HTN["handle_textnode(elem, options, comments_fix, preserve_spaces)"] --> GraphicCheck{"elem.tag == 'graphic' & is_image_element(elem)? "}
  GraphicCheck -- Yes --> ReturnElem["Return elem unchanged"]
  GraphicCheck -- No --> DoneCheck{"elem.tag == 'done' or empty?"}
  DoneCheck -- Yes --> ReturnNone["Return None"]
  DoneCheck -- No --> LBCheck{"elem.tag == 'lb' and not comments_fix?"}
  LBCheck -- Yes --> TrimTail["Trim elem.tail if not preserve_spaces"]
  TrimTail --> ReturnLB["Return elem (line break)"]
  LBCheck -- No --> NoTextCheck{"elem.text is None and len(elem) == 0?"}
  NoTextCheck -- Yes --> SwapTextTail["Set elem.text = elem.tail; elem.tail = ''"]
  SwapTextTail --> LBConvertCheck{"comments_fix and elem.tag == 'lb'?"}
  LBConvertCheck -- Yes --> ConvertP["Convert 'lb' tag to 'p'"]
  LBConvertCheck -- No --> TrimStage["Trim elem.text and elem.tail"]
  NoTextCheck -- No --> TrimStage
  TrimStage --> TextFilterCheck{"textfilter(elem) == True?"}
  TextFilterCheck -- Yes --> ReturnNone2["Return None"]
  TextFilterCheck -- No --> DedupCheck{"options.dedup and duplicate_test() == True?"}
  DedupCheck -- Yes --> ReturnNone3["Return None"]
  DedupCheck -- No --> ReturnValid["Return processed elem"]
```

**Key points:**

- Elements detected as purely decorative or empty are removed.
- Line breaks (`lb` tags) are handled optionally converting to paragraphs in comment fixes.
- Text is trimmed using standard `trim()` to normalize whitespace.
- Elements with filtered social keywords (via `textfilter()`) or duplicates (via deduplication) are removed.
- Images represented by `<graphic>` and confirmed by `is_image_element()` are retained as-is.

Sources: [trafilatura/htmlprocessing.py:218-261](), [trafilatura/utils.py:340-346]()

### `process_node()` Function

A simplified, lighter-weight text node cleaner mainly for nodes outside paragraphs.

It trims text and tail, swaps tail into text if text is empty, and performs duplicate and filter checks.

Sources: [trafilatura/htmlprocessing.py:264-281]()

### Text Filtering (`textfilter()`)

Rejects elements containing only whitespace or social media keywords such as Instagram, Twitter, Facebook, etc., to avoid extracting navigational or social clutter.

Sources: [trafilatura/utils.py:445-449]()

---

## Text Sanitization

### `sanitize()` and `line_processing()` Functions

Located in `utils.py`, these work together to clean raw text strings:

- Remove control characters (including invalid XML chars).
- Replace common HTML entity encodings (`&#13;`, `&#10;`, `&nbsp;`) with standard whitespace.
- Normalize line endings.
- Apply per-line trimming.
- `line_processing()` performs per-line cleansing with options to preserve or trim spaces.

Sources: [trafilatura/utils.py:283-312]()

### `sanitize_tree()` Functions

Two versions of `sanitize_tree()` exist:

1. **In `utils.py`**: Iterates over all tree elements, sanitizing their `.text` and `.tail` as per `sanitize()`. It respects tags like `<code>` and `<pre>` to preserve original spacing.

2. **In `external.py`**: Cleans trees from external algorithms (Readability, JusText). It removes certain tags, calls `tree_cleaning()`, strips certain tags, converts tags, and removes those not in a defined whitelist.

Both ensure the resulting tree is clean, valid, and uniform for further processing.

Sources: [trafilatura/utils.py:315-336](), [trafilatura/external.py:163-190]()

### Unicode Normalization

Unicode normalization to NFC form is applied on the final output string to ensure consistency.

This is done in `determine_returnstring()` in `core.py` by calling `normalize_unicode()` from `utils.py`.

Sources: [trafilatura/utils.py:277-279](), [trafilatura/core.py:78-132]()

---

## Configuration Options Affecting HTML Processing

The `Extractor` class defined in `settings.py` holds multiple options impacting HTML cleaning:

| Option Name  | Type     | Effect on HTML Processing                             |
|--------------|----------|-----------------------------------------------------|
| `tables`     | `bool`   | When False, disables table elements; cleans tables aggressively |
| `images`     | `bool`   | When True, image-related tags are preserved and `<img>` converted to `<graphic>` |
| `links`      | `bool`   | Enables or disables link processing; disabling strips `<a>` tags |
| `formatting` | `bool`   | If True, formatting tags are converted to `<hi>` with rend attributes |
| `focus`      | `str`    | `"precision"`, `"balanced"`, or `"recall"` controlling pruning strictness |
| `fast`       | `bool`   | Skips backup extraction in main pipeline for speed |
| `dedup`      | `bool`   | Enables duplicate section removal in `handle_textnode()` |

Behavioral differences determined by these options guide the tree pruning and conversion logic accordingly.

Sources: [trafilatura/settings.py:70-183](), [trafilatura/htmlprocessing.py:47-82](), [trafilatura/htmlprocessing.py:387-423]()

---

## Mermaid Diagrams

### Diagram 1: HTML Processing Pipeline from Natural Language to Code Entities

```mermaid
graph LR
    NL["Natural Language Content: Raw HTML"] -->|Parsing| LH[load_html()]
    LH --> TC[tree_cleaning()]
    TC --> TC_lists["Uses MANUALLY_CLEANED/MANUALLY_STRIPPED"]
    TC --> prune_unwanted[prune_unwanted_nodes()]
    TC --> prune_html[prune_html()]

    TC --> Backup["Backup cleaned tree (deepcopy)"]

    TC --> CT[convert_tags()]
    CT --> link_conv[convert_link() + fix_relative_urls()]
    CT --> tag_fmt[formatting tag conversion (b,i,u → hi)]
    CT --> converters["convert_lists(), convert_quotes(), convert_headings(), ..."]
    CT --> img_conv[<img> → <graphic> if enabled]

    CT --> OutputTree["Normalized XML Tree"]

    OutputTree --> Sanitizer[sanitize_tree()]
    Sanitizer --> Extract[extract_content() / main extractor]

    classDef nlfill fill:#fff,stroke:#000,stroke-dasharray: 5 3;
    classDef codefill fill:#fff,stroke:#000;

    class NL nlfill;
    class LH,TC,CT,Backup,Sanitizer,Extract codefill;
```

### Diagram 2: Module and Function Relationships in HTML Processing

```mermaid
graph TD
    core["core.py"]
    htmlproc["htmlprocessing.py"]
    external["external.py"]
    utils["utils.py"]
    settings["settings.py"]

    core --> htmlproc: uses\n(tree_cleaning(), convert_tags())
    core --> utils: uses\n(normalize_unicode())

    htmlproc --> settings: reads\n(MANUALLY_CLEANED, MANUALLY_STRIPPED)
    htmlproc --> utils: calls\ntrim(), textfilter()
    htmlproc --> external: alternative extractor fallback (justext/readability)
    htmlproc --> courlan: uses fix_relative_urls() for links

    external --> utils: calls\nsanitize_tree()
    utils --> settings: configuration\n(like formatting tag sets)

    core --> external: fallback extraction methods
    core --> xml.py: final output formatting via determine_returnstring()

```

---

## Summary

The HTML Processing and Cleaning module of Trafilatura is designed to carefully prepare scrappy web content for accurate extraction. It removes extraneous markup, normalizes tags, filters link-heavy boilerplate, and fixes relative URLs. The configuration-driven and modular design supports multiple extraction focuses (precision, recall) and optional features (images, tables, links). This well-structured pre-processing pipeline feeds into the core extractor to achieve high-quality content extraction.

---

## Source Code References

- `tree_cleaning()`: [trafilatura/htmlprocessing.py:47-82]()
- `prune_html()`: [trafilatura/htmlprocessing.py:85-92]()
- `prune_unwanted_nodes()`: [trafilatura/htmlprocessing.py:95-114]()
- `link_density_test()`: [trafilatura/htmlprocessing.py:126-172]()
- `delete_by_link_density()`: [trafilatura/htmlprocessing.py:187-215]()
- `convert_tags()`: [trafilatura/htmlprocessing.py:387-423]()
- `convert_lists()`, `convert_quotes()`, `convert_headings()`, `convert_link()`: [trafilatura/htmlprocessing.py:283-384]()
- `handle_textnode()`: [trafilatura/htmlprocessing.py:218-261]()
- `process_node()`: [trafilatura/htmlprocessing.py:264-281]()
- `sanitize_tree()`:
  - utils version: [trafilatura/utils.py:315-336]()
  - external version: [trafilatura/external.py:163-190]()
- `fix_relative_urls()`: used from `courlan.urlutils` in `htmlprocessing.py` [trafilatura/htmlprocessing.py:9-10]()
- `MANUALLY_CLEANED`, `MANUALLY_STRIPPED`: [trafilatura/settings.py:316-404]()
- Usage in main pipeline: [trafilatura/core.py:224-288]()

---

Sources:  
trafilatura/htmlprocessing.py, trafilatura/core.py, trafilatura/settings.py, trafilatura/utils.py, trafilatura/external.py

---

# Page: Fallback Extraction Methods

# Fallback Extraction Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



## Overview

This page details the fallback extraction mechanism in Trafilatura, focusing on baseline extraction via `baseline()` and the integration of third-party algorithms like Readability (`readability_lxml`) and JusText (`justext_rescue`). These fallback methods serve as recovery strategies when the primary main extraction produces insufficient or no usable content.

Fallback extraction is critical to maximize recall and improve extraction robustness by adapting to diverse and adversarial HTML structures. The fallback sequence progresses from Trafilatura's own extraction through external algorithms to a final baseline extraction as the last resort.

For the overall pipeline context, see the [Main Extraction Pipeline (2.1)]() page.

Sources: [trafilatura/core.py:18-131](), [trafilatura/baseline.py:21-124](), [trafilatura/external.py:20-121]()

---

## Fallback Trigger Conditions

Trafilatura invokes fallback extraction methods when:

- The main extractor yields extracted content shorter than the configured minimum extraction size (`min_extracted_size`).
- The extracted content fails quality or sanity checks.
- No content is extracted from the main extraction stages.

Fallbacks are skipped if:

- The `fast` parameter is `True`, implying a speed-optimized extraction.
- The extraction focus is set to `"precision"`, emphasizing accuracy and minimizing false positives.

This conditional engagement enables flexible trade-offs between recall, precision, and processing speed.

Sources: [trafilatura/core.py:40-131](), [trafilatura/settings.py:70-184]()

---

## High-Level Fallback Sequence

```mermaid
flowchart TD
    A["HTML Input"] --> B["Main Extraction (extract_content)"]
    B --> C{"Extracted text length >= min_extracted_size?"}
    C -->|Yes| F["Return extracted content"]
    C -->|No| D{"Fast mode enabled?"}
    D -->|Yes| F
    D -->|No| E["External Extractors Comparison (compare_extraction)"]
    E --> G{"Extracted text length >= min_extracted_size?"}
    G -->|Yes| F
    G -->|No| H{"Focus == 'precision'?"}
    H -->|Yes| F
    H -->|No| I["Baseline Extraction (baseline)"]
    I --> J{"Extracted content valid?"}
    J -->|Yes| F
    J -->|No| K["Extraction failed - return empty"]
```

This sequence reflects a cascade:

1. Run Trafilatura main extraction.
2. If too little extracted content and not in fast mode, run external extractors (Readability and JusText).
3. If still insufficient and not focusing on precision, run baseline extractor as last resort.
4. Return the best available extraction or empty if all fail.

Sources: [trafilatura/core.py:40-131](), [trafilatura/external.py:77-121](), [trafilatura/baseline.py:21-124]()

---

## Baseline Extraction (`baseline()`)

`baseline()` is the final fallback extraction strategy. It comprises a tiered heuristic approach that progressively attempts different content sources within the HTML document, ordered from most structured to least:

```mermaid
flowchart TD
    Start["Input HTML Tree"] --> Jsonld["Extract from JSON-LD <script> (articleBody)"]
    Jsonld --> CheckJson["Is length > 100?"]
    CheckJson -->|Yes| ReturnJson["Return JSON content"]
    CheckJson -->|No| CleanTree["Clean tree (basic_cleaning)"]
    CleanTree --> ArticleElem["Extract text from <article> tags"]
    ArticleElem --> CheckArticleLen["Is length > 100?"]
    CheckArticleLen -->|Yes| ReturnArticle["Return article content"]
    CheckArticleLen -->|No| TextBlocks["Extract text from block elements: blockquote, code, p, pre, q, quote"]
    TextBlocks --> CheckTextBlocks["Is length > 100?"]
    CheckTextBlocks -->|Yes| ReturnTextBlocks["Return concatenated paragraphs"]
    CheckTextBlocks -->|No| FullBody["Apply `html2txt` to extract full body text"]
    FullBody --> ReturnFullBody["Return full body text"]
```

### Details of the Baseline Steps

1. **JSON-LD Extraction**  
   Attempts to parse `<script type="application/ld+json">` elements searching for an `articleBody` property, a common structured data field denoting main content.  
   If successful and content is sufficiently long (>100 characters), it returns this content.  
   ```python
   for elem in tree.iterfind('.//script[@type="application/ld+json"]'):
       if elem.text and 'articleBody' in elem.text:
           try:
               json_body = json.loads(elem.text).get("articleBody", "")
           except Exception:
               json_body = ""
           if json_body:
               # Use json_body as content
   ```
   Sources: [trafilatura/baseline.py:40-59]()

2. **Article Tag Extraction**  
   If JSON-LD extraction fails, extracts text concatenated from `<article>` HTML tags.  
   Extracted text is trimmed and returned if longer than 100 characters.  
   Sources: [trafilatura/baseline.py:60-72]()

3. **Text Element Extraction**  
   Scans for paragraphs inside common containers such as `<blockquote>`, `<code>`, `<p>`, `<pre>`, `<q>`, and `<quote>`.  
   Unique trimmed texts of these elements get concatenated with double line breaks.  
   Sources: [trafilatura/baseline.py:73-86]()

4. **Full Body Text Extraction (`html2txt`)**  
   As a last resort, it extracts all text from the `<body>` element using `html2txt()`, which approximately converts the whole raw HTML body subtree to plaintext respecting some formatting.  
   This approach ensures some textual content is extracted even if all other semantic markers are missing.  
   Sources: [trafilatura/baseline.py:87-101](), [trafilatura/baseline.py:3-26]()

---

## `html2txt()` Function Highlights

- Extracts all textual content from a given `<body>` element, concatenating text nodes, paragraphs, headings, list items, and tables.
- Preserves some semantic structure by introducing line breaks for block-level elements.
- Does not perform any semantic analysis; relies purely on tag structure.
- Used specifically within `baseline()` as the fallback textual representation of the entire page content.

Sources: [trafilatura/baseline.py:3-26]()

---

## External Algorithm Integration

Beyond Trafilatura's own extraction, a secondary fallback integrates two well-known external extraction algorithms:

- **Readability (using `readability_lxml` fork)**  
  Processes the HTML tree with Readability algorithm, producing a summarized article DOM subtree.  
  The library is invoked via `try_readability()` and the output is compared against Trafilatura’s extraction in `compare_extraction()`.

- **JusText**  
  JusText is run as `justext_rescue()` on the cleaned HTML tree. Paragraphs classified as boilerplate by JusText are discarded, and remaining non-boilerplate paragraphs build the fallback body.  
  JusText tends to over-include whole unrelated sections, so additional heuristics, including a strict ratio threshold (`JUSTEXT_OVERRIDE_RATIO = 3`), control when its extraction replaces Trafilatura's.

These external algorithms act as a safety net to improve recall when Trafilatura's initial extraction fails or underperforms. The system chooses the best extraction based on content length and heuristics described in `_prefer_readability()`.

### External Extraction Decision Logic

- If Readability extraction length is zero or equals Trafilatura's length, fallback is avoided.
- Trafilatura's extract much longer than Readability's triggers a skip.
- If Readability extraction is substantially longer (e.g., 1.5–2x), it may replace Trafilatura's extraction.
- Recall mode prioritizes longer outputs.
- If content contains raw JSON or markup suggesting non-article layout, fallback is bypassed.

Sources: [trafilatura/external.py:30-121](), [trafilatura/core.py:80-130]()

---

## Recall Escalation Mechanism

To further improve recall when the extracted content is too short, Trafilatura uses a staged retry:

- If the main extraction result length is below `ESCALATION_MAX_LENGTH` (3000) and covers less than `ESCALATION_PAGE_SHARE` (20%) of the original page text,
- Then Trafilatura retries the cascade in recall mode on the original or comment-pruned tree.
- This retry avoids comment capture and baseline extraction to reduce noise.
- JusText rescue is also used but with a stricter acceptance ratio (`ESCALATION_JUSTEXT_RATIO = 2`).

This escalation attempts to gently escalate recall without unduly sacrificing precision.

Sources: [trafilatura/core.py:42-119]()

---

## Forum Thread Page Detection

An important nuance in the fallback logic is the detection of forum thread pages, where user posts are integral content, not comments.

- Trafilatura scans `<script type="application/ld+json">` for the schema.org `"DiscussionForumPosting"` type.
- If detected, comment-pruning is disabled to preserve thread posts as primary content.
- This detection relies on a regex:  
  ```python
  _DISCUSSION_FORUM_POSTING_RE = re.compile(
      r'"@type"\s*:\s*"DiscussionForumPosting"|"@type"\s*:\s*\[[^\]]*"DiscussionForumPosting"'
  )
  ```
- The check is done in function `_forum_thread_page(tree)` which returns a boolean indicating whether the page fits this category.

Sources: [trafilatura/core.py:134-153]()

---

## Key Functions Summary and Data Flow

```mermaid
graph TD
    InputHTML["Input raw HTML"] --> LoadHTML["load_html()"]
    LoadHTML --> TreeCleaning["tree_cleaning()"]
    TreeCleaning --> MainExtract["extract_content() (Main Extractor)"]
    MainExtract --> ExtractLenCheck{"Length >= min_extracted_size?"}
    ExtractLenCheck -- Yes --> FormatOutput["determine_returnstring()"]
    FormatOutput --> Output["Return extracted content"]

    ExtractLenCheck -- No --> FastModeCheck{"fast=True?"}
    FastModeCheck -- Yes --> FormatOutput

    FastModeCheck -- No --> ExternalCompare["compare_extraction()"]
    ExternalCompare --> ExternalLenCheck{"Length >= min_extracted_size?"}
    ExternalLenCheck -- Yes --> FormatOutput
    ExternalLenCheck -- No --> PrecisionFocusCheck{"focus=='precision'?"}
    PrecisionFocusCheck -- Yes --> FormatOutput
    PrecisionFocusCheck -- No --> BaselineExtract["baseline()"]
    BaselineExtract --> BaselineLenCheck{"Content extracted?"}
    BaselineLenCheck -- Yes --> FormatOutput
    BaselineLenCheck -- No --> EmptyOutput["Return empty"]

    subgraph External Extraction
        ExternalCompare
        Readability["try_readability()"]
        JusText["justext_rescue()"]
    end
```

- `extract_content()` is the primary main extractor.
- `compare_extraction()` assesses external algorithms (Readability, JusText).
- `baseline()` is the final fallback extracting content heuristically.
- The text is then formatted via `determine_returnstring()` to requested output format.

Sources: [trafilatura/core.py:40-128](), [trafilatura/external.py:35-121](), [trafilatura/baseline.py:20-124]()

---

## Conclusion

The fallback extraction system in Trafilatura provides a layered, robust approach to content extraction:

- Rapid main extraction aims for high precision.
- External algorithms help recover content missed by the main extractor.
- Baseline extraction guarantees some content is extracted, even from difficult or malformed pages.
- Recall escalation and forum detection tune fallbacks to minimize false negatives without sacrificing precision.
- Configuration parameters enable users to balance recall vs precision vs speed as per application needs.

This design ensures Trafilatura remains effective across a vast variety of web content formats and presentation styles.

---
### Sources

- [trafilatura/core.py:18-131]()
- [trafilatura/baseline.py:20-124]()
- [trafilatura/external.py:20-121]()
- [trafilatura/settings.py:70-184]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)

</details>



## Purpose and Scope

This document describes the command-line interface (CLI) for trafilatura, a feature-rich tool designed to enable batch web content extraction, URL discovery, and focused crawling from the terminal. The CLI unifies the core extraction engine, download management, and content discovery functionalities into a single user-friendly tool, capable of processing diverse inputs like URLs, local files, feeds, sitemaps, or crawling websites.

For details on the core extraction algorithm and pipeline, see [Core Extraction System](#2). For comprehensive URL discovery and crawling mechanisms, see [Web Crawling and URL Discovery](#5). For usage as a Python API, refer to [Overview](#1).

---

## CLI Architecture Overview

The CLI architecture cleanly separates argument parsing and workflow orchestration from the functional processing pipelines. Two principal modules implement the CLI:

- **`cli.py`** — defines argument parsing, validation, mapping, and the main entry point routing to proper processing workflows based on user options.
- **`cli_utils.py`** — implements core workflows including input loading, URL and file processing pipelines, content extraction orchestration, and output handling.

The workflows integrate comprehensive parallelization, domain-aware download throttling, and modular pipeline execution to optimize throughput and system resource utilization.

```mermaid
graph TB
    main["main() — cli.py:192"] --> parse_args["parse_args() — cli.py:174"]
    parse_args --> add_args["add_args() — cli.py:27"]
    parse_args --> map_args["map_args() — cli.py:182"]
    map_args --> process_args["process_args() — cli.py:198"]

    process_args --> cli_discovery["cli_discovery() — cli_utils.py:291"]
    process_args --> cli_crawler["cli_crawler() — cli_utils.py:351"]
    process_args --> probe_homepage["probe_homepage() — cli_utils.py:399"]
    process_args --> file_processing_pipeline["file_processing_pipeline() — cli_utils.py:466"]
    process_args --> url_processing_pipeline["url_processing_pipeline() — cli_utils.py:434"]
    process_args --> examine_write["examine() + write_result() — cli_utils.py:489"]

    cli_discovery --> url_store["UrlStore (courlan)"]
    cli_crawler --> spider_module["spider.py"]
    url_processing_pipeline --> download_queue["download_queue_processing() — cli_utils.py:268"]
    file_processing_pipeline --> file_processor["file_processing() — cli_utils.py:230"]
    download_queue --> extract["extract() — core.py"]
    file_processor --> extract
    examine_write --> extract

    extract --> write_result["write_result() — cli_utils.py:201"]

    write_result --> stdout["sys.stdout"]
    write_result --> fs["File System"]

    classDef highlight fill:#f9f9f9;
    class main,process_args,extract highlight;
```
*Diagram: High-Level CLI Architecture and Control Flow*

Sources: [trafilatura/cli.py:1-245](), [trafilatura/cli_utils.py:1-512]()

---

## Argument Structure and Groups

The CLI arguments are logically divided into five groups to streamline functionality configuration and user experience:

| Group       | Purpose                           | Representative Options                                                      |
|-------------|---------------------------------|---------------------------------------------------------------------------|
| **Input**   | Define source(s) to process      | `-i` (input file), `--input-dir`, `-u` (URL), `--parallel`, `-b` (blacklist) |
| **Output**  | Control output location and mode | `--list`, `-o` (output-dir), `--backup-dir`, `--keep-dirs`                  |
| **Navigation** | URL discovery and crawling     | `--feed`, `--sitemap`, `--crawl`, `--explore`, `--probe`, `--archived`, `--url-filter` |
| **Extraction** | Customize extraction behavior  | `-f` (fast), `--formatting`, `--links`, `--images`, `--no-comments`, `--no-tables`, `--with-metadata`, `--only-with-metadata`, `--target-language`, `--deduplicate`, `--config-file`, `--precision`, `--recall` |
| **Format**  | Output serialization options     | `--output-format`, `--csv`, `--json`, `--xml`, `--xmltei`, `--markdown`, `--validate-tei` |

Arguments are implemented using `argparse` with mutually exclusive groups (e.g., for input sources and output formats), enforcing valid user option combinations.

Sources: [trafilatura/cli.py:27-171]()

---

### Argument Mapping to Extraction Configuration

Several CLI flags serve as convenient shortcuts mapped internally to canonical parameter values. The `map_args()` function normalizes shorthand flags like `--json`, `--xmltei` to a unified `--output-format` argument to simplify downstream processing.

```mermaid
graph LR
    CSV["--csv"] --> Map["map_args() — cli.py:182"]
    JSON["--json"] --> Map
    XML["--xml"] --> Map
    XMLTEI["--xmltei"] --> Map
    HTML["--html"] --> Map
    MD["--markdown"] --> Map
    Explicit["--output-format"] --> Map

    Map --> OutFormat["args.output_format (canonical)"]

    OutFormat --> ArgsToExtractor["args_to_extractor() — settings.py:175"]
    ArgsToExtractor --> ExtractorObj["Extractor instance"]
```
*Diagram: CLI Argument Mapping to Extractor Configuration*

Sources: [trafilatura/cli.py:182-189](), [trafilatura/settings.py:175-194]()

---

## Input Source Processing Overview

The CLI can accept input from multiple sources, selecting proper processing pipelines accordingly:

| Input Type           | Example CLI Option              | Loading Function                | Processing Pipeline                |
|----------------------|--------------------------------|--------------------------------|----------------------------------|
| Single URL           | `-u https://example.org/`       | `load_input_dict()`             | `url_processing_pipeline()`       |
| URL List File        | `-i urls.txt`                   | `load_input_dict()`             | `url_processing_pipeline()`       |
| Local HTML Files     | `--input-dir ./html_files/`     | `generate_filelist()`           | `file_processing_pipeline()`      |
| RSS/Atom/JSON Feeds  | `--feed`                       | `load_input_dict()`             | `cli_discovery()`                  |
| XML Sitemaps         | `--sitemap`                   | `load_input_dict()`             | `cli_discovery()`                  |
| Focused Crawl        | `--crawl`                     | `load_input_urls()`             | `cli_crawler()`                   |
| Exploration (Combined)| `--explore`                  | `load_input_dict()`             | `cli_discovery()` + `cli_crawler()` |
| Probing Mode         | `--probe`                     | `load_input_urls()`             | `probe_homepage()`                 |
| Standard Input       | None (stdin pipe)               | None (stdin input)              | `examine()` + `write_result()`    |

```mermaid
graph TB
    URL["-u URL"] --> LoadDict["load_input_dict() — cli_utils.py:110"]
    InputFile["-i file"] --> LoadDict
    LoadDict --> URLPipeline["url_processing_pipeline()"]

    InputDir["--input-dir"] --> GenFiles["generate_filelist() — cli_utils.py:223"]
    GenFiles --> FilePipeline["file_processing_pipeline()"]

    Feed["--feed"] --> LoadDict
    Sitemap["--sitemap"] --> LoadDict
    Explore["--explore"] --> LoadDict
    LoadDict --> Discovery["cli_discovery()"]

    Crawl["--crawl"] --> LoadURLs["load_input_urls() — cli_utils.py:78"]
    LoadURLs --> Crawler["cli_crawler()"]

    Probe["--probe"] --> LoadURLs
    LoadURLs --> Probe["probe_homepage()"]

    StdIn["stdin"] --> Examine["examine() + write_result()"]
```
*Diagram: Input Sources and Processing Pipelines*

Sources: [trafilatura/cli.py:198-241](), [trafilatura/cli_utils.py:78-121]()

---

### URL Input Loading and Filtering

- **`load_input_urls()`** reads URLs from either an input file or direct CLI arguments, deduplicating them while preserving their order [cli_utils.py:72-93]().
- **`load_input_dict()`** wraps `load_input_urls()` by applying blacklist and URL filters, then organizes URLs into a `UrlStore` dictionary structure optimized for domain-aware operations [cli_utils.py:104-114]().
- Blacklist files (`-b/--blacklist`) contain unwanted URL patterns; the CLI excludes matching URLs during loading.
- URL filtering (`--url-filter`) allows inclusion only of URLs containing specified space-separated patterns.

```mermaid
graph LR
    InputURLs["Input URLs"] --> AddToDict["add_to_compressed_dict() — downloads.py:367"]
    Blacklist["Blacklist set"] --> AddToDict
    URLFilter["URL filter patterns"] --> AddToDict
    AddToDict --> UrlStore["UrlStore object"]
```
*Diagram: URL Input Filtering Process*

Sources: [trafilatura/cli_utils.py:96-114](), [trafilatura/downloads.py:367-390]()

---

## URL Processing Pipeline

The central processing route for URL batches coordinates parallel domain-aware downloads, extraction, error handling, and optional offline archive fallback.

```mermaid
graph TB
    Start["url_processing_pipeline() — cli_utils.py:434"]
    Start --> CheckList{"--list option?"}
    CheckList -->|Yes| PrintList["url_store.print_unvisited_urls()"]
    PrintList --> Exit["return False"]

    CheckList -->|No| InitOpts["args_to_extractor() — settings.py:175"]
    InitOpts --> SetCounter["Set counter to URL count"]
    SetCounter --> DownloadQueue["download_queue_processing() — cli_utils.py:268"]

    DownloadQueue --> LoadBuffer["load_download_buffer() — downloads.py:393"]
    LoadBuffer --> BufferedDL["buffered_downloads() — downloads.py:419"]
    BufferedDL --> ProcessRes["process_result() — cli_utils.py:251"]
    ProcessRes --> ArchiveHTML["archive_html() if backup_dir"]
    ArchiveHTML --> ExamineRes["examine()"]
    ExamineRes --> Extract["extract() — core.py"]
    Extract --> WriteRes["write_result() — cli_utils.py:201"]

    DownloadQueue --> Errors["Collect errors"]
    Errors --> CheckArchived{"--archived option?"}
    CheckArchived -->|Yes| ArchiveRetry["Retry fetch with web.archive.org"]
    CheckArchived -->|No| DefineExit["_define_exit_code() — cli_utils.py:422"]
    ArchiveRetry --> DefineExit
    DefineExit --> ExitCode["return exit code"]
```
*Diagram: URL Processing Pipeline Control Flow*

### Download Queue and Rate Limiting

- URLs are fed into a domain-aware "download buffer" via `load_download_buffer()`, which applies polite per-domain throttling based on crawl delay policies and configured sleep time [downloads.py:393-402]().
- `buffered_downloads()` executes downloads in parallel worker threads limited by the `--parallel` argument, chunking URLs to efficiently handle large volumes [downloads.py:419-439]().
- Each downloaded response is processed for extraction via `process_result()`, which also archives raw HTML if requested [cli_utils.py:251-288]().

This architecture ensures scaled, responsible web scraping with controlled concurrency and domain fairness.

Sources: [trafilatura/cli_utils.py:434-463](), [trafilatura/cli_utils.py:268-288](), [trafilatura/downloads.py:393-440]()

---

### Parallelization Strategy

The CLI defaults to parallelizing network-bound operations (downloads) using `ThreadPoolExecutor`. Parallelism level is configurable via `--parallel` (default: CPU count, capped at 16).

- For CPU-intensive local file extraction, `ProcessPoolExecutor` is used due to Python's GIL [cli_utils.py:466-487]().

```python
def _buffered_downloads(bufferlist, download_threads, worker, chunksize=10000):
    with ThreadPoolExecutor(max_workers=download_threads) as executor:
        for chunk in make_chunks(bufferlist, chunksize):
            future_to_url = {executor.submit(worker, url): url for url in chunk}
            for future in as_completed(future_to_url):
                yield future_to_url[future], future.result()
```

Sources: [trafilatura/downloads.py:405-439](), [trafilatura/settings.py:307]()

---

## File Processing Pipeline

For batch extraction from local HTML files, this pipeline recursively walks the input directory to generate files, then processes them in parallel batches with date constraints.

```mermaid
graph TB
    Start["file_processing_pipeline() — cli_utils.py:466"]
    Start --> GenFiles["generate_filelist() — cli_utils.py:223"]
    GenFiles --> MakeChunks["make_chunks() — utils.py"]
    MakeChunks --> ProcessPool["ProcessPoolExecutor — cli_utils.py:477"]

    ProcessPool --> FileBatch["File batch processing"]
    FileBatch --> FileProc["file_processing() — cli_utils.py:230"]
    FileProc --> OpenFile["Open & read HTML file"]
    OpenFile --> GetTS["Get file timestamps (stat)"]
    GetTS --> SetMaxDate["Set date_params['max_date']"]
    SetMaxDate --> ExamineFile["examine()"]
    ExamineFile --> Extract["extract() — core.py"]
    Extract --> WriteRes["write_result() — cli_utils.py:201"]

    ProcessPool --> IncCounter["Increment file counter & loop"]
    IncCounter --> NextBatch{"More batches?"}
    NextBatch -->|Yes| FileBatch
    NextBatch -->|No| Done["Complete"]
```
*Diagram: File Processing Pipeline*

### Details

- `generate_filelist()` recursively enumerates all files under the input directory without filtering [cli_utils.py:223-227]().
- Files are processed in batches of size `MAX_FILES_PER_DIRECTORY` (default 1000) to avoid memory overload [settings.py:311]().
- Each file's modification and creation times are fetched and passed as reference maximum dates for metadata extraction to limit future-dated content [cli_utils.py:237-248]().
- Processing runs in parallel with process pools for scalable CPU usage [cli_utils.py:466-487]().

Sources: [trafilatura/cli_utils.py:466-487](), [trafilatura/settings.py:311]()

---

## Output Handling

Output can be sent to stdout or written to files in an output directory, with optional backup of raw HTML.

```mermaid
graph TB
    write_result["write_result() — cli_utils.py:201"]
    write_result --> CheckResult{"result is None?"}
    CheckResult -->|Yes| ReturnEarly["return"]
    CheckResult -->|No| CheckOutDir{"args.output_dir?"}
    
    CheckOutDir -->|No| Stdout["Write to stdout"]
    CheckOutDir -->|Yes| DeterminePath["determine_output_path() — cli_utils.py:163"]
    
    DeterminePath --> CheckKeepDirs{"args.keep_dirs?"}
    CheckKeepDirs -->|Yes| PreserveStruc["Preserve input directory structure"]
    CheckKeepDirs -->|No| BucketDir["Use bucketed subdirectory by counter"]
    
    PathBuild --> CheckFileName{"new_filename passed?"}
    CheckFileName -->|Yes| UseNewName["Use new_filename"]
    CheckFileName -->|No| GenHashName["generate_hash_filename() — cli_utils.py:157"]
    
    UseNewName --> BuildFinalPath
    GenHashName --> BuildFinalPath
    PreserveStruc --> BuildFinalPath
    
    BuildFinalPath --> CheckDir["check_outputdir_status() — cli_utils.py:117"]
    CheckDir --> CreateDir["Create directory if needed"]
    CreateDir --> WriteFile["Write result to file"]
```
*Diagram: Output Handling Flow*

---

### File Naming and Directory Structure

Two naming strategies exist:

1. **Hash-based** (default):

   - Content is hashed using a bag-of-words SimHash function.
   - The hash is base64 URL-safe encoded for filename safety [cli_utils.py:149-156]().
   - This produces strong uniqueness with file names derived directly from content.

2. **Preserving Directory Structure** (`--keep-dirs`):

   - The original directory path relative to input directory is kept.
   - Original filename is stripped of extension; new extension matches output format [cli_utils.py:161-178]().
   - Useful for maintaining contextual organization of outputs.

To avoid too many files in one directory, outputs are stored in numbered subdirectories, each holding up to `MAX_FILES_PER_DIRECTORY` files (default 1000) [cli_utils.py:133-137](), [settings.py:311]().

---

### HTML Backup Option

If `--backup-dir` is specified, raw HTML of downloaded pages is archived using gzip compression with randomly generated unique filenames [cli_utils.py:181-191]().

This backup can be valuable for replication, debugging, or offline processing.

---

## URL Discovery Integration

The CLI provides integrated URL discovery to supplement or replace direct input.

```mermaid
graph TB
    Start["cli_discovery() — cli_utils.py:291"]
    Start --> LoadDict["load_input_dict()"]
    LoadDict --> CheckList{"--list?"}
    CheckList -->|Yes| ResetStore["url_store.reset()"]
    
    CheckList --> SetupFunc["Select discovery function (feed or sitemap)"]
    SetupFunc --> ThreadPool["ThreadPoolExecutor — max_workers=args.parallel"]
    ThreadPool --> ParallelDisc["Parallel discovery per input URL"]
    ParallelDisc --> AddURLs["url_store.add_urls()"]
    AddURLs --> CheckBuffer["Buffer threshold & --list?"]
    CheckBuffer -->|Yes| PrintList["print url_store.unvisited_urls"]
    PrintList --> ResetCaches["url_store.reset() & reset_caches()"]
    
    CheckBuffer -->|No| Continue["Continue discovery"]
    Continue --> MoreURLs{"More URLs to process?"}
    MoreURLs -->|Yes| ParallelDisc
    MoreURLs -->|No| ProcessURLs["url_processing_pipeline()"]

    ProcessURLs --> CheckExplore{"--explore?"}
    CheckExplore -->|Yes| BuildDict["build_exploration_dict() — cli_utils.py:334"]
    BuildDict --> Crawl["cli_crawler()"]
    CheckExplore -->|No| Exit["return exit code"]
    Crawl --> Exit
```
*Diagram: URL Discovery and Exploration Workflow*

### Discovery Modes Overview

| Mode           | CLI Flag     | Function             | Description                                         |
|----------------|--------------|----------------------|-----------------------------------------------------|
| **Feed discovery**    | `--feed`       | `find_feed_urls()`    | Find RSS/Atom/JSON feeds on homepages or feeds    |
| **Sitemap discovery** | `--sitemap`    | `sitemap_search()`   | Locate and parse XML sitemap files                  |
| **Exploration**       | `--explore`   | Combination           | Runs sitemap + feed discovery and focused crawl     |

Discovered URLs are merged into the URL store, providing deduplicated lists for batch extraction. The exploration mode further attempts focused crawling on domains with no returned URLs.

Sources: [trafilatura/cli_utils.py:291-331](), [trafilatura/feeds.py](), [trafilatura/sitemaps.py]()

---

### Exploration Mode Domain Differentiation

The `build_exploration_dict()` function detects input domains that yielded no results during discovery and constructs a URL list for focused crawling [cli_utils.py:334-348]():

```python
def build_exploration_dict(url_store, input_urls, args):
    input_domains = {extract_domain(u) for u in input_urls}
    found_domains = {extract_domain(u) for u in url_store.get_known_domains()}
    domains_to_crawl = input_domains - found_domains
    urls_to_crawl = [u for u in input_urls if extract_domain(u) in domains_to_crawl]
    return add_to_compressed_dict(urls_to_crawl, ...)
```

This approach improves coverage by fallbacks to crawling when discovery yields no URLs.

---

## Focused Crawler CLI

The CLI interface to the focused web crawler allows crawling a given domain with constraints, respecting robots.txt and politeness.

```mermaid
graph TB
    Start["cli_crawler() — cli_utils.py:351"]
    Start --> InitOpts["Create extractor options"]
    InitOpts --> CheckStore{"Has url_store?"}
    CheckStore -->|No| LoadURLs["spider.URL_STORE.add_urls()"]
    CheckStore -->|Yes| UseStore["Use provided url_store"]

    LoadURLs --> LoopDomains["Loop over domains"]
    UseStore --> LoopDomains

    LoopDomains --> GetStart["URL_STORE.get_url()"]
    GetStart --> InitCrawl["spider.init_crawl()"]

    InitCrawl --> CrawlLoop["While not done crawling"]
    CrawlLoop --> LoadBuffer["load_download_buffer()"]
    LoadBuffer --> BufferedResp["buffered_response_downloads()"]
    BufferedResp --> ProcessResp["spider.process_response()"]
    
    ProcessResp --> CheckCount["Crawl count >= threshold?"]
    CheckCount -->|Yes| BreakLoop["Break loop"]
    CheckCount -->|No| CrawlLoop

    BreakLoop --> DumpURLs["URL_STORE.dump_urls() — print URLs"]
    CrawlLoop --> DoneCheck["All domains done?"]
    DoneCheck -->|No| LoopDomains
    DoneCheck -->|Yes| DumpURLs
```
*Diagram: Focused Crawler Workflow*

The crawl manages state in the global `spider.URL_STORE` ([spider.py:248-272]()), applies polite rate limiting, and stops once a domain's maximum number of URLs (default 30) is reached. Extracted URLs are printed line-by-line to stdout.

Sources: [trafilatura/cli_utils.py:351-396](), [trafilatura/spider.py:228-353]()

---

## Probing Mode

The probing mode (`--probe`) performs light processing to detect whether input URLs possess sufficient extractable content. It uses a fast baseline extraction (`html2txt`) to estimate content presence before deeper extraction.

```mermaid
graph TB
    Start["probe_homepage() — cli_utils.py:399"]
    Start --> LoadURLs["load_input_urls()"]
    LoadURLs --> CreateOpts["args_to_extractor()"]
    CreateOpts --> BufferedDL["buffered_downloads()"]

    BufferedDL --> Baseline["html2txt() — baseline.py"]
    Baseline --> CheckLength["Length > min_extracted_size?"]
    CheckLength -->|No| SkipURL["Skip URL"]
    CheckLength -->|Yes| CheckAlpha["Check for alphabetic chars"]
    CheckAlpha -->|No| SkipURL
    CheckAlpha -->|Yes| CheckLang["If LANGID_FLAG & target_language, verify language"]

    CheckLang -->|No| PrintURL["Print URL"]
    CheckLang -->|Yes| LanguageCLF["language_classifier()"]
    LanguageCLF --> MatchLang{"Language matches?"}
    MatchLang -->|Yes| PrintURL
    MatchLang -->|No| SkipURL

    PrintURL --> NextURL{"More URLs?"}
    SkipURL --> NextURL
    NextURL -->|Yes| BufferedDL
    NextURL -->|No| Done["Finish"]
```
*Diagram: Probing Mode Workflow*

Useful to verify coverage of target content or quickly filter millions of URLs for promising pages without full heavy extraction.

Sources: [trafilatura/cli_utils.py:399-419](), [trafilatura/baseline.py]()

---

## Extraction Options Configuration

CLI arguments affecting extraction behavior are converted into an `Extractor` configuration object that drives the core extraction engine.

| CLI Option                | Extractor Field          | Functionality                                              |
|---------------------------|-------------------------|------------------------------------------------------------|
| `--output-format`          | `output_format`          | Output serialization format                                 |
| `-f`, `--fast`             | `fast`                   | Skip fallback extraction paths                              |
| `--formatting`             | `formatting`             | Include bold, italic, and other text formatting             |
| `--links`                 | `links`                  | Include links within content                                |
| `--images`                | `images`                 | Include image sources                                       |
| `--no-comments`           | `comments` (inverted)    | Exclude comment sections                                   |
| `--no-tables`             | `tables` (inverted)      | Exclude tables                                            |
| `--deduplicate`           | `dedup`                  | Enable deduplication filtering                             |
| `--target-language`       | `lang`                   | Language filtering by ISO 639-1 codes                      |
| `--with-metadata`         | `with_metadata`           | Extract and include metadata                               |
| `--only-with-metadata`    | `only_with_metadata`      | Output only documents with metadata                       |
| `--validate-tei`          | `tei_validation`          | Validate TEI-XML output                                  |
| `--precision`             | `focus='precision'`       | Favor precision (less noise)                             |
| `--recall`                | `focus='recall'`          | Favor recall (more text)                                 |
| `--config-file`           | `config` (config file path) | Override default configuration file                   |

The function `args_to_extractor()` performs this mapping and returns a configured Extractor instance [settings.py:175-194]().

```python
def args_to_extractor(args, url=None):
    options = Extractor(
        config=use_config(filename=args.config_file),
        output_format=args.output_format,
        formatting=args.formatting,
        precision=args.precision,
        recall=args.recall,
        comments=args.no_comments,
        tables=args.no_tables,
        dedup=args.deduplicate,
        lang=args.target_language,
        url=url,
        with_metadata=args.with_metadata,
        only_with_metadata=args.only_with_metadata,
        tei_validation=args.validate_tei,
    )
    for attr in ("fast", "images", "links"):
        setattr(options, attr, getattr(args, attr))
    return options
```

Sources: [trafilatura/settings.py:175-194](), [trafilatura/cli.py:94-133]()

---

## Exit Codes

To support automation and scripting, the CLI uses specific exit codes indicating success or failure states:

| Exit Code | Meaning                 | Condition                                             |
|-----------|-------------------------|-------------------------------------------------------|
| 0         | Success                 | All URLs processed with no or acceptable errors      |
| 1         | Partial failure         | Some URLs failed (error rate below 99%)               |
| 126       | Complete failure        | Nearly all URLs failed (error rate >= 99%)            |

The function `_define_exit_code(errors, total)` computes the error ratio and selects the appropriate exit code [cli_utils.py:422-431]():

```python
def _define_exit_code(errors, total):
    ratio = len(errors) / total if total > 0 else 0
    if ratio > 0.99:
        return 126
    if errors:
        return 1
    return 0
```

This mechanism facilitates robust integration in CI/CD pipelines or larger automated workflows.

Sources: [trafilatura/cli_utils.py:422-431](), [trafilatura/cli.py:239-240]()

---

## Usage Examples Summary

### Basic extraction

```bash
trafilatura -u "https://example.org/article"
trafilatura -i urls.txt
trafilatura --input-dir ./html_files/
cat page.html | trafilatura
```

### Output control

```bash
trafilatura -i urls.txt -o ./output/
trafilatura -i urls.txt --json -o ./output/
trafilatura --input-dir ./html_files/ --keep-dirs -o ./output/
trafilatura -i urls.txt -o ./output/ --backup-dir ./backup/
```

### URL discovery & crawling

```bash
trafilatura --sitemap "https://example.org" -o ./output/
trafilatura --feed "https://example.org" -o ./output/
trafilatura --explore "https://example.org" -o ./output/
trafilatura --sitemap "https://example.org" --list
trafilatura --crawl "https://example.org"
trafilatura --probe "https://example.org" --target-language en
trafilatura -i urls.txt --url-filter blog news -o ./output/
```

### Extraction options

```bash
trafilatura -i urls.txt -f -o ./output/            # fast mode (no fallbacks)
trafilatura -i urls.txt --formatting --links -o ./output/
trafilatura -i urls.txt --target-language en -o ./output/
trafilatura -i urls.txt --precision --deduplicate -o ./output/
trafilatura -i urls.txt --config-file custom.cfg -o ./output/
```

### Parallel processing

```bash
trafilatura -i urls.txt --parallel 8 -o ./output/
trafilatura --input-dir ./html_files/ --parallel 4 -o ./output/
```

Sources: [trafilatura/cli.py](), [tests/cli_tests.py]()

---

## Next Steps

For detailed technical descriptions of individual CLI subsystems, see the following child pages:

- [URL Processing Pipeline](#3.1) — URL download and extraction with parallel handling, domain-aware throttling, and Internet Archive fallback.
- [File Processing Pipeline](#3.2) — Local file batch processing, including directory traversal, parallel extraction, and cached HTML handling.
- [CLI Options and Parameters](#3.3) — Comprehensive reference of CLI flags, options, and usage examples.

---

# End of Command Line Interface Documentation

---

# Page: URL Processing Pipeline

# URL Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/crawls.rst](docs/crawls.rst)
- [docs/docs_tests.py](docs/docs_tests.py)
- [docs/downloads.rst](docs/downloads.rst)
- [docs/tests.rst](docs/tests.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [docs/url-management.rst](docs/url-management.rst)
- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of how Trafilatura’s command-line interface (CLI) processes URLs from various input sources such as files, command-line arguments, feeds, sitemaps, and single URLs. It describes the orchestration of URL loading, filtering, deduplication, parallel downloading with domain-aware throttling, fallback mechanisms including the Internet Archive, and the central `url_processing_pipeline()` function that manages the entire workflow.

The document assumes familiarity with Trafilatura’s extraction system and CLI usage. For related topics, consult:
- File-based extraction: [File Processing Pipeline](#3.2)
- URL discovery mechanisms: [Sitemap and Feed Processing](#5.1), [Focused Crawling](#5.2)
- CLI options: [CLI Options and Parameters](#3.3)

---

## Pipeline Overview

The URL processing pipeline converts raw URL inputs into extracted content outputs in a multi-stage, modular workflow:

- URL input acquisition from CLI parameters or input files
- URL cleaning, deduplication, filtering via a domain-aware data structure (`courlan.UrlStore`)
- Download queue loading with respect to politeness (throttling and per-domain delays)
- Parallel download execution via `buffered_downloads()` with thread pools
- Result processing including extraction, archiving, and writing outputs
- Error handling and optional retry from Internet Archive snapshots 

The following diagram summarizes the main flow controlled by the CLI utilities:

```mermaid
graph TB
    Input["Input Sources\n(-i, -u, --feed, --sitemap, etc.)"]
    Load["load_input_urls()\nRead raw URLs"]
    Convert["load_input_dict()\nadd_to_compressed_dict()"]
    Store["UrlStore\n(domain-aware URL store, courlan)"]

    Filter["URL Filtering\nBlacklist, url_filter"]
    Dedup["Deduplication\nIn UrlStore"]

    Pipeline["url_processing_pipeline()\nMain driver"]
    ListCheck{"--list flag?"}
    Print["print_unvisited_urls()"]

    QueueProc["download_queue_processing()\nMain download loop"]
    Buffer["load_download_buffer()\nDomain-aware throttling buffer"]
    Sleep["sleep(SLEEP_TIME)\nPoliteness delay"]

    Download["buffered_downloads()\nParallel downloads via ThreadPoolExecutor"]
    Parallel["Concurrent fetch_url() calls"]

    Process["process_result()\nexamine() + extract()"]
    Archive["archive_html()\nOptional backing up HTML"]
    Write["write_result()\nOutput results"]

    Errors["Error tracking\n(add failed URLs)"]
    ArchiveFallback["Internet Archive\nFallback downloads with --archived"]
    ExitCode["_define_exit_code()\nSet CLI exit status"]

    Input --> Load
    Load --> Convert
    Convert --> Store
    Store --> Filter
    Filter --> Dedup
    Dedup --> Pipeline

    Pipeline --> ListCheck
    ListCheck -->|Yes| Print
    ListCheck -->|No| QueueProc

    QueueProc --> Buffer
    Buffer --> Sleep
    Sleep --> Download
    Download --> Parallel
    Parallel --> Process

    Process --> Archive
    Process --> Write
    Parallel --> Errors

    QueueProc --> Errors
    Errors -->|--archived| ArchiveFallback
    ArchiveFallback --> ExitCode
    Errors -->|Done| ExitCode

    style Pipeline fill:#f9f9f9
    style QueueProc fill:#f9f9f9
    style Buffer fill:#e8e8e8
    style Download fill:#e8e8e8
```

**Sources:** [trafilatura/cli_utils.py:78-463](), [trafilatura/cli.py:210-241]()

---

## Input URL Sources

The pipeline accepts URLs from diverse input types configured via CLI arguments, normalized into a single list by the `load_input_urls()` function.

### Supported Input Methods

| CLI Parameter     | Description                                        | Method                     |
|-------------------|--------------------------------------------------|----------------------------|
| `-i, --input-file`| Read URLs line-by-line from UTF-8 encoded file   | File input                 |
| `-u, --URL`       | Single URL provided on command line               | Direct argument            |
| `--feed`          | Feed URL or discovery mode to extract feed URLs  | Feed discovery             |
| `--sitemap`       | Sitemap URL or sitemap discovery                   | Sitemap discovery          |
| `--crawl`         | Focused crawl starting from a given URL           | Focused crawler            |
| `--explore`       | Combined sitemap + crawl exploration               | Exploration mode           |
| `--probe`         | Homepage probing for extractable content           | Homepage check             |

### Input Loading Process

The `load_input_urls()` reads URLs based on the input methods hierarchy:
- If an input file is specified, it reads URLs line-by-line and strips whitespace.
- Otherwise, it checks known CLI URL arguments (e.g. `URL`, `crawl`, `feed`, etc.) and returns them as singleton lists.
- Finally, duplicates are removed while preserving order.

```mermaid
graph LR
    Args["CLI Arguments\n(args object)"]

    LoadInputUrls["load_input_urls()"]
    CheckFile{"args.input_file?"}
    ReadFile["Read file lines\nStrip whitespaces"]

    CheckArgs{"Check URL, crawl, explore,\nprobe, feed, sitemap args"}
    SingleURL["Extract single URL from CLI argument"]

    Dedup["Deduplicate URLs\n(list(dict.fromkeys()))"]
    Return["Return list[str]"]

    Args --> LoadInputUrls
    LoadInputUrls --> CheckFile
    CheckFile -->|Yes| ReadFile
    CheckFile -->|No| CheckArgs
    CheckArgs -->|Yes| SingleURL

    ReadFile --> Dedup
    SingleURL --> Dedup
    Dedup --> Return
```

**Sources:** [trafilatura/cli_utils.py:72-93]()

---

## URL Storage and Filtering

After loading URLs, the pipeline converts the raw list into a domain-aware dictionary to facilitate deduplication, filtering, and politeness during downloading.

### UrlStore Creation and Filtering Process

The function `load_input_dict()` calls `add_to_compressed_dict()` to:

- Deduplicate URLs
- Filter URLs against an optional blacklist and user-supplied `url_filter` patterns
- Validate URLs using `courlan.check_url()` (filter out invalid)
- Group URLs by domain, storing them in `courlan.UrlStore` with separate visited/unvisited sets

```mermaid
graph TB
    InputList["Raw list of URLs"]

    AddToDict["add_to_compressed_dict()"]
    DedupStep["Deduplicate URLs"]

    BlacklistCheck{"Blacklist provided?"}
    ApplyBlacklist["Filter URLs using\nURL_BLACKLIST_REGEX"]

    FilterCheck{"URL filter patterns provided?"}
    ApplyFilter["Keep URLs matching\nany url_filter patts"]

    StoreInit["Create UrlStore instance\ncompressed, strict=False"]
    AddUrls["Add filtered URLs to UrlStore\nvalidation & grouping"]

    Return["Return UrlStore"]
    
    InputList --> AddToDict
    AddToDict --> DedupStep
    DedupStep --> BlacklistCheck
    BlacklistCheck -->|Yes| ApplyBlacklist
    BlacklistCheck -->|No| FilterCheck
    ApplyBlacklist --> FilterCheck
    FilterCheck -->|Yes| ApplyFilter
    FilterCheck -->|No| StoreInit
    ApplyFilter --> StoreInit

    StoreInit --> AddUrls
    AddUrls --> Return
```

### `UrlStore` Characteristics

- Organizes URLs by hostname/domain for domain-aware processing
- Allows tracking of visited and unvisited URLs independently
- Enforces URL validation and duplicate suppression
- Supports compression to save memory on large batches

---

### Blacklist and URL Filter

- The blacklist file read by `load_blacklist()` provides exact URL patterns to exclude, normalized via regex.
- The `url_filter` argument includes substrings that must appear in URLs to be kept.

| Feature      | CLI Argument     | Implementation                    | Purpose                      |
|--------------|------------------|---------------------------------|------------------------------|
| URL Blacklist| `-b, --blacklist`| `load_blacklist()` + regex filter| Exclude unwanted URLs         |
| URL Filter   | `--url-filter`   | Filtering based on substring match| Include only URLs that match  |

**Sources:** [trafilatura/cli_utils.py:96-114](), [trafilatura/downloads.py:367-390]()

---

## Domain-Aware Buffering and Throttling

To ensure respectful crawling and avoid hammering single domains, the pipeline uses domain-aware buffering with throttling delays between downloads per domain.

### Buffer Loading via `load_download_buffer()`

The function `load_download_buffer(url_store, sleep_time)` requests up to a maximum batch of URLs from the `UrlStore` that satisfy the following:

- Respect a minimum delay (configured `time_limit`) since last request to their domain
- Provide URLs for domains whose delay window has elapsed
- If no URL available but the store is not done, it sleeps `sleep_time` seconds before retrying
- Return a buffer list of URLs ready to download and the updated `UrlStore`

```mermaid
graph TB
    UrlStore["UrlStore\n(domain-organized URLs)"]
    LoadBuffer["load_download_buffer()"]

    GetUrls["url_store.get_download_urls()\ntime_limit, max_urls"]
    TimeLimit["Per-domain time delay\nRespect time_limit"]
    CheckDone{"url_store.done?"}

    BufferEmpty{"Buffer empty but not done?"}
    Sleep["sleep(sleep_time)"]
    Retry["Retry loading buffer"]

    Return["Return bufferlist, url_store"]
    
    UrlStore --> LoadBuffer
    LoadBuffer --> GetUrls
    GetUrls --> TimeLimit
    TimeLimit --> CheckDone

    CheckDone -->|Yes| Return
    CheckDone -->|No| BufferEmpty

    BufferEmpty -->|Yes| Sleep
    BufferEmpty -->|No| Return
    Sleep --> Retry
    Retry --> GetUrls
```

### Politeness Parameters

- `SLEEP_TIME`: minimum delay between requests to a same domain (typically 5 seconds, configurable)
- `time_limit`: controls per-domain throttling window, often equal to `SLEEP_TIME`
- `max_urls`: max number of URLs to load into buffer per iteration (default very high)

The `UrlStore` internally tracks last access timestamp per domain and only returns URLs from domains with expired delay windows.

**Sources:** [trafilatura/downloads.py:393-402](), [trafilatura/cli_utils.py:273-288]()

---

## Download Queue Processing

The `download_queue_processing()` function is the core loop that iteratively:

- Loads buffers of URLs respecting politeness
- Launches parallel downloads via `buffered_downloads()` over the buffered URLs
- Processes each download result via extraction and output
- Tracks errors and continues until all URLs are processed

### Queue Processing Loop

```mermaid
graph TB
    Start["download_queue_processing()"]
    Init["Initialize errors = []\nsleep_time from config"]

    Loop{"url_store.done == False"}
    LoadBuf["load_download_buffer()\nthrottled URL batch"]

    BuffDownload["buffered_downloads()\nparallel download threads"]
    ProcessLoop["for each (url, result) in buffer"]

    CheckResult{"result is str?"}
    SetURL["options.url = url"]
    ProcResult["process_result()\nexamination + extraction"]
    IncrementCounter["counter += 1"]

    LogError["LOGGER.warning()\nrecord in errors"]

    EndLoop["Check if url_store.done"]
    Return["Return errors, counter"]

    Start --> Init
    Init --> Loop
    Loop -->|True| LoadBuf
    LoadBuf --> BuffDownload
    BuffDownload --> ProcessLoop

    ProcessLoop --> CheckResult
    CheckResult -->|Yes| SetURL
    CheckResult -->|No| LogError

    SetURL --> ProcResult
    ProcResult --> IncrementCounter
    IncrementCounter --> Loop
    LogError --> Loop

    Loop -->|False| Return
```

- If a download is a valid string, the `process_result()` function performs extraction and writes output.
- Errors are logged and tracked in a list.
- The loop continues requesting new buffers until `url_store.done` indicates all URLs processed.

**Sources:** [trafilatura/cli_utils.py:268-288]()

---

## Parallel Download Execution

Downloads execute concurrently using `buffered_downloads()`, a wrapper around `ThreadPoolExecutor`.

### Parallel Download Execution Architecture

```mermaid
graph TB
    BuffList["Buffered list of URLs"]
    BuffDownloads["buffered_downloads()"]

    Worker["partial(fetch_url, options)"]

    Executor["_buffered_downloads() ThreadPoolExecutor"]
    Chunk["make_chunks()\nchunksize=10000"]

    Submit["executor.submit(worker, url) for url in chunk"]
    Futures["future_to_url dict"]

    AsCompleted["as_completed(future_to_url)"]
    Yield["yield (url, result) pairs"]

    BuffList --> BuffDownloads
    BuffDownloads --> Worker
    Worker --> Executor

    Executor --> Chunk
    Chunk --> Submit
    Submit --> Futures
    Futures --> AsCompleted
    AsCompleted --> Yield
```

### Parameters

- The number of parallel threads is set via the CLI `--parallel` argument, capped at roughly CPU count or a default value. Internally used as `max_workers` in `ThreadPoolExecutor`.
- A chunk size of 10,000 URLs is used internally for submission batching.
- `partial()` is used to bind download options to the worker function, so threads only need a URL parameter.

The parallel executor enables efficient fetching of URLs across different domains simultaneously.

**Sources:** [trafilatura/downloads.py:405-427](), [trafilatura/cli_utils.py:278-280](), [trafilatura/settings.py:307]()

---

## Result Processing and Output

Each successfully downloaded HTML string is processed into extracted text (and optionally metadata), optionally archived, and written to disk or stdout.

### Processing Flow

```mermaid
graph LR
    Download["HTML string from fetch_url()"]

    ProcResult["process_result()"]

    BackupCheck{"args.backup_dir set?"}
    Archive["archive_html()\ncompress to .html.gz"]

    Examine["examine()\nSafety checks, extraction calls"]
    Extract["extract()\nCore extraction engine"]

    Write["write_result()"]
    OutputCheck{"args.output_dir set?"}

    ToFile["Write to file\n(determine_output_path())"]
    ToStdout["Write to stdout\n(sys.stdout.write())"]

    Counter["Increment output counter"]

    Download --> ProcResult
    ProcResult --> BackupCheck
    BackupCheck -->|Yes| Archive
    BackupCheck -->|No| Examine
    Archive --> Examine

    Examine --> Extract
    Extract --> Write
    Write --> OutputCheck

    OutputCheck -->|Yes| ToFile
    OutputCheck -->|No| ToStdout

    ToFile --> Counter
    ToStdout --> Counter
```

### Output Path Logic

- If `--keep-dirs` is enabled, the input directory structure and filenames are preserved.
- Otherwise, output filenames are generated by hashing content using a base64-encoded hash (`generate_bow_hash()`) to ensure uniqueness.
- If the number of files exceeds a threshold (`MAX_FILES_PER_DIRECTORY`), outputs are grouped into numbered subdirectories.
- Output format extension is determined by CLI argument (`--output-format`) with default `.txt`.

**Sources:** [trafilatura/cli_utils.py:251-265](), [trafilatura/cli_utils.py:163-186](), [trafilatura/cli_utils.py:201-220]()

---

## Pipeline Orchestration Function

The high-level function `url_processing_pipeline(args, url_store)` manages pipeline execution:

- Handles printing URL lists (`--list` flag), returning early
- Converts CLI arguments to extractor options (`args_to_extractor()`)
- Initializes counters based on URL count to trigger subdirectory creation if needed
- Runs `download_queue_processing()` on the main URL store
- If download errors occur and `--archived` flag is set, retries failed URLs using Internet Archive snapshots by:
  - Prepending archive URL prefixes
  - Creating a new `UrlStore`
  - Running `download_queue_processing()` again on archive URLs
- Calculates and returns proper exit status code for shell environment via `_define_exit_code()`

### Control Flow

```mermaid
graph TB
    Start["url_processing_pipeline(args, url_store)"]

    ListMode{"args.list == True?"}
    PrintUrls["url_store.print_unvisited_urls()"]
    ReturnFalse["return False"]

    InitOptions["args_to_extractor(args)"]
    UrlCount["url_store.total_url_number()"]

    CounterCheck{"UrlCount > MAX_FILES_PER_DIRECTORY?"}
    SetCounter["counter = 0"]
    SetCounterNeg["counter = -1"]

    QueueProc["download_queue_processing()"]
    GetErrors["errors, counter = result"]

    LogErrors["LOGGER.debug() error count"]

    ArchivedCheck{"args.archived?"}
    CreateArchiveStore["Create UrlStore for archive URLs"]
    AddArchiveUrls["Add archive prefix:\nweb.archive.org/web/20/"]

    ArchiveQueueProc["download_queue_processing() (archive)"]
    ArchiveErrors["archived_errors, _ = result"]

    DefineExit["_define_exit_code(errors, UrlCount)"]
    ReturnCode["return exit_code"]

    Start --> ListMode
    ListMode -->|Yes| PrintUrls
    PrintUrls --> ReturnFalse

    ListMode -->|No| InitOptions
    InitOptions --> UrlCount
    UrlCount --> CounterCheck

    CounterCheck -->|Yes| SetCounter
    CounterCheck -->|No| SetCounterNeg

    SetCounter --> QueueProc
    SetCounterNeg --> QueueProc

    QueueProc --> GetErrors
    GetErrors --> LogErrors
    LogErrors --> ArchivedCheck

    ArchivedCheck -->|Yes| CreateArchiveStore
    ArchivedCheck -->|No| DefineExit

    CreateArchiveStore --> AddArchiveUrls
    AddArchiveUrls --> ArchiveQueueProc
    ArchiveQueueProc --> ArchiveErrors
    ArchiveErrors --> DefineExit

    DefineExit --> ReturnCode
```

**Sources:** [trafilatura/cli_utils.py:434-463]()

---

## Error Handling and Exit Codes

The function `_define_exit_code(errors, total_url_count)` calculates the process exit status based on download success ratio:

- If more than 99% URLs failed → Exit code `126`: likely a configuration or network issue
- If some but less than 99% failed → Exit code `1`: partial failure, errors present
- If no errors → Exit code `0`: success

### Exit Code Logic

```mermaid
graph TB
    Errors["List of error URLs"]
    Total["Total URL count"]

    CalcRatio["ratio = len(errors) / total"]

    Check99{"ratio > 0.99?"}
    Return126["return 126\n(Almost all failed)"]

    CheckAny{"errors exist?"}
    Return1["return 1\n(Some failures)"]

    Return0["return 0\n(Success)"]

    Errors --> CalcRatio
    Total --> CalcRatio
    CalcRatio --> Check99

    Check99 -->|Yes| Return126
    Check99 -->|No| CheckAny

    CheckAny -->|Yes| Return1
    CheckAny -->|No| Return0
```

### Internet Archive Fallback

When the `--archived` flag is active, `url_processing_pipeline` uses the Internet Archive Wayback Machine as a fallback to retrieve unavailable pages:

- Creates a new `UrlStore` with URLs prefixed by `https://web.archive.org/web/20/`
- Runs the download loop again on archived URLs
- Returns exit status based on archive retrieval success

---

## Discovery Integration

The function `cli_discovery(args)` combines URL discovery options with the URL processing pipeline:

- Loads initial URL store from inputs
- Uses thread pool to concurrently perform discovery requests:
  - `find_feed_urls()` if `--feed`
  - `sitemap_search()` if `--sitemap`
- Adds discovered URLs to main `UrlStore`
- In `--list` mode, periodically flushes and prints URLs while resetting caches
- Passes resulting URL store and args to `url_processing_pipeline()`
- If `--explore` is set, initiates focused crawling with `cli_crawler()` as fallback

### Discovery Control Flow

```mermaid
graph TB
    Start["cli_discovery(args)"]
    LoadDict["load_input_dict()\nInitial URL store"]
    DumpUrls["input_urls = url_store.dump_urls()"]

    CheckList{"args.list?"}
    ResetStore["url_store.reset()"]

    InitOptions["args_to_extractor(args)"]
    SelectFunc{"args.feed?"}
    FeedFunc["partial(find_feed_urls)"]
    SitemapFunc["partial(sitemap_search)"]

    ThreadPool["ThreadPoolExecutor\n(max_workers=parallel)"]
    Submit["Submit discovery for each URL"]

    ProcessFutures["as_completed(futures)"]
    AddUrls["url_store.add_urls(result)"]

    BufferCheck{"--list flag &\nbuffer full?"}
    PrintReset["Print URLs & reset store"]
    ResetCaches["reset_caches()"]

    UrlPipeline["url_processing_pipeline()"]
    GetExitCode["exit_code = result"]

    ExploreCheck{"args.explore?"}
    BuildExplore["build_exploration_dict()"]
    Crawler["cli_crawler()"]

    Return["return exit_code"]

    Start --> LoadDict
    LoadDict --> DumpUrls
    DumpUrls --> CheckList

    CheckList -->|Yes| ResetStore
    CheckList -->|No| InitOptions
    ResetStore --> InitOptions

    InitOptions --> SelectFunc
    SelectFunc -->|feed| FeedFunc
    SelectFunc -->|sitemap| SitemapFunc

    FeedFunc --> ThreadPool
    SitemapFunc --> ThreadPool

    ThreadPool --> Submit
    Submit --> ProcessFutures
    ProcessFutures --> AddUrls

    AddUrls --> BufferCheck
    BufferCheck -->|Yes| PrintReset
    BufferCheck -->|No| ProcessFutures
    PrintReset --> ResetCaches
    ResetCaches --> ProcessFutures

    ProcessFutures --> UrlPipeline
    UrlPipeline --> GetExitCode
    GetExitCode --> ExploreCheck

    ExploreCheck -->|Yes| BuildExplore
    ExploreCheck -->|No| Return
    BuildExplore --> Crawler
    Crawler --> Return
```

This function enables seamless integration of discovery and extraction operations using parallelism and caching strategies.

**Sources:** [trafilatura/cli_utils.py:291-331](), [trafilatura/cli_utils.py:334-348]()

---

## Key Functions Reference

| Function Name                | Location                     | Description                                             |
|-----------------------------|------------------------------|---------------------------------------------------------|
| `load_input_urls()`          | `cli_utils.py:72-93`          | Reads URLs from CLI or input file                        |
| `load_blacklist()`           | `cli_utils.py:96-107`         | Reads blacklist URL patterns from file                   |
| `load_input_dict()`          | `cli_utils.py:104-114`        | Converts URL list to domain-aware `UrlStore`             |
| `add_to_compressed_dict()`   | `downloads.py:367-390`        | Filters and builds compressed `UrlStore`                 |
| `load_download_buffer()`     | `downloads.py:393-402`        | Returns throttled buffered lists from `UrlStore`         |
| `buffered_downloads()`       | `downloads.py:419-427`        | Parallel download executor using threads                  |
| `download_queue_processing()`| `cli_utils.py:268-288`        | Main download and extraction loop                         |
| `process_result()`           | `cli_utils.py:251-265`        | Processes HTML extraction and writes output              |
| `url_processing_pipeline()`  | `cli_utils.py:434-463`        | Orchestrates entire processing pipeline                   |
| `_define_exit_code()`        | `cli_utils.py:422-431`        | Returns shell exit code based on download error ratio    |
| `cli_discovery()`            | `cli_utils.py:291-331`        | Integrates feed and sitemap URL discovery with pipeline  |
| `archive_html()`             | `cli_utils.py:181-191`        | Compresses and archives raw HTML to backup directory     |
| `write_result()`             | `cli_utils.py:193-220`        | Writes extracted results to file or stdout                |

**Sources:** [trafilatura/cli_utils.py:1-512](), [trafilatura/downloads.py:1-526]()

---

This completes the detailed technical overview of the URL processing pipeline as implemented in Trafilatura's command-line interface.

---

# Page: File Processing Pipeline

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)

</details>



## Purpose and Scope

The file processing pipeline in Trafilatura is designed to handle extraction of textual content from HTML files present on the local filesystem rather than downloading them from the web. It is primarily activated via the CLI `--input-dir` option to process entire directory trees of cached or stored HTML documents efficiently. The pipeline supports parallel extraction and robust error handling for large batch processing.

This page documents how local files and directories are ingested, how extraction is conducted in parallel from cached HTML content using `file_processing_pipeline()`, and the role of the wrapper function `examine()` in enforcing size limits and error handling.

For web downloads and URL processing, please refer to [URL Processing Pipeline](#3.1).

---

## Pipeline Overview

The local file processing pipeline orchestrates the ingestion of files by walking directory trees, batching the files into chunks, then using multiprocessing to extract content in parallel. Extraction from each file invokes `examine()`, a wrapper that applies document size validations and guards against exceptions while delegating actual content extraction to the core engine.

```mermaid
graph TB
    CLIEntry["CLI Entry Point<br/>--input-dir option"]
    Pipeline["file_processing_pipeline() <br/>cli_utils.py:466-487"]
    GenFiles["generate_filelist()<br/>Directory walk<br/>cli_utils.py:223-228"]
    Chunking["make_chunks()<br/>Batch by MAX_FILES_PER_DIRECTORY"]
    PoolExec["ProcessPoolExecutor<br/>Parallel workers"]
    FileProc["file_processing()<br/>Per-file extraction<br/>cli_utils.py:230-249"]
    ReadFile["Read HTML from disk<br/>open(filename, 'rb')"]
    FileStat["stat() timestamps"]
    SetDate["Set max_date from earliest file timestamp"]
    Examine["examine() wrapper<br/>cli_utils.py:489-511"]
    CoreExtract["extract()<br/>Core extraction engine"]
    WriteOut["write_result()<br/>Output management"]
    CounterDir["Counter-based output directory organization"]
    
    CLIEntry --> Pipeline
    Pipeline --> GenFiles
    GenFiles --> Chunking
    Chunking --> PoolExec
    PoolExec --> FileProc
    FileProc --> ReadFile
    ReadFile --> FileStat
    FileStat --> SetDate
    SetDate --> Examine
    Examine --> CoreExtract
    CoreExtract --> WriteOut
    WriteOut --> CounterDir

    style Pipeline fill:#e1f5ff
    style FileProc fill:#e1f5ff
    style Examine fill:#fff4e1
```

*Diagram: Complete file processing pipeline*

Sources: [trafilatura/cli_utils.py:223-249](), [trafilatura/cli_utils.py:466-487](), [trafilatura/cli_utils.py:489-511](), [trafilatura/cli.py:225-226]()

---

## Directory Traversal and File Discovery

The initial step in file processing is to enumerate all files for extraction under the user-specified input directory. This is accomplished by the function `generate_filelist()` which recursively walks the directory tree and yields full file paths.

```mermaid
graph LR
    InputDir["Input directory (args.input_dir)"]
    Walk["os.walk() recursion"]
    GenFiles["generate_filelist() generator<br/>cli_utils.py:223-228"]
    FullPath["path.join(root, filename)<br/>Full paths yielded"]
    Output["File paths to processing queue"]
    
    InputDir --> Walk
    Walk --> GenFiles
    GenFiles --> FullPath
    FullPath --> Output
```

Details:
- Uses Python's `os.walk()` to recursively visit directories and files.
- Yields file paths lazily, minimizing memory footprint.
- Supports any depth directory structures with arbitrary filenames.

Sample logic (simplified):

```python
def generate_filelist(inputdir):
    for root, dirs, files in walk(inputdir):
        for fname in files:
            yield path.join(root, fname)
```

Sources: [trafilatura/cli_utils.py:223-228](), [tests/cli_tests.py:400-401]()

---

## Parallel Extraction Architecture

`file_processing_pipeline()` builds on file discovery to perform extraction in parallel, using `ProcessPoolExecutor` to exploit multiple CPU cores.

```mermaid
graph TB
    Pipeline["file_processing_pipeline()"]
    Executor["ProcessPoolExecutor<br/>max_workers=args.parallel"]
    BatchFiles["make_chunks()<br/>Batch files by MAX_FILES_PER_DIRECTORY"]
    WorkerFunc["file_processing() partial<br/>with args and counter"]
    MapCall["executor.map()<br/>chunksize=10"]
    WorkerProcesses["Multiple Worker Processes"]
    OutputCounter["Output file counter<br/>track total files processed"]

    Pipeline --> BatchFiles
    BatchFiles --> WorkerFunc
    WorkerFunc --> MapCall
    Executor --> MapCall
    MapCall --> WorkerProcesses
    WorkerProcesses --> OutputCounter
```

Key points:
- The file list is chunked into batches sized by `MAX_FILES_PER_DIRECTORY` (default 1000).
- Each worker process handles a set of files concurrently with a chunksize of 10 for load balancing.
- The file counter organizes output directories and filenames systematically.
- Extraction timeout is enforced per file to avoid blocking on problematic inputs.

Batch processing example snippet:

```python
with ProcessPoolExecutor(max_workers=args.parallel) as executor:
    for batch in make_chunks(generate_filelist(args.input_dir), MAX_FILES_PER_DIRECTORY):
        if filecounter < 0 and len(batch) >= MAX_FILES_PER_DIRECTORY:
            filecounter = 0
        worker = partial(file_processing, args=args, counter=filecounter, options=options)
        executor.map(worker, batch, chunksize=10, timeout=timeout)
        if filecounter >= 0:
            filecounter += len(batch)
```

Parameters:

| Parameter              | Source                   | Default             | Purpose                                    |
|------------------------|--------------------------|---------------------|--------------------------------------------|
| `args.parallel`        | CLI argument (`--parallel`) | `PARALLEL_CORES` (`min(CPU_COUNT,16)`) | Number of parallel extraction workers      |
| `MAX_FILES_PER_DIRECTORY` | `settings.py` (#311)       | 1000                | Batch size for directory partitioning     |
| `EXTRACTION_TIMEOUT`   | Config file              | Varies              | Timeout per file extraction in seconds    |
| `chunksize`            | Hardcoded                | 10                  | Chunk size passed to `executor.map()`     |

Sources: [trafilatura/cli_utils.py:466-487](), [trafilatura/settings.py:307-312](), [tests/cli_tests.py:386-408]()

---

## Individual File Processing Details

The `file_processing()` function manages the entire extraction flow for a single file:

```mermaid
graph TB
    FileProc["file_processing(filename, args, counter, options)"]
    OptionsCreate["Create or reuse Extractor<br/>args_to_extractor()"]
    SetSource["options.source = filename"]
    FileOpen["open(filename, 'rb')"]
    FileRead["Read raw HTML bytes"]
    FileStat["os.stat(filename)"]
    DateSet["Set max_date in options.date_params"]
    CallExamine["examine() wrapper"]
    WriteResult["write_result() output handling"]

    FileProc --> OptionsCreate
    OptionsCreate --> SetSource
    SetSource --> FileOpen
    FileOpen --> FileRead
    FileRead --> FileStat
    FileStat --> DateSet
    DateSet --> CallExamine
    CallExamine --> WriteResult
```

Functionally:
- Reads the HTML file in binary mode.
- Fetches file creation/modification time to constrain extraction dates.
- Passes the content through the `examine()` function which wraps extraction with validations and error handling.
- Writes results either to files or stdout respecting output directory organization and CLI flags.

Timestamp extraction example:

```python
file_stat = stat(filename)
ref_timestamp = min(file_stat.st_ctime, file_stat.st_mtime)
options.date_params["max_date"] = datetime.fromtimestamp(ref_timestamp).strftime("%Y-%m-%d")
```

This ensures extraction honors the file's archival timestamp, preventing dates later than the file modification date from being extracted.

Sources: [trafilatura/cli_utils.py:230-249](), [trafilatura/cli_utils.py:241-247](), [tests/cli_tests.py:399-406]()

---

## The `examine()` Wrapper Function

`examine()` is a crucial function wrapping the core extraction to ensure robustness and enforce file size constraints.

```mermaid
graph TB
    Input["Input: HTML string or bytes"]
    CheckNone["Check if document is None or empty"]
    SizeCheck["Check length with is_acceptable_length()"]
    CallExtract["Call extract() core extraction"]
    ExceptionCatch["except Exception"]
    LogError["Log error to sys.stderr"]
    ReturnResult["Return extraction result or None"]

    Input --> CheckNone
    CheckNone -->|None or empty| ReturnResult
    CheckNone --> SizeCheck
    SizeCheck -->|Fail size limit| ReturnResult
    SizeCheck --> CallExtract
    CallExtract --> ReturnResult
    ExceptionCatch --> LogError
    LogError --> ReturnResult
```

Responsibilities:
- Returns `None` immediately if input is empty or None.
- Validates document length against minimum and maximum thresholds using `is_acceptable_length()`.
- Calls the core extraction function `extract()`.
- Catches all exceptions, logging detailed tracebacks to `sys.stderr` without interrupting processing.
- Returns the extracted string on success or `None` on failure.

Excerpt (simplified):

```python
def examine(htmlstring, args):
    if htmlstring is None:
        return None
    if not is_acceptable_length(len(htmlstring), options):
        return None
    try:
        result = extract(htmlstring, ...)
        return result
    except Exception as err:
        sys.stderr.write(f"ERROR: {str(err)}\n{traceback.format_exc()}\n")
        return None
```

This defensive approach makes the batch processing robust against corrupted or unsupported files.

Sources: [trafilatura/cli_utils.py:489-511](), [tests/cli_tests.py:167-176]()

---

## Output Management

Extracted content is written either to standard output or files depending on CLI options and output directory configuration.

```mermaid
graph TB
    Result["Extraction Result String"]
    CheckNone{"Is result None?"}
    CheckOutputDir{"Is args.output_dir set?"}
    KeepDirsFlag{"Is args.keep_dirs True?"}
    PreserveDirs["Preserve input directory structure"]
    CounterBasedDirs["Use counter-based subdirectories"]
    DeterminePath["determine_output_path()"]
    CheckDir["check_outputdir_status()"]
    WriteFile["Write content to output file"]
    WriteStdout["Write content to stdout"]

    Result --> CheckNone
    CheckNone -->|Yes| End["Skip writing"]
    CheckNone -->|No| CheckOutputDir
    CheckOutputDir -->|No| WriteStdout
    CheckOutputDir -->|Yes| KeepDirsFlag
    KeepDirsFlag -->|Yes| PreserveDirs
    KeepDirsFlag -->|No| CounterBasedDirs
    PreserveDirs --> DeterminePath
    CounterBasedDirs --> DeterminePath
    DeterminePath --> CheckDir
    CheckDir --> WriteFile
```

### Directory Structure Preservation

When the `--keep-dirs` flag is used, the pipeline preserves input directory trees and filenames, only changing the file extension to match the output format.

```python
if args.keep_dirs:
    original_dir = STRIP_DIR.sub("", orig_filename)  # strips filename, keeps directories
    destination_dir = path.join(args.output_dir, original_dir)
    filename = STRIP_EXTENSION.sub("", orig_filename)  # strips extension
```

### Counter-Based Directory Organization

Without `--keep-dirs`, files are grouped into numbered subdirectories based on file count batches:

```python
def determine_counter_dir(dirname: str, c: int) -> str:
    c_dir = str(int(c / MAX_FILES_PER_DIRECTORY) + 1) if c >= 0 else ""
    return path.join(dirname, c_dir)
```

This strategy avoids extremely large output directories and organizes results systematically.

Sources: [trafilatura/cli_utils.py:141-187](), [trafilatura/cli_utils.py:201-221](), [tests/cli_tests.py:236-247]()

---

## Configuration and Settings

File processing extraction honors the same configuration options as URL processing but applies file-specific constraints and parameters.

Key configuration options affecting file processing:

| Option               | Location                | Effect                                              |
|----------------------|-------------------------|-----------------------------------------------------|
| `parallel`           | CLI `--parallel`        | Number of parallel extraction workers               |
| `EXTRACTION_TIMEOUT` | Config file             | Timeout (seconds) per file extraction                |
| `MIN_FILE_SIZE`      | Config file             | Minimum file size allowed for processing             |
| `MAX_FILE_SIZE`      | Config file             | Maximum file size allowed for processing             |
| `fast`               | CLI flag `--fast`       | Disable fallback extractors for faster extraction   |
| `deduplicate`        | CLI flag `--deduplicate`| Enable filtering out duplicate content               |

Users may specify a custom configuration file using `--config-file`. This results in the extraction options being regenerated accordingly via `args_to_extractor()`.

Sample from tests reflecting configuration usage:

```python
testargs = ["", "--input-dir", "/dev/null", "--config-file", "newsettings.cfg"]
args = parse_args(testargs)
args.config_file = path.join(RESOURCES_DIR, args.config_file)
options = args_to_extractor(args)
```

Sources: [trafilatura/cli_utils.py:466-487](), [trafilatura/settings.py:175-194](), [tests/cli_tests.py:410-422]()

---

## Comparison: File Processing vs URL Processing

| Aspect            | File Processing                               | URL Processing                                  |
|-------------------|-----------------------------------------------|------------------------------------------------|
| **Entry function**| `file_processing_pipeline()`                   | `url_processing_pipeline()`                     |
| **Input source**  | Local filesystem files and directories          | Downloaded web pages                             |
| **Parallelism**   | Multiprocessing with `ProcessPoolExecutor`      | Multithreading with `ThreadPoolExecutor`        |
| **Metadata**      | File timestamps used for date bounding          | HTTP headers and HTML metadata                   |
| **Rate Limiting** | No domain throttling                             | Domain-aware download throttling                  |
| **Source tracking**| File paths set in `options.source`               | URLs set in `options.url`                         |
| **Backup**        | No backup/archiving                              | Backup dirs and Internet Archive fallback available |
| **Extraction**    | Same core extraction engine                       | Same core extraction engine                       |

Use file processing when handling pre-downloaded HTML caches or large archives without network connectivity. Use URL processing pipeline when directly downloading and extracting fresh web content with network-aware politeness controls.

Sources: [trafilatura/cli_utils.py:230-249](), [trafilatura/cli_utils.py:268-289](), [trafilatura/cli_utils.py:434-463]()

---

## Error Handling and Robustness

Resilience is integral to the file processing pipeline because it often handles numerous files of unknown quality. `file_processing()` wraps extraction calls in try-except blocks that log failures and continue processing subsequent files.

```mermaid
graph TB
    file_processing["file_processing()"]
    TryBlock["try ... except Exception"]
    EmptyCheck["Check None or empty document"]
    SizeCheck["Validate length with is_acceptable_length()"]
    ExtractCall["Call extract()"]
    ExceptionHandler["Catch and log exceptions"]
    LogError["Write error to sys.stderr"]
    ContinueProcessing["Continue to next file"]

    file_processing --> TryBlock
    TryBlock --> EmptyCheck
    EmptyCheck --> SizeCheck
    SizeCheck --> ExtractCall
    ExtractCall --> ContinueProcessing
    ExceptionHandler --> LogError
    LogError --> ContinueProcessing
```

- Checks input validity before extraction.
- Prevents crashes by catching all extraction-related errors.
- Logs detailed traceback information for diagnosis.
- Allows smooth batch processing even if single files are corrupt or problematic.

Sources: [trafilatura/cli_utils.py:489-511](), [tests/cli_tests.py:167-176]()

---

## Performance Considerations

- **Process Pool Scaling:** `args.parallel` defaults to `min(CPU_COUNT, 16)` balancing CPU utilization and resource constraints.
- **Batch Size:** `MAX_FILES_PER_DIRECTORY` controls batch size and directory grouping; larger sizes reduce overhead but increase memory usage.
- **Timeouts:** `EXTRACTION_TIMEOUT` prevents individual files from stalling the pipeline.
- **Memory Usage:** Using generators for file discovery avoids large memory consumption when processing big directory trees.

Sources: [trafilatura/cli_utils.py:470-486](), [trafilatura/settings.py:307-312]()

---

## Integration with Core Extraction

Ultimately, `file_processing()` configures an `Extractor` instance per file batch via `args_to_extractor()`:

```python
options = args_to_extractor(args)
options.source = filename
```

The extracted result is produced by calling:

```python
result = examine(htmlstring, args)
```

Which internally calls:

```python
extracted = extract(htmlstring, options=options, url=None, fast=args.fast)
```

The core extraction engine handles content isolation, HTML processing, and extraction cascades as detailed on [Main Extraction Pipeline](#2.1).

Sources: [trafilatura/cli_utils.py:230-249](), [trafilatura/cli_utils.py:489-511](), [trafilatura/core.py]()

---

This concludes the detailed documentation of the Trafilatura File Processing Pipeline, covering directory input handling, parallel extraction from cached HTML, and the robust extraction wrapper `examine()`.

---

# Page: CLI Options and Parameters

# CLI Options and Parameters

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
- [tests/cli_tests.py](tests/cli_tests.py)
- [tests/downloads_tests.py](tests/downloads_tests.py)
- [trafilatura/cli.py](trafilatura/cli.py)
- [trafilatura/cli_utils.py](trafilatura/cli_utils.py)
- [trafilatura/downloads.py](trafilatura/downloads.py)

</details>



This page provides a comprehensive reference for all command-line interface options and parameters available in trafilatura. It documents each flag, its purpose, valid values, and usage examples. It covers input and output options, extraction presets, format flags, navigation options, and filtering options. This reference is aimed at developers and advanced users who want fine control over the CLI tool's behavior.

For information about CLI processing pipelines and workflows, see [URL Processing Pipeline](#3.1) and [File Processing Pipeline](#3.2). For programmatic configuration using Python, see [Configuration Options](#7.3).

---

## CLI Architecture Overview

The trafilatura CLI is built using Python’s `argparse` module with a modular organization of argument groups. The CLI entry point is the `main()` function [trafilatura/cli.py:188-243](), which calls `parse_args()`, `process_args()`, and various processing functions.

Arguments are defined and organized in `add_args()` [trafilatura/cli.py:49-154]() into groups:

- Input: defining sources of documents (files, URLs, directories)
- Output: defining where/how extracted output is stored
- Navigation: options for discovering URLs via sitemaps, feeds, crawling
- Extraction: options for content extraction presets and features
- Format: output format choices and shorthand flags

The CLI uses mapping functions (`map_args`) to unify shorthand flags into explicit options.

Extraction options are internally mapped to the `Extractor` class attributes [trafilatura/settings.py:63-194]() for consistent downstream processing.

### Architectural Flow Diagram

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main["main()<br/>cli.py:188"]
        parse_args["parse_args()<br/>cli.py:174"]
        process_args["process_args()<br/>cli.py:198"]
    end

    subgraph "Argument Definition"
        add_args["add_args()<br/>cli.py:49"]
        group1["Input Group<br/>URLs, files, directories"]
        group2["Output Group<br/>File writing options"]
        group3["Navigation Group<br/>Crawling and discovery"]
        group4["Extraction Group<br/>Content processing"]
        group5["Format Group<br/>Output format selection"]
    end

    subgraph "Processing Functions"
        cli_discovery["cli_discovery()<br/>cli_utils.py:291"]
        cli_crawler["cli_crawler()<br/>cli_utils.py:351"]
        probe_homepage["probe_homepage()<br/>cli_utils.py:399"]
        file_processing_pipeline["file_processing_pipeline()<br/>cli_utils.py:466"]
        url_processing_pipeline["url_processing_pipeline()<br/>cli_utils.py:434"]
    end

    subgraph "Configuration Mapping"
        args_to_extractor["args_to_extractor()<br/>settings.py:175"]
        Extractor["Extractor class<br/>settings.py:63"]
    end

    main --> parse_args
    parse_args --> add_args
    add_args --> group1
    add_args --> group2
    add_args --> group3
    add_args --> group4
    add_args --> group5
    
    parse_args --> process_args

    process_args --> cli_discovery
    process_args --> cli_crawler
    process_args --> probe_homepage
    process_args --> file_processing_pipeline
    process_args --> url_processing_pipeline

    process_args --> args_to_extractor
    args_to_extractor --> Extractor
```

Sources: [trafilatura/cli.py:1-244](), [trafilatura/cli_utils.py:1-512](), [trafilatura/settings.py:63-194]()

---

## Argument Groups and Mutual Exclusivity

The CLI argument parser utilizes mutually exclusive groups to prevent conflicting options within these main sets:

- **Input Group**: exclusive among `-i/--input-file` (batch URLs file), `--input-dir` (local files), and `-u/--URL` (single URL)
- **Navigation Group**: exclusive among `--feed`, `--sitemap`, `--crawl`, `--explore`, `--probe`
- **Format Group**: exclusive among `--output-format`, `--csv`, `--html`, `--json`, `--markdown`, `--xml`, `--xmltei`

Other extraction and output options can co-exist freely.

### Groups and Exclusivity Diagram

```mermaid
graph TB
    subgraph "Input Group (Mutually Exclusive)"
        input_file["-i, --input-file<br/>Read URLs from file"]
        input_dir["--input-dir<br/>Process local HTML files"]
        url_flag["-u, --URL<br/>Single URL download"]
    end
    
    subgraph "Navigation Group (Mutually Exclusive)"
        feed["--feed<br/>Find and process feeds"]
        sitemap["--sitemap<br/>Find and process sitemaps"]
        crawl["--crawl<br/>Focused crawler"]
        explore["--explore<br/>Sitemap + crawl combination"]
        probe["--probe<br/>Content probe"]
    end
    
    subgraph "Format Group (Mutually Exclusive)"
        output_format["--output-format<br/>txt/csv/json/xml/xmltei/html/markdown"]
        csv["--csv<br/>Shorthand for CSV"]
        html["--html<br/>Shorthand for HTML"]
        json["--json<br/>Shorthand for JSON"]
        markdown["--markdown<br/>Shorthand for Markdown"]
        xml["--xml<br/>Shorthand for XML"]
        xmltei["--xmltei<br/>Shorthand for XML-TEI"]
    end
    
    subgraph "Output Group (Compatible)"
        list["--list<br/>Print URLs only"]
        output_dir["-o, --output-dir<br/>Output directory"]
        backup_dir["--backup-dir<br/>HTML backup directory"]
        keep_dirs["--keep-dirs<br/>Preserve directory structure"]
    end
    
    subgraph "Extraction Group (Compatible)"
        fast["-f, --fast<br/>Skip fallback algorithms"]
        formatting["--formatting<br/>Include text formatting"]
        links["--links<br/>Include hyperlinks"]
        images["--images<br/>Include image sources"]
        no_comments["--no-comments<br/>Exclude comments"]
        no_tables["--no-tables<br/>Exclude tables"]
        with_metadata["--with-metadata<br/>Extract metadata"]
        only_with_metadata["--only-with-metadata<br/>Require metadata"]
        target_language["--target-language<br/>ISO 639-1 code"]
        deduplicate["--deduplicate<br/>Filter duplicates"]
        config_file["--config-file<br/>Custom settings file"]
        precision["--precision<br/>Favor precision"]
        recall["--recall<br/>Favor recall"]
    end
    
    subgraph "Other Options (Compatible)"
        parallel["--parallel N<br/>Threads"]
        blacklist["-b, --blacklist<br/>URL blacklist file"]
        archived["--archived<br/>Use Internet Archive"]
        url_filter["--url-filter<br/>URL pattern filters"]
        verbose["-v, --verbose<br/>Logging level"]
        version["--version<br/>Show version"]
    end
```

Sources: [trafilatura/cli.py:27-171]()

---

## Input Options

Options defining input sources for processing. These are mutually exclusive.

### -i, --input-file

Read URLs from a file to process in batch.

- **Type:** `str`
- **Mutually exclusive with:** `--input-dir`, `-u/--URL`
- **Implementation:** Reads UTF-8 file lines as URLs, strips whitespace, preserves order, deduplicates [trafilatura/cli_utils.py:74-93]()

**Example:**

```bash
trafilatura -i urls.txt -o output/
trafilatura -i urls.txt --json -o results/ --parallel 4
```

### --input-dir

Process local HTML files recursively from the specified directory.

- **Type:** `str`
- **Mutually exclusive with:** `-i/--input-file`, `-u/--URL`
- **Implementation:** Uses `generate_filelist()` to walk directory tree for files to process [trafilatura/cli_utils.py:223-228](), processes with `file_processing_pipeline()` [trafilatura/cli_utils.py:466-486]()

**Example:**

```bash
trafilatura --input-dir htmlfiles/ -o output/
trafilatura --input-dir htmlfiles/ --parallel 8 --xml
```

File timestamps influence maximum date for metadata extraction [trafilatura/cli_utils.py:241-245]().

### -u, --URL

Process a single URL by downloading and extracting.

- **Type:** `str`
- **Mutually exclusive with:** `-i/--input-file`, `--input-dir`
- **Implementation:** Single URL enqueued in download pipeline [trafilatura/cli.py:157-160]()

**Example:**

```bash
trafilatura -u "https://example.org/article"
trafilatura -u "https://example.org" --xml -o output/
```

### Standard Input

If no input option is specified, the CLI reads HTML from standard input and extracts it directly.

**Example:**

```bash
cat page.html | trafilatura
curl https://example.org | trafilatura --json
```

Sources: [trafilatura/cli.py:39-49](), [trafilatura/cli_utils.py:74-94, 223-245]()

---

## Output Options

Options controlling output destination and preservation.

### --list

Display URL list only without downloading or extracting text.

- **Type:** `flag` (boolean)
- **Default:** `False`
- **Implementation:** The URL queue is enumerated and printed, skipping download and extraction [trafilatura/cli_utils.py:435-440]()

**Example:**

```bash
trafilatura --sitemap "https://example.org" --list
trafilatura --feed "https://example.org" --list
```

### -o, --output-dir

Directory to save extracted content files. If omitted, output sent to stdout.

- **Type:** `str`
- **Default:** `None`
- **Implementation:** Directory created if missing. Filenames generated randomly or from content-based hash. Directory structure may be preserved with `--keep-dirs` flag [trafilatura/cli_utils.py:117-131, 162-180]()

**Example:**

```bash
trafilatura -i urls.txt -o output/
trafilatura -u "https://example.org"
```

### --backup-dir

Store a gzip-compressed copy of downloaded HTML.

- **Type:** `str`
- **Implementation:** Backup files saved with random filenames in gzip format, directory created as needed [trafilatura/cli_utils.py:181-190]()

**Example:**

```bash
trafilatura -i urls.txt -o output/ --backup-dir html-backups/
```

### --keep-dirs

Preserve input directory layout and original filenames in output directory.

- **Type:** `flag` (boolean)
- **Implementation:** Extracts original directory and filename from input path and recreates in output [trafilatura/cli_utils.py:165-178]()

**Example:**

```bash
trafilatura --input-dir htmlfiles/ -o output/ --keep-dirs
```

Without this option, files are saved in numbered subdirectories or flat with hashed names.

Sources: [trafilatura/cli.py:56-69](), [trafilatura/cli_utils.py:115-194]()

---

## Navigation and Discovery Options

Enable sophisticated URL discovery and crawling strategies. Mutually exclusive among themselves.

```mermaid
graph LR
    subgraph "Navigation Options Flow"
        feed["--feed<br/>Feed Discovery"]
        sitemap["--sitemap<br/>Sitemap Discovery"]
        crawl["--crawl<br/>Focused Crawler"]
        explore["--explore<br/>Combined Discovery"]
        probe["--probe<br/>Content Probe"]
    end
    
    subgraph "URL Discovery Functions"
        find_feed_urls["find_feed_urls()<br/>feeds.py"]
        sitemap_search["sitemap_search()<br/>sitemaps.py"]
        focused_crawler["focused_crawler()<br/>spider.py"]
    end
    
    subgraph "Processing"
        cli_discovery["cli_discovery()<br/>cli_utils.py:291"]
        cli_crawler["cli_crawler()<br/>cli_utils.py:351"]
        probe_homepage["probe_homepage()<br/>cli_utils.py:399"]
    end
    
    subgraph "URL Storage"
        UrlStore["UrlStore<br/>courlan"]
        load_download_buffer["load_download_buffer()<br/>downloads.py:393"]
    end
    
    feed --> cli_discovery
    sitemap --> cli_discovery
    explore --> cli_discovery
    
    cli_discovery --> find_feed_urls
    cli_discovery --> sitemap_search
    
    crawl --> cli_crawler
    cli_crawler --> focused_crawler
    
    probe --> probe_homepage
    
    find_feed_urls --> UrlStore
    sitemap_search --> UrlStore
    focused_crawler --> UrlStore
    
    UrlStore --> load_download_buffer
```

Sources: [trafilatura/cli.py:69-97](), [trafilatura/cli_utils.py:282-426](), [trafilatura/spider.py:300-352]()

### --feed

Discover and process feed URLs (RSS, Atom, JSON) from a website or directly specified feed.

- **Type:** `str` or `True` (optional argument)
- **Implementation:** Calls `find_feed_urls()` for discovery, then loads URLs into a `UrlStore` [trafilatura/cli_utils.py:286-315]()

**Example:**

```bash
trafilatura --feed "https://example.org" --list
trafilatura --feed "https://example.org/feed.xml" -o output/
trafilatura --feed "https://example.org" --url-filter news article
```

### --sitemap

Discover and process sitemaps (TXT, XML) from robots.txt or directly specified sitemap URL.

- **Type:** `str` or `True` (optional argument)
- **Implementation:** Uses `sitemap_search()` to find sitemaps, then loads with `add_to_compressed_dict` creating `UrlStore` [trafilatura/cli_utils.py:301-330]()

**Example:**

```bash
trafilatura --sitemap "https://example.org" --list
trafilatura --sitemap "https://example.org/sitemap.xml" --parallel 4
```

### --crawl

Focused crawler starting at the given URL, visiting up to a default maximum of pages (30 by default).

- **Type:** `str` or `True`
- **Implementation:** Calls `focused_crawler()` which respects robots.txt and implements polite crawl delays [trafilatura/cli_utils.py:351-396](), [trafilatura/spider.py:303-352]()

**Example:**

```bash
trafilatura --crawl "https://example.org" --list
trafilatura --crawl "https://example.org" -o output/
```

### --explore

Combined mode: attempts sitemap discovery then runs crawler for domains without sitemaps.

- **Type:** `str` or `True`
- **Implementation:** Calls `sitemap_search()` first then a limited `focused_crawler()` per domain [trafilatura/cli_utils.py:326-337]()

**Example:**

```bash
trafilatura --explore "https://example.org" --list
trafilatura -i domains.txt --explore --parallel 4
```

### --probe

Probe URLs to test if extractable content exists, without full extraction.

- **Type:** `str` or `True`
- **Implementation:** Uses `html2txt()` for quick extraction, applies minimum size and language checks [trafilatura/cli_utils.py:399-418]()

**Example:**

```bash
trafilatura --probe "https://example.org"
trafilatura -i urls.txt --probe --target-language en
```

### --archived

Fallback option to fetch pages from Internet Archive if initial downloads fail.

- **Type:** `flag`
- **Default:** `False`
- **Compatible with:** URL download modes
- **Implementation:** Prepends Internet Archive prefix URL on failures to retry download [trafilatura/cli_utils.py:448-461]()

**Example:**

```bash
trafilatura -i urls.txt --archived -o output/
```

### --url-filter

Only process URLs containing at least one of the specified substring patterns.

- **Type:** `list[str]`
- **Default:** `None` (no filtering)
- **Implementation:** URLs filtered during URL loading using OR match on patterns [trafilatura/downloads.py:386-387]()

**Example:**

```bash
trafilatura --sitemap "https://example.org" --url-filter article blog post
trafilatura -i urls.txt --url-filter news events
```

Sources: [trafilatura/cli.py:69-97](), [trafilatura/cli_utils.py:280-420](), [trafilatura/downloads.py:385-390]()

---

## Extraction Options

Customize extraction behavior, metadata, speed, and output details.

### -f, --fast

Skip fallback extraction algorithms (Readability, JusText) for faster processing.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.fast` boolean [trafilatura/settings.py:128](), [trafilatura/cli.py:117-119]()

**Example:**

```bash
trafilatura -u "https://example.org" --fast
trafilatura -i urls.txt --fast --parallel 8
```

### --formatting

Include text formatting (bold, italic, underline etc.) in output when format supports it.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.formatting` boolean [trafilatura/settings.py:133]()

**Note:** Markdown output automatically enables formatting.

**Example:**

```bash
trafilatura -u "https://example.org" --formatting --xml
```

### --links

Include links and their targets (href) in output (experimental).

- **Type:** `flag`
- **Implementation:** Sets `Extractor.links` boolean [trafilatura/settings.py:134]()

**Example:**

```bash
trafilatura -u "https://example.org" --links
```

### --images

Include image sources (e.g., `<img>` attributes) in output (experimental).

- **Type:** `flag`
- **Implementation:** Sets `Extractor.images` boolean [trafilatura/settings.py:135]()

**Example:**

```bash
trafilatura -u "https://example.org" --images --xml
```

### --no-comments

Disable extraction of HTML comment sections.

- **Type:** `flag` (inverted logic)
- **Default:** Comments are included unless this flag is present
- **Implementation:** Sets `Extractor.comments = False` [trafilatura/settings.py:132]()

**Example:**

```bash
trafilatura -u "https://example.org" --no-comments
```

### --no-tables

Disable extraction of table elements.

- **Type:** `flag` (inverted logic)
- **Default:** Tables included unless flag present
- **Implementation:** Sets `Extractor.tables = False` [trafilatura/settings.py:136]()

**Example:**

```bash
trafilatura -u "https://example.org" --no-tables
```

### --with-metadata

Extract and include metadata (title, author, date, etc.) in output.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.with_metadata = True` [trafilatura/settings.py:144-149]()

**Example:**

```bash
trafilatura -u "https://example.org" --with-metadata --json
```

### --only-with-metadata

Output only documents that have title, URL, and date metadata.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.only_with_metadata = True` and implicitly `with_metadata=True` [trafilatura/settings.py:140]()

**Example:**

```bash
trafilatura -i urls.txt --only-with-metadata -o output/
```

### --target-language

Filter processed text to a specified ISO 639-1 language code.

- **Type:** `str`
- **Implementation:** Sets `Extractor.lang` code; used in extraction filtering and crawling stages [trafilatura/settings.py:138](), [trafilatura/cli.py:119-121]()

**Example:**

```bash
trafilatura --sitemap "https://example.org" --target-language en
trafilatura -i urls.txt --target-language de
```

### --deduplicate

Enable filtering out duplicate documents and document segments using SimHash.

- **Type:** `flag`
- **Implementation:** Enables `Extractor.dedup`, which triggers duplicate detection during extraction [trafilatura/settings.py:137]()

**Example:**

```bash
trafilatura -i urls.txt --deduplicate -o output/
```

### --config-file

Specify a custom configuration file to override default extraction parameters.

- **Type:** `str`
- **Implementation:** Overrides `Extractor.config` with parsed configuration file [trafilatura/settings.py:29-45]()

**Example:**

```bash
trafilatura -i urls.txt --config-file custom.cfg
```

### --precision

Favor greater precision in extraction: less noise, possibly less text.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.focus = "precision"`; undocumented conflict resolution prefers last option if both precision and recall are set [trafilatura/settings.py:129-131]()

**Example:**

```bash
trafilatura -u "https://example.org" --precision
```

### --recall

Favor greater recall in extraction: more text, possibly more noise.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.focus = "recall"` [trafilatura/settings.py:129-131]()

**Example:**

```bash
trafilatura -i urls.txt --recall -o output/
```

Sources: [trafilatura/cli.py:94-132](), [trafilatura/settings.py:101-172]()

---

## Format Options

Specify output format. Mutually exclusive options.

### --output-format

Specify output format among:

- `txt` (default)
- `csv`
- `json`
- `html`
- `markdown`
- `xml`
- `xmltei`

**Defined as:** `SUPPORTED_FMT_CLI` [trafilatura/settings.py:25]()

**Example:**

```bash
trafilatura -u "https://example.org" --output-format xml
trafilatura -i urls.txt --output-format csv -o output/
```

### Shorthand Flags

Set output format by flag (internally mapped to `output_format`):

- `--csv` → `"csv"`
- `--html` → `"html"`
- `--json` → `"json"`
- `--markdown` → `"markdown"` (implies `--formatting`)
- `--xml` → `"xml"`
- `--xmltei` → `"xmltei"` (implies `--with-metadata`)

**Examples:**

```bash
trafilatura -i urls.txt --csv -o output/
trafilatura -u "https://example.org" --html
trafilatura -i urls.txt --json -o output/
trafilatura -u "https://example.org" --markdown
trafilatura -i urls.txt --xml -o output/
trafilatura -u "https://example.org" --xmltei
```

### --validate-tei

Enable XML-TEI output validation against the TEI schema.

- **Type:** `flag`
- **Implementation:** Sets `Extractor.tei_validation` [trafilatura/settings.py:190]()

**Example:**

```bash
trafilatura -i urls.txt --xmltei --validate-tei -o output/
```

### Format Processing Diagram

```mermaid
graph TB
    subgraph "Format Mapping"
        shorthand["Shorthand Flags<br/>--csv/--html/--json/etc."]
        explicit["--output-format<br/>Explicit format"]
        map_args["map_args()<br/>cli.py:182"]
    end
    
    subgraph "Format Extensions"
        EXTENSION_MAPPING["EXTENSION_MAPPING dict<br/>cli_utils.py:64-70"]
        txt[".txt"]
        csv[".csv"]
        json[".json"]
        xml[".xml"]
        xmltei[".xml"]
    end
    
    subgraph "File Writing"
        determine_output_path["determine_output_path()<br/>cli_utils.py:156-180"]
        write_result["write_result()<br/>cli_utils.py:193-221"]
    end
    
    shorthand --> map_args
    explicit --> map_args
    
    map_args --> EXTENSION_MAPPING
    EXTENSION_MAPPING --> txt
    EXTENSION_MAPPING --> csv
    EXTENSION_MAPPING --> json
    EXTENSION_MAPPING --> xml
    EXTENSION_MAPPING --> xmltei
    
    EXTENSION_MAPPING --> determine_output_path
    determine_output_path --> write_result
```

Sources: [trafilatura/cli.py:135-159](), [trafilatura/cli_utils.py:64-180]()

---

## Additional Options

### --parallel

Specify number of cores/threads for downloads and processing.

- **Type:** `int`
- **Default:** `PARALLEL_CORES` (auto-detected, capped at 16) [trafilatura/settings.py:307]()
- **Implementation:** Controls parallelism in download queue and file processing [trafilatura/cli.py:56-67](), [trafilatura/cli_utils.py:268-288, 467-487]()

**Example:**

```bash
trafilatura -i urls.txt --parallel 4 -o output/
trafilatura -i urls.txt --parallel 16
```

### -b, --blacklist

Specify a file listing unwanted URLs to exclude from processing.

- **Type:** `str` (file path)
- **Implementation:** Reads lines, applies URL normalization and filtering [trafilatura/cli_utils.py:96-102]()

**Example:**

```bash
trafilatura -i urls.txt -b blacklist.txt -o output/
```

### -v, --verbose

Increase logging verbosity; can be specified multiple times.

- **Type:** `count` (`-v` for warning, `-vv` or higher for debug)
- **Implementation:** Adjusts logging level in CLI [trafilatura/cli.py:160-170]()

**Example:**

```bash
trafilatura -i urls.txt -v
trafilatura -i urls.txt -vv
```

### --version

Print package and Python version then exit.

- **Type:** `flag`
- **Implementation:** Uses `version()` from `importlib.metadata` [trafilatura/cli.py:164-170]()

**Example:**

```bash
trafilatura --version
# Output: Trafilatura 1.12.0 - Python 3.10.8
```

Sources: [trafilatura/cli.py:49-171](), [trafilatura/cli_utils.py:96-110]()

---

## CLI Argument to Extractor Mapping

The CLI arguments are processed and mapped to an internal `Extractor` configuration object that drives the extraction pipeline.

```mermaid
graph LR
    subgraph "CLI Arguments"
        output_format["--output-format<br/>args.output_format"]
        fast["--fast<br/>args.fast"]
        precision["--precision<br/>args.precision"]
        recall["--recall<br/>args.recall"]
        no_comments["--no-comments<br/>args.no_comments"]
        no_tables["--no-tables<br/>args.no_tables"]
        formatting["--formatting<br/>args.formatting"]
        links["--links<br/>args.links"]
        images["--images<br/>args.images"]
        deduplicate["--deduplicate<br/>args.deduplicate"]
        target_language["--target-language<br/>args.target_language"]
        with_metadata["--with-metadata<br/>args.with_metadata"]
        only_with_metadata["--only-with-metadata<br/>args.only_with_metadata"]
        validate_tei["--validate-tei<br/>args.validate_tei"]
        config_file["--config-file<br/>args.config_file"]
    end
    
    subgraph "Mapping Function"
        args_to_extractor["args_to_extractor()<br/>settings.py:175"]
    end
    
    subgraph "Extractor Class"
        e_format["format"]
        e_fast["fast"]
        e_focus["focus"]
        e_comments["comments"]
        e_formatting["formatting"]
        e_links["links"]
        e_images["images"]
        e_tables["tables"]
        e_dedup["dedup"]
        e_lang["lang"]
        e_with_metadata["with_metadata"]
        e_only_with_metadata["only_with_metadata"]
        e_tei_validation["tei_validation"]
        e_config["config"]
    end
    
    output_format --> args_to_extractor
    fast --> args_to_extractor
    precision --> args_to_extractor
    recall --> args_to_extractor
    no_comments --> args_to_extractor
    no_tables --> args_to_extractor
    formatting --> args_to_extractor
    links --> args_to_extractor
    images --> args_to_extractor
    deduplicate --> args_to_extractor
    target_language --> args_to_extractor
    with_metadata --> args_to_extractor
    only_with_metadata --> args_to_extractor
    validate_tei --> args_to_extractor
    config_file --> args_to_extractor
    
    args_to_extractor --> e_format
    args_to_extractor --> e_fast
    args_to_extractor --> e_focus
    args_to_extractor --> e_comments
    args_to_extractor --> e_formatting
    args_to_extractor --> e_links
    args_to_extractor --> e_images
    args_to_extractor --> e_tables
    args_to_extractor --> e_dedup
    args_to_extractor --> e_lang
    args_to_extractor --> e_with_metadata
    args_to_extractor --> e_only_with_metadata
    args_to_extractor --> e_tei_validation
    args_to_extractor --> e_config
```

This centralized mapping ensures that all extraction parameters are consistently configured when invoking the core extractor.

Sources: [trafilatura/settings.py:175-194](), [trafilatura/settings.py:101-172]()

---

## Complete CLI Workflow Examples

### Example 1: Basic URL Processing

```bash
trafilatura -i urls.txt -o output/ --json --parallel 4
```

**Workflow:**

1. Load URLs from `urls.txt` [trafilatura/cli_utils.py:72-94]()
2. Create a domain-aware `UrlStore` for polite downloads [trafilatura/cli_utils.py:104-114]()
3. Perform parallel downloads with 4 worker threads [trafilatura/cli_utils.py:268-288]()
4. Extract content with JSON output [trafilatura/cli_utils.py:247]()
5. Write extracted results to output directory [trafilatura/cli_utils.py:193-221]()

---

### Example 2: Sitemap Discovery and Extraction

```bash
trafilatura --sitemap "https://example.org" \
  --url-filter article blog \
  --target-language en \
  --with-metadata \
  --xml \
  -o output/ \
  --parallel 8
```

**Workflow:**

1. Discover sitemaps from homepage or URL [trafilatura/cli_utils.py:291-331]()
2. Filter URLs to those containing "article" or "blog" [trafilatura/downloads.py:386-387]()
3. Apply language filtering (English) during processing [trafilatura/cli_utils.py:301]()
4. Extract HTML with metadata included [trafilatura/settings.py:144-149]()
5. Output in XML format to directory [trafilatura/cli.py:187]()

---

### Example 3: Local File Processing

```bash
trafilatura --input-dir htmlfiles/ \
  --config-file custom.cfg \
  --markdown \
  --keep-dirs \
  -o output/ \
  --parallel 4
```

**Workflow:**

1. Recursively scan HTML files in directory [trafilatura/cli_utils.py:223-227]()
2. Load custom extraction configuration from `custom.cfg` [trafilatura/settings.py:29-45]()
3. Process files in parallel [trafilatura/cli_utils.py:466-486]()
4. Preserve directory structure and filenames [trafilatura/cli_utils.py:165-179]()
5. Output results in Markdown format [trafilatura/cli.py:187]()

---

### Example 4: Focused Crawling

```bash
trafilatura --crawl "https://example.org" \
  --target-language en \
  --deduplicate \
  --backup-dir backups/ \
  -o output/
```

**Workflow:**

1. Initialize focused crawler starting with root URL [trafilatura/cli_utils.py:351-396]()
2. Visits up to the default max pages (30) [trafilatura/spider.py:306-352]()
3. Language filter applied to outgoing links and extracted content [trafilatura/spider.py:180-190]()
4. Deduplicate output documents using SimHash [trafilatura/deduplication.py]()
5. Backup downloaded raw HTML files [trafilatura/cli_utils.py:181-190]()

Sources: [trafilatura/cli.py:188-243](), [trafilatura/cli_utils.py:1-512]()

---

## Common Option Combinations

| Use Case                                | Command                                               |
|----------------------------------------|-------------------------------------------------------|
| Quick single URL extraction             | `trafilatura -u "URL"`                                |
| Batch processing with metadata          | `trafilatura -i urls.txt --with-metadata --json -o output/` |
| High-speed batch processing             | `trafilatura -i urls.txt --fast --parallel 16 -o output/` |
| Quality-focused extraction (precision) | `trafilatura -i urls.txt --precision --only-with-metadata --xml` |
| Comprehensive extraction (recall)       | `trafilatura -i urls.txt --recall --formatting --links --images` |
| Sitemap-based harvesting                 | `trafilatura --sitemap "URL" --target-language en --list` |
| Website exploration                      | `trafilatura --explore "URL" --deduplicate -o output/` |
| Local file processing                    | `trafilatura --input-dir htmlfiles/ --parallel 8`     |
| Scholarly XML-TEI output                 | `trafilatura -i urls.txt --xmltei --validate-tei -o output/` |
| Filtered focused crawling                | `trafilatura --crawl "URL" --url-filter pattern --backup-dir backups/` |

Sources: [trafilatura/cli.py:1-244](), [tests/cli_tests.py:30-180]()

---

## Exit Codes

CLI returns integer exit codes to indicate success or failure:

| Exit Code | Meaning                                     | Implementation                            |
|-----------|---------------------------------------------|------------------------------------------|
| 0         | All downloads and extractions succeeded    | [trafilatura/cli_utils.py:422-431]()     |
| 1         | Some URLs failed but majority succeeded    | [trafilatura/cli_utils.py:429-430]()     |
| 126       | > 99% of URLs failed, considered complete failure | [trafilatura/cli_utils.py:427-428]() |

Exit code determined by download success ratio and propagated by main CLI function to shell.

**Example:**

```bash
trafilatura -i urls.txt -o output/
echo $?  # 0 = success, 1 = partial failure, 126 = failure
```

Sources: [trafilatura/cli_utils.py:422-431](), [trafilatura/cli.py:238-240]()

---

# Summary

This page thoroughly documents all CLI options of trafilatura, grouped by function and usage context. It describes input source flags, output destination flags, extraction presets, output format choices, navigation mechanisms for URL discovery, filtering and deduplication features, and verbosity controls. Examples demonstrate common workflows. Internal architecture and code mappings are explained with diagrams to bridge user-facing natural language options with code entities controlling execution.

This reference complements other pages about the CLI pipelines and configuration to enable precise and efficient use of the trafilatura command-line tool.

---

# END OF PAGE 3.3 - CLI Options and Parameters

---

# Page: Metadata Extraction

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

# Page: Metadata Extraction Pipeline

# Metadata Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



The Metadata Extraction Pipeline is responsible for identifying and extracting structured metadata from web documents. This includes elements such as titles, authors, publication dates, URLs, site names, categories, tags, licenses, images, and other related information. The pipeline is designed to handle various metadata formats, primarily HTML meta tags, JSON-LD structures, OpenGraph Protocol metadata, and embedded information in the HTML content itself.

For details on how the extracted metadata is stored and used, see [Document Class and Data Structures (4.2)](4.2).

---

## Pipeline Overview

The core entrypoint for metadata extraction is the function `extract_metadata()` defined in `trafilatura/metadata.py`. It orchestrates metadata extraction by applying prioritized extraction attempts across multiple sources:

- **OpenGraph metadata via `extract_opengraph()`**
- **JSON-LD metadata via `extract_meta_json()` (internally calls `extract_json()`)**
- **HTML meta tags via `examine_meta()`**
- **Fallback extraction of specific fields in HTML content patterns**

Excess or missing metadata fields are handled by additional helper functions that attempt to fill gaps based on XPath patterns and heuristic parsing.

### High-Level Data Flow Diagram

```mermaid
flowchart TD
    A["HTML Document"] --> B["extract_metadata()"]

    subgraph Main_Extraction_Process
        B --> C["Parse HTML to Tree"]
        C --> D["examine_meta() - Meta Tags Extraction"]
        D --> E["extract_meta_json() - JSON-LD Extraction"]
        E --> F{"Identify Missing Fields"}

        F -->|"Missing/empty title"| G["extract_title()"]
        F -->|"Missing/empty author"| H["extract_author()"]
        F -->|"Missing/empty url"| I["extract_url()"]
        F -->|"Missing/empty sitename"| J["extract_sitename()"]
        F -->|"Missing categories/tags"| K["extract_catstags()"]
        F -->|"Missing license"| L["extract_license()"]
        F -->|"Missing date"| M["find_date() (htmldate)"]
        F -->|"Missing image"| N["extract_image()"]

        G --> O["Normalize & Clean Metadata"]
        H --> O
        I --> O
        J --> O
        K --> O
        L --> O
        M --> O
        N --> O
    end

    O --> P["Populated Document Object"]
```

This design allows the pipeline to integrate metadata from multiple heterogeneous sources while prioritizing richer and more structured data like JSON-LD when available.

Sources: [trafilatura/metadata.py:480-589](), [trafilatura/metadata.py:200-385]()

---

## Document Object

The results of the extraction are stored in a `Document` dataclass-like object defined in `trafilatura/settings.py`. This object provides a stable interface to access metadata fields.

### Document Class Summary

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
        +categories: List~str~
        +tags: List~str~
        +license: str
        +image: str
        +pagetype: str
        +body: Element
        +commentsbody: Element
        +fingerprint: str
        +id: str
        +clean_and_trim()
        +as_dict() str
    }
```

- The `Document` class supports fields for essential metadata such as `title`, `author`, and `url`.
- Lists like `categories` and `tags` store multiple labels.
- The `clean_and_trim()` method enforces normalization and trimming.
- The `as_dict()` method serializes the document to a dictionary form for output formats (JSON, YAML, etc.)

Sources: [trafilatura/settings.py:20-50](), [trafilatura/metadata.py:30-100]()

---

## Extraction Strategies

### 1. Meta Tag Extraction (`examine_meta()`)

The pipeline first attempts to extract metadata from HTML meta tags in the `<head>` section. This includes:

- **OpenGraph tags (`og:title`, `og:author`, etc.)**
- **Twitter Card tags (`twitter:title`, `twitter:image`, etc.)**
- **Standard meta tags for `author`, `description`, `keywords`**
- **Dublin Core metadata (`dc.creator`, `dc.title`)**
- **Schema.org properties via `itemprop` attributes**

The function `extract_opengraph()` extracts the OpenGraph metadata from `<meta property="og:*">` tags into a dictionary mapping standardized fields like `"title"`, `"author"`, `"url"`, `"sitename"`, and `"image"`.

`examine_meta()` initializes a `Document` object from OpenGraph data, then iterates over other `meta` tags to populate missing fields based on their attributes like `name`, `property`, and `itemprop`. It applies cleaning and normalization to ensure consistency.

#### Meta Tag Extraction Flow Diagram

```mermaid
flowchart TD
    A["HTML Document"] --> B["examine_meta()"]

    B --> C["extract_opengraph()"]
    C --> D["Meta Tags with 'property' attribute"]
    C --> E["Meta Tags with 'name' attribute"]
    C --> F["Meta Tags with 'itemprop' attribute"]

    D --> G["Populate Document Fields (title, author, url, sitename, image, etc.)"]
    E --> G
    F --> G

    G --> H["Return Document with meta data"]
```

Sources: [trafilatura/metadata.py:185-236](), [trafilatura/metadata.py:206-320]()

---

### 2. JSON-LD Extraction (`extract_meta_json()`)

Another extraction strategy targets embedded JSON-LD scripts (`<script type="application/ld+json">`). This structured JSON format follows Schema.org vocabularies for articles, organizations, persons, and more.

The function parses each JSON-LD script, normalizes it, and uses `extract_json()` (from `json_metadata.py`) to extract fields like:

- `title` (e.g. `"headline"`, `"name"`)
- `author` (including multiple authors and organizations)
- `date` (publication date)
- `sitename` or `publisher`
- `pagetype`

It also handles JSON parsing errors gracefully via `extract_json_parse_error()`.

#### JSON-LD Extraction Flow Diagram

```mermaid
flowchart TD
    A["HTML Document"] --> B["extract_meta_json()"]

    B --> C["Find JSON-LD Script Tags"]
    C --> D["Parse JSON content"]

    D --> E{"Successful JSON? (json.loads)"}
    E -->|"Yes"| F["extract_json() - Process metadata"]
    E -->|"No"| G["extract_json_parse_error() - Attempt fallback"]

    F --> H["Map schema.org types: Article, Person, Organization"]
    H --> I["Set fields in Document object"]

    G --> I
    I --> J["Return Populated Document"]
```

Sources: [trafilatura/metadata.py:169-195](), [trafilatura/json_metadata.py:105-620]()

---

### 3. HTML Content Extraction (Fallback)

If critical fields are missing after meta tag and JSON-LD extraction, the pipeline extracts metadata directly from HTML content using XPath and heuristic patterns:

- **Title extraction (`extract_title()`):** Searches for first meaningful `<h1>`, then tries prioritized XPath expressions targeting article title classes or attributes, then falls back to `<title>` tag content and finally any `<h1>` or `<h2>`.
- **Author extraction (`extract_author()`):** Uses XPath to match author-like elements in `<body>`, cleans and normalizes author strings, and checks against an `author_blacklist`.
- **URL extraction (`extract_url()`):** Extracts canonical or alternate URLs from `<link>` tags or `<base>` element.
- **Sitename extraction (`extract_sitename()`):** Uses heuristics based on title processing or publisher meta tags.
- **Categories/Tags extraction (`extract_catstags()`):** Extracts categories or tags from matching XPath patterns.
- **License detection (`extract_license()`):** Looks for Creative Commons license links or text in footer or `<head>`.
- **Image extraction (`extract_image()`):** Extracts main image URL from OpenGraph, JSON-LD, or meta tags.

#### HTML Content Extraction Flow Diagram

```mermaid
flowchart LR
    A["HTML Document"] --> B["After Meta/JSON-LD extraction"]

    B --> C["extract_title()"]
    B --> D["extract_author()"]
    B --> E["extract_url()"]
    B --> F["extract_sitename()"]
    B --> G["extract_catstags()"]
    B --> H["extract_license()"]
    B --> I["extract_image()"]

    C --> J["XPath patterns & heuristics"]
    D --> K["XPath author nodes & clean names"]
    E --> L["<link rel='canonical|alternate'> or <base>"]
    F --> M["Publisher or site title heuristics"]
    G --> N["Category & tag XPath expressions"]
    H --> O["License link detection & regex"]
    I --> P["Image from multiple sources"]

    J --> Q["Update Document"]
    K --> Q
    L --> Q
    M --> Q
    N --> Q
    O --> Q
    P --> Q
```

Sources: [trafilatura/metadata.py:350-487](), [trafilatura/xpaths.py:210-270]()

---

## Handling Specific Metadata Fields

### Title

- The pipeline first looks for one `<h1>` element to be used as title.
- If none or multiple `<h1>`, tries XPath queries in `TITLE_XPATHS` to find elements with classes such as "article-title", "post-title", or heading levels.
- Falls back to the `<title>` element content after cleaning delimiters or site names.
- If still missing, selects the first non-empty `<h1>` or `<h2>` element.
- The title is trimmed and normalized.

### Author

- Extraction uses XPath expressions in `AUTHOR_XPATHS` to find common author metadata markup (e.g., elements with `rel="author"` or classes like "author").
- Multiple authors are joined with semicolons.
- The system normalizes and cleans author names with regexes to remove titles, emojis, nicknames, and social media handles.
- An `author_blacklist` allows filtering out known irrelevant or unwanted author names.
- Single-word authors or obviously invalid strings are discarded.

### URL

- Extracted from canonical or alternate links in `<head>`, or `<base>` element.
- Normalized and validated using `courlan` functions.
- The `default_url` parameter to `extract_metadata()` can provide a fallback URL if none is found.

### Sitename

- Attempts to extract publisher or site name from `og:site_name`, publisher meta tags, or JSON-LD publisher information.
- Fallback logic prioritizes longer and plausible names over URLs.

### Categories / Tags

- Extracted from matching XPath expressions (`CATEGORIES_XPATHS`, `TAGS_XPATHS`).
- Tags/ categories strings are cleaned of special characters and split on delimiters.
- Stored as lists on the Document object.

### License

- Looks for `<a rel="license">` anchor tags or license links in the page footer.
- Parses license URLs for Creative Commons license types and versions using regexes.
- Converts detected license info to standard form (e.g., `"CC BY-SA 4.0"`).
- Also scans textual license descriptions for Creative Commons variants.

### Date

- Delegates to the external `htmldate` library (`find_date()`), which uses heuristics to extract and normalize publication dates.
- Configurable via `date_params` passed to `extract_metadata()`.

### Image

- Main image URLs are extracted from OpenGraph meta tags (`og:image`), JSON-LD data, or meta tags.
- Provides a consolidated field to link the main image associated with the content.

Sources: [trafilatura/metadata.py:341-487](), [trafilatura/json_metadata.py:100-300](), [trafilatura/settings.py]()

---

## Priority System Across Sources

The extraction logic prioritizes richer structured data formats over less structured ones:

| Priority | Source                   | Function(s)                | Notes                              |
|----------|--------------------------|---------------------------|----------------------------------|
| 1        | OpenGraph                | `extract_opengraph()`     | Extracts `og:*` meta tags        |
| 2        | JSON-LD                  | `extract_meta_json()`     | Parses structured JSON-LD scripts|
| 3        | HTML meta tags           | `examine_meta()`          | Reads other meta tags            |
| 4        | HTML content/XPath       | `extract_title()`, `extract_author()`, `extract_url()`, etc. | Fallback extraction when metadata missing |

This cascading approach maximizes extraction completeness and accuracy by preferring explicit structured sources and falling back to heuristic extraction.

Sources: [trafilatura/metadata.py:185-320](), [trafilatura/metadata.py:480-590]()

---

## Author Blacklist Filtering

For author extraction, an `author_blacklist` parameter can be passed to `extract_metadata()`. This is a set of lowercased author name strings considered invalid or unwanted. After initial author extraction, the extracted author string is split by semicolons, and any blacklisted authors are filtered out.

This mechanism prevents common false positives, such as site names or bot names leaking into author fields.

Filtering logic is implemented in `check_authors()`.

---

## Error Handling and Fallback Strategies

The metadata extraction handles errors and missing values robustly:

- **Graceful JSON parsing error handling:** `extract_meta_json()` catches `json.JSONDecodeError` and invokes fallback regex extraction.
- **Trimming and normalization:** All strings are trimmed of whitespace and cleaned of HTML entities.
- **Validation:** URLs and dates are validated and normalized.
- **Fallback XPath attempts:** Missing fields trigger secondary XPath extraction attempts.
- **Blacklist filtering:** Invalid authors and URLs are discarded.
- **Default values:** Parameters let callers provide default URL and date configuration.

### Error and Fallback Overview

```mermaid
flowchart TD
    A["extract_metadata()"] --> B{"HTML tree parsing successful?"}
    B -->|"No"| C["Return empty Document"]
    B -->|"Yes"| D["Run OpenGraph Extraction"]
    D --> E["Run JSON-LD Extraction"]
    E --> F["Run Meta Tag Extraction"]
    F --> G{"Missing Fields?"}
    G -->|"Yes"| H["Run Fallback Field Extraction"]
    H --> I["Clean and Normalize all fields"]
    I --> J["Apply author_blacklist filtering"]
    J --> K["Return Document with Metadata"]
```

Sources: [trafilatura/metadata.py:169-195](), [trafilatura/metadata.py:480-589]()

---

## Integration with Main Extraction Pipeline

`extract_metadata()` is primarily called within the main extraction workflow (`core.py`, function `extract_with_metadata()`), which simultaneously extracts textual content and metadata. The extracted metadata is appended or integrated into the final `Document` object.

The caller may specify parameters such as:

- `default_url`: fallback URL if none is found in the HTML document metadata
- `date_config`: dictionary controlling date extraction granularity and verbosity
- `extensive`: flag to enable more comprehensive but slower metadata extraction
- `author_blacklist`: set of author names to filter out

### Integration Relationship Diagram

```mermaid
flowchart TD
    A["User Input (URL or HTML Content)"] --> B["core.extract_with_metadata()"]
    B --> C["Core Extraction Engine"]
    B --> D["extract_metadata()"]

    C --> E["Extract main body content"]
    D --> F["Populate metadata fields"]

    E --> G["Assemble Document object"]
    F --> G

    G --> H["Serialize and format output"]
    H --> I["Return extracted content and metadata"]
```

Sources: [trafilatura/core.py:28-32,157-180](), [trafilatura/metadata.py:480-489](), [trafilatura/settings.py:70-175]()

---

## Performance Considerations

The metadata extraction pipeline applies several design tactics for efficiency and correctness:

- **Short-circuiting extraction:** If meta tags or JSON-LD cover all fields, fallback routines run only if missing.
- **Targeted XPath queries:** Efficient XPath expressions restrict search scope, avoiding full DOM traversal.
- **Caching and normalization:** Strings and intermediate results normalized once and cached for reuse.
- **Optional extensive mode:** Developers can enable more thorough date extraction (`extensive=True`) though at performance cost.
- **Minimal external dependencies:** Uses `lxml` and lightweight libraries like `courlan` and `htmldate` to balance speed and robustness.

Sources: [trafilatura/metadata.py:220-238](), [trafilatura/settings.py]()

---

## Common Issues and Troubleshooting

- **Incomplete metadata from pages:** Some web pages omit metadata or use non-standard formats.
- **Incorrect author extraction:** Author name extraction may pick site names or social media handles if not filtered using `author_blacklist`.
- **Dynamic content:** Metadata loaded dynamically via JavaScript may not be present in static HTML.
- **Multiple conflicting values:** When multiple metadata values exist, the pipeline uses heuristics to prioritize.
- **Special characters and encodings:** Extraction normalizes UTF-8 and handles HTML entities, but some edge cases may remain.
- **License detection limited to Creative Commons:** Non-CC licenses are often missed or incorrectly parsed.

Users can extend or customize metadata extraction by adjusting XPath expressions, or supplying extra author blacklists and URL filters.

Sources: [trafilatura/metadata.py:551-566](), [trafilatura/json_metadata.py:210-270]()

---

# Summary

The Metadata Extraction Pipeline in Trafilatura is a modular, cascading system that extracts rich metadata from diverse webpage formats. It integrates OpenGraph, JSON-LD, and conventional meta tags, with fallback heuristics inspecting HTML content directly. Specific fields like titles, authors (with blacklist filtering), URLs, site names, categories, tags, licenses, dates, and images receive special handling informed by standards and practical website patterns.

This pipeline is tightly integrated with the core content extraction engine yet remains independently useful as a metadata scraper configurable via flexible parameters.

---

# References

- `extract_metadata()` and related extraction functions: `trafilatura/metadata.py` [169-195], [220-590]()
- OpenGraph extraction: `extract_opengraph()` in `trafilatura/metadata.py` [185-204]()
- JSON-LD extraction: `extract_meta_json()` and `extract_json()` in `trafilatura/json_metadata.py` [19-80] and [118-300]()
- HTML meta tag examination: `examine_meta()` in `trafilatura/metadata.py` [206-320]()
- Field-specific extraction helpers (title, author, url, sitename, etc.): `trafilatura/metadata.py` [341-487]()
- `Document` class definition: `trafilatura/settings.py` [20-90]()
- Integration: usage in `trafilatura/core.py` around line 28 and 157-180
- Author blacklist and normalization logic: `check_authors()` in `trafilatura/metadata.py` [160-166]()
- Date extraction via `htmldate.find_date()`: `trafilatura/metadata.py` [546-547]()

These citations explicitly reference the relevant line ranges for the detailed implementation and logic.

---

# Page: Document Class and Data Structures

# Document Class and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [tests/resources/newsettings.cfg](tests/resources/newsettings.cfg)
- [tests/resources/zerolength.cfg](tests/resources/zerolength.cfg)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.cfg](trafilatura/settings.cfg)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



## Purpose and Scope

This page documents the `Document` class, the primary structured data container in the trafilatura extraction system for holding extracted web page content and metadata. It explains its fields and data flow, serialization, and related configuration objects. Additionally, it describes the `Extractor` class, which configures extraction options during runtime.

The reader should be familiar with the overall extraction and metadata pipelines (see [Metadata Extraction Pipeline](#4.1)) and output formats (see [Output Formats](#6)) for full context.

---

## Document Class Overview

The `Document` class is the canonical representation of a processed web page in trafilatura. It encapsulates both *content* (main text body, comments) and *metadata* (title, author, URL, date, categories, tags, license, image, etc.) in a fixed, efficient structure designed for consistent downstream processing and output serialization.

- Implemented with Python `__slots__` for memory efficiency.
- Defined in `trafilatura/settings.py` and imported elsewhere ([settings.py:69-152]()).
- Fields include text metadata, lxml element trees, and processing-related data.
- Serialization methods convert the object for diverse output formats.

### High-Level Entities and Flow

```mermaid
graph TB
    A["HTML Input"] --> B["Document() Instance Creation<br/>trafilatura/settings.py"]
    B --> C["Metadata Extraction<br/>extract_metadata(), metadata.py"]
    C --> D["Content Extraction<br/>core.py (bare_extraction, trafilatura_sequence)"]
    D --> E["Populate Document fields with body, commentsbody"]
    E --> F["Serialize to string output<br/>determine_returnstring(), core.py"]
```

This flow shows the `Document` object as the nexus between input processing, metadata enrichment, and final output serialization.

**Sources**: [trafilatura/settings.py:69-152](), [trafilatura/core.py:123-348](), [trafilatura/metadata.py:400-592]() 

---

## Document Fields and Data Types

The `Document` class manages **21** fields via `__slots__`, split across metadata, content, and processing labels:

| Field         | Type                          | Category    | Description                                                           |
|---------------|-------------------------------|-------------|-----------------------------------------------------------------------|
| `title`       | `str \| None`                 | Metadata    | Document/page title                                                   |
| `author`      | `str \| None`                 | Metadata    | Author(s), multiple authors separated by semicolon                   |
| `url`         | `str \| None`                 | Metadata    | Canonical URL                                                        |
| `description` | `str \| None`                 | Metadata    | Page description                                                     |
| `sitename`    | `str \| None`                 | Metadata    | Website or publisher name                                            |
| `date`        | `str \| None`                 | Metadata    | Publication date in ISO format                                       |
| `categories`  | `list[str]` (or `None`)        | Metadata    | Article categories or sections                                       |
| `tags`        | `list[str]` (or `None`)        | Metadata    | Article tags or keywords                                             |
| `license`     | `str \| None`                 | Metadata    | Content license info                                                |
| `image`       | `str \| None`                 | Metadata    | Primary image URL                                                   |
| `pagetype`    | `str \| None`                 | Metadata    | Page type string (e.g., "article", "webpage")                      |
| `hostname`    | `str \| None`                 | Metadata    | Domain from the URL                                                 |
| `body`        | `lxml.etree._Element \| None` | Content     | XML Element tree of the main extracted content                     |
| `commentsbody`| `lxml.etree._Element \| None` | Content     | XML Element tree of extracted comments section                     |
| `fingerprint` | `str \| None`                 | Processing  | Content fingerprint for deduplication                              |
| `id`          | `str \| None`                 | Metadata    | Record/document identifier                                         |
| `language`    | `str \| None`                 | Metadata    | Detected language code (ISO 639-1)                                 |
| `filedate`    | `str \| None`                 | Processing  | Date of file extraction/processing                                  |
| `text`        | `str \| None`                 | Content     | Serialized plain text of `body`                                    |
| `comments`    | `str \| None`                 | Content     | Serialized plain text of `commentsbody`                            |
| `raw_text`    | `str \| None`                 | Content     | Concatenated raw text, less processed than `text`                   |

These fields provide a detailed snapshot of the extracted page in a structured yet flexible format.

---

## Content Representations

The `Document` uses *two parallel representations* for content to optimize different use cases:

```mermaid
graph LR
    XmlTrees["XML trees"]
    Strings["Strings"]

    XmlTrees --> body["body (_Element)"]
    XmlTrees --> commentsbody["commentsbody (_Element)"]

    Strings --> text["text (str)"]
    Strings --> comments["comments (str)"]
    Strings --> raw_text["raw_text (str)"]
```

- `body` and `commentsbody`: XML elements holding a normalized DOM subtree of extracted main content and comments respectively.
- `text` and `comments`: Plain text representations derived from serializing the XML trees with formatting normalized.
- `raw_text`: Plain concatenated raw text without formatting markup.

Typical output formats use either XML trees (for XML/TEI/HTML output) or strings (for plain text and markdown), balancing memory and processing needs.

**Sources**: [trafilatura/core.py:286-346](), [trafilatura/settings.py:69-152]() 

---

## XML Content Structure

The `body` and `commentsbody` fields contain normalized, semantic XML trees. These elements enable rich, standardized processing and output formatting.

### Element Types and Attributes

```mermaid
graph TB
    Body["<body> / commentsbody"]

    Body --> P["<p> Paragraph"]
    Body --> Head["<head rend='h1'..'h6'> Heading"]
    Body --> List["<list rend='ul','ol','dl'> List"]
    List --> Item["<item rend='dt-N','dd-N'> List item"]
    Body --> Table["<table> Table"]
    Table --> Row["<row> Table row"]
    Row --> Cell["<cell role='head'?> Table cell"]
    Body --> Quote["<quote> Block quotes"]
    Body --> Code["<code> Code blocks"]
    P --> Hi["<hi rend='#b','#i','#u','#t'> Formatting"]
    P --> Ref["<ref target='url'> Link"]
    P --> Graphic["<graphic src='url' alt='alt text' title='title'> Image"]
    P --> Del["<del rend='overstrike'> Deleted text"]
    P --> LB["<lb/> Line break"]
```

- Headings carry the level in the `rend` attribute.
- Inline formatting in `<hi>` tags, using `rend` for bold (`#b`), italics (`#i`), underline (`#u`), teletype (`#t`).
- Links in `<ref>` with a `target` attribute pointing to the URL.
- Images in `<graphic>` with `src`, `alt`, and `title`.
- List semantics reflected by `<list>` and `<item>` elements.
- Tables with rows and cells tagged appropriately.
- Inline and block semantic HTML converted to this XML representation for further processing.

**Sources**: [trafilatura/xml.py:26-58](), [trafilatura/main_extractor.py:1-1000](), [trafilatura/htmlprocessing.py:260-373]() 

---

## Metadata Collections: Categories and Tags

Categories and tags are managed as Python lists internally, but serialized differently depending on output:

```mermaid
graph TB
    Internal["Internal Representation: Python list"]
    JSONOutput["JSON Output: semicolon-separated string"]
    XMLOutput["XML Attribute: semicolon-separated string"]
    TEIOutput["TEI terms: comma-separated string"]

    Internal -->|";".join()| JSONOutput
    Internal -->|";".join()| XMLOutput
    Internal -->|",".join()| TEIOutput
```

- Internally stored as `list[str]`
- JSON outputs represent them as semicolon-separated strings (e.g., `"Politics;Technology"`)
- XML outputs also join as semicolon-separated strings
- TEI (Text Encoding Initiative) output uses comma-separated strings in its `<term>` elements.

**Sources**: [trafilatura/xml.py:116-135](), [trafilatura/xml.py:479-515]() 

---

## Serialization Methods

### Method `as_dict()`

`Document` provides an `as_dict()` method returning a dictionary of all its fields and values for JSON serialization or debugging.

Example usage:

```python
document = bare_extraction(html_string, output_format="python")
dict_repr = document.as_dict()  # includes all 21 Document fields as key-value pairs
```

This method is commonly used internally and in tests to verify extraction correctness.

**Sources**: [trafilatura/core.py:304-348](), [tests/unit_tests.py:225-231]()

---

### Output String Determination

The function `determine_returnstring(document: Document, options: Extractor) -> str` orchestrates conversion of `Document` into the final output string.

```mermaid
graph TD
    DocumentObj["Document Object"] --> DetermineReturn["determine_returnstring()"]

    DetermineReturn -->|formats: xml, xmltei| CleanXML["Remove empty elements"]
    CleanXML --> BuildXML["build_xml_output() / build_tei_output()"]
    BuildXML --> ControlXML["control_xml_output() (cleaning & validation)"]
    ControlXML --> OutputStr["Output XML String"]

    DetermineReturn -->|csv| ToCSV["xmltocsv()"]
    ToCSV --> OutputStr

    DetermineReturn -->|json| ToJSON["build_json_output()"]
    ToJSON --> OutputStr

    DetermineReturn -->|html| ToHTML["build_html_output()"]
    ToHTML --> OutputStr

    DetermineReturn -->|txt, markdown| ToText["YAML metadata header + xmltotxt()"]
    ToText --> OutputStr

    OutputStr --> Normalize["normalize_unicode()"]
    Normalize --> Result["Final string output"]
```

- XML/TEI output includes final tree cleaning and optional validation.
- CSV output creates a tab-delimited string with defined fields.
- JSON output returns serialized dict with adjusted field names.
- Plain text / Markdown includes YAML-style metadata front-matter optionally.

**Sources**: [trafilatura/core.py:78-134](), [trafilatura/xml.py:150-280]() 

---

## Configuring Extraction: The Extractor Class

The `Extractor` class encapsulates runtime extraction options controlling filtering, formatting, output, and metadata preferences.

### Extractor Key Characteristics

- Defined in `trafilatura/settings.py` ([settings.py:69-180]())
- Uses `__slots__` for fixed attribute set and memory efficiency
- Fields include output format, booleans for features (tables, images, links), deduplication flags, language settings, blacklists, size thresholds, metadata flags, and validation options

### Slots Summary

```text
- config: ConfigParser
- format: str (output format e.g. 'txt', 'json', 'xml')
- fast: bool
- focus: str ('precision', 'balanced', 'recall')
- comments: bool
- formatting: bool
- links: bool
- images: bool
- tables: bool
- dedup: bool
- lang: Optional[str]
- min_extracted_size: int
- min_output_size: int
- min_output_comm_size: int
- min_extracted_comm_size: int
- min_duplcheck_size: int
- max_repetitions: int
- max_file_size: int
- min_file_size: int
- max_tree_size: Optional[int]
- source: Optional[str]
- url: Optional[str]
- with_metadata: bool
- only_with_metadata: bool
- tei_validation: bool
- date_params: dict[str, str]
- author_blacklist: set[str]
- url_blacklist: set[str]
```

**Sources**: [trafilatura/settings.py:69-180](), [trafilatura/core.py:20-50]() 

---

## Data Flow and Interaction Between Document and Extractor

```mermaid
flowchart LR
    InputHTML["Raw HTML Input"]
    MetadataExtract["extract_metadata(tree)"]
    DocumentCreate["Document() instance"]
    ContentExtract["bare_extraction()/trafilatura_sequence()"]
    PopulateDoc["Document fields assigned:<br/>metadata + content"]
    OutputDetermine["determine_returnstring(document, Extractor)"]
    SerializedOutput["Final serialized text output"]

    InputHTML -->|parse| MetadataExtract
    MetadataExtract --> DocumentCreate
    DocumentCreate --> PopulateDoc
    InputHTML --> ContentExtract
    ContentExtract --> PopulateDoc
    DocumentCreate -- is configured by --> ExtractorConfig["Extractor instance"]
    PopulateDoc --> OutputDetermine
    OutputDetermine --> SerializedOutput
```

- Extraction starts with low-level metadata and document object creation.
- Content extraction populates the `body` and other XML fields.
- The `Extractor` instance configures extraction behavior and output format.
- Serialization consolidates everything for final output.

---

## Clean-and-Trim Enforcement in Document

The textual content and metadata fields managed in the `Document` class undergo strict cleaning and trimming to ensure:

- Removal of extraneous whitespace
- Unicode normalization (NFC by default)
- Filtering of unwanted control characters
- Consistent formatting for downstream use

This cleaning is enforced at population time during extraction and metadata processing, such as in `trim()` and `sanitize()` calls.

This ensures that all `Document` string attributes contain well-formed, standardized data without leading/trailing spaces or malformed text.

**Sources**: [trafilatura/core.py:61-75](), [trafilatura/utils.py:135-160]() 

---

## Summary and Recommendations

- Use the `Document` class for all internal representation of extracted web content and metadata.
- Control extraction outputs via the `Extractor` configuration object.
- For complex workflows needing structured content (tables, images, formatting), keep output_format `"python"` and manipulate `body` (XML tree).
- For lightweight textual output or exporting, convert with `determine_returnstring()` into any supported format.
- Metadata fields enable filtering, filtering (author_blacklist, url_blacklist), and richer outputs like TEI-XML.
- Use `as_dict()` method as a generic export or API method for extracted metadata and text.
- Document's internal dual storage of XML and text allows flexible usage in downstream processing or data pipelines.

---

**Page Sources**:  
- [trafilatura/settings.py:69-152]()  
- [trafilatura/core.py:44-134, 123-348]()  
- [trafilatura/metadata.py:400-592]()  
- [trafilatura/xml.py:26-58, 116-135, 179-280, 391-415, 479-515]()  
- [trafilatura/htmlprocessing.py:260-373]()  
- [trafilatura/main_extractor.py:1-1000]()  
- [tests/unit_tests.py:225-231]()  
- [tests/metadata_tests.py:1-250]()

---

# Page: Web Crawling and URL Discovery

# Web Crawling and URL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/feeds_tests.py](tests/feeds_tests.py)
- [tests/sitemaps_tests.py](tests/sitemaps_tests.py)
- [tests/spider_tests.py](tests/spider_tests.py)
- [trafilatura/feeds.py](trafilatura/feeds.py)
- [trafilatura/sitemaps.py](trafilatura/sitemaps.py)
- [trafilatura/spider.py](trafilatura/spider.py)

</details>



## Overview

This page documents trafilatura’s web crawling and URL discovery capabilities, which enable efficient and scalable collection of web content for downstream text extraction. Trafilatura features multiple complementary strategies for discovering and gathering URLs: sitemap parsing, feed analysis, and focused crawling. Each method targets different common web mechanisms for disseminating URLs and can be combined to build comprehensive and targeted document corpora.

These techniques are foundational for large-scale or targeted corpus construction and content harvesting workflows, connecting seamlessly with the core extraction engine described in [Core Extraction System](#2).

Sources: [trafilatura/sitemaps.py:165-246](), [trafilatura/feeds.py:190-220](), [trafilatura/spider.py:40-100](), [trafilatura/cli_utils.py:289-351]()

---

## URL Discovery Architecture

Trafilatura’s URL discovery system is modularized into three primary mechanisms of URL acquisition, all orchestrated via a URL management component and integrated within polite web crawling constraints:

```mermaid
flowchart TD
    UserInput["User Input / CLI"] --> Discovery["URL Discovery Strategies"]
    
    subgraph Discovery["URL Discovery Strategies"]
        Sitemap["Sitemap Processing\n(`sitemaps.py`)"]
        Feed["Feed Processing\n(`feeds.py`)"]
        Crawler["Focused Crawler\n(`spider.py`)"]
    end
    
    Discovery --> URLStore["URL Store\n(`courlan.UrlStore`)"]
    URLStore --> Downloader["Download System\n(`downloads.py`)"]
    Downloader --> Extraction["Content Extraction\n(`core.py`)"]
    
    subgraph Politeness
        Robots["robots.txt Parser"]
        CrawlDelay["Crawl Delay"]
    end
    
    Sitemap --> Robots
    Crawler --> Robots
    CrawlDelay --> URLStore
```

- **Sitemap Processing** scans for XML sitemaps and sitemap indexes as recommended by websites.
- **Feed Processing** retrieves URLs from RSS, Atom, or JSON feeds that sites expose.
- **Focused Crawling** traverses site links, prioritizing navigation pages and respecting polite web crawl practices.

At the heart is the URL Store, which manages URL queues, domain grouping, and duplicate elimination.

Sources: [trafilatura/cli_utils.py:289-351](), [trafilatura/sitemaps.py:165-246](), [trafilatura/feeds.py:190-220](), [trafilatura/spider.py:40-100]()

---

## URL Discovery Methods

### Sitemap Processing

Sitemaps provide structured lists of URLs representing entire or partial site content. Trafilatura’s sitemap processor can discover, fetch, and parse sitemaps and sitemap indexes to extract URLs efficiently.

The primary entry point is the `sitemap_search()` function, which orchestrates discovery and iterative extraction:

```mermaid
flowchart TD
    Start["sitemap_search(url)"] --> Validate["Validate URL & Domain"]
    Validate --> LiveCheck["Check if Site is Live"]
    LiveCheck --> RobotsSitemaps["Discover sitemaps from robots.txt"]
    RobotsSitemaps --> InitQueue["Initialize Sitemap Queue"]
    
    subgraph SitemapLoop["Process Sitemap URLs Loop"]
        InitQueue --> FetchSitemap["Fetch Sitemap Content"]
        FetchSitemap --> ValidSitemap{"Is Content a Valid Sitemap?"}
        ValidSitemap -- Yes --> ExtractLinks["Extract URLs & Sub-Sitemaps"]
        ValidSitemap -- No --> SkipSitemap["Skip Invalid Sitemap"]
        ExtractLinks --> UpdateQueue["Add New Sitemaps to Queue"]
        UpdateQueue --> SitemapLoop
    end
    
    SitemapLoop --> FilterResults["Filter URLs (language, domain)"]
    FilterResults --> Return["Return Discovered URLs"]
```

The `SitemapObject` class encapsulates individual sitemap fetching and link processing, supporting:

- XML and gzipped XML sitemap formats
- Sitemap indexes referencing other sitemaps
- Language filtering via hreflang attributes for multilingual sites
- Plain-text lists of URLs as fallback

Sources: [trafilatura/sitemaps.py:49-177](), [trafilatura/sitemaps.py:165-246]()

### Feed Processing

RSS, Atom, and JSON feeds provide frequently updated lists of new or recent content URLs. Trafilatura identifies and extracts URLs from these feed formats via `find_feed_urls()` and related functions.

Feed discovery flow is as follows:

```mermaid
flowchart TD
    Start["find_feed_urls(url)"] --> Validate["Validate & Fetch URL"]
    Validate --> CheckFeed["Is Content a Feed?"]
    CheckFeed -- Yes --> ParseFeed["Parse Atom/RSS/JSON Feed"]
    CheckFeed -- No --> DiscoverFeedInHTML["Search for Feed URLs in HTML"]
    
    DiscoverFeedInHTML --> FoundFeeds{"Found Feed Links?"}
    FoundFeeds -- Yes --> FetchFeeds["Fetch & Process Feeds"]
    FoundFeeds -- No --> TryGNews["Try Google News Feed (Optional)"]
    
    ParseFeed --> Filter["Filter and Clean Extracted URLs"]
    FetchFeeds --> Filter
    TryGNews --> Filter
    
    Filter --> Return["Return Feed URLs"]
```

Key capabilities:

- Supports multiple feed types with thorough type and structure checks
- Extracts URLs from `<link rel="alternate" />` tags or direct feed URLs
- Cleans and normalizes URLs using courlan utilities
- Filters by language and domain similarity to target scope
- Optionally probes Google News RSS feeds for more discovery

Sources: [trafilatura/feeds.py:168-212](), [trafilatura/feeds.py:89-166]()

### Focused Crawling

Focused crawling explores site structure starting from a homepage or seed URL, selectively following internal links deemed likely to lead to relevant content. The crawler prioritizes navigation pages (e.g., archive/tag pages) to accelerate discovery breadth.

The `focused_crawler()` function implements this controlled crawling strategy:

```mermaid
flowchart TD
    Start["focused_crawler(homepage)"] --> Init["Initialize Crawl State (`CrawlParameters`)"]
    Init --> RobotsParsing["Fetch & Parse robots.txt"]
    RobotsParsing --> VisitStart["Visit Seed URL"]
    
    subgraph CrawlLoop["Main Focused Crawl Loop"]
        VisitStart --> GetNextURL["Get Next URL from Queue"]
        GetNextURL --> FetchURL["Download URL Content"]
        FetchURL --> ProcessResponse["Extract & Filter Links"]
        ProcessResponse --> PriorityQueue["Prioritize Navigation Links"]
        PriorityQueue --> ContinueCrawl{"Has Crawl Limit Been Reached?"}
        ContinueCrawl -- Yes --> GetNextURL
        ContinueCrawl -- No --> EndCrawl["Stop Crawl & Return URLs"]
    end
```

Additional features include:

- Respect for `robots.txt` rules for access politeness
- Detection and handling of meta-refresh redirects to avoid crawl traps
- Optional HTML subtree pruning via XPath for targeted link extraction
- Control over maximum URLs seen and known for crawl limits
- Language filtering on extracted page content

Sources: [trafilatura/spider.py:42-86](), [trafilatura/spider.py:125-170](), [trafilatura/spider.py:187-243]()

---

## URL Management and Processing

### URL Store and Domain-Based Queuing

Trafilatura leverages the `UrlStore` class from the courlan library to manage URL queues efficiently:

```mermaid
classDiagram
    class UrlStore {
        +urldict: Dict[str,DomainCollection]
        +add_urls(urls: List[str])
        +get_download_urls(max_time:float): List[str]
        +find_known_urls(domain: str): List[str]
        +find_unvisited_urls(domain: str): List[str]
        +get_url(domain: str): str
    }
```

- URLs are grouped and stored by domain for politeness management.
- Duplicate URLs across different discovery methods are consolidated.
- Separate retrieval of visited and unvisited URLs supports crawl state tracking.
- Domain-aware batching facilitates crawl delay enforcement.

Sources: [trafilatura/downloads.py:370-402](), [trafilatura/spider.py:35-38]()

### Download Management and Politeness

The download subsystem, described in `downloads.py`, schedules HTTP requests with features including:

- Concurrent downloading using thread pools for speed
- Support for gzip, Brotli, and zstd compression
- Redirect and SSL handling
- User-agent rotation and cookie management
- Respect for per-domain crawl delays and maximum request rates

Politeness mechanisms include:

- Parsing and adherence to `robots.txt` rules fetched via `get_rules()`
- Delayed request scheduling per domain
- Limited maximum redirects and maximum file sizes
- Filtering out URLs disallowed by `robots.txt` or identified as non-crawlable

Sources: [trafilatura/spider.py:164-170](), [trafilatura/downloads.py:420-440](), [trafilatura/spider.py:87-90]()

---

## Command-Line Interface

The CLI exposes URL discovery functionality through various options corresponding to distinct discovery modes:

| Command Option | Description                               | Associated Functionality                  |
| -------------- | --------------------------------------- | ----------------------------------------|
| `--sitemap URL`| Discover and process URLs via sitemaps  | `sitemap_search()` in `sitemaps.py`     |
| `--feed URL`   | Discover URLs from feed sources          | `find_feed_urls()` in `feeds.py`         |
| `--crawl URL`  | Perform focused crawling                  | `focused_crawler()` in `spider.py`       |
| `--explore URL`| Combine sitemap and crawl discovery      | `cli_discovery()` combining strategies   |
| `--probe URL`  | Test URL for extractable content         | Lightweight probe without download        |
| `--list`       | List discovered URLs without processing  | Output URLs only                          |
| `--archived`   | Fallback to Internet Archive snapshots   | Integration in download pipeline          |

Example commands:

```shell
trafilatura --sitemap https://example.org --list
trafilatura --feed https://blog.example.org/feed --output-dir corpus/
trafilatura --crawl https://example.org --xml --output-dir corpus/
```

Sources: [trafilatura/cli.py:69-86](), [trafilatura/cli_utils.py:289-351]()

---

## URL Processing Pipeline (High-Level)

The full URL processing pipeline integrates discovery, filtering, downloading, and extraction stages:

```mermaid
flowchart TD
    InputURLs["Input URLs / Sources"] --> DiscoveryModule["URL Discovery Methods\n(sitemap/feed/crawl)"]
    DiscoveryModule --> UrlStore["UrlStore\n(URL Management & Deduplication)"]
    
    UrlStore --> DownloadQueue["Download Queue\n(Polite, Concurrent)"]
    DownloadQueue --> FetchBatch["Download Batch URLs"]
    FetchBatch --> ContentExtraction["Content Extraction\n(main engine)"]
    ContentExtraction --> OutputResults["Write Outputs / Logs"]
    
    subgraph Filters["URL Filtering"]
        BlacklistFilter["Blacklist Filter"]
        PatternFilter["URL Pattern Filter"]
        LanguageFilter["Language Filter"]
    end
    
    DiscoveryModule --> BlacklistFilter --> PatternFilter --> LanguageFilter --> UrlStore
```

This pipeline ensures that URLs discovered by various methods undergo comprehensive filtering before efficient and polite download scheduling, leading to extraction.

Sources: [trafilatura/cli_utils.py:434-463]()

---

## Configuration and Extension

### Key Configuration Parameters

| Parameter        | Description                                       | Default                    |
|------------------|-------------------------------------------------|----------------------------|
| `SLEEP_TIME`     | Seconds to wait between requests to the same domain | 5.0                      |
| `DOWNLOAD_TIMEOUT`| HTTP request timeout in seconds                   | 30                        |
| `MAX_REDIRECTS`  | Maximum HTTP redirects followed per URL          | 5                         |
| `MAX_FILE_SIZE`  | Maximum download size in bytes                     | 20MB                      |
| `MAX_SITEMAPS_SEEN`| Max number of sitemaps to process                 | 100                       |
| `MAX_LINKS`      | Max number of links extracted from a sitemap/feed | 1000                      |
| `USER_AGENTS`    | List of user-agent strings for rotation           | Defined in settings        |
| `COOKIE`         | Cookie header for HTTP requests                    | None                      |

These parameters influence crawl speed, resource usage, and politeness and can be overridden via user config files.

Sources: [trafilatura/settings.py:42-47](), [trafilatura/downloads.py:140-160]()

### Extension Points

Trafilatura provides flexible extension options for crawling and discovery:

- Custom URL filtering via the `--url-filter` CLI option
- Blacklist integration with `-b/--blacklist` files or patterns
- HTML subtree pruning before link extraction using the `prune_xpath` parameter in crawling
- Language targeting with `--target-language` filters to focus on relevant content
- User-agent customization and cookie management configurable in the settings

Sources: [trafilatura/cli.py:80-90](), [trafilatura/spider.py:250-260]()

---

## Performance Considerations

- **Concurrency:** Multi-threaded downloading maximizes network utilization and reduces crawl time.
- **Memory Management:** Chunked processing and domain partitioning keep memory use manageable.
- **Deduplication:** URLs are deduplicated early to avoid redundant fetches.
- **Incremental Crawling:** The `UrlStore` supports tracking crawl progress for resumable operations.
- **Output Organization:** Results can be segmented into batches and folders for large-scale processing.

Careful balance between speed and politeness is maintained through rate limiting, delays, and adherence to robots.txt.

Sources: [trafilatura/cli_utils.py:418-487](), [trafilatura/downloads.py:420-440]()

---

This page provides a high-level overview of URL discovery in trafilatura. For more detailed exploration, see the specialized child pages:

- [Sitemap and Feed Processing](#5.1) — Detailed explanation of sitemap and feed handling.
- [Focused Crawling](#5.2) — In-depth documentation of the focused crawler implementation.

---

# References

- Sitemap and Feed Processing: [trafilatura/sitemaps.py:40-246](), [trafilatura/feeds.py:80-220]()
- Focused Crawling: [trafilatura/spider.py:40-128](), [trafilatura/spider.py:180-300]()
- CLI and Utilities: [trafilatura/cli_utils.py:260-400](), [trafilatura/cli.py:60-100]()

---

# Page: Sitemap and Feed Processing

# Sitemap and Feed Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/crawls.rst](docs/crawls.rst)
- [docs/docs_tests.py](docs/docs_tests.py)
- [docs/downloads.rst](docs/downloads.rst)
- [docs/tests.rst](docs/tests.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [docs/url-management.rst](docs/url-management.rst)
- [tests/feeds_tests.py](tests/feeds_tests.py)
- [tests/sitemaps_tests.py](tests/sitemaps_tests.py)
- [trafilatura/feeds.py](trafilatura/feeds.py)
- [trafilatura/sitemaps.py](trafilatura/sitemaps.py)

</details>



This page documents the sitemap and feed processing capabilities in Trafilatura, which are used to discover URLs from websites for subsequent content extraction. These components serve as entry points for web crawling and large-scale content collection. For information about the focused web crawling system, see [Focused Crawling](#5.2).

## 1. Overview

Trafilatura provides tools to systematically discover and extract URLs from websites using two common web protocols:

1. **Sitemaps**: XML or text files that list pages on a website, often including metadata.
2. **Web Feeds**: Structured feed formats such as RSS, Atom, or JSON Feed listing the latest content of a website.

These URL discovery mechanisms efficiently supply relevant pages for content extraction, avoiding the need for exhaustive crawling.

```mermaid
flowchart TD
    InputURL["Input URL"] --> DiscoveryMethod{"Discovery Method"}
    DiscoveryMethod -->|sitemap_search()| SitemapProcessing["Sitemap Processing"]
    DiscoveryMethod -->|find_feed_urls()| FeedProcessing["Feed Processing"]

    SitemapProcessing --> SitemapObj["SitemapObject"]
    SitemapObj --> RobotsTxtSearch["Robots.txt Search"]
    SitemapObj --> XMLParsing["XML Sitemap Parsing"]
    SitemapObj --> LangFiltering["Language Filtering"]

    FeedProcessing --> FeedParams["FeedParameters"]
    FeedParams --> FeedDetect["Feed Detection"]
    FeedDetect --> RSSAtomJSON["RSS/Atom/JSON Parsing"]
    FeedDetect --> HTMLFeedFind["HTML Feed Link Discovery"]
    FeedDetect --> GoogleNewsFallback["Google News Fallback"]

    XMLParsing --> OutputURLs["Output URLs"]
    LangFiltering --> OutputURLs
    RSSAtomJSON --> OutputURLs
    HTMLFeedFind --> OutputURLs
    GoogleNewsFallback --> OutputURLs
```

Sources: [trafilatura/sitemaps.py:179-246](), [trafilatura/feeds.py:251-305]()

---

## 2. Sitemap Processing

### 2.1 Sitemap Discovery and Processing Flow

Trafilatura's sitemap functionality, implemented in `sitemaps.py`, discovers and processes sitemaps from a given URL, extracting page URLs efficiently.

- Initially, `sitemap_search()` derives the base domain and URL.
- If the URL ends with typical sitemap patterns (e.g., `.xml`, `.gz`), it is directly treated as a sitemap.
- Otherwise, the function tries to discover sitemap URLs from the site's `robots.txt` via `find_robots_sitemaps()`.
- If no sitemap URLs are found there, a set of common sitemap filename guesses is used.
- The `SitemapObject` is instantiated with found sitemap URLs and manages the actual downloading and extraction process.
- It downloads and processes each sitemap iteratively, parsing discovered sitemap URLs and page URLs.
- Processing respects polite crawling with a configurable delay and caps the maximum number of sitemaps processed.

```mermaid
sequenceDiagram
    participant User
    participant sitemap_search
    participant SitemapObject
    participant find_robots_sitemaps

    User->>sitemap_search: Provide URL, target_lang, external, etc.
    sitemap_search->>sitemap_search: Extract domain and base URL
    
    alt URL already sitemap file
        sitemap_search->>SitemapObject: Create with initial sitemap URL
    else
        sitemap_search->>find_robots_sitemaps: fetch robots.txt and parse sitemaps
        find_robots_sitemaps-->>sitemap_search: list of sitemap URLs
        
        alt sitemaps found in robots.txt
            sitemap_search->>SitemapObject: Create with found sitemaps
        else no sitemaps found
            sitemap_search->>SitemapObject: Create with default guesses
        end
    end
    
    loop For sitemap URLs and within max limit
        SitemapObject->>SitemapObject: fetch() sitemap content
        SitemapObject->>SitemapObject: process() extract links and sitemaps
        SitemapObject->>SitemapObject: add new sitemap URLs and page URLs
    end
    
    SitemapObject-->>sitemap_search: Return collected URLs
    sitemap_search-->>User: Output list of discovered URLs
```

The `sitemap_search()` function provides the following parameters:

| Parameter    | Type       | Default             | Description                                  |
|--------------|------------|---------------------|----------------------------------------------|
| `url`        | `str`      | required            | Webpage or sitemap URL                        |
| `target_lang`| `str` or None | `None`            | Language code to filter URLs (ISO 639-1)     |
| `external`   | `bool`     | `False`             | Whether to include external domains           |
| `sleep_time` | `float`    | `2.0`               | Pause between requests (seconds)              |
| `max_sitemaps`| `int`     | `MAX_SITEMAPS_SEEN` | Max number of sitemap files to process        |

Sources: [trafilatura/sitemaps.py:165-246]()

---

### 2.2 The `SitemapObject` Class

The `SitemapObject` is a central data class managing sitemap download and processing state.

```mermaid
classDiagram
    class SitemapObject {
        +str base_url
        +str content
        +str domain
        +bool external
        +str current_url
        +set seen
        +list sitemap_urls
        +str|None target_lang
        +list urls

        +fetch(): void
        +handle_link(link: str): void
        +extract_links(regex: Pattern, index: int, handler: Callable): void
        +extract_sitemap_langlinks(): void
        +extract_sitemap_links(): void
        +process(): void
    }
```

- **`fetch()`** downloads the current sitemap URL.
- **`handle_link(link)`** validates and categorizes links into either further sitemaps or page URLs while applying domain and language filters.
- **`extract_links()`** extracts URLs from sitemap content using configurable regex and a handler function.
- **`extract_sitemap_langlinks()`** extracts URLs for a given target language using `hreflang` attributes.
- **`extract_sitemap_links()`** extracts all sitemaps and URLs from standard XML sitemaps.
- **`process()`** determines if the content is a valid sitemap and applies relevant extraction methods.

Sources: [trafilatura/sitemaps.py:49-176]()

---

### 2.3 Sitemap Formats and Processing Logic

Trafilatura supports diverse sitemap formats and uses regex-based parsing to extract URLs:

| Sitemap Type             | Parsing Approach                                               |
|-------------------------|----------------------------------------------------------------|
| XML Sitemap             | Parsed using `LINK_REGEX` for `<loc>` elements                  |
| Hreflang-enabled Sitemap| Uses `XHTML_REGEX` combined with `hreflang` attributes for lang filtering |
| Sitemap Index           | XML that references other sitemaps, parsed recursively         |
| Plaintext Sitemap       | Extract URLs by matching HTTP URLs via regex                   |

The processing logic distinguishes content and chooses the extraction method:

```mermaid
flowchart TD
    Content["Sitemap Content"] --> IsXML{"Matches SITEMAP_FORMAT regex?"}
    IsXML -->|No| ExtractTXT["Extract links using DETECT_LINKS regex"]
    IsXML -->|Yes| HasLang{"Target language specified?"}
    HasLang -->|Yes| ExtractLangLinks["extract_sitemap_langlinks()"]
    ExtractLangLinks --> CheckLinks{"Found links?"}
    CheckLinks -->|Yes| ReturnLinks["Return Lang-filtered URLs"]
    CheckLinks -->|No| ExtractAllLinks["extract_sitemap_links()"]
    HasLang -->|No| ExtractAllLinks
    ExtractAllLinks --> ReturnLinks
    ExtractTXT --> ReturnLinks
```

Sources: [trafilatura/sitemaps.py:127-162]()

---

### 2.4 Robots.txt Sitemap Discovery

`find_robots_sitemaps()` searches for sitemap URLs listed in a site's `robots.txt` file by:

- Downloading `robots.txt` from the base URL.
- Scanning lines for entries starting with `Sitemap: `.
- Normalizing these URLs relative to the base URL.

```mermaid
flowchart TD
    Start["Start with baseurl"] --> FetchTXT["Fetch robots.txt"]
    FetchTXT --> ParseLines["Iterate lines"]
    ParseLines --> CheckSitemap["Is line Sitemap:?"]
    CheckSitemap -->|Yes| ExtractURL["Extract sitemap URL"]
    ExtractURL --> FixURL["Fix relative to base url"]
    FixURL --> CollectSitemaps["Add to list"]
    CheckSitemap -->|No| IgnoreLine["Skip line"]
    CollectSitemaps --> ReturnList["Return sitemap URLs"]
```

This is used by `sitemap_search()` as a preferred means of discovering sitemap URLs.

Sources: [trafilatura/sitemaps.py:270-304]()

---

## 3. Feed Processing

### 3.1 Feed URL Discovery and Processing Flow

Feed processing is implemented in `feeds.py`. Its goal is to discover feed URLs from a given website URL and extract the article links listed in those feeds.

- The main function `find_feed_urls()` initializes the process, prepares parameters, and downloads content.
- It attempts to treat the content as a feed and extract links using `extract_links()`.
- If no links are extracted, it tries to find feed URLs in HTML using `determine_feed()`.
- Downloads are attempted on each feed URL found; links are extracted from each feed.
- If still no links, it tries Google News RSS search as a fallback via `probe_gnews()`.
- If initial URL download fails, it tries the homepage as a more generic fallback.

```mermaid
sequenceDiagram
    participant User
    participant find_feed_urls
    participant FeedParameters
    participant extract_links
    participant determine_feed
    participant probe_gnews

    User->>find_feed_urls: Provide URL, target_lang, external, etc.
    find_feed_urls->>find_feed_urls: Extract domain/baseurl and create FeedParameters
    find_feed_urls->>find_feed_urls: download content from URL

    alt Content downloaded successfully
        find_feed_urls->>extract_links: Try to extract links assuming feed content
        alt Links found
            extract_links-->>find_feed_urls: extracted links
        else No links (likely not a feed)
            find_feed_urls->>determine_feed: search HTML for feed URLs
            loop For each feed URL found
                find_feed_urls->>find_feed_urls: download feed content
                find_feed_urls->>extract_links: extract article links from feed
            end
        end

        alt Still no links found
            find_feed_urls->>probe_gnews: query Google News RSS as fallback
            probe_gnews-->>find_feed_urls: links from Google News search
        end
    else Download fails
        find_feed_urls->>find_feed_urls: try homepage download and repeat
    end

    find_feed_urls-->>User: Return list of collected article URLs
```

Function parameters include:

| Parameter    | Type       | Default | Description                          |
|--------------|------------|---------|------------------------------------|
| `url`        | `str`      | Required| Webpage or feed URL                 |
| `target_lang`| `str` or None | None  | ISO 639-1 language code filter     |
| `external`   | `bool`     | False   | Include external feeds              |
| `sleep_time` | `float`    | 2.0     | Delay between requests (seconds)   |

Sources: [trafilatura/feeds.py:251-278]()

---

### 3.2 Feed Formats and Link Extraction Logic

Trafilatura handles multiple standard feed formats:

| Feed Type | Detection Method                                                   | Parsing Method                                   |
|-----------|-------------------------------------------------------------------|-------------------------------------------------|
| Atom      | Check if feed string contains `<link ` tags without `rel="self"` | Extract `href` attributes from `<link>` elements |
| RSS       | Detect `<link>` elements containing URLs                          | Extract URL content inside `<link>` tags         |
| JSON Feed | JSON string with an `"items"` field listing objects               | Parse JSON, extract `"url"` or fallback to `"id"`|

The logic flow in `find_links()` is:

```mermaid
flowchart TD
    Content["Feed content"] --> IsFeed["is_potential_feed()"]
    IsFeed -->|Yes| AtomCheck["Contains '<link ' tag?"]
    IsFeed -->|No| JSONCheck["Starts with '{'?"]
    
    AtomCheck -->|Yes| ExtractAtom["Extract Atom links"]
    AtomCheck -->|No| RSSCheck["Contains '<link>' tags?"]
    
    RSSCheck -->|Yes| ExtractRSS["Extract RSS links"]
    RSSCheck -->|No| ReturnEmpty["Return []"]
    
    JSONCheck -->|Yes| ExtractJSON["Parse and extract URLs from JSON"]
    JSONCheck -->|No| ReturnEmpty

    ExtractAtom --> LinksOut["Return feed links"]
    ExtractRSS --> LinksOut
    ExtractJSON --> LinksOut
```

Sources: [trafilatura/feeds.py:90-164]()

---

### 3.3 The `FeedParameters` Class

`FeedParameters` stores context needed during feed processing. This includes the base URL, domain, external flag, target language, and the reference URL.

```mermaid
classDiagram
    class FeedParameters {
        +str base
        +str domain
        +bool ext
        +str|None lang
        +str ref
    }
```

It is instantiated early in `find_feed_urls()` and handed to relevant functions for validation and URL fixing.

Sources: [trafilatura/feeds.py:69-89]()

---

### 3.4 Feed Discovery in HTML Pages

If the given URL does not directly point to a feed, Trafilatura tries to discover feed URLs from the HTML homepage.

The `determine_feed()` function parses the HTML content and tries to locate feed URLs from `<link rel="alternate" href="...">` elements.

- It filters these links by accepted feed MIME types (`FEED_TYPES`) or patterns (`LINK_VALIDATION_RE`).
- If none are found, it falls back to checking `<a>` elements matching feed URL patterns.
- Discovered URLs are fixed relative to the base URL, cleaned, and validated.

```mermaid
flowchart TD
    HTMLContent["HTML Content"] --> parseTree["Load HTML Tree"]
    parseTree --> CheckLinkElements["Check <link rel='alternate'> elements"]
    CheckLinkElements -->|valid feed type| AddFeedUrls["Add to feed URLs"]
    CheckLinkElements -->|no valid feed| CheckAnchorTags["Check <a href> elements"]
    CheckAnchorTags -->|match feed patterns| AddFeedUrls
    AddFeedUrls --> CleanNormalize["Clean and normalize URLs"]
    CleanNormalize --> ReturnFeedUrls["Return valid feed URLs"]
```

Sources: [trafilatura/feeds.py:168-199]()

---

### 3.5 Google News Fallback

As an alternative, `probe_gnews()` attempts to gather recent news feed links via a Google News RSS query, filtered by site and language.

Requests a URL like:
```
https://news.google.com/rss/search?q=site:{domain}&hl={language}&scoring=n&num=100
```
and extracts news URLs from the resulting RSS.

This fallback aids when no standard feeds or sitemaps are available.

Sources: [trafilatura/feeds.py:200-212]()

---

## 4. Common Features and Integration

### 4.1 URL Handling, Validation, and Filtering

Both sitemap and feed processing rely heavily on the `courlan` package to:

- Fix relative URLs to absolute URLs based on a base URL.
- Clean URLs by stripping unsafe or superfluous query/fragments.
- Validate URLs to ensure proper format and filter by language and domain.
- Filter URLs according to user parameters like `target_lang` and `external`.

The `SitemapObject.handle_link()` and `handle_link_list()` in feeds demonstrate these URL validation and cleaning steps.

Sources: [trafilatura/sitemaps.py:88-120](), [trafilatura/feeds.py:97-115]()

---

### 4.2 Language Filtering

Both sitemaps and feed processors accept a `target_lang` parameter for:

- Filtering links by language heuristics.
- Using explicit language tags when available, e.g., `hreflang` attributes in sitemaps.
- Passing language hints to `courlan.check_url()` for language-based URL filtering.

This supports corpus-building workflows targeting specific languages.

Sources: [trafilatura/sitemaps.py:127-153](), [trafilatura/feeds.py:105-107]()

---

### 4.3 Politeness and Safety Mechanisms

To avoid overloading servers or processing excessive URLs:

- A sleep time (`sleep_time`) is imposed between requests to the same domain.
- A maximum cap (`max_sitemaps` in sitemaps) limits recursive sitemap processing.
- Domain and external URL options (`external` flag) restrict scope for safer crawling.

These measures ensure respectful, scalable processing.

Sources: [trafilatura/sitemaps.py:220-241](), [trafilatura/feeds.py:288-301]()

---

### 4.4 Integration in Trafilatura Workflow

The sitemap and feed processing modules link directly into Trafilatura's broader architecture. They are entry points for URL discovery used by the CLI and Python API.

```mermaid
flowchart TB
    CLI["Command Line Interface"] -->|--sitemap| SitemapSearch["sitemap_search()"]
    CLI -->|--feed| FeedSearch["find_feed_urls()"]

    SitemapSearch --> URLListS["List of URLs"]
    FeedSearch --> URLListF["List of URLs"]

    URLListS --> DownloadQueue["URL Download Queue"]
    URLListF --> DownloadQueue

    DownloadQueue --> ExtractionPipeline["HTML Extraction Pipeline"]
    ExtractionPipeline --> OutputFormats["Output: XML, JSON, TXT, etc."]
```

Both sitemap- and feed-discovered URLs feed downstream for downloading, extraction, and serialization.

Sources: [trafilatura/sitemaps.py:179-246](), [trafilatura/feeds.py:251-305]()

---

## 5. Usage Examples

### 5.1 Using the CLI

```
# Extract URLs from a sitemap and extract content
trafilatura --sitemap https://example.org/sitemap.xml --output results.xml

# Extract and process URLs from a feed, filtering for German
trafilatura --feed https://example.org/feed.rss --langcodes de --output results.json

# List URLs discovered from sitemap without extraction
trafilatura --sitemap https://example.org/sitemap.xml --list --outputdir ./corpus
```

### 5.2 Using the Python API

```python
from trafilatura.sitemaps import sitemap_search
from trafilatura.feeds import find_feed_urls
import trafilatura

# Discover page URLs by sitemap
urls = sitemap_search('https://example.org', target_lang='en')

for url in urls:
    html = trafilatura.fetch_url(url)
    if html:
        content = trafilatura.extract(html, url=url)
        # process content

# Discover page URLs by feed
feed_urls = find_feed_urls('https://example.org/feed', target_lang='en')
```

---

## 6. Summary

Trafilatura's sitemap and feed processing system efficiently discovers content URLs using established protocols, supporting a variety of sitemap and feed formats with flexible language and domain filtering. It integrates URL validation and politeness mechanisms to ensure robust web crawling practices.

These components provide solid foundations for large-scale web text extraction workflows by coupling URL discovery with Trafilatura's advanced content extraction and metadata identification.

---

# Appendix: Key Regex and Constants

| Name                | Description                                    |
|---------------------|------------------------------------------------|
| `LINK_REGEX`        | Matches `<loc>` URLs in XML sitemaps            |
| `XHTML_REGEX`       | Matches `<xhtml:link>` language annotations     |
| `SITEMAP_FORMAT`    | Regex to detect if content is XML sitemap       |
| `FEED_TYPES`        | Set of MIME types recognized as valid feeds    |
| `LINK_VALIDATION_RE`| Regex that matches common feed URL patterns    |

---

# Abbreviations & Modules Referenced

- **sitemaps.py**: Sitemap downloading and parsing
- **feeds.py**: Feed discovery and parsing
- **courlan**: URL cleaning, fixing, validation, and filtering
- **deduplication.py**: Similar domain heuristics (used for domain checks)
- **downloads.py**: Fetching URLs over network

---

# Sources

- [trafilatura/sitemaps.py:27-176,165-246,269-306]()
- [trafilatura/feeds.py:25-150,165-212,250-305]()
- [tests/sitemaps_tests.py:25-166]()
- [tests/feeds_tests.py:14-220]()

---

# Page: Focused Crawling

# Focused Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/crawls.rst](docs/crawls.rst)
- [docs/docs_tests.py](docs/docs_tests.py)
- [docs/downloads.rst](docs/downloads.rst)
- [docs/tests.rst](docs/tests.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [docs/tutorial-dwds.rst](docs/tutorial-dwds.rst)
- [docs/tutorial0.rst](docs/tutorial0.rst)
- [docs/tutorial1.rst](docs/tutorial1.rst)
- [docs/tutorial2.rst](docs/tutorial2.rst)
- [docs/url-management.rst](docs/url-management.rst)
- [docs/usage.rst](docs/usage.rst)
- [tests/spider_tests.py](tests/spider_tests.py)
- [trafilatura/spider.py](trafilatura/spider.py)

</details>



## Purpose and Scope

This document details the implementation and architecture of the focused crawling feature in *trafilatura*. The focused crawler supports site-specific exploration by systematically downloading pages within a given website, extracting relevant internal links, and prioritizing navigation pages (e.g., category or tag indexes) to efficiently discover content pages for extraction. It respects robots.txt politeness, handles meta-refresh redirects, applies language filtering, and manages crawl state via a centralized URL store. This component complements the sitemap and feed URL discovery mechanisms and forms the basis for web-scale content collection within domains.

---

## Architecture Overview

The focused crawler is organized around a crawl state object (`CrawlParameters`) and a global `URL_STORE` that tracks URLs per domain for visited and pending links. The crawler follows a loop evaluating the crawl frontier, fetches pages, extracts and filters links, and updates crawl state accordingly. Robots.txt rules and language heuristics guide crawl choices, while navigation pages are prioritized in traversal.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI[cli_crawler()<br/>Command-Line Interface]
        API[focused_crawler()<br/>Python API]
    end

    subgraph "Crawl State Management"
        Params[CrawlParameters<br/>(start, base, ref, lang, rules)]
        URLStore[Global URL_STORE<br/>courlan.UrlStore instance]
    end

    subgraph "Crawl Orchestration"
        Init[init_crawl()<br/>Initialize crawl state]
        Loop[Main Crawl Loop]
        CrawlPage[crawl_page()<br/>Fetch and process page]
    end

    subgraph "Page Processing"
        Fetch[fetch_response()<br/>Download page]
        ProcessResp[process_response()<br/>Decode & process]
        ProcessLinks[process_links()<br/>Extract & filter links]
    end

    subgraph "Link Analysis"
        ExtractLinks[courlan.extract_links()<br/>Parse links from HTML]
        ValidLink[is_valid_link()<br/>Check robots, scope, crawlability]
        NavDetect[is_navigation_page()<br/>Navigation page detection]
        LangCheck[is_target_language()<br/>Language filter]
    end

    subgraph "Politeness Layer"
        Robots[get_rules()<br/>Get robots.txt]
        ParseRobots[parse_robots()<br/>Parse robots.txt file]
        CrawlDelay[get_crawl_delay()<br/>Respect crawl delays]
    end

    CLI --> Init
    API --> Init

    Init --> Params
    Init --> URLStore
    Init --> Robots

    Robots --> ParseRobots
    ParseRobots --> Params

    Init --> Loop
    Loop --> CrawlPage
    CrawlPage --> Fetch
    Fetch --> ProcessResp
    ProcessResp --> ProcessLinks

    ProcessLinks --> ExtractLinks
    ProcessLinks --> LangCheck
    ExtractLinks --> ValidLink
    ValidLink --> NavDetect

    NavDetect -->|Navigation Page| URLStore
    NavDetect -->|Content Page| URLStore

    URLStore -->|Next URL| Loop
    Loop --> CrawlDelay

    Params -.-> ValidLink
    Params -.-> LangCheck
    Params -.-> CrawlPage
```

*Diagram: Focused Crawler Architecture* — Illustrates key modules and data flow spanning initialization, crawling loops, page fetching, link extraction, validation with politeness and language heuristics, and prioritized URL queuing.

Sources: [trafilatura/spider.py:1-353]()

---

## CrawlParameters Class

The `CrawlParameters` class centralizes crawl configuration and dynamic state variables for a focused crawl. It stores seed URLs, crawl scope markings, language preferences, robots.txt rules, and counters.

```mermaid
classDiagram
    class CrawlParameters {
        +str start
        +str base
        +str ref
        +Optional~str~ lang
        +Optional~RobotFileParser~ rules
        +int i
        +int known_num
        +bool is_on
        +Optional~str~ prune_xpath
        +_get_base_url(start) str
        +_get_reference(start) str
        +update_metadata(url_store) None
        +filter_list(todo) List~str~
        +is_valid_link(link) bool
    }

    class RobotFileParser {
        +can_fetch(useragent, url) bool
        +crawl_delay(useragent) float
    }

    CrawlParameters --> RobotFileParser
```

**Field Descriptions:**

| Field         | Type                     | Description                                                                               |
|---------------|--------------------------|-------------------------------------------------------------------------------------------|
| `start`       | `str`                    | Initial seed URL to start the crawl                                                      |
| `base`        | `str`                    | Base site URL extracted (scheme + domain)                                               |
| `ref`         | `str`                    | Reference URL marking crawl boundaries (parent path for scoping)                         |
| `lang`        | `Optional[str]`          | Target language ISO code (e.g., "en") for filtering links by language                    |
| `rules`       | `Optional[RobotFileParser]` | Parsed robots.txt rules object for crawl politeness                                   |
| `i`           | `int`                    | Counter for visited URLs                                                                 |
| `known_num`   | `int`                    | Number of known URLs for this crawl (discovered so far)                                  |
| `is_on`       | `bool`                   | Flag: crawl active (has URLs to visit)                                                  |
| `prune_xpath` | `Optional[str]`          | XPath expression(s) for pruning parts of the HTML before link extraction (optional)     |

**Methods:**

- `_get_base_url(start)`: Extracts the scheme + hostname from `start` URL to define crawl base.
- `_get_reference(start)`: Sets crawl scope by trimming last path segment if URL path depth >= 3.
- `update_metadata(url_store)`: Refreshes crawl state flags based on URLs tracked in `UrlStore`.
- `filter_list(todo)`: Filters candidate URLs, ensuring they fall under the crawl scope.
- `is_valid_link(link)`: Checks if a link respects robots.txt, belongs within the crawl scope (`ref`), and is crawlable.

The `is_valid_link()` method imposes these conditions:
1. **robots.txt permissions:** `rules.can_fetch("*", link)` if robots rules exist.
2. **Scope inclusion:** Link URL contains `ref` substring for intra-site confinement.
3. **Crawlability:** Reject URLs matching patterns like login pages or feeds using `is_not_crawlable()`.

Sources: [trafilatura/spider.py:42-94]()

---

## Crawl Initialization

The `init_crawl()` function sets up the focused crawler before entering the page-fetch loop. It initializes `CrawlParameters`, obtains robots.txt rules if not provided, populates the URL store with known and todo URLs, and may immediately fetch the start page for initial link expansion.

```mermaid
sequenceDiagram
    participant Caller
    participant init_crawl
    participant CrawlParameters
    participant URL_STORE
    participant get_rules
    participant crawl_page

    Caller->>init_crawl: start, lang, rules, todo, known
    init_crawl->>CrawlParameters: create with start, lang, rules
    CrawlParameters->>CrawlParameters: determine base_url, ref

    alt rules not provided
        init_crawl->>get_rules: retrieve robots.txt rules for base_url
        get_rules-->>CrawlParameters: rules
    end

    init_crawl->>URL_STORE: add known URLs (visited=True)
    init_crawl->>URL_STORE: add todo URLs (visited=False)
    init_crawl->>URL_STORE: store rules per base_url

    alt no todo URLs
        init_crawl->>URL_STORE: add start URL (visited=False)
        init_crawl->>crawl_page: fetch start page (initial=True)
        crawl_page-->>init_crawl: update params
    else todo URLs given
        init_crawl->>CrawlParameters: update_metadata(URL_STORE)
    end

    init_crawl-->>Caller: CrawlParameters instance
```

Details:

- The function establishes the crawl scope based on the start URL.
- If no politeness rules supplied, it fetches and parses the website's robots.txt file.
- The global `URL_STORE` is populated with URLs known as visited or pending.
- If no frontier to start from, the start URL is added and its page immediately crawled.
- The `CrawlParameters` metadata is updated according to the current URL store state.

Sources: [trafilatura/spider.py:248-273]()

---

## Main Crawl Loop

The internal crawl loop within `focused_crawler()` runs until configured limits or exhaustion of the crawl frontier. At each iteration, a URL is dequeued, fetched, processed, and newly discovered links are added.

```mermaid
graph TB
    Start[focused_crawler()] --> Init[init_crawl()]
    Init --> LoopStart[Check crawl continuation criteria]
    LoopStart{Conditions:<br/> - is_on<br/> - visited < max_seen_urls<br/> - known < max_known_urls} -->|True| CrawlPage[crawl_page()]
    CrawlPage --> Fetch[fetch_response()]
    Fetch --> Process[process_response()]
    Process --> Extract[process_links()]
    Extract --> URLStore[URL_STORE.add_urls()]
    URLStore --> UpdateCounters[Increment visited count, update known count]
    UpdateCounters --> Sleep[sleep crawl_delay]
    Sleep --> LoopStart

    LoopStart -->|False| ReturnResults[Return todo & known URLs]
```

**Loop Control Variables:**

| Variable         | Default   | Purpose                                           |
|------------------|-----------|---------------------------------------------------|
| `max_seen_urls`  | 10        | Maximum number of pages to crawl/visit             |
| `max_known_urls` | 100,000   | Maximum total unique URLs to store/discover        |
| `params.is_on`   | True      | Whether there are URLs in the queue to continue crawl |

The crawl delay is computed dynamically from:

- The site's robots.txt `Crawl-delay` directive (via `URL_STORE.get_crawl_delay()`), or falls back to
- The configured `SLEEP_TIME` value (default 5 seconds)

This delay is honored between page fetches to implement politeness.

Sources: [trafilatura/spider.py:306-353]()

---

## CLI Integration

The `cli_crawler()` function integrates focused crawling into the CLI environment, supporting multi-threaded parallel downloads while respecting politeness and crawl state.

```mermaid
graph LR
    subgraph "CLI Entry"
        Args[CLI Arguments (e.g., --crawl URL, --parallel N)]
        ParseArgs[Argument Parsing]
    end
    
    subgraph "Crawler Setup & Management"
        LoadURLs[Load input URLs or use global URL_STORE]
        InitParams[Create dict of CrawlParameters by hostname]
        MainLoop{URL_STORE.done?}
    end
    
    subgraph "Parallel Downloads"
        LoadBuffer[load_download_buffer() respecting politeness]
        BufferedDL[buffered_response_downloads() with thread pool]
    end
    
    subgraph "Link Processing & State Updates"
        ProcessResp[process_response() per downloaded page]
        UpdateParams[Update CrawlParameters with new URLs]
    end
    
    subgraph "Output & Termination"
        CheckLimit{Reached crawl limit?}
        DumpURLs[Dump collected URLs via URL_STORE]
        PrintResults[Print URLs to stdout]
    end
    
    Args --> ParseArgs --> LoadURLs --> InitParams --> MainLoop
    MainLoop -->|No| LoadBuffer --> BufferedDL --> ProcessResp --> UpdateParams --> CheckLimit
    CheckLimit -->|No| MainLoop
    CheckLimit -->|Yes| DumpURLs --> PrintResults
    MainLoop -->|Yes| DumpURLs --> PrintResults
```

Key points:

- `cli_crawler()` uses `buffered_response_downloads()` to fetch pages concurrently with a max number of threads (`args.parallel`).
- Crawl parameters are maintained separately per hostname, enabling domain-aware politeness.
- Early termination occurs when any domain's crawl count reaches the configured maximum.
- The global URL store is printed to stdout, allowing easy inspection or shell further processing.

Example:

```bash
trafilatura --crawl "https://example.org" --parallel 4
```

Sources: [trafilatura/cli_utils.py:351-397](), [trafilatura/cli.py:75-77,217-218]()

---

## Link Processing and Filtering

The core of link discovery occurs in the `process_links()` function, which extracts, filters, prioritizes, and registers discovered URLs.

```mermaid
graph TB
    InputHTML[HTML string] --> LangFilter{is_target_language?}
    LangFilter --No--> ReturnNoProcess[Return early]
    LangFilter --Yes--> PruneCheck{prune_xpath set?}
    
    PruneCheck --Yes--> LoadHTML[load_html()]
    LoadHTML --> PruneNodes[prune_unwanted_nodes()]
    PruneNodes --> SerializeHTML[tostring()]
    SerializeHTML --> ExtractLinks[courlan.extract_links()]
    
    PruneCheck --No--> ExtractLinks[courlan.extract_links()]
    
    ExtractLinks --> ForEachLinkLoop
    ForEachLinkLoop --> ValidCheck[params.is_valid_link()]
    
    ValidCheck --No--> SkipLink[Discard]
    ValidCheck --Yes--> NavCheck{is_navigation_page()}
    
    NavCheck --Yes--> AppendPriorityList[Add to priority_links]
    NavCheck --No--> AppendRegularList[Add to regular_links]
    
    AppendPriorityList --> ForEachLinkLoop
    AppendRegularList --> ForEachLinkLoop
    ForEachLinkLoop --> AddToURLStore[URL_STORE.add_urls()]
```

Workflow breakdown:

1. **Language Filtering**: Verifies page's extracted text language matches `params.lang` (if set) using a baseline extraction and py3langid classification. If mismatch, extraction stops early.
2. **Optional Pruning**: Nodes matching `params.prune_xpath` (single or list of XPath expressions) are removed from the HTML tree, which can reduce noise and prevent extraneous navigation links.
3. **Link Extraction**: Calls `courlan.extract_links()` with parameters to retrieve internal, language-matching links including categorized navigation links.
4. **Validation and Classification**:
   - Each link is validated against crawl rules, domain scope, and crawlability.
   - Navigational links (detected via `is_navigation_page()`) are separated from content links.
5. **Storage**:
   - Navigation links are prepended to the URL store queue (priority) to accelerate discovery.
   - Content links are appended normally.

This prioritization strategy helps guide the crawler through structural pages before delving into content pages.

Sources: [trafilatura/spider.py:187-232]()

---

## Navigation Page Detection

Identifying pages that act as navigation hubs (tags, categories, archives) is fundamental to focused crawling efficiency. 

- `is_navigation_page()` (from *courlan*) applies heuristics to URLs, detecting common URL path patterns like `/category/`, `/tag/`, `/archive/`, `/page/`, or URL query parameters indicating pagination or filtered views.
- `is_still_navigation()` checks if any URLs in the frontier queue remain navigation pages, useful to decide crawl continuation.
- The crawler always adds navigation pages at higher priority (`appendleft`) to the URL store queue to visit them sooner.

Typical navigation URLs include:

| Navigation Type | URL Examples                         |
|-----------------|------------------------------------|
| Category Page   | `https://example.org/category/science/` |
| Tag Page        | `https://example.org/tag/technology/`  |
| Archive         | `https://example.org/2024/03/`          |
| Pagination      | `https://example.org/page/2/`            |

This affirms a breadth-first expansion of the site structure, accumulating content links stored for lower-priority crawling.

Sources: [trafilatura/spider.py:191-193](), courlan package documentation

---

## Response Processing

The function `process_response()` manages the HTTP response returned by the downloader and triggers link scanning.

```mermaid
sequenceDiagram
    participant Caller
    participant process_response
    participant URL_STORE
    participant decode_file
    participant process_links

    Caller->>process_response: response, params
    
    alt response missing or empty
        process_response->>Caller: return None
    else
        process_response->>URL_STORE: add_urls([response.url], visited=True)
        process_response->>decode_file: decode response data to str
        decode_file-->>process_response: html string
        process_response->>process_links: extract and filter links
        process_links-->>process_response: None
        process_response->>Caller: None
    end
```

Key points:

- Returns immediately if no valid response or empty content.
- Marks the final resolved URL (taking redirects into account) as visited in the URL store.
- Decodes response data considering encoding and compression.
- Calls `process_links()` to discover and queue new URLs.

Sources: [trafilatura/spider.py:234-246]()

---

## Homepage Handling and Meta-Refresh Redirects

The crawler handles homepage redirections robustly, including both HTTP redirects and HTML meta-refresh redirect tags.

```mermaid
graph TB
    Start[crawl_page, initial=True] --> Probe[probe_alternative_homepage()]
    Probe --> FetchResp[fetch_response(decode=False)]
    FetchResp --> ResponseOk{Response & data?}
    
    ResponseOk --No--> ReturnNone[Return None, None, None]
    ResponseOk --Yes--> CheckRedirect[response.url != homepage?]
    
    CheckRedirect --Yes--> LogRedirect["Log followed homepage redirect"]
    CheckRedirect --No--> Continue
    
    Continue --> Decode[decode_file()]
    Decode --> RefreshCheck[refresh_detection()]
    RefreshCheck --> MetaFound{meta-refresh URL found?}
    
    MetaFound --No--> UseOriginal[Use original HTML, homepage URL]
    MetaFound --Yes--> CheckTargetUrl[Valid meta URL?]
    
    CheckTargetUrl --No--> ReturnNone
    CheckTargetUrl --Yes--> FetchMeta[fetch_url meta URL]
    
    FetchMeta --> MetaValid{Successful fetch?}
    MetaValid --Yes--> UseNew[Use new HTML, URL]
    MetaValid --No--> ReturnNone
    
    UseOriginal --> GetBaseUrl[get_base_url()]
    UseNew --> GetBaseUrl
    GetBaseUrl --> Return[Return htmlstring, homepage, base_url]
```

- `probe_alternative_homepage()` fetches the homepage without decoding initially to detect HTTP redirects.
- If redirected at HTTP level, it updates the homepage URL.
- Then it calls `refresh_detection()` to parse meta-refresh tags and follow them if valid.
- If meta-refresh points to a valid URL, that target page is fetched and returned.
- This two-step approach ensures the crawler follows both HTTP and meta refresh redirections gracefully.

Sources: [trafilatura/spider.py:91-147]()

---

## Politeness and Robots.txt

The focused crawler enforces crawling etiquette by fetching and respecting `robots.txt` files per domain.

```mermaid
graph TB
    subgraph "Robots.txt Fetch"
        get_rules[Called with base_url] --> fetch_url["Download base_url/robots.txt"]
        fetch_url --> HasData{Data returned?}
        HasData --No--> ReturnNone[Return None]
        HasData --Yes--> parse_robots[parse_robots()]
    end

    subgraph "Parsing"
        parse_robots --> RobotFileParser["RobotFileParser.parse()"]
        RobotFileParser --Exception?--> LogError[Log and return None]
        RobotFileParser --No Exception--> ReturnParser[Return rules]
    end

    subgraph "Enforcement"
        CrawlParams.is_valid_link --> CheckCanFetch["rules.can_fetch() if rules exists"]
        CheckCanFetch --> AllowOrDeny
        AllowOrDeny --> is_valid_link
    end

    subgraph "Crawl Delays"
        URL_STORE.get_crawl_delay --> retrieve Crawl-delay directive
        Fallback --> config SLEEP_TIME
        sleep() used before next fetch
    end
```

- `get_rules()` downloads robots.txt and parses it safely.
- On parse errors or no robots.txt found, no rules are enforced (default allow).
- `is_valid_link()` consults these rules using the wildcard user-agent "*".
- Crawl delays returned from robots.txt (if any) or configured defaults govern request pacing.

Rules are stored in `URL_STORE` per base domain for quick access during crawling.

Sources: [trafilatura/spider.py:150-177]()

---

## Configuration Options

`focused_crawler()` exposes parameters to tune crawl breadth, depth, scope, and politeness.

| Parameter       | Type               | Default                  | Description                                |
|-----------------|--------------------|--------------------------|--------------------------------------------|
| `homepage`      | `str`              | —                        | Starting URL (seed)                        |
| `max_seen_urls` | `int`              | 10                       | Max pages to visit during crawl           |
| `max_known_urls`| `int`              | 100,000                  | Max known URLs to keep from the crawl     |
| `todo`          | `Optional[list]`   | None                     | Previously collected URLs to visit        |
| `known_links`   | `Optional[list]`   | None                     | Previously known URLs                      |
| `lang`          | `Optional[str]`    | None                     | Target language ISO code to filter links  |
| `config`        | `ConfigParser`     | DEFAULT_CONFIG           | General config options                     |
| `rules`         | `Optional[RobotFileParser]` | None             | Preloaded robots.txt rules                 |
| `prune_xpath`   | `Optional[str]`    | None                     | XPath to prune nodes before link extraction|

CLI flags mirror these controls and add options for parallelism and output mode.

Example CLI commands:

```bash
trafilatura --crawl https://example.org
trafilatura --crawl https://example.org --target-language en
trafilatura --crawl https://example.org --parallel 4
```

Source: [trafilatura/spider.py:306-334](), [trafilatura/cli_utils.py:351-397]()

---

## URL Scope and Filtering

The crawler defines the crawl scope around a *reference URL* derived from the start URL. This restricts the crawl to paths beneath the seed's root.

```mermaid
graph TB
    StartURL[Start URL] --> ExtractBase[_get_base_url()]
    ExtractBase --> BaseURL["Base (scheme + domain) e.g., https://example.org"]
    
    StartURL --> ComputeRef[_get_reference()]
    ComputeRef --> RefDecision{Count '/' in URL >= 3?}
    
    RefDecision --Yes--> RefURL["Reference URL trimmed to parent path"]
    RefDecision --No--> RefURL[Same as Start URL]
    
    RefURL --> FilterCheck{Link contains RefURL?}
    FilterCheck --No--> Reject[Reject URL]
    FilterCheck --Yes--> Accept[Allow URL]
```

- `_get_reference()` strips the last path segment if path depth >= 3.
- This scope inclusion check is applied to candidate URLs to maintain focused crawling within site sections.
- Additional filtering includes:

   - Rejecting non-crawlable URLs (login pages, mailto, tel, feeds)
   - Language-based filtering (`is_target_language()`)
   - Robots.txt restrictions
   
This approach balances crawl breadth and relevance to avoid drifting across unrelated parts of the web or the site.

Sources: [trafilatura/spider.py:64-93]()

---

## Global URL_STORE

*trafilatura* uses a global `URL_STORE` variable of type `courlan.UrlStore` to maintain and coordinate URLs encountered during crawling.

```mermaid
graph TB
    URL_STORE[courlan.UrlStore<br/>compressed=False, strict=False]
    
    URL_STORE --> add_urls[add_urls(urls, visited=False, appendleft=False)]
    URL_STORE --> get_url[get_url(hostname, as_visited=True)]
    URL_STORE --> find_unvisited_urls[find_unvisited_urls(hostname)]
    URL_STORE --> find_known_urls[find_known_urls(hostname)]
    URL_STORE --> dump_urls[dump_urls()]
    URL_STORE --> store_rules[store_rules(hostname, rules)]
    URL_STORE --> get_crawl_delay[get_crawl_delay(hostname, default)]
    URL_STORE --> get_known_domains[get_known_domains()]
    URL_STORE --> get_all_counts[get_all_counts()]
    URL_STORE --> done_property[done (bool): all URLs visited]
```

Features:

- Organizes URLs per hostname to avoid domain flooding.
- Tracks visited and pending URLs distinctly.
- Supports priority insertion via `appendleft` mostly for navigation URLs.
- Stores per-domain robots rules to respect politeness and delays.
- Thread-safe operations enable multi-threaded crawling.
- Global instance resettable per crawl session.

Usage pattern:

- URLs are enqueued via `add_urls()`.
- URLs to visit are retrieved with `get_url()`, marking them visited.
- Crawl status can be inspected via counts and `done` property.
- `dump_urls()` outputs all stored URLs for inspection or persistence.

Sources: [trafilatura/spider.py:35-39](), [trafilatura/cli_utils.py:351-397]()

---

## Integration Examples

**Python API usage:**

```python
from trafilatura import spider
from courlan import UrlStore

# Reset global URL store for a fresh crawl
spider.URL_STORE = UrlStore(compressed=False, strict=False)

# Start a focused crawl limited to 50 pages, targeting English content
todo, known = spider.focused_crawler(
    homepage="https://example.org",
    max_seen_urls=50,
    lang="en",
)

print(f"Known URLs: {len(known)}")
print(f"To visit next: {len(todo)}")

# Resume crawl later with previously accumulated URLs
todo2, known2 = spider.focused_crawler(
    homepage="https://example.org",
    max_seen_urls=50,
    todo=todo,
    known_links=known,
)

# Crawl with XPath pruning to remove navigation or sidebars before extracting links
todo3, known3 = spider.focused_crawler(
    homepage="https://example.org",
    max_seen_urls=20,
    prune_xpath="//nav|//aside"
)
```

**CLI usage:**

```bash
# Crawl a site with 4 parallel downloads, extract and dump URLs
trafilatura --crawl https://example.org --parallel 4

# Crawl with language filtering to English only, output as XML
trafilatura --crawl https://example.org --target-language en --xml

# Explore mode — combines sitemap discovery and crawling
trafilatura --explore https://example.org --list

# Crawl a specific subsection with defined parallelism
trafilatura --crawl https://example.org/blog/ --parallel 2
```

Sources: [trafilatura/spider.py:306-353](), [trafilatura/cli_utils.py:351-397](), [trafilatura/cli.py:75-80,217-218]()

---

# Summary

The focused crawler in *trafilatura* orchestrates efficient and polite discovery of internal links within domains, with support for language filtering, politeness rules, handling of redirects (including meta-refresh), and prioritization of navigation pages. Configured via `CrawlParameters` and using the global domain-aware `URL_STORE`, it enables stepwise or concurrent crawling tailored to research or extraction needs. The CLI integration further allows practical use with multi-threaded download queues and flexible output modes.

This focused crawling mechanism forms a core foundation for large-scale web corpus gathering with precision control on domain, language, and crawl breadth.

# End of 5.2 Focused Crawling

---

**Sources:**

- [trafilatura/spider.py:1-353]()
- [trafilatura/cli_utils.py:351-397]()
- [trafilatura/cli.py:75-80,217-218]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page provides a high-level overview of all output formats supported by Trafilatura and the way extracted content is serialized into these formats. As output formatting is an important final step after content extraction, this page bridges the gap between the core extraction system and the various ways users can consume the extracted data. Technical details and format-specific implementations are covered in dedicated child pages:

- [XML and XML-TEI Output](#6.1)
- [JSON, CSV, and Other Formats](#6.2)

---

## Supported Output Formats

Trafilatura supports a comprehensive set of output formats, designed to cover a broad range of use cases including plain text processing, structured data exchange, and scholarly text encoding.

The supported formats include:

- **Plain Text (TXT)** – simple unformatted text output
- **Markdown** – lightweight markup format for text formatting
- **XML** – custom XML structure preserving document hierarchy and formatting
- **XML-TEI** – TEI-compliant XML specialized for scholarly text encoding
- **JSON** – structured machine-readable format including metadata and text
- **CSV** – tabular format for spreadsheet-style processing
- **HTML** – reconstructed HTML sections for web display
- **Python** – internal `Document` object, available only for some API usage (`bare_extraction()`)

These formats are explicitly maintained in the settings as both CLI-usable and internal API options:

```mermaid
graph TD
    subgraph Format_Definition_in_Code
        CLI_Formats["formats supported in CLI:<br>csv, json, html, markdown, txt, xml, xmltei"]
        Python_Formats["formats supported in Python API:<br>csv, json, html, markdown, txt, xml, xmltei, python"]
    end
```

Sources: [trafilatura/settings.py:25-27](), [trafilatura/core.py:78-132]()

---

## How Format Selection Works

Format selection occurs through parameters either in the Python API or CLI interface.

- **Python API** – specify one of the supported formats using the `output_format` parameter in extraction functions; e.g. `output_format="json"`.
- **CLI** – choose format via flags such as `--json`, `--csv`, `--xml`, `--xmltei`, or specify with `--output-format` option.

The core conversion logic lives in the function `determine_returnstring(document: Document, options: Extractor)`, which dispatches output serialization based on the chosen format.

Conversion steps typically include:

1. Final pruning of empty or superfluous XML elements (for XML-based formats).
2. Calling format-specific serialization functions which transform the in-memory `Document` tree or data into the desired string representation.
3. Normalizing Unicode in the final string output before delivery.

```mermaid
flowchart TD
    Document["Extracted Document Object<br>(metadata + body + comments)"]
    FormatChoice["determine_returnstring()"]
    
    Document --> FormatChoice
    
    FormatChoice --> |"xml/xmltei"| XMLSerializer["control_xml_output()"]
    FormatChoice --> |"csv"| CSVSerializer["xmltocsv()"]
    FormatChoice --> |"json"| JSONSerializer["build_json_output()"]
    FormatChoice --> |"html"| HTMLSerializer["build_html_output()"]
    FormatChoice --> |"txt / markdown"| TXTSerializer["xmltotxt() + YAML headers"]
    
    XMLSerializer --> FinalOutput["Normalized Unicode Output"]
    CSVSerializer --> FinalOutput
    JSONSerializer --> FinalOutput
    HTMLSerializer --> FinalOutput
    TXTSerializer --> FinalOutput
```

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-176](), [trafilatura/htmlprocessing.py:465-476]()

---

## Overview of Each Format

### Plain Text (TXT) and Markdown

- **Use Case**: Simple readable text or lightly formatted text.
- **Serialization**: The main textual content is serialized by `xmltotxt()`, which strips XML tags and converts them into either plain paragraphs or markdown markup depending on options.
- **Metadata**: When enabled, metadata is serialized as a YAML-like header prepended to the text.
- **Formatting**: Markdown output preserves basic inline styles by mapping `<hi rend='#b'>` tags to `**bold**` and similar syntax.
- **Options**: The `include_formatting`, `include_links`, and `include_images` parameters control the richness of formatting and embedded content.
  
This format is ideal for pipelines expecting plain text or markdown documents without complex structure or metadata.

---

### XML and XML-TEI

- **XML**: Trafilatura produces a custom XML that encodes document structure (`<p>`, `<list>`, `<item>`, `<head>`, etc.) and preserves inline formatting (`<hi rend='#b'>` for bold, `<ref>` for links, `<graphic>` for images). This format is mainly intended for downstream processing in tailored XML workflows.

- **XML-TEI**: This is a specialized variant conforming to the TEI (Text Encoding Initiative) standard, which is a scholarly XML format used widely in digital humanities. Trafilatura builds a TEI header including bibliographic metadata such as publication statements and source descriptions, and serializes the content accordingly.

- **Validation**: TEI output can be validated against the TEI DTD (`tei_corpus.dtd`), optionally enabled via the `tei_validation` option.

- **Processing Path**: XML-TEI serialization happens through `build_tei_output()`, which assembles the `<teiHeader>`, the body, and comments sections with detailed element mappings. The validation and clean-up involve `validate_tei()` and use of XSLT transformations for performance.

More detailed information on the TEI format specifics, header construction, and validation are available on the child page [XML and XML-TEI Output](#6.1).

---

### JSON, CSV, HTML

- **JSON**: Converts the structured Document metadata and text content into a key-value JSON object. It serializes main text and comments separately. The `Document.as_dict()`-like structure is used internally.

- **CSV**: Generates tabulated textual summaries designed for spreadsheet and bulk processing workflows, mapping metadata fields and text content into columns.

- **HTML**: Reconstructs HTML output preserving document structure and markup. Useful for web publishing or further HTML-based transformations.

The function `determine_returnstring()` routes to appropriate serializers like `build_json_output()` and `xmltocsv()` (CSV) depending on the format parameter.

The handling of formatting tags mapping to Markdown markers, inclusion of links and images, and metadata serialization logic are documented in detail on the child page [JSON, CSV, and Other Formats](#6.2).

---

## Metadata Integration in Output

Trafilatura uses its `Document` class to encapsulate all content and metadata fields, including:

- Title, author, URL, hostname, description, sitename
- Date, categories, tags, license, fingerprint, id
- Body content and comments as XML elements

Depending on the output format, metadata is serialized differently:

| Format    | Metadata Handling                                         |
|-----------|----------------------------------------------------------|
| TXT/MD    | YAML-style header with key-value pairs                   |
| XML       | Attributes on root `<doc>` element                        |
| XML-TEI   | Rich TEI header with `<publicationStmt>`, `<sourceDesc>` |
| JSON      | Fields as JSON key-value pairs                            |
| CSV       | Columns dedicated to metadata fields                      |
| HTML      | `<meta>` tags in `<head>` optionally                     |

Metadata inclusion can be toggled with the `with_metadata` option. Formats like `xmltei` have it enabled by default due to the nature of the format.

---

## Summary: Format Feature Support

| Feature                   | TXT | Markdown | XML | XML-TEI | JSON | CSV | HTML |
|---------------------------|-----|----------|-----|---------|------|-----|------|
| Plain text extraction     | ✓   | ✓        | ✓   | ✓       | ✓    | ✓   | ✓    |
| Paragraphs / structure    | Newlines | Newlines / `#` syntax | `<p>`, `<list>` | TEI structural elements | No | No | HTML tags |
| Headings                  | No  | `#` syntax | `<head>` | `<ab type="header">` | No   | No  | `<h1>-<h6>` |
| Bold / Italic             | No  | `**` / `*` | `<hi rend>` | `<hi rend>` | No | No | `<b>`, `<i>` |
| Links                     | No  | `[text](url)` | `<ref>` | `<ref>` | No | No | `<a>` |
| Images                    | No  | `![](url)` | `<graphic>` | `<graphic>` | No | No | `<img>` |
| Tables                    | No  | Limited    | `<table>` | `<table>` | No | No | `<table>` |
| Comments                  | Text appended | Text appended | `<comments>` | `<div type="comments">` | `comments` field | Comments column | HTML comments or sections |
| Metadata                  | YAML header | YAML header | XML attributes | TEI header | JSON keys | CSV columns | `<meta>` tags |

---

# Child Pages for Format Details

- **6.1 XML and XML-TEI Output**  
  This page explains how Trafilatura implements XML and TEI-XML serialization. It covers the `build_tei_output()` function, TEI header construction elements like `publicationStmt` and `sourceDesc`, the TEI validation process using `validate_tei()` and the `tei_corpus.dtd` file, and how the serialization traverses XML with `xmltotxt()` and `process_element()`. It also discusses the TEI encoding guidelines, the use of the `tei_validation` parameter, and optimizations applied with XSLT.

- **6.2 JSON, CSV, and Other Formats**  
  This page documents the creation of JSON, CSV, HTML, Markdown, and plain text formats. It details the routing logic inside `determine_returnstring()`, how formatting and inline tags map to Markdown syntax (e.g., the mapping of `<hi rend='#b'>` to `**bold**`), and options like `include_formatting`, `include_links`, and `include_images`. The `Document.as_dict()` method and related serialization for JSON output is also described.

---

# Internal Processing Workflow from Extraction to Output

The following diagram links the natural language concepts related to output formats with the main code entities that implement them:

```mermaid
graph LR
    ExtractionOutput["Document Object<br>(from extraction)"] --> FormattingDecision["determine_returnstring()"]
    
    FormattingDecision -->|XML / XML-TEI| XMLProcessor["control_xml_output()"]
    FormattingDecision -->|JSON| JSONProcessor["build_json_output()"]
    FormattingDecision -->|CSV| CSVProcessor["xmltocsv()"]
    FormattingDecision -->|HTML| HTMLProcessor["build_html_output()"]
    FormattingDecision -->|TXT / Markdown| TextProcessor["xmltotxt() with header"]

    subgraph XML_Processing
        XMLProcessor --> BuildXMLOutput["build_xml_output() / build_tei_output()"]
        BuildXMLOutput --> CleanAttributes["clean_attributes()"]
        CleanAttributes --> SanitizeTree["sanitize_tree()"]
        SanitizeTree --> XMLProcessor
    end

    subgraph JSON_CSV_HTML_Processing
        JSONProcessor --> JSONOutput["json.dumps() string"]
        CSVProcessor --> CSVOutput["tabular text output"]
        HTMLProcessor --> HTMLOutput["HTML text output"]
    end

    subgraph TXT_Markdown_Processing
        TextProcessor --> YAMLHeader["metadata YAML header (if enabled)"]
        YAMLHeader --> TextContent["plain/markdown text content"]
    end
```

This bridges the user's conceptual understanding of output formats to the concrete functions in the codebase responsible for serialization.

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-210](), [trafilatura/htmlprocessing.py:465-476]()

---

# Summary

Trafilatura provides flexible and modular support for multiple output formats. Output generation starts from a unified `Document` data structure carrying extracted text and metadata, then routes content through format-specific functions to produce usable outputs optimized for textual analysis, academic work, or integration in data pipelines.

To dive into technical detail on specific formats and implementation internals, consult the child pages on:

- [XML and XML-TEI Output](#6.1)
- [JSON, CSV, and Other Formats](#6.2)

---

**Sources:**  
- [trafilatura/core.py:61-132](), [trafilatura/xml.py:30-238](), [trafilatura/settings.py:25-27, 70-174](), [trafilatura/htmlprocessing.py:461-476]()

---

# Page: XML and XML-TEI Output

# XML and XML-TEI Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/tutorial-dwds.rst](docs/tutorial-dwds.rst)
- [docs/tutorial0.rst](docs/tutorial0.rst)
- [docs/tutorial1.rst](docs/tutorial1.rst)
- [docs/tutorial2.rst](docs/tutorial2.rst)
- [docs/usage.rst](docs/usage.rst)
- [tests/unit_tests.py](tests/unit_tests.py)
- [tests/xml_tei_tests.py](tests/xml_tei_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/data/tei_corpus.dtd](trafilatura/data/tei_corpus.dtd)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page documents the XML and XML-TEI output formats available in Trafilatura, explaining their structure, generation process, and usage. For information about other output formats such as JSON, CSV, and Markdown, see [JSON, CSV, and Other Formats](#6.2).

## Overview

Trafilatura supports two distinct XML-based output formats:

1. **XML**: A custom XML structure representing extracted content along with metadata.
2. **XML-TEI**: An output format compliant with the Text Encoding Initiative (TEI) guidelines, widely used for standardized encoding of digital texts in humanities research.

Both formats preserve the content's internal structure—paragraphs, headings, lists, code blocks, tables, etc.—while embedding document metadata when available.

```mermaid
flowchart TD
    HTML["HTML Document"] --> Extraction["Content Extraction Process"]
    Extraction --> ExtractedContent["Extracted Content\n(Document object)"]
    
    ExtractedContent --> XML["XML Format\n(doc element with attributes)"]
    ExtractedContent --> TEI["XML-TEI Format\n(TEI structure with teiHeader)"]
    
    XML --> CleanXML["Sanitized XML Output"]
    TEI --> ValidateTEI["Validated TEI Output"]
    
    ValidateTEI --> FinalTEI["Final XML-TEI"]
    CleanXML --> FinalXML["Final XML"]
```

Sources: [trafilatura/xml.py:186-197](trafilatura/xml.py:186-197), [trafilatura/core.py:78-132](trafilatura/core.py:78-132)

---

## Selecting XML Output Formats

The output format is controlled via the `output_format` parameter in Trafilatura's extraction API or CLI flags:

- Use `output_format='xml'` for the simple XML format.
- Use `output_format='xmltei'` to generate TEI-compliant XML output.

### API Example

```python
import trafilatura

# Extract content as XML
xml_output = trafilatura.extract(html_content, output_format='xml')

# Extract content as XML-TEI
tei_output = trafilatura.extract(html_content, output_format='xmltei')
```

### CLI Example

```bash
trafilatura -u https://example.com -out xml > output.xml
trafilatura -u https://example.com -out xmltei > output.tei.xml
```

Sources: [trafilatura/core.py:350-444](trafilatura/core.py:350-444)

---

## XML Output Structure

The standard XML output consists of a root `<doc>` element containing metadata as attributes and nested elements for content and comments. The main textual content is wrapped inside a `<main>` element, and comments inside a `<comments>` element.

```mermaid
flowchart TD
    doc["doc (root element)\nwith metadata attributes"]
    main["main (body content)"]
    comments["comments (comment content)"]
    
    doc --> main
    doc --> comments
    
    main --> p1["p (paragraphs)"]
    main --> head["head (headings)"]
    main --> quote["quote (block quotes)"]
    main --> list["list (lists)"]
    main --> item["item (list items)"]
    main --> code["code (code blocks)"]
    main --> table["table (tables)"]
    main --> graphic["graphic (images)"]
    
    comments --> cp["p (comment paragraphs)"]
```

### Key Elements and Attributes

| Element   | Description                                          |
|-----------|------------------------------------------------------|
| `doc`     | Root element that holds metadata as attributes      |
| `main`    | Container for primary extracted content             |
| `comments`| Container for comment content, if present            |
| `p`       | Paragraphs                                          |
| `head`    | Headings with optional `rend` attribute (e.g., `h1`, `h2`) |
| `list`    | Lists                                                |
| `item`    | List items                                           |
| `quote`   | Block quotes                                         |
| `code`    | Code blocks                                          |
| `table`, `row`, `cell` | Table structure with `cell` optionally using `role="head"` for header cells |
| `hi`      | Highlighted text with `rend` values like `#b` (bold) |
| `graphic` | Images with `src`, `alt`, and `title` attributes    |
| `ref`     | Hyperlinks with `target` attribute                   |

Metadata attributes on `<doc>` include:

- `title`
- `author`
- `date`
- `url`
- `hostname`
- `sitename`
- `description`
- `categories` (semicolon-separated)
- `tags` (semicolon-separated)
- `fingerprint` (for deduplication)
- `id`
- `license`
- `language`

### XML Example Output

```xml
<doc title="Example Article" author="John Smith" date="2023-06-15" url="https://example.com/article">
  <main>
    <head rend="h1">Example Article</head>
    <p>This is a sample paragraph with <hi rend="#b">bold text</hi> and a <ref target="https://example.com">link</ref>.</p>
    <list>
      <item>First item</item>
      <item>Second item</item>
    </list>
  </main>
  <comments>
    <p>This is a comment on the article.</p>
  </comments>
</doc>
```

Sources: [trafilatura/xml.py:186-197](trafilatura/xml.py:186-197), [trafilatura/xml.py:179-185](trafilatura/xml.py:179-185)

---

## XML-TEI Output Structure

The XML-TEI output follows the TEI P5 guidelines, a rich and standardized XML encoding scheme widely adopted in digital humanities. It structures the output as follows:

```mermaid
flowchart TD
    TEI["TEI (root element)"] --> teiHeader["teiHeader (metadata)"]
    TEI --> textElement["text"]
    
    textElement --> body["body"]
    body --> divEntry["div type='entry'\n(main content)"]
    body --> divComments["div type='comments'\n(comments)"]
    
    teiHeader --> fileDesc["fileDesc"]
    teiHeader --> profileDesc["profileDesc"]
    teiHeader --> encodingDesc["encodingDesc"]
    
    fileDesc --> titleStmt["titleStmt"]
    fileDesc --> publicationStmt["publicationStmt"]
    fileDesc --> sourceDesc["sourceDesc"]
    
    titleStmt --> title["title"]
    titleStmt --> author["author"]
    
    profileDesc --> abstract["abstract"]
    profileDesc --> textClass["textClass"]
    profileDesc --> creation["creation"]
    
    divEntry --> pElements["p, list, table, etc.\n(content elements)"]
    divComments --> commentElements["p, list, table, etc.\n(comment elements)"]
```

### TEI Elements and Metadata Sections

- **TEI Root (`<TEI>`)**: The XML root element with the TEI namespace.
- **Header (`<teiHeader>`)**: Contains metadata.
  - `fileDesc`: Bibliographic description.
    - `titleStmt`: Document title and authors.
    - `publicationStmt`: Publisher, license, availability.
    - `sourceDesc`: Source description and bibliographic information.
  - `profileDesc`: Additional document metadata.
    - `abstract`: Description or excerpt.
    - `textClass`: Categories and tags.
    - `creation`: Date of creation/publication.
  - `encodingDesc`: Encoding details (optional).
- **Text (`<text>`)**: The text body.
  - `body`: Main container.
    - `div type="entry"`: Main extracted content.
    - `div type="comments"`: Comments content.

### Content Elements

TEI content elements correspond to those available in the standard XML output, but often use TEI-specific element names and attributes:

| Element | Description                    |
|---------|--------------------------------|
| `div`   | Division containers with `type` attribute (e.g., `entry`, `comments`) |
| `p`     | Paragraph                     |
| `ab`    | Anonymous block (e.g., headers) |
| `list`  | List container               |
| `item`  | List item                    |
| `quote` | Block quote                 |
| `code`  | Code block                   |
| `table` | Table structure              |
| `row`   | Table row                   |
| `cell`  | Table cell                  |
| `hi`    | Highlighted text with `rend` attribute |
| `graphic`| Images                     |
| `ref`   | Hyperlinks with `target` attribute |
| `lb`    | Line breaks                 |

Sources: [trafilatura/xml.py:33-58](trafilatura/xml.py:33-58), [trafilatura/xml.py:418-516](trafilatura/xml.py:418-516)

---

## TEI Validation and Compliance

Trafilatura supports validating the generated XML-TEI output against the official TEI corpus DTD (`tei_corpus.dtd`), included in the package data.

Validation checks performed include:

- Compliance with TEI element and attribute sets.
- Proper nesting and legal document structure.
- Correct usage of required TEI header sections.

### Validation Configuration

- Validation is controlled by the boolean parameter `tei_validation` in the `Extractor` configuration class.
- Validation only applies when `output_format='xmltei'`.
- When enabled, the `validate_tei` function loads the DTD and validates the generated TEI tree.
- Validation errors (if any) are logged with debug-level verbosity.

The DTD file path:

```python
TEI_SCHEMA = str(Path(__file__).parent / "data" / "tei_corpus.dtd")
```

Sources: [trafilatura/xml.py:34-56,239-251](trafilatura/xml.py:34-56,239-251), [trafilatura/settings.py:103-148](trafilatura/settings.py:103-148)

---

## XML Generation Process

The flow of transforming extracted content into XML or XML-TEI involves these stages:

```mermaid
sequenceDiagram
    participant E as "extract()"
    participant B as "bare_extraction()"
    participant D as "determine_returnstring()"
    participant C as "control_xml_output()"
    participant X as "build_xml_output()"
    participant T as "build_tei_output()"
    
    E->>B: Extract and parse content -> Document object
    B-->>E: Return Document
    E->>D: Convert document to string format
    D->>C: For XML/TEI format -> pass document and options
    alt XML format
        C->>X: build_xml_output(Document)
        X-->>C: XML tree
    else XML-TEI format
        C->>T: build_tei_output(Document)
        T-->>C: TEI tree
    end
    C->>C: Sanitize and clean XML tree
    alt tei_validation enabled and format xmltei
        C->>C: validate_tei(TEI tree)
    end
    C-->>D: Return serialized XML string
    D-->>E: Return final XML string output
```

### Step Details

1. **Content Extraction**: Trafilatura extracts main content and metadata into a `Document` object.
2. **Format Determination**: Based on the `output_format`, `determine_returnstring` decides which XML builder to use.
3. **XML Tree Construction**:
   - Calls `build_xml_output` for standard XML.
   - Calls `build_tei_output` for TEI output.
4. **Sanitization**: Cleans empty elements, removes duplicate tags, and sanitizes the tree.
5. **Validation** (only for TEI with validation enabled).
6. **Serialization**: Converts the XML element tree to Unicode string ready for output.

Sources: [trafilatura/core.py:78-132](trafilatura/core.py:78-132), [trafilatura/xml.py:187-210](trafilatura/xml.py:187-210)

---

## Key Functions and Classes

### `build_tei_output(document: Document) -> _Element`

- Constructs the TEI XML tree from the extracted `Document`.
- Builds a `<TEI>` root element with the necessary namespace.
- Creates and appends a `teiHeader` with bibliographical and document metadata.
  - Includes `publicationStmt` (publisher, availability/license).
  - Includes `sourceDesc` (source info).
- Wraps main content in `<text><body><div type="entry">...</div></body></text>`.
- Handles comments in a separate `<div type="comments">`.
- Ensures cleaned hierarchical structure, fixing unwanted siblings and tails to conform with TEI guidelines.

### `write_fullheader(teidoc: _Element, metadata: Document)`

- Helper that writes the full `teiHeader` metadata subtree inside the TEI root.
- Creates all major TEI header sections (`fileDesc`, `profileDesc`, `encodingDesc`).
- Adds title, authors, publication information, license, descriptions, categories, tags, date, and IDs.
- Ensures required and recommended TEI metadata elements are present.

### `validate_tei(tree: _Element) -> bool`

- Validates the TEI XML tree against the `tei_corpus.dtd`.
- Caches the DTD after first load to improve repeated validations.
- Returns True if valid, False otherwise, and logs validation errors.

### `determine_returnstring(document: Document, options: Extractor) -> str`

- Main entry point to produce final output string after extraction.
- For `format=="xml"`, calls `control_xml_output` that sanitizes and builds XML.
- For `format=="xmltei"`, calls `control_xml_output` which calls `build_tei_output`.
- Applies Unicode normalization to the output string.
- Supports other formats too (JSON, CSV, Markdown, plain text).

### `xmltotxt(tree: _Element, include_formatting: bool = False) -> str`

- Serializes XML nodes back into plain text or Markdown-like format.
- Used to represent XML content as formatted plain text if needed.

Sources: [trafilatura/xml.py:200-251](trafilatura/xml.py:200-251), [trafilatura/core.py:78-133](trafilatura/core.py:78-133)

---

## TEI Header Construction: `publicationStmt` and `sourceDesc`

The `<publicationStmt>` and `<sourceDesc>` elements form the core bibliographic metadata inside the TEI header:

- **publicationStmt**:
  - Includes the `publisher` element, which is derived hierarchically from `sitename`, `hostname`, or "N/A".
  - Includes `availability` element describing the license text if present.
  - Added if license information is available, else a placeholder paragraph is used.

- **sourceDesc**:
  - Describes the origin of the text, referencing the source URL and other details.
  - Includes bibliographic information where available.

The construction ensures that the publisher is always present if any license info exists, inserting "N/A" when both `sitename` and `hostname` are missing.

Sources: [trafilatura/xml.py:440-520](trafilatura/xml.py:440-520), [tests/xml_tei_tests.py:48-110](tests/xml_tei_tests.py:48-110)

---

## Validation and TEI Compliance

- The validation uses the DTD in `tei_corpus.dtd` bundled with Trafilatura.
- TEI compliance implies a rigorous structure, including specific child elements in header and text.
- Validation errors during development can be logged to debug problems in output generation.
- The validation step is optional and controlled by the `tei_validation` configuration flag.
- The TEI output is namespaced with the official TEI XML namespace: `http://www.tei-c.org/ns/1.0`

Sources: [trafilatura/xml.py:33-58,239-251](trafilatura/xml.py:33-58,239-251)

---

## Serialization via `xmltotxt` / `process_element`

- Serialization of XML content to plain text or Markdown is done by `xmltotxt()` and low-level `process_element()` functions.
- These functions walk the XML tree recursively, converting elements to appropriate text segments.
- Inline formatting (bold, italic) is denoted with special markup (e.g., `hi` elements with `rend` attribute).
- This path is used internally when converting XML content to final string output for text-based formats.
- Serialization respects options like `include_formatting` and `include_links`.

Sources: [trafilatura/xml.py:70-90](trafilatura/xml.py:70-90), [trafilatura/core.py:78-133](trafilatura/core.py:78-133)

---

## `tei_validation` Parameter and Performance Notes

- The `tei_validation` boolean parameter in the `Extractor` class enables TEI validation.
- Validation loads and caches the TEI DTD for repeated use, reducing overhead.
- There is an XSLT transformation applied before serialization to improve performance:
  - The output XML tree is sanitized and cleaned, including stripping double tags and removing empty elements.
  - This reduces the size and complexity of the output.
- When `tei_validation` is true, validation occurs at the end of the XML-TEI build process.
- Setting `tei_validation=True` when not using `xmltei` output will log a warning but take no action.

Sources: [trafilatura/core.py:103-130](trafilatura/core.py:103-130), [trafilatura/xml.py:210-260](trafilatura/xml.py:210-260)

---

## Summary of Data Flow for XML and TEI Output

```mermaid
flowchart LR
    subgraph "Natural Language / Web Content Space"
        HTMLDoc[/"HTML Document"/]
        Metadata[/"Metadata Extraction"/]
        Comments[/"Comments Extraction"/]
    end
    subgraph "Code Entity Space"
        Extract_fn["extract()"]
        BareExtract_fn["bare_extraction()"]
        Document_obj["Document (body, commentsbody,\nmetadata fields)"]
        DetermineReturnstring_fn["determine_returnstring()"]
        ControlXmlOutput_fn["control_xml_output()"]
        BuildXmlOutput_fn["build_xml_output()"]
        BuildTEIOutput_fn["build_tei_output()"]
        ValidateTEI_fn["validate_tei()"]
        Serialization_fn["xmltotxt()/process_element()"]
    end
    HTMLDoc --> Extract_fn
    Extract_fn --> BareExtract_fn
    BareExtract_fn --> Document_obj
    Extract_fn --> DetermineReturnstring_fn
    Document_obj --> DetermineReturnstring_fn
    DetermineReturnstring_fn --> ControlXmlOutput_fn
    ControlXmlOutput_fn --> BuildXmlOutput_fn
    ControlXmlOutput_fn --> BuildTEIOutput_fn
    BuildTEIOutput_fn --> ValidateTEI_fn
    BuildXmlOutput_fn --> Serialization_fn
    BuildTEIOutput_fn --> Serialization_fn
    Serialization_fn --> DetermineReturnstring_fn
```

Sources: [trafilatura/core.py:78-132](trafilatura/core.py:78-132), [trafilatura/xml.py:185-251](trafilatura/xml.py:185-251), [tests/xml_tei_tests.py](tests/xml_tei_tests.py)

---

# References to Source Files

- `trafilatura/xml.py:33-58,186-251,418-516,239-260` — All core XML and XML-TEI building functions, validation, and sanitization.
- `trafilatura/core.py:78-133,350-444` — Extraction flow including the routing to XML builders.
- `trafilatura/settings.py:100-149` — Extractor options controlling format and validation.
- `tests/xml_tei_tests.py:48-110,110-160` — Unit tests demonstrating TEI header correctness and structural cleaning.

---

By understanding these implementation details and data flows, developers can more effectively utilize Trafilatura's XML and TEI output formats for use cases ranging from structured web content archiving to compliant digital humanities projects.

---

# Page: JSON, CSV, and Other Formats

# JSON, CSV, and Other Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/baseline_tests.py](tests/baseline_tests.py)
- [tests/json_metadata_tests.py](tests/json_metadata_tests.py)
- [tests/metadata_tests.py](tests/metadata_tests.py)
- [tests/realworld_tests.py](tests/realworld_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/baseline.py](trafilatura/baseline.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/json_metadata.py](trafilatura/json_metadata.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/metadata.py](trafilatura/metadata.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page documents the various output formats supported by Trafilatura beyond XML and XML-TEI. These formats include JSON, CSV, HTML, Markdown, plain text, and native Python dictionary outputs. It explains the internal routing logic that selects the output format, the handling of formatting tags as Markdown markers, configuration options for including formatting, links, and images, and the `Document.as_dict()` method used for JSON serialization.

For XML and TEI-specific output details, see [XML and XML-TEI Output](#6.1).

---

## Overview of Supported Output Formats

Trafilatura supports the following output formats, configurable via the `output_format` parameter:

- **JSON:** Structured JSON with content and metadata.
- **CSV:** Tabular data with selected metadata and text.
- **HTML:** Simplified HTML retaining basic formatting.
- **Markdown/Text:** Plain text or Markdown preserving format like bold or links.
- **Python dictionary:** Native `Document` object or dict representation for programmatic consumption.
- **XML/XML-TEI:** (covered elsewhere)

The function responsible for dispatching these conversions is `determine_returnstring()` inside `core.py`. It inspects the output format and routes the `Document` object through the appropriate serialization pipeline.

```mermaid
flowchart TD
    Doc["Document object"] --> R["determine_returnstring(document, options)"]
    R -->|format = "json"| JSON["build_json_output(doc, with_metadata) → JSON string"]
    R -->|format = "csv"| CSV["xmltocsv(doc, include_formatting) → CSV string"]
    R -->|format = "html"| HTML["build_html_output(doc, with_metadata) → HTML string"]
    R -->|format in {"txt","markdown"}| TXTMD["Header + xmltotxt(doc.body, formatting) → Text/Markdown"]
    R -->|format in {"xml","xmltei"}| XML["control_xml_output(doc, options) → XML/TEI string"]
```

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-179](), [trafilatura/xml.py:390-415](), [trafilatura/htmlprocessing.py:432-476]()

---

## determine_returnstring(): Format Routing Logic

This central function consolidates all output format conversions by examining `options.format` on the extracted `Document` object:

- **XML/XML-TEI:** Performs final pruning of empty elements and dispatches to the XML output builder with `control_xml_output()`.
- **CSV:** Calls `xmltocsv()` with `formatting` option for CSV serialization.
- **JSON:** Calls `build_json_output()` passing `with_metadata` to include or exclude metadata.
- **HTML:** Calls `build_html_output()` with optional metadata embedding.
- **Markdown/Text:** Prepends a YAML-style metadata header (if `with_metadata=True`), then converts the main body and optionally comments to text or Markdown via `xmltotxt()`, respecting `formatting` option (for Markdown-style markers). Unicode is normalized at the end.

### Metadata Header in Text/Markdown

If metadata inclusion is enabled, a plain or JSON-quoted YAML header is generated for fields like `title`, `author`, `url`, `hostname`, `description`, etc., adhering to safe YAML escaping rules. This header is delimited by `---` markers separating metadata from content.

The scalar quoting logic ensures that reserved YAML words, values with leading/trailing spaces, or containing YAML special characters are double-quoted by JSON serialization for safety.

```python
def _yaml_scalar(value: str) -> str:
    """Render metadata string as YAML-safe scalar or quote as JSON string."""
```

---

## Formatting Tags and Markdown Mapping

Trafilatura uses XML-like `hi` tags with a `rend` attribute as a generic formatting mechanism internally. The values of `rend` (such as `#b`, `#i`, `#u`, `#t`) correspond to text format types and are mapped to Markdown syntax when outputting in Markdown mode.

| `hi` tag `rend` | Description       | Markdown Equivalent |
|-----------------|-------------------|---------------------|
| `#b`            | Bold              | `**text**`          |
| `#i`            | Italic            | `*text*`            |
| `#u`            | Underline         | `__text__`          |
| `#t`            | Monospace / Code  | `` `text` ``        |

This mapping occurs in the XML to text conversion function `xmltotxt()` in `xml.py`, which traverses the XML elements and outputs corresponding Markdown markers around their text. The function supports toggling various options:

- `include_formatting`: Whether to include Markdown formatting.
- `include_links`: Whether to preserve hyperlinks as `[text](url)` or just text.
- `include_images`: Whether to include image markdown or omit images entirely.

This allows flexible output depending on user preferences or downstream consumer requirements.

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:254-378](), [trafilatura/htmlprocessing.py:26-41]()

---

## Include Formatting, Links, and Images Options

The extractor's configuration object `Extractor` manages flags to include formatting markup, links, and images in output formats that support them (mainly Markdown and HTML):

- `include_formatting` (`formatting` slot): Includes Markdown tags like **bold**, *italic*, `code`.
- `include_links` (`links` slot): Includes Markdown or HTML links `[text](url)`.
- `include_images` (`images` slot): Includes images as `![alt](url)` in Markdown or `<img>` tags in HTML.

These options are set by the user either from CLI flags or API parameters, and respected by the formatter functions. For example, `determine_returnstring()` reads these options from the passed `Extractor` instance and passes them along as parameters into downstream formatting functions like `xmltotxt()` and `build_html_output()`.

```python
options.formatting = True or False
options.links = True or False
options.images = True or False
```

The default behavior is to exclude links and images unless explicitly enabled, and to include formatting for Markdown output. For JSON and CSV formats, formatting options have no effect.

Sources: [trafilatura/settings.py:70-191](), [trafilatura/core.py:78-132](), [trafilatura/xml.py:254-378](), [trafilatura/htmlprocessing.py:26-66]()

---

## JSON Serialization and Document.as_dict()

### Document Class

The extraction process results in a `Document` object representing the extracted content and metadata. This class is defined in `settings.py`. Its fields include:

- `title`, `author`, `url`, `hostname`, `description`
- `sitename`, `date`
- `categories` (list of strings)
- `tags` (list of strings)
- `license`, `id`, `fingerprint`
- `body` (XML element for main content)
- `commentsbody` (XML element for comments)

The `body` and `commentsbody` fields hold XML trees representing the structured textual content.

### as_dict() Method

The `Document` class implements an `as_dict()` method (not shown explicitly but implied), which creates a serializable dictionary of all stored metadata fields including the serialized text.

The `build_json_output()` function in `xml.py` uses this method or directly reads document attributes and:

- Converts `categories` and `tags` lists to semicolon-separated strings.
- Extracts the main text by calling `xmltotxt()` on the `body` element with `include_formatting=False`.
- Captures comments similarly.
- Serializes comments, metadata aliases, and content as JSON string.

This enables safe, complete JSON output for programmatic APIs or data storage.

```python
def build_json_output(docmeta: Document, with_metadata: bool = True) -> str:
    ...
```

### JSON Output Example

```json
{
    "title": "...",
    "author": "...",
    "url": "...",
    "hostname": "...",
    "description": "...",
    "sitename": "...",
    "date": "...",
    "categories": "cat1;cat2",
    "tags": "tag1;tag2",
    "fingerprint": "...",
    "id": "...",
    "license": "...",
    "source": "original_url",
    "source-hostname": "site_name",
    "excerpt": "...",
    "text": "...",
    "comments": "..."
}
```

Sources: [trafilatura/xml.py:154-178](), [trafilatura/core.py:78-132](), [trafilatura/settings.py:70-191]()

---

## CSV Output Format

CSV output uses tabular format for metadata and textual content, convenient for data analysis workflows.

### CSV Structure

The CSV rows include the following columns:

| Field          | Description                                |
| -------------- | ------------------------------------------ |
| URL            | Source URL                                |
| ID             | Document ID                               |
| Fingerprint    | Document content hash                     |
| Hostname       | Hostname/domain of the page               |
| Title          | Extracted document title                   |
| Image          | URL of main image                         |
| Date           | Publication or extraction date             |
| Text Content   | Extracted main content (plain text)       |
| Comments       | Extracted comments text (if any)           |
| License        | License information                        |
| Page Type      | Type of page (article, blog, etc.)          |

### Implementation Details

`xmltocsv()` in `xml.py` builds the CSV by:

- Extracting text and comments with `xmltotxt()` and cleaning.
- Writing a header row and a single data row using Python's `csv` module with tabs as delimiter.
- Returning the CSV content as a string.

Trafilatura CLI supports a `--csv` flag to trigger this format.

Sources: [trafilatura/xml.py:390-415](), [trafilatura/core.py:78-132](), [tests/unit_tests.py:189-214]()

---

## Markdown and Plain Text Output

### Formatting Support

Markdown output preserves basic formatting elements mapped as:

| HTML/XML tag | Markdown |
|--------------|-----------|
| `hi rend='#b'` | `**bold**` |
| `hi rend='#i'` | `*italic*` |
| `hi rend='#u'` | `__underline__` |
| `hi rend='#t'` | `` `code` `` |
| Links        | `[text](url)` |
| Lists        | Bulleted lists |
| Headings     | `#`, `##`, etc. |

Plain text output omits formatting entirely.

### Implementation

`determine_returnstring()` in `core.py` calls `xmltotxt()` from `xml.py` which recursively traverses the XML tree, converting nodes to text or Markdown based on the `include_formatting` flag.

Metadata can optionally be prepended as a YAML header block.

Comments body is appended if it exists.

### Configuration Flags

- `include_formatting` enables Markdown markers.
- `include_links` enables hyperlinks.
- `include_images` is typically False in Markdown/plain text.

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:254-378](), [tests/unit_tests.py:320-490]()

---

## HTML Output Format

HTML output provides a simplified HTML document with extracted content and basic metadata.

### Implementation Details

The `build_html_output()` function in `htmlprocessing.py` translates the internal XML elements to corresponding HTML tags, e.g.:

- `<head>` → `<h1>`, `<h2>`, etc.
- `<list>` → `<ul>`
- `<item>` → `<li>`
- `<ref>` → `<a href=...>`

When `with_metadata=True`, metadata fields are included as `<meta>` tags in the HTML `<head>` section.

The result is a valid HTML string representing the extracted content with optional formatting, links, and images.

Sources: [trafilatura/htmlprocessing.py:432-476](), [trafilatura/core.py:78-132]()

---

## Python Dictionary Format

This format outputs the native Python `Document` object or its dictionary representation for use within Python programs without serializing to a string.

- Produced by `bare_extraction()` function with `output_format='python'`.
- Contains all metadata and raw extracted text fields.
- Useful for custom further processing or integration with Python pipelines.
- Can convert to JSON by calling `.as_dict()` and then `json.dumps()` externally.

Sources: [trafilatura/core.py:156-347](), [trafilatura/settings.py:70-191]()

---

## Data Flow Diagram: Extraction to Output Formats

```mermaid
flowchart TD
    RawHTML["Raw HTML input"] -->|parse and clean| CleanTree["Cleaned XML tree"]
    CleanTree -->|extract_metadata()| Metadata[Document metadata]
    CleanTree -->|extract_content()| Content[Document XML body]
    Metadata & Content --> DocumentObj["Document object"]
    DocumentObj --> DecideFormat{"determine_returnstring()"}
    
    DecideFormat -->|JSON| JSONOut["build_json_output() → JSON string"]
    DecideFormat -->|CSV| CSVOut["xmltocsv() → CSV string"]
    DecideFormat -->|HTML| HTMLOut["build_html_output() → HTML string"]
    DecideFormat -->|Markdown/Text| MDOut["xmltotxt() + optional header → Text/Markdown string"]
    DecideFormat -->|XML / XML-TEI| XMLOut["control_xml_output() → XML string"]
```

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-179](), [trafilatura/htmlprocessing.py:430-480]()

---

## Code Entity Association Diagram: Output Formats and Functions

```mermaid
flowchart TD
    subgraph Extraction Pipeline
        ext1["bare_extraction() / extract()"] --> ext2["_internal_extraction()"]
        ext2 --> doc["Document instance"]
    end

    subgraph Output Dispatch
        doc --> det["determine_returnstring(document, options)"]
        det -->|format='json'| jsonf["build_json_output(Document, with_metadata)"]
        det -->|format='csv'| csvf["xmltocsv(Document, include_formatting)"]
        det -->|format='html'| htmlf["build_html_output(Document, with_metadata)"]
        det -->|format='txt'/'markdown'| txtf["xmltotxt(XML body, formatting) + header"]
        det -->|format='xml'/'xmltei'| xmlf["control_xml_output(Document, options)"]
    end

    jsonf --> out1["JSON string"]
    csvf --> out2["CSV string"]
    htmlf --> out3["HTML string"]
    txtf --> out4["Text / Markdown string"]
    xmlf --> out5["XML string"]
```

Sources: [trafilatura/core.py:78-132](), [trafilatura/xml.py:154-178](), [trafilatura/htmlprocessing.py:432-476]()

---

## Summary

Trafilatura offers comprehensive support for multiple output formats, each served by dedicated functions coordinated through the `determine_returnstring()` router. The internal intermediate format is a `Document` object with XML tree bodies and rich metadata. Markdown formatting uses `hi` tags with specific rend attribute values translated to typical Markdown syntax. Flags in the `Extractor` options configure the inclusion of formatting, links, and images selectively per output format.

This architecture provides:

- Flexible multi-format output from the same extracted data.
- Safe, YAML-compliant metadata headers in textual formats.
- Clear separation of concerns with specific functions per format.
- Easy extensibility for new formats if needed.

---

# References to Source Files and Code Lines

- Trafilatura core format dispatch: [trafilatura/core.py:78-132]()
- JSON output builder and dict conversion: [trafilatura/xml.py:154-179]()
- CSV output builder: [trafilatura/xml.py:390-415]()
- Markdown and plain text conversion logic: [trafilatura/xml.py:254-378]()
- HTML output functions and tag mapping: [trafilatura/htmlprocessing.py:432-476]()
- Extractor class and options: [trafilatura/settings.py:70-191]()
- Unit tests demonstrating output handling: [tests/unit_tests.py:300-510]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/resources/newsettings.cfg](tests/resources/newsettings.cfg)
- [tests/resources/zerolength.cfg](tests/resources/zerolength.cfg)
- [trafilatura/deduplication.py](trafilatura/deduplication.py)
- [trafilatura/settings.cfg](trafilatura/settings.cfg)

</details>



## Overview and Purpose

This page presents an overview of Trafilatura’s advanced features that extend beyond the core extraction pipeline. These include content deduplication to avoid repeated extraction of the same or very similar text, language detection and filtering capabilities to focus on chosen languages, and a comprehensive configuration system to fine-tune extraction and crawling behavior. The advanced features empower users to build customized and efficient extraction workflows suited for large-scale or language-specific web data collection.

For detailed technical explanations and usage instructions, the advanced features are split into three child pages:
- [Deduplication System](#7.1)
- [Language Detection and Filtering](#7.2)
- [Configuration Options](#7.3)

Sources: [trafilatura/settings.cfg:1-51](), [trafilatura/deduplication.py:1-278]()

---

## Configuration System

Trafilatura supports a flexible and extensible configuration system based on an INI-style settings file. These settings control various aspects of the library’s runtime behavior, such as download parameters, extraction thresholds, deduplication controls, and crawling policies.

### Configuration Overview

The configuration file typically contains a `[DEFAULT]` section with key-value pairs specifying parameters. Examples of configurable areas include:

- **Download settings:** timeouts, user agents, cookies, redirect limits
- **Extraction settings:** minimum text sizes, extraction timeouts, maximum tree sizes
- **Deduplication settings:** minimum text length for duplicate checks, maximum repetitions allowed
- **Crawling options:** inclusion of external URLs, politeness delays, etc.

Configuration adjustments can be made either by editing the default settings file or by providing a custom file loaded at runtime. Additionally, many parameters can be overridden programmatically via API arguments or CLI flags.

```mermaid
flowchart TD
    ConfigFile["Configuration File (INI)"] --> Parser["Settings Parser (ConfigParser)"]
    Parser --> ExtractorOpts["Extractor Class Options"]
    ExtractorOpts --> DownloadSettings["Download Parameters"]
    ExtractorOpts --> ExtractionSettings["Extraction Parameters"]
    ExtractorOpts --> DeduplicationSettings["Deduplication Parameters"]
    ExtractorOpts --> CrawlingSettings["Crawling Parameters"]
    CLIArgs["Command Line Arguments"] --> ExtractorOpts
    APIParams["API Parameters"] --> ExtractorOpts
```

### Key Configuration Parameters at a Glance

| Category        | Key Parameters                 | Role                                     |
|-----------------|-------------------------------|------------------------------------------|
| Download        | `DOWNLOAD_TIMEOUT`, `MAX_FILE_SIZE`, `SLEEP_TIME`, `USER_AGENTS`, `COOKIE`, `MAX_REDIRECTS` | Control web download behavior and politeness |
| Extraction      | `MIN_EXTRACTED_SIZE`, `MIN_OUTPUT_SIZE`, `MIN_EXTRACTED_COMM_SIZE`, `MAX_TREE_SIZE`, `EXTRACTION_TIMEOUT`, `EXTENSIVE_DATE_SEARCH` | Filter extraction results and set timeouts |
| Deduplication   | `MIN_DUPLCHECK_SIZE`, `MAX_REPETITIONS`    | Manage when and how duplicate content is identified |
| URLs and Crawling| `EXTERNAL_URLS`                | Control whether to include external URLs in feeds/sitemaps |

For example, the `MAX_TREE_SIZE` parameter restricts the maximum number of HTML elements processed to avoid excessive memory use on huge pages.

Sources: [trafilatura/settings.cfg:1-51](), [tests/resources/zerolength.cfg:33-34]()

---

## Deduplication System

The deduplication subsystem helps prevent the processing and extraction of duplicate or near-duplicate content, which is critical in large-scale crawling scenarios to avoid redundant data.

### Deduplication Workflow Overview

```mermaid
flowchart TD
    HTMLSegment["HTML Segment Text"] --> DuplicateTest["duplicate_test(text)"]
    DuplicateTest --> SizeCheck{"Length > MIN_DUPLCHECK_SIZE?"}
    SizeCheck --> |No| Unique["Not Duplicate"]
    SizeCheck --> |Yes| CacheCheck{"Is in LRU Cache?"}
    CacheCheck --> |No| CacheAdd["Add to LRU Cache with count=1"]
    CacheCheck --> |Yes| CountCheck{"Count > MAX_REPETITIONS?"}
    CountCheck --> |No| IncrementCount["Increment count in cache"]
    CountCheck --> |Yes| Duplicate["Mark as Duplicate"]
    CacheAdd --> Unique
    IncrementCount --> Unique
```

The `duplicate_test` function leverages an LRU cache to record recent content hashes and counts how many times similar content has appeared. When a segment or document is repeated more than the configured `MAX_REPETITIONS`, it is considered duplicate and discarded.

### Content Fingerprinting using Simhash

Similarity between texts is computed using the Simhash algorithm which produces small fingerprints that preserve similarity:

```mermaid
flowchart LR
    InputTextA["Input Text"] --> TokenizerA["sample_tokens()"]
    TokenizerA --> SimhashA["Simhash.create_hash()"]
    SimhashA --> HexA["Hex Hash"]

    InputTextB["Compared Text"] --> TokenizerB["sample_tokens()"]
    TokenizerB --> SimhashB["Simhash.create_hash()"]
    SimhashB --> HexB["Hex Hash"]

    HexA --> Compare["Simhash.similarity()"]
    HexB --> Compare
    Compare --> SimilarityScore["Similarity Score (0.0 - 1.0)"]
```

The tokenization functions tokenize and sample bi-grams from text, including a fallback for languages with non-Latin punctuation (e.g. Mandarin). The Simhash class implements a Charikar hashing approach using hashed token vectors.

### LRU Cache for Duplicate Tracking

Trafilatura maintains a lightweight pure-python LRU cache to track recurring content counts efficiently:

```mermaid
flowchart TD
    NewContentText["New Text Segment"] --> CacheGet["LRU_TEST.get(text)"]
    CacheGet --> CacheHit{"Found?"}
    CacheHit --> |No| CachePutNew["LRU_TEST.put(text, 1)"]
    CacheHit --> |Yes| CountCheck2{"Count > MAX_REPETITIONS?"}
    CountCheck2 --> |No| CacheIncrement["Update count with +1"]
    CountCheck2 --> |Yes| DuplicateFlag["Return True (duplicate)"]
    CachePutNew --> NotDuplicateFlag["Return False (not duplicate)"]
    CacheIncrement --> NotDuplicateFlag
```

The cache is implemented via a circular doubly-linked list for fast updates and automatic removal of least-recently-used entries when reaching maximum size.

### Memory Management

The function `reset_caches()` in `meta.py` exists to clear cached data structures if needed to control memory footprints during long runs.

Sources: [trafilatura/deduplication.py:25-152,155-278]()

---

## Language Detection and Filtering

Trafilatura integrates language detection pipelines to facilitate extraction in specified language(s).

### Language Detection Flow

```mermaid
flowchart TD
    HTMLDoc["HTML Document"] --> CheckLangAttr["Check <html lang> attribute"]
    CheckLangAttr --> MatchLang{"Matches target_language?"}
    MatchLang --> |No| Reject["Reject Document"]
    MatchLang --> |Yes| MainExtract["Perform Text Extraction"]
    MainExtract --> PostDetect["Detect language of extracted text"]
    PostDetect --> MatchDetectedLang{"Is target_language?"}
    MatchDetectedLang --> |No| Reject
    MatchDetectedLang --> |Yes| Accept["Accept Document"]
```

Language detection primarily uses the `py3langid` package if available, or falls back to HTML `lang` attributes and metadata where possible. The filtering can be applied both at the HTML document level and on the extracted text content.

### Language Filtering Usage

- The `target_lang` parameter is propagated through core APIs such as `extract()`, `sitemap_search()`, `find_feed_urls()`, and `focused_crawler()`.
- Language filtering can be strict or permissive and supports multiple target languages.
- This enables building focused crawling and extraction pipelines for multilingual environments.

Sources: [tests/filters_tests.py:20-82]()

---

## Integration of Advanced Features in the Extraction Pipeline

The advanced functionalities integrate seamlessly with the primary extraction workflow to yield an efficient, reliable, and configurable system:

```mermaid
flowchart TD
    URL_or_HTML["Input: URL or HTML"] --> DownloadPrep["Download & Prepare HTML"]
    DownloadPrep --> TreeSizeCheck["Check MAX_TREE_SIZE"]
    TreeSizeCheck --> TreeSizePass{"Tree size OK?"}
    TreeSizePass --> |No| RejectDoc["Reject large document"]
    TreeSizePass --> |Yes| LangCheck["Check HTML Language"]
    LangCheck --> LangMatch{"Matches target_language?"}
    LangMatch --> |No| RejectDoc
    LangMatch --> |Yes| Extraction["Main Extraction Pipeline"]
    Extraction --> ExtractionSucc{"Extraction succeeded?"}
    ExtractionSucc --> |No| BaselineFallback["Baseline/Fallback Extraction"]
    ExtractionSucc --> |Yes| LangContentCheck["Check extracted content language"]
    BaselineFallback --> LangContentCheck
    LangContentCheck --> ContentMatch{"Content language matches?"}
    ContentMatch --> |No| RejectDoc
    ContentMatch --> |Yes| DuplicationCheck["Run duplicate_test()"]
    DuplicationCheck --> DupCheck{"Is duplicate?"}
    DupCheck --> |Yes| RejectDoc
    DupCheck --> |No| FormatOutput["Format and return output"]
    RejectDoc -.-> [*]
    FormatOutput --> [*]
```

This pipeline ensures only relevant, unique, and valuable content is produced, optimizing downstream use such as indexing, NLP, or corpus building.

Sources: [trafilatura/deduplication.py:267-278](), [tests/filters_tests.py:20-52](), [trafilatura/baseline.py:25-101]()

---

## Links to Detailed Child Pages

- **[Deduplication System](#7.1)**: Detailed explanation of the SimHash-based deduplication, tokenization pipeline, LRU caching internals, duplicate testing functions, caching and memory management.

- **[Language Detection and Filtering](#7.2)**: In-depth coverage of language detection algorithms, integration with extraction and crawling, parameter usage for target language filtering, and configuration nuances.

- **[Configuration Options](#7.3)**: Comprehensive documentation of configuration parameters, including download and extraction tuning, deduplication thresholds, runtime adjustments, and usage examples for customizing behavior via files or API.

---

# Summary

Trafilatura’s advanced features provide essential tools for practical large-scale and multilingual web content extraction workflows. The deduplication system prevents redundant extractions, language filtering focuses processing on the desired languages, and the configuration system allows precise behavior tuning for diverse use cases.

To implement effective and performant extraction solutions, users should become familiar with these subsystems and leverage the available configuration options to match their specific needs.

For detailed technical and usage information, consult the respective child pages linked above.

Sources:  
[trafilatura/settings.cfg:1-51](), [trafilatura/deduplication.py:1-278](), [tests/filters_tests.py:20-82]()

---

# Page: Deduplication System

# Deduplication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/corpus-data.rst](docs/corpus-data.rst)
- [docs/deduplication.rst](docs/deduplication.rst)
- [docs/sources.rst](docs/sources.rst)
- [docs/tutorial-epsilla.rst](docs/tutorial-epsilla.rst)
- [docs/usage-api.rst](docs/usage-api.rst)
- [docs/usage-gui.rst](docs/usage-gui.rst)
- [tests/deduplication_tests.py](tests/deduplication_tests.py)
- [tests/filters_tests.py](tests/filters_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/deduplication.py](trafilatura/deduplication.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/meta.py](trafilatura/meta.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



## Purpose and Scope

The Deduplication System in Trafilatura is designed to detect and filter duplicate or near-duplicate content during web text extraction. This functionality operates at two distinct levels:

- **Segment-level deduplication**: Removes repeated identical text segments such as navigation menus, repeated disclaimers, or footers within the same extraction session.
- **Document-level deduplication**: Identifies near-duplicate documents by generating locality-sensitive fingerprints, facilitating detection of very similar or duplicated documents.

Together, these mechanisms enhance the quality of the extracted dataset by eliminating redundant content prevalent across multiple pages or within a single page.

The system is integrated into the extraction pipeline and configurable via the `Extractor` options. For language-oriented filtering complementary to deduplication, see [Language Detection and Filtering (#7.2)](). For general workflow context, refer to [Core Extraction System (#2)]().

---

## Architecture Overview

The deduplication system features two independent components:

- **Segment-level deduplication** employs exact text matching with a Least Recently Used (LRU) cache to track previously seen text segments in the current extraction context.
- **Document-level deduplication** uses SimHash, a locality-sensitive hashing (LSH) algorithm, to generate compact fingerprints that express similarity between textual documents.

```mermaid
graph TB
    subgraph "Deduplication System"
        SegmentDedup["Segment-Level Deduplication<br/>Function: duplicate_test()"]
        DocDedup["Document-Level Deduplication<br/>Class: Simhash"]
    end
    
    subgraph "Core Components"
        LRUCache["Class: LRUCache<br/>Circular doubly-linked list"]
        SimhashClass["Class: Simhash<br/>Charikar SimHash Algorithm"]
        TokenSampler["Functions: sample_tokens(), sample_tokens_fallback()"]
        HashFunc["Function: generate_bow_hash() (blake2b based)"]
    end
    
    subgraph "Extraction Pipeline Integration"
        Extract["Functions: extract(), bare_extraction()"]
        ProcessNode["Function: htmlprocessing.process_node()"]
        Options["Class: Extractor (configuration options)"]
    end
    
    Extract --> SegmentDedup
    ProcessNode --> SegmentDedup
    SegmentDedup --> LRUCache
    
    DocDedup --> SimhashClass
    SimhashClass --> TokenSampler
    SimhashClass --> HashFunc
    
    Options --> SegmentDedup
    Options --> DocDedup
    
    LRUCache -->|"Global instance: LRU_TEST"| SegmentDedup
```

The diagram clarifies the relationship between core code entities and their linguistic or pipeline roles.

**Summary:**

- LRUCache manages recently seen text segments efficiently.
- The Simhash class generates similarity-preserving fingerprints.
- Token sampling functions enable meaningful hash computation.
- The extraction pipeline calls the deduplication check during HTML node processing.
- Configuration with `Extractor` controls deduplication behavior.

Sources: [trafilatura/deduplication.py:1-279](), [trafilatura/htmlprocessing.py:13-13](), [trafilatura/settings.py:70-193](), [trafilatura/core.py:19-19](), [tests/unit_tests.py:43-44]()

---

## Segment-Level Deduplication

### Duplicate Detection Mechanism

At the core is the function `duplicate_test(element, options)` which determines if a given HTML element is a duplicate segment. The process is:

1. Extract and normalize the text content of the element using `trim(" ".join(element.itertext()))`.
2. Skip deduplication if the text content length is less than `options.min_duplcheck_size`.
3. Use the global LRU cache (`LRU_TEST`) to check if the text string was seen before.
4. If the string is found and its occurrence count exceeds `options.max_repetitions`, mark the element as duplicate (`True`).
5. Otherwise, increase the count or add it to the cache and return `False`.

```mermaid
graph LR
    Element["HTML Element<br/>_Element"] --> ExtractText["Extract Text<br/>trim + join itertext()"]
    ExtractText --> CheckLength["Check Length<br/>len > min_duplcheck_size"]
    CheckLength -->|"Too short (skip)"| ReturnFalse["Return False<br/>(Not duplicate)"]
    CheckLength -->|"Long enough"| LookupCache["Check cache LRU_TEST.get(text)"]
    
    LookupCache -->|"Not found (cacheval == -1)"| InsertCache["Insert text with count=1"]
    LookupCache -->|"Found: count <= max_repetitions"| UpdateCache["Increment count"]
    LookupCache -->|"Found: count > max_repetitions"| MarkDuplicate["Return True<br/>(Duplicate)"]
    
    InsertCache --> ReturnFalse
    UpdateCache --> ReturnFalse
```

This method operates at extraction time on each content segment, eliminating repeated passages encountered within a crawl or extraction process.

Sources: [trafilatura/deduplication.py:267-278](), [trafilatura/htmlprocessing.py:13]()

### LRU Cache Implementation

The LRU cache underlying segment deduplication is implemented as a pure-Python, thread-safe `LRUCache` class, inspired by CPython's `functools.lru_cache`:

- The cache uses a **circular doubly-linked list** to track item order.
- A **dictionary** provides O(1) key-to-link mapping.
- The `get` method checks and moves the accessed entry to the MRU (most recently used) position.
- The `put` method inserts or updates entries, evicting the LRU (least recently used) when full.
- Thread safety is ensured by an RLock around modifications.

```mermaid
graph TB
    subgraph "LRUCache Structure"
        Root["root (list): [prev, next, key, value]"]
        Link1["link1: [prev, next, 'text1', 2]"]
        Link2["link2: [prev, next, 'text2', 1]"]
        Link3["link3: [prev, next, 'text3', 3]"]
        
        Root -->|"NEXT" | Link1
        Link1 -->|"NEXT" | Link2
        Link2 -->|"NEXT" | Link3
        Link3 -->|"NEXT" | Root
        
        Root -->|"PREV" | Link3
        Link3 -->|"PREV" | Link2
        Link2 -->|"PREV" | Link1
        Link1 -->|"PREV" | Root
    end
    
    CacheDict["cache: dict {text: link}"]
    CacheDict -.-> |"'text1'"| Link1
    CacheDict -.-> |"'text2'"| Link2
    CacheDict -.-> |"'text3'"| Link3
    
    Lock["RLock - thread safety"]
    Lock -.-> Root
```

This design supports fast cache operations with bounded memory. The global instance `LRU_TEST` is initialized with size from the `LRU_SIZE` config setting.

Sources: [trafilatura/deduplication.py:155-265](), [trafilatura/settings.py:56-60]()

---

## Document-Level Deduplication

### Simhash Algorithm

Document-level deduplication uses the `Simhash` class to generate compact fingerprints of textual content. This class implements Charikar's SimHash approach:

- Text input is tokenized into a bag of words using `sample_tokens()`.
- Each token is hashed with `blake2b` (8-byte digest) to a 64-bit vector of +1/-1 ints.
- The vectors for all tokens are summed component-wise.
- The final simhash value sets bits i=1 where the sum is non-negative, 0 otherwise.
- This produces a 64-bit hash where similar texts generate close hashes.

```mermaid
graph TB
    InputText["Input String"] --> SampleTokens["sample_tokens()<br/>Extract tokens"]
    SampleTokens --> TokenHashing["Hash each token with blake2b"]
    TokenHashing --> VectorTransform["Generate vector (+1 / -1 for bits)"]
    VectorTransform --> VectorSum["Accumulate vectors"]
    VectorSum --> FinalBitmask["Set bits for positive sums"]
    FinalBitmask --> SimhashValue["64-bit SimHash integer"]
    SimhashValue --> HexString["to_hex() returns hex string"]
```

Key methods:

- `__init__(inputstring, length=64)`: Generate hash from input string or accept an existing hash.
- `hamming_distance(other)`: Counts number of differing bits between hashes.
- `similarity(other)`: Returns similarity score [0..1] based on hamming distance.

This enables efficient approximate duplicate detection, beneficial when exact matching fails due to small variations.

Sources: [trafilatura/deduplication.py:86-162]()

### Token Sampling Strategy

The token sampling pipeline extracts representative tokens from text for hashing:

1. `sample_tokens()` splits the input string by whitespace and keeps only alphanumeric tokens (stripping punctuation).
2. It applies a heuristic to select tokens with length above thresholds from 4 down to 0 to ensure enough tokens.
3. If no tokens are found (common with certain languages e.g. Mandarin), it falls back to `sample_tokens_fallback()`.
4. The fallback function replaces all Unicode punctuation with spaces using a translation table (`PUNCT_TBL`), then extracts alphanumeric tokens.

```mermaid
graph TB
    Input["Input String"] --> Split["Split on whitespace"]
    Split --> Strip["Strip punctuation"]
    Strip --> Filter["Keep alphanumeric tokens"]
    Filter --> _get_sample_by_length["Select tokens by length threshold"]
    
    _get_sample_by_length --> CheckEmpty{"Are tokens empty?"}
    CheckEmpty -->|"Yes"| Fallback["sample_tokens_fallback()"]
    CheckEmpty -->|"No"| ReturnTokens["Return tokens"]
    
    Fallback --> TranslatePunct["Replace Unicode punctuation with spaces"]
    TranslatePunct --> SplitClean["Split on whitespace"]
    SplitClean --> FilterAlnum["Keep alphanumeric tokens"]
    FilterAlnum --> _get_sample_by_length
```

This pipeline guarantees stable token sets used by `Simhash` or by the bag-of-words hashing function.

Sources: [trafilatura/deduplication.py:33-70]()

### Similarity Metrics

The `Simhash` class provides two core similarity metrics:

| Method             | Description                                            | Return                        |
|--------------------|--------------------------------------------------------|-------------------------------|
| `hamming_distance`  | XOR between two hashes, count differing bits           | Integer (0 = identical)       |
| `similarity`        | Converts hamming_distance to similarity ratio (0.0-1.0) | Float [0.0 .. 1.0], 1.0 = equal |

The hamming count uses `int.bit_count()` or a fallback implementation for compatibility.

Sources: [trafilatura/deduplication.py:136-145]()

---

## Utility Functions

### Content Fingerprinting

The helper function `content_fingerprint()` is a simple wrapper returning the hex simhash string given input content:

```python
def content_fingerprint(content: str) -> str:
    return Simhash(content).to_hex()
```

This is used throughout the codebase for indexing or duplicate detection when only a fingerprint string is needed.

Sources: [trafilatura/deduplication.py:147-150]()

### Bag-of-Words Hashing

`generate_bow_hash()` produces a blake2b digest of the sampled tokens joined as a string (default 24-byte digest). This representation is used for CLI filename hashing or lightweight similarity checks.

```python
def generate_bow_hash(inputstring: str, length: int = 24) -> bytes:
    teststring = " ".join(sample_tokens(inputstring)).strip()
    return blake2b(teststring.encode(), digest_size=length).digest()
```

Sources: [trafilatura/deduplication.py:72-79]()

### Domain Similarity Helper

`is_similar_domain()` compares two domain strings for similarity with an adjustable threshold by stripping extensions and applying `SequenceMatcher`. It is cached to improve performance.

Sources: [trafilatura/deduplication.py:25-33]()

---

## Integration with Extraction Pipeline

### Extraction Function Integration

Deduplication is integrated into the main extraction functions (`extract()`, `bare_extraction()`):

- The `Extractor` configuration has a `dedup` flag to enable segment-level deduplication.
- When enabled, during node processing (`htmlprocessing.process_node()`), each element is passed to `duplicate_test()`.
- If `duplicate_test()` returns `True`, the element is skipped and excluded from output.

```mermaid
graph TB
    Extract["extract() / bare_extraction()"] --> OptionsCheck{"options.dedup = True?"}
    OptionsCheck -->|"No"| ProcessAll["Process all elements"]
    OptionsCheck -->|"Yes"| ProcessElements["Process each HTML element"]
    
    ProcessElements --> CallDupTest["duplicate_test(element, options)"]
    
    CallDupTest -->|True| SkipElement["Skip element; return None"]
    CallDupTest -->|False| IncludeElement["Process element content"]
    
    IncludeElement --> NextElement["Continue iteration"]
    SkipElement --> NextElement
    NextElement --> ProcessElements
```

This filtering leads to cleaner extracted documents without repeated boilerplate text causing interference.

Sources: [trafilatura/deduplication.py:267-278](), [trafilatura/htmlprocessing.py:13](), [trafilatura/core.py:19]()

### Configuration Parameters

Deduplication tuning is configured via the `Extractor` options object prepared from config files or defaults:

| Parameter              | Type  | Purpose                                         |
|-----------------------|-------|--------------------------------------------------|
| `dedup`               | bool  | Enable segment-level deduplication (default: False) |
| `min_duplcheck_size`  | int   | Minimum text length for deduplication check         |
| `max_repetitions`     | int   | Maximum allowed repeated occurrences before flagging duplicate |

Additionally, the global cache size is controlled by `LRU_SIZE` in the settings file:

| Setting name | Description                     |
|--------------|---------------------------------|
| `LRU_SIZE`   | Max size of the LRU cache for duplicate tracking |

Sources: [trafilatura/settings.py:70-193](), [trafilatura/deduplication.py:254-258](), [docs/deduplication.rst:145-151]()

---

## Usage Examples

### Segment-Level Deduplication

```python
from lxml.etree import fromstring
from trafilatura.deduplication import duplicate_test
from trafilatura.settings import Extractor

# Configure options to check all lengths and allow zero repetitions
options = Extractor()
options.min_duplcheck_size = 0
options.max_repetitions = 0

elem = fromstring("<p>Here is text.</p>")

# First occurrence, returns False (not duplicate)
print(duplicate_test(elem, options))  # Output: False

# Second occurrence, returns True (duplicate detected)
print(duplicate_test(elem, options))  # Output: True
```

### Document-Level Similarity

```python
from trafilatura.deduplication import Simhash

first = Simhash("This is a text.")
second = Simhash("This is a test.")

# Similarity score from 0.0 to 1.0
print(second.similarity(first))  # e.g., 0.84375

# Reuse existing hash
first_copy = Simhash(existing_hash=first.hash)
print(first_copy.similarity(first))  # 1.0 (identical)
```

### Content Fingerprinting

```python
from trafilatura.deduplication import content_fingerprint

text = "Here is text."
fingerprint = content_fingerprint(text)
print(fingerprint)  # e.g., 'd2ff47ba297cc254'
```

This fingerprint can be used to track duplicates across multiple documents.

Sources: [docs/deduplication.rst:60-75](), [docs/deduplication.rst:100-120](), [docs/deduplication.rst:127-131]()

---

## Thread Safety and Performance

### Thread-Local Duplicate Tracking

- The global `LRU_TEST` cache instance is shared within a single thread or process.
- Multiple threads/processes maintain separate caches, no shared-state coordination is needed.
- This design avoids bottlenecks and simplifies concurrency handling.

### LRU Cache Concurrency

The `LRUCache` class uses a `threading.RLock` to protect shared data during `get`, `put`, and `clear` operations, ensuring thread-safety when multiple threads access the deduplication cache.

```python
class LRUCache:
    def __init__(self, maxsize: int = 128) -> None:
        self.lock = RLock()

    def get(self, key: Any) -> Any:
        with self.lock:
            # safe cache access code
            pass

    def put(self, key: str, value: Any) -> None:
        with self.lock:
            # safe cache update code
            pass
```

### Performance Characteristics

| Operation                 | Complexity            | Notes                                   |
|---------------------------|----------------------|-----------------------------------------|
| `duplicate_test()`        | O(n) text extract + O(1) cache lookup | n = text length                |
| `LRUCache.get()`          | O(1)                 | Dictionary and linked list operations    |
| `LRUCache.put()`          | O(1)                 | Evicts oldest entry when full             |
| `Simhash.create_hash()`   | O(m × k), m tokens, k=64 (bit length) | Token hashing and vector summation    |
| `Simhash.similarity()`    | O(1)                 | XOR and bit counting                      |

The use of memoization via `@lru_cache` decorators on helper functions accelerates frequent operations like domain similarity and token vector generation.

Sources: [trafilatura/deduplication.py:173-253](), [docs/deduplication.rst:15-16]()

---

## Managing Memory with Cache Reset

The `reset_caches()` function in `meta.py` clears all in-memory caches used by Trafilatura, including:

- LRU cache (`LRU_TEST`) of deduplication segments.
- Cache on the tokenization and trimming helper functions.
- Other memoized data structures.

This function is critical for long-running processes to avoid memory growth caused by caching of many distinct texts during extensive crawling operations.

Sources: [trafilatura/meta.py:20-33](), [tests/unit_tests.py:158-167]()

---

# Summary Table of Key Code Entities

| System Concept                 | Code Entity/Function                     | File                    | Lines          | Description                                  |
|-------------------------------|-----------------------------------------|-------------------------|----------------|----------------------------------------------|
| Segment-level Deduplication    | `duplicate_test(element, options)`      | deduplication.py        | 267-278        | Check repeated element text with LRU cache.  |
| LRU Cache                     | `LRUCache` class and `LRU_TEST` instance | deduplication.py        | 155-265        | Thread-safe, circular doubly-linked LRU cache. |
| Document-level Fingerprinting  | `Simhash` class                         | deduplication.py        | 86-162         | Charikar SimHash for approximate duplicate detection. |
| Token Sampling                | `sample_tokens()`, `sample_tokens_fallback()` | deduplication.py        | 33-72          | Token selection pipeline for hash generation.  |
| Bag-of-words hash             | `generate_bow_hash()`                    | deduplication.py        | 72-79          | Blake2b digest of sampled tokens string.      |
| Content Fingerprint Utility   | `content_fingerprint()`                  | deduplication.py        | 147-150        | Convenience function returning simhash hex.  |
| Cache Reset                   | `reset_caches()`                         | meta.py                 | 20-33          | Clear all caches to free memory.               |

This structured overview aligns natural language system components to codebase entities, facilitating developer navigation.

Sources: [trafilatura/deduplication.py](), [trafilatura/meta.py](), [tests/unit_tests.py]()

---

# Detailed Example of Data Flow for Segment-Level Deduplication

```mermaid
flowchart TD
    subgraph "Element Processing"
      A[Raw HTML Element (_Element)]
      B[Text extraction: trim + itertext join]
      C{Length > min_duplcheck_size?}
      D[Check LRU_TEST cache]
      E{Occurrences in cache > max_repetitions?}
      F[Mark as Duplicate (filter out)]
      G[Add/Increment cache count]
      H[Element accepted]
    end
    A --> B --> C
    C -- No --> H
    C -- Yes --> D
    D -- Not found --> G --> H
    D -- Found --> E
    E -- No --> G --> H
    E -- Yes --> F
```

In this flow, textual segments below the minimum length bypass deduplication. Longer segments are checked for repetition, with those exceeding allowed repetitions rejected from further processing.

Sources: [trafilatura/deduplication.py:267-278]()

---

# Detailed Example of Document-Level Simhash Computation

```mermaid
flowchart TD
    subgraph "Simhash Computation"
      TextInput["Input text string"]
      Tokenize["Tokenize with sample_tokens()"]
      VectorInit["Initialize vector of zeros (length 64)"]
      ForEachToken["For each token"]
      TokenHash["Hash token with blake2b (8 bytes)"]
      TokenVector["Generate +1/-1 vector for bits"]
      VectorSum["Add token vector to accumulator"]
      FinalBits["Set bits where vector[i] >= 0"]
      SimhashValue["Simhash integer"]
      HexOutput["Convert to hex string via to_hex()"]
    end
    TextInput --> Tokenize --> VectorInit
    VectorInit --> ForEachToken
    ForEachToken --> TokenHash --> TokenVector --> VectorSum --> ForEachToken
    VectorSum --> FinalBits --> SimhashValue --> HexOutput
```

This process enables similarity preserving representations for fast approximate duplicate detection.

Sources: [trafilatura/deduplication.py:86-162]()

---

# Conclusion

Trafilatura's deduplication system effectively leverages a combination of exact and approximate techniques to eliminate duplicate text on the page level and document level. Its integration into the extraction pipeline and reliance on efficient, thread-safe data structures make it practical for large-scale web content mining. The system's configurability and fallback tokenization strategies ensure robust operation across diverse languages and content types.

For developers, understanding the interplay of the LRU cache, Simhash computation, token sampling, and cache management is key to extending or modifying deduplication behavior.

Sources: All above.

---

# Page: Language Detection and Filtering

# Language Detection and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/feeds_tests.py](tests/feeds_tests.py)
- [tests/sitemaps_tests.py](tests/sitemaps_tests.py)
- [tests/spider_tests.py](tests/spider_tests.py)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/feeds.py](trafilatura/feeds.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/sitemaps.py](trafilatura/sitemaps.py)
- [trafilatura/spider.py](trafilatura/spider.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This document details the implementation of language detection and filtering in **trafilatura**, a web content extraction tool. Language filtering allows the extraction pipeline and crawlers to include or exclude content based on the detected language, improving precision by discarding irrelevant or mismatched documents.

The language detection system uses both **HTML metadata signals** for speed and a **content-based classifier** for accuracy. This is integrated throughout the extraction pipeline, URL discovery mechanisms, and focused crawling.

---

## Overview and Detection Strategies

Trafilatura employs two main language detection approaches:

- **HTML Metadata-Based Detection**: Uses meta tags and attributes within the HTML document (such as `http-equiv="content-language"` or `property="og:locale"`) to quickly determine the document language. This method is fast but less reliable.
- **Content-Based Detection**: Utilizes the third-party `py3langid` library to classify the language based on the extracted document text. This is slower but more accurate.

The presence of the `py3langid` library is indicated by the boolean `LANGID_FLAG` in the codebase. When it is not available, or when extraction is run in fast mode, trafilatura falls back to HTML metadata detection exclusively.

| Detection Method        | Description                          | Speed     | Accuracy | Usage Condition                                    |
|------------------------|------------------------------------|-----------|----------|---------------------------------------------------|
| HTML Metadata          | Examines meta tags and HTML lang   | Very Fast | Moderate | If `fast=True` or `py3langid` not installed       |
| Content-Based (py3langid) | Classifies full extracted content | Slower    | High     | If `fast=False` and `py3langid` available         |

This dual strategy balances precision and efficiency depending on extraction mode and environment.

**Sources:** [trafilatura/utils.py:40-50](), [trafilatura/core.py:230-234]()

---

## Language Detection Architecture

The architecture below illustrates how language detection integrates into the extraction pipeline, differentiating between fast-mode quick checks and thorough content-based classification:

```mermaid
graph TB
    subgraph Extraction_Pipeline
        Start[HTML Document Input]
        FastModeCheck{"Fast mode or<br>py3langid unavailable?"}
        HTMLMetadataCheck[check_html_lang()]
        ContentExtraction[Content Extraction]
        TargetLangSet?{"Is target_lang set?"}
        ContentClassifier[language_classifier()]
        LangFilter[language_filter()]
        DocumentOutput[Return Document]
        RejectOutput[Reject Document (None)]
    end

    subgraph HTML_Metadata_Detection
        MetaTagsCheck["Check meta tags: <meta http-equiv=\"content-language\">,<br>property=\"og:locale\""]
        HtmlLangAttr["Check <html lang='...'> attribute"]
        CodeExtract[RE_HTML_LANG.split()]
    end

    subgraph Content_Based_Detection
        Py3LangidClassify["py3langid.classify()"]
        TextVsComments{"Text length > Comments length?"}
        ClassifyText["Classify main text"]
        ClassifyComments["Classify comments"]
    end

    Start --> FastModeCheck
    FastModeCheck -- Yes --> HTMLMetadataCheck
    FastModeCheck -- No --> ContentExtraction

    HTMLMetadataCheck --> MetaTagsCheck
    HTMLMetadataCheck --> HtmlLangAttr
    MetaTagsCheck --> CodeExtract
    HtmlLangAttr --> CodeExtract
    CodeExtract -- No match --> RejectOutput
    CodeExtract -- Match or None --> ContentExtraction

    ContentExtraction --> TargetLangSet?
    TargetLangSet? -- No --> DocumentOutput
    TargetLangSet? -- Yes --> ContentClassifier

    ContentClassifier --> Py3LangidClassify
    Py3LangidClassify --> TextVsComments
    TextVsComments -- Text longer --> ClassifyText
    TextVsComments -- Comments longer --> ClassifyComments

    ClassifyText --> LangFilter
    ClassifyComments --> LangFilter
    LangFilter -- Language mismatch --> RejectOutput
    LangFilter -- Language match --> DocumentOutput
```

**Diagram: Language Detection Flow in Extraction Pipeline**

- In **fast mode** or without `py3langid`, only HTML metadata is checked early before extraction.
- In **thorough mode** with `py3langid`, language classification runs on extracted content plus comments.

**Sources:**   
- `bare_extraction` lang check: [trafilatura/core.py:230-234]()  
- `language_filter` usage: [trafilatura/core.py:324-331]()  
- Helper functions in utils.py: [trafilatura/utils.py:390-443]()  

---

## HTML Metadata-Based Detection

This method checks the HTML document's embedded language metadata to approximate the language without heavy text analysis. It involves inspecting meta tags and the `<html>` element's `lang` attribute.

### Priority of Sources

- Meta tag `http-equiv="content-language"`  
- Meta tag `property="og:locale"`  
- `lang` attribute on the `html` element (only checked if previous are absent and strict mode is enabled)

```mermaid
graph LR
    subgraph "check_html_lang Function"
        Input[HTML Tree + target_lang]
        CheckMetaTags["Check <meta> tags"]
        MetaContentLang["<meta http-equiv='content-language'>"]
        MetaOGLocale["<meta property='og:locale'>"]
        CheckHtmlLangAttr["Check <html lang='...'>"]
        ExtractCodes[Split lang codes using RE_HTML_LANG]
        CompareLang{Does target_lang match any code?}
        ReturnTrue[Return True]
        ReturnFalse[Return False]
    end

    Input --> CheckMetaTags
    CheckMetaTags --> MetaContentLang
    CheckMetaTags --> MetaOGLocale
    MetaContentLang --> ExtractCodes
    MetaOGLocale --> ExtractCodes
    ExtractCodes --> CompareLang
    CompareLang -- Match --> ReturnTrue
    CompareLang -- No match --> ReturnFalse

    CheckMetaTags -.-> CheckHtmlLangAttr
    CheckHtmlLangAttr --> ExtractCodes
```

**Diagram: HTML Metadata Language Detection Hierarchy**

Notes:
- `og:locale` is checked alongside `content-language` meta tag.
- If both meta tags and `html lang` attribute are missing, detection permits extraction.
- Regex `RE_HTML_LANG` extracts language tokens (e.g., "en-US" → `"en"`, `"US"`).

### Implementation Details

The function `check_html_lang(tree, target_lang, strict=False)` implements this logic. It returns `True` if the target language is found or the detection is permissive, otherwise `False`.

Used early in `bare_extraction` to reject content mismatched with target language for fast extraction.

```python
if options.lang and (options.fast or not LANGID_FLAG):
    if check_html_lang(tree, options.lang) is False:
        LOGGER.error('wrong HTML meta language: %s', options.source)
        raise ValueError
```

**Sources:** [trafilatura/utils.py:390-412](), [trafilatura/core.py:230-234]()

---

## Content-Based Language Detection

When `py3langid` is installed and extraction is not in fast mode, language classification is performed on the validated text content to improve accuracy.

### Language Classifier

The `language_classifier(temp_text, temp_comments)` function chooses the longer string among main extracted text and comments, then classifies the language via `py3langid.classify()`.

```mermaid
graph TB
    Input["temp_text + temp_comments"]
    CompareLengths{len(temp_text) >< len(temp_comments)?}
    ClassifyText["py3langid.classify(temp_text)"]
    ClassifyComments["py3langid.classify(temp_comments)"]
    ExtractLang["Extract language from result"]
    ReturnLang["Return detected language code"]

    Input --> CompareLengths
    CompareLengths -- Text longer --> ClassifyText
    CompareLengths -- Comments longer --> ClassifyComments
    ClassifyText --> ExtractLang
    ClassifyComments --> ExtractLang
    ExtractLang --> ReturnLang
```

### language_filter Function

This function integrates the call to `language_classifier` and compares the returned language to the target.

| Parameter       | Type        | Purpose                                                 |
|-----------------|-------------|---------------------------------------------------------|
| `temp_text`     | str         | Main extracted text content                             |
| `temp_comments` | str         | Extracted comments text                                 |
| `target_language` | str       | Specified target language ISO 639-1 code to match      |
| `docmeta`       | Document    | Metadata object updated with detected language          |

Returns a tuple (`mismatch_flag: bool`, `updated_docmeta: Document`):

- Sets `docmeta.language` with detected language
- Returns `True` if the language mismatches (to trigger rejection)
- Returns `False` on language match

```python
result = language_classifier(temp_text, temp_comments)
docmeta.language = result
if target_language != result:
    LOGGER.warning('Language mismatch detected')
    return True, docmeta
return False, docmeta
```

### Integration in Core Extraction

In `bare_extraction`, after extraction success, language filtering may reject unwanted languages:

```python
if options.lang:
    is_not_target_lang, document = language_filter(temp_text, temp_comments, options.lang, document)
    if is_not_target_lang:
        LOGGER.debug('wrong language: %s', options.source)
        raise ValueError
```

This rejection causes `bare_extraction` to return `None` and the extraction to be discarded.

**Sources:** [trafilatura/utils.py:414-443](), [trafilatura/core.py:324-331]()

---

## Language-Aware Filtering in Crawling and Feeds

The target language parameter is also used in:

- **Sitemap discovery (`sitemap_search`)**: filters extracted links based on language heuristics during URL gathering.
- **Feed URL discovery (`find_feed_urls`)**: filters feed URLs.
- **Focused crawling (`focused_crawler`)**: filters links during crawling to stay within the target language.

Filtering is implemented via calls to Courlan's `lang_filter()` function (checking the URL text and origin language tags) and by applying `is_target_language()` function if HTML content is downloaded during crawling:

```python
def is_target_language(htmlstring: str, language: str | None) -> bool:
    """Check page content language with py3langid or bypass when unavailable."""
    if htmlstring and language and LANGID_FLAG:
        _, text, _ = baseline(htmlstring)
        result, _ = py3langid.classify(text)
        return bool(result == language)
    return True
```

**Sources:**   
- `sitemap_search()`: [trafilatura/sitemaps.py:165-191]()  
- `find_feed_urls()`: [trafilatura/feeds.py:65-201]()  
- `focused_crawler()`: [trafilatura/spider.py:40-212]()  

---

## Language Support in External Extraction Algorithms

Trafilatura optionally uses external extraction fallbacks, notably JusText, which supports language-specific token stoplists. JusText stoplists are selected based on the target language detected:

```mermaid
graph TB
    Input["Input: tree + target_language"]
    HasLang{target_language in JUSTEXT_LANGUAGES?}
    UseSpecificStoplist["get_stoplist(JUSTEXT_LANGUAGES[target_language])"]
    UseGenericStoplist["JT_STOPLIST lazy init"]
    RunCustomJustext["custom_justext(tree, stoplist)"]
    OutputBody["Element('body') with paragraphs"]
    
    Input --> HasLang
    HasLang -- yes --> UseSpecificStoplist
    HasLang -- no --> UseGenericStoplist
    UseSpecificStoplist --> RunCustomJustext
    UseGenericStoplist --> RunCustomJustext
    RunCustomJustext --> OutputBody
```

This improves boilerplate removal by matching language-specific textual features.

**Sources:** [trafilatura/external.py:129-163](), [trafilatura/settings.py]()

---

## The `target_language` Parameter Across the Codebase

`target_language` is exposed as a parameter in all extraction-related functions and processes:

| Function/Method               | File/Location                   | Description                            |
|------------------------------|-------------------------------|--------------------------------------|
| `extract()`                  | [core.py:131-156]()            | Python/CLI main extraction entry     |
| `bare_extraction()`          | [core.py:215-270]()            | Core extraction with lang checks     |
| `extract_with_metadata()`    | [core.py:350-444]()            | Extraction with metadata, lang aware |
| `sitemap_search()`           | [sitemaps.py:165-191]()        | Sitemap URL discovery with lang filter|
| `find_feed_urls()`           | [feeds.py:65-201]()            | Feed URL discovery with lang filter  |
| `focused_crawler()`          | [spider.py:40-212]()           | Focused crawling respects lang filter|

The internal configuration class `Extractor` also includes a field `.lang` representing the target language:

```python
class Extractor:
    ...
    lang: str | None = None
    ...
```

### Language Codes

The accepted values are two-letter ISO 639-1 codes (e.g., `"en"`, `"de"`, `"fr"`, `"es"`).

---

## Extraction Mode Language Behavior

The behavior of language detection differs by extraction mode:

```mermaid
graph LR
    subgraph Fast_Mode
        InputHTML[Input HTML]
        MetaLangCheck[HTML Metadata Language Check]
        Extraction[Content Extraction]
        OutputDoc[Return Document]
        RejectEarly[Reject Early If No Match]
    end

    subgraph Thorough_Mode
        InputHTML2[Input HTML]
        Extraction2[Content Extraction]
        Classifier[py3langid Classification]
        LangFilter2[Language Filter]
        OutputDoc2[Return Document]
        RejectLate[Reject After Extraction]
    end

    InputHTML --> MetaLangCheck
    MetaLangCheck -- Match --> Extraction
    MetaLangCheck -- Mismatch --> RejectEarly
    Extraction --> OutputDoc

    InputHTML2 --> Extraction2
    Extraction2 --> Classifier
    Classifier --> LangFilter2
    LangFilter2 -- Match --> OutputDoc2
    LangFilter2 -- Mismatch --> RejectLate
```

**Summary:**
- **Fast Mode (`fast=True`)**: Only HTML metadata-based detection is applied early to avoid costly classification.
- **Thorough Mode (`fast=False`)**: Full text-based detection via `py3langid` after extraction, plus HTML checks fallback if py3langid unavailable.

**Sources:** [trafilatura/core.py:230-234](), [trafilatura/core.py:324-331]()

---

## Example Usage

### Basic Extraction With Language Filter

```python
from trafilatura import extract

html = "<html> ... </html>"
# Extract content only if language is English
result = extract(html, target_language="en")
# result is None if detected language is not English
```

### Using Extractor Configuration Explicitly

```python
from trafilatura import bare_extraction
from trafilatura.settings import Extractor

options = Extractor(lang="de", fast=False)
doc = bare_extraction(html_input, options=options)
```

### Extraction With Metadata and Language Detection

```python
from trafilatura import extract_with_metadata

doc = extract_with_metadata(html_input, target_language="fr")
if doc:
    print(f"Detected language: {doc.language}")
```

**Sources:**   
- `extract` and `bare_extraction` use [trafilatura/core.py:131-156](), [trafilatura/core.py:215-270]()  
- `extract_with_metadata` uses [trafilatura/core.py:350-444]()  

---

## Code Entity Mapping and Function Summary

| Concept                      | Function/Method                 | Location                      | Description                                   |
|------------------------------|--------------------------------|-------------------------------|-----------------------------------------------|
| HTML metadata language check | `check_html_lang(tree, lang)`   | utils.py:390-412              | Checks meta tags and html `lang` attribute   |
| Content language classification | `language_classifier(text, comments)` | utils.py:414-426        | Classifies document text with py3langid       |
| Language filter orchestration | `language_filter(text, comments, lang, docmeta)` | utils.py:428-443 | Combines classification and applies filtering |
| Core pipeline application    | `bare_extraction(...)`           | core.py:215-270              | Incorporates early metadata and later filter   |
| Sitemap language filtering   | In `sitemap_search()`             | sitemaps.py:165-191          | URL filtering during sitemap processing       |
| Feed URL filtering           | In `find_feed_urls()`             | feeds.py:65-201              | Filtering discovered feed URLs by language   |
| Focused crawler language filtering | `focused_crawler()`          | spider.py:40-212             | Crawl link filtering by language              |
| JusText language-aware stoplists | `try_justext(tree, url, lang)` | external.py:129-163          | Uses language-specific stoplists in fallback  |

---

## Configuration Options for Language-Aware Crawling

The `Extractor` class in `settings.py` supports a `.lang` attribute to specify the target language of extraction and crawling. This propagates to the CLI and internal processes.

Relevant config attributes include:

- `lang`: Target language ISO 639-1 code (e.g., `"en"`).
- Fast mode (`fast=True`) disables content-based classification and uses only meta checks.

Language filtering is integrated into URL filtering by courlan, sitemaps, and spider logic.

---

## Summary Table: Language Detection in Key Functions

| Function          | Parameter `target_lang` | Uses HTML metadata detection | Uses Content-based detection (py3langid) | Filters URLs/Links in Crawling |
|-------------------|------------------------|-----------------------------|------------------------------------------|-------------------------------|
| `extract`         | Yes                    | Early rejection in fast mode| Classification after extraction          | No                            |
| `bare_extraction` | Yes                    | Early rejection in fast mode| Classification after extraction          | No                            |
| `extract_with_metadata` | Yes               | Same as above               | Same as above                            | No                            |
| `sitemap_search`  | Yes                    | No                          | No                                       | Yes (via courlan)              |
| `find_feed_urls`  | Yes                    | No                          | No                                       | Yes (via courlan)              |
| `focused_crawler` | Yes                    | Yes (at fetching time)       | Yes (lang checks on downloaded HTML)    | Yes                           |

---

## Testing and Validation

The test suite verifies that:

- HTML metadata detection correctly recognizes languages from various meta tag configurations.
- Content-based detector using py3langid accurately filters documents by language.
- Extraction returns `None` when the detected language mismatches the target.
- The `language` field is assigned in the document metadata after detection.
- Language filtering affects crawling and sitemap URL discovery correctly.

Example from test cases:

```python
# Fast mode: match on html lang attribute
assert extract(html_with_en_lang, no_fallback=True, target_language="en") is not None
assert extract(html_with_en_lang, no_fallback=True, target_language="de") is None

# Thorough mode with py3langid classifier
assert extract(english_text, config=ZERO_CONFIG, target_language="de") is None
assert extract(english_text, config=ZERO_CONFIG, target_language="en") is not None

# HTML meta content-language detection
assert check_html_lang(html_with_content_lang_meta, target_language="en") is True
assert check_html_lang(html_with_content_lang_meta, target_language="de") is False
```

**Source:** [tests/filters_tests.py:21-82]()

---

# Summary

Language detection and filtering in trafilatura is a critical quality assurance layer, enabled by a dual-stage approach:

- Fast, metadata-based checks using HTML meta tags and attributes.
- Thorough, content-based detection leveraging `py3langid` after text extraction.

This layered design optimizes for performance and accuracy in both extraction and crawling workflows, with configurable parameters exposed through the `target_language` option.

---

# References and Source Citations

- Language detection flag, base classifier, and meta detection: [trafilatura/utils.py:40-50](), [trafilatura/utils.py:390-443]()
- Language filtering integration in extraction: [trafilatura/core.py:215-270](), [trafilatura/core.py:324-331]()
- Sitemap language filtering: [trafilatura/sitemaps.py:165-191]()
- Feed URL language-aware filtering: [trafilatura/feeds.py:65-201]()
- Focused crawler language filtering: [trafilatura/spider.py:40-212]()
- External algorithm (JusText) lang support: [trafilatura/external.py:129-163]()
- Extractor configuration and target language parameter: [trafilatura/settings.py:70-193]()
- Tests validating language detection behavior: [tests/filters_tests.py:21-82]()

---

This concludes the full technical documentation for language detection and filtering in trafilatura.

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/settings.rst](docs/settings.rst)
- [tests/resources/newsettings.cfg](tests/resources/newsettings.cfg)
- [tests/resources/zerolength.cfg](tests/resources/zerolength.cfg)
- [tests/unit_tests.py](tests/unit_tests.py)
- [trafilatura/core.py](trafilatura/core.py)
- [trafilatura/external.py](trafilatura/external.py)
- [trafilatura/htmlprocessing.py](trafilatura/htmlprocessing.py)
- [trafilatura/main_extractor.py](trafilatura/main_extractor.py)
- [trafilatura/readability_lxml.py](trafilatura/readability_lxml.py)
- [trafilatura/settings.cfg](trafilatura/settings.cfg)
- [trafilatura/settings.py](trafilatura/settings.py)
- [trafilatura/utils.py](trafilatura/utils.py)
- [trafilatura/xml.py](trafilatura/xml.py)
- [trafilatura/xpaths.py](trafilatura/xpaths.py)

</details>



This page documents the configuration options available in Trafilatura, detailing their role, default values, and how they integrate within the system. It describes the parameters defined in the settings.cfg configuration file, the `Extractor` class options that control extraction behavior, runtime configuration via Python’s `ConfigParser`, and the mechanism to override default settings with custom config files.

Configuration options govern Trafilatura’s behavior for downloading content, controlling extraction thresholds, deduplication parameters, runtime processing limits, and more, enabling adaptable usage for diverse scraping and text extraction scenarios.

---

## Configuration File Format and Loading

Trafilatura utilizes a standard INI-style configuration format, with default parameters stored in the file [`trafilatura/settings.cfg`](trafilatura/settings.cfg). The configuration is read at runtime using Python’s `ConfigParser`.

### Config File Loading Order

The system loads configuration settings in this order of precedence:

1. The default configuration file (`settings.cfg`), located relative to the `settings.py` module.
2. If specified, a user-provided custom config file overrides default values.
3. Runtime overrides applied programmatically on top of the loaded config.

This layering provides maximum flexibility to customize Trafilatura behavior persistently (via config files) or per invocation (via runtime parameters).

```mermaid
flowchart TD
    U["User Code"] --> L["Configuration Loading"]
    L --> K{"Config Source"}
    K -->|"Default Config"| D["trafilatura/settings.cfg"]
    K -->|"Custom Config File"| F["User Custom settings.cfg"]
    K -->|"Runtime Overrides"| R["Code Parameters"]
    D --> M["Merged Config"]
    F --> M
    R --> M
    M --> C["Trafilatura Core"]
```

Sources: trafilatura/settings.py:30-46, trafilatura/settings.cfg

---

## Main Configuration Parameters

The main configurable settings cover these groups:

1. **Download Settings** — Controls download timeouts, file size limits, user-agent lists, etc.
2. **Extraction Settings** — Controls thresholds for content extraction size, timeout, and processing.
3. **Deduplication Settings** — Controls parameters for detecting duplicate content.
4. **Other Settings** — Miscellaneous options, e.g. date extraction search scope and URL filtering.

Below are key parameters extracted from [`settings.cfg`](trafilatura/settings.cfg) with their default values and meaning.

---

### Download Settings

| Parameter        | Description                                           | Default           | Units    |
|------------------|-------------------------------------------------------|-------------------|----------|
| `DOWNLOAD_TIMEOUT`  | Maximum wait time for HTTP response                   | 30                | seconds  |
| `MAX_FILE_SIZE`     | Maximum file size allowed to download                 | 20,000,000 (20MB) | bytes    |
| `MIN_FILE_SIZE`     | Minimum valid file size to consider (skip smaller)   | 10                | bytes    |
| `SLEEP_TIME`        | Delay between consecutive requests                     | 5.0               | seconds  |
| `USER_AGENTS`       | List of HTTP user agents to rotate                      | empty             | N/A      |
| `COOKIE`            | HTTP cookie string to include in requests             | empty             | N/A      |
| `MAX_REDIRECTS`     | Maximum number of HTTP redirects to follow             | 2                 | count    |

Example excerpt from an overridden config file:

```ini
# Download
DOWNLOAD_TIMEOUT = 10
MAX_FILE_SIZE = 20000000
MIN_FILE_SIZE = 10

# sleep between requests
SLEEP_TIME = 0.25

# one line per user-agent
USER_AGENTS =
    Firefox
    Chrome
    
# cookie for HTTP requests
COOKIE = yummy_cookie=choco; tasty_cookie=strawberry

# maximum number of redirects that we will follow
MAX_REDIRECTS = 2
```

Sources: trafilatura/settings.cfg:5-23, tests/resources/newsettings.cfg:5-24

---

### Extraction Settings

These settings dictate size thresholds and constraints during extraction.

| Parameter             | Description                                              | Default | Units    |
|-----------------------|----------------------------------------------------------|---------|----------|
| `MIN_EXTRACTED_SIZE`    | Minimum size of extracted text to consider valid         | 250     | characters |
| `MIN_EXTRACTED_COMM_SIZE` | Minimum size of extracted comments                        | 1       | characters |
| `MIN_OUTPUT_SIZE`       | Minimum size of output text after processing              | 1       | characters |
| `MIN_OUTPUT_COMM_SIZE`  | Minimum size of comments in output                         | 1       | characters |
| `MAX_TREE_SIZE`         | Max number of elements in parsed HTML tree (empty = no limit) | *(empty)* | count    |
| `EXTRACTION_TIMEOUT`    | Timeout for extraction (applies in CLI mode only)         | 30      | seconds  |

Example snippet for disabling extraction timeout and setting limits:

```ini
# Extraction
MIN_EXTRACTED_SIZE = 0
MIN_EXTRACTED_COMM_SIZE = 0
MIN_OUTPUT_SIZE = 0
MIN_OUTPUT_COMM_SIZE = 0

# discard documents with too many elements
MAX_TREE_SIZE = 100

# Set to 0 to disable signal
EXTRACTION_TIMEOUT = 0
```

Sources: trafilatura/settings.cfg:25-37, tests/resources/zerolength.cfg

---

### Deduplication Settings

Configure minimum size for duplicate checking and the maximum repetitions tolerated:

| Parameter           | Description                                 | Default | Units   |
|---------------------|--------------------------------------------|---------|---------|
| `MIN_DUPLCHECK_SIZE` | Minimum content size to perform duplication check | 100     | characters |
| `MAX_REPETITIONS`    | Maximum allowed repetitions of a phrase    | 2       | count   |

Example:

```ini
# Deduplication
MIN_DUPLCHECK_SIZE = 10
MAX_REPETITIONS = 3
```

Sources: trafilatura/settings.cfg:40-42, tests/resources/newsettings.cfg:38-39

---

### Other Settings

Additional parameters affecting specific internal features:

| Parameter            | Description                                           | Default | Values           |
|----------------------|-------------------------------------------------------|---------|------------------|
| `EXTENSIVE_DATE_SEARCH` | Enables extensive date extraction via `htmldate`     | on      | on / off         |
| `EXTERNAL_URLS`       | Whether to include external URLs from feeds/sitemaps   | off     | on / off         |

Example configuration:

```ini
# Extraction option for Htmldate
EXTENSIVE_DATE_SEARCH = off

# URLs in feeds and sitemaps
EXTERNAL_URLS = off
```

Sources: trafilatura/settings.cfg:45-50, tests/resources/newsettings.cfg:43,47-48

---

## The Extractor Class and Runtime Configuration

Trafilatura provides an `Extractor` class (defined in `trafilatura/settings.py`) which bundles extraction options. This class encapsulates configuration parameters either loaded from a `ConfigParser` or manually set, and it is passed at runtime to control extraction behavior.

Key features of `Extractor`:

- Uses `__slots__` for memory efficiency.
- Maps config file options to instance attributes.
- Supports output format selection, extraction focus (precision, recall, balanced).
- Flags for including comments, formatting, images, links, tables.
- Deduplication toggling and language filtering.
- Optional author or URL blacklists.
- Date extraction parameters and size thresholds.
- Can be initialized with a custom config file or object.

Typical initialization:

```python
from trafilatura.settings import Extractor, use_config

config = use_config(filename="customsettings.cfg")  # load a custom config or use default
options = Extractor(config=config, output_format="markdown", fast=True, dedup=True, lang="en")
```

You can also construct from CLI arguments or override attributes after creation.

```python
options.min_output_size = 500
options.max_tree_size = 1000
```

```mermaid
classDiagram
    class Extractor {
        +ConfigParser config
        +str format
        +bool fast
        +str focus
        +bool comments
        +bool formatting
        +bool links
        +bool images
        +bool tables
        +bool dedup
        +str lang
        +str url
        +str source
        +bool with_metadata
        +bool only_with_metadata
        +bool tei_validation
        +int min_extracted_size
        +int min_output_size
        +int min_extracted_comm_size
        +int min_output_comm_size
        +int min_duplcheck_size
        +int max_repetitions
        +int max_file_size
        +int min_file_size
        +int max_tree_size
        +int extraction_timeout
        +dict date_params
        +set author_blacklist
        +set url_blacklist
    }
    
    class DEFAULT_CONFIG {
        +ConfigParser object
        +Contains default settings
    }
    DEFAULT_CONFIG --> Extractor : loads defaults

```

Sources: trafilatura/settings.py:69-191, tests/unit_tests.py:68-71,72

---

## Using ConfigParser at Runtime

The main mechanism for configuration loading is the function:

```python
from trafilatura.settings import use_config

config = use_config()  # Loads default config
custom_config = use_config(filename="path/to/custom.cfg")  # merge with default
```

The `use_config` function reads the default `settings.cfg` and then overlays any custom file if provided, returning a `ConfigParser` object. This object can be inspected or passed to an `Extractor` for extraction control.

Key details:

- If an invalid or missing filename is given, `FileNotFoundError` is raised.
- Partial overrides in user config files only affect the specified options, others remain defaults.
- The `Extractor` constructor uses `use_config` internally.

Snippets of `use_config`:

```python
def use_config(filename: str | None = None, config: ConfigParser | None = None) -> ConfigParser:
    if config is not None:
        return config
    config = ConfigParser()
    default_file = str(Path(__file__).parent / "settings.cfg")
    if filename is None:
        config.read(default_file)
    else:
        if not Path(filename).is_file():
            raise FileNotFoundError("The given config file does not exist")
        config.read([default_file, filename])
    return config
```

Sources: trafilatura/settings.py:30-46

---

## Overriding Defaults with Custom Config Files

Users can customize Trafilatura by creating a modified copy of the default `settings.cfg` and passing it during runtime, for example via:

- CLI option `--config-file`.
- Python API, passing the filename to `use_config` or directly to `Extractor`.

The system merges the default settings first, then applies the custom file options. This allows selective modification without redefining the entire config.

Example of creating a custom config and using it in Python:

```python
custom_cfg_path = "mytraff.cfg"
config = use_config(filename=custom_cfg_path)
options = Extractor(config=config)
```

This approach enables environments to tailor Trafilatura precisely, e.g., lowered download timeouts, altered size thresholds, or user-agent rotation.

---

## Integration of Configuration Parameters within Trafilatura Components

The configuration parameters map to various Trafilatura modules controlling download, extraction, deduplication, and navigation subsystems.

```mermaid
flowchart TD
    cfg["settings.cfg / ConfigParser"] --> cfg_obj["Config Object"]
    
    cfg_obj --> dl["Download Module"]
    dl --> dl_timeout["DOWNLOAD_TIMEOUT"]
    dl --> dl_max_size["MAX_FILE_SIZE"]
    dl --> dl_min_size["MIN_FILE_SIZE"]
    dl --> dl_sleep["SLEEP_TIME"]
    dl --> dl_agents["USER_AGENTS"]
    dl --> dl_cookie["COOKIE"]
    dl --> dl_redirects["MAX_REDIRECTS"]

    cfg_obj --> ext["Extraction Module"]
    ext --> ext_minextracted["MIN_EXTRACTED_SIZE"]
    ext --> ext_minoutput["MIN_OUTPUT_SIZE"]
    ext --> ext_mincommsize["MIN_EXTRACTED_COMM_SIZE"]
    ext --> ext_maxtree["MAX_TREE_SIZE"]
    ext --> ext_timeout["EXTRACTION_TIMEOUT"]
    ext --> ext_extdate["EXTENSIVE_DATE_SEARCH"]

    cfg_obj --> dedup["Deduplication Module"]
    dedup --> dedup_minsize["MIN_DUPLCHECK_SIZE"]
    dedup --> dedup_maxrep["MAX_REPETITIONS"]

    cfg_obj --> nav["Navigation / Crawling Module"]
    nav --> nav_external_urls["EXTERNAL_URLS"]
```

This diagram shows the hierarchical configuration flow from file to components.

Sources: trafilatura/settings.cfg, trafilatura/settings.py, tests/resources/newsettings.cfg

---

# Summary of Key Configuration Options

| Parameter               | Description                                         | Default         | Category    | Location           |
|-------------------------|-----------------------------------------------------|-----------------|-------------|--------------------|
| `DOWNLOAD_TIMEOUT`       | HTTP response timeout (seconds)                     | 30              | Download    | settings.cfg       |
| `MAX_FILE_SIZE`          | Max file size allowed to download (bytes)           | 20000000        | Download    | settings.cfg       |
| `MIN_FILE_SIZE`          | Min file size acceptable (bytes)                     | 10              | Download    | settings.cfg       |
| `SLEEP_TIME`             | Sleep between HTTP requests                          | 5.0             | Download    | settings.cfg       |
| `USER_AGENTS`            | User-agent strings for HTTP requests                 | Empty           | Download    | settings.cfg       |
| `COOKIE`                 | HTTP cookie string                                   | Empty           | Download    | settings.cfg       |
| `MAX_REDIRECTS`          | Maximum HTTP redirects to follow                     | 2               | Download    | settings.cfg       |
| `MIN_EXTRACTED_SIZE`     | Minimum extraction text size (chars)                 | 250             | Extraction  | settings.cfg       |
| `MIN_EXTRACTED_COMM_SIZE`| Minimum size comments extraction (chars)             | 1               | Extraction  | settings.cfg       |
| `MIN_OUTPUT_SIZE`        | Minimum final output size (chars)                    | 1               | Extraction  | settings.cfg       |
| `MIN_OUTPUT_COMM_SIZE`   | Minimum final output comments size                   | 1               | Extraction  | settings.cfg       |
| `MAX_TREE_SIZE`          | Max HTML tree elements before discard (empty=none) | None            | Extraction  | settings.cfg       |
| `EXTRACTION_TIMEOUT`     | Extraction timeout (CLI only)                         | 30              | Extraction  | settings.cfg       |
| `MIN_DUPLCHECK_SIZE`     | Min size for duplicate detection                      | 100             | Deduplication | settings.cfg       |
| `MAX_REPETITIONS`        | Max allowed repetitions in duplicate content         | 2               | Deduplication | settings.cfg       |
| `EXTENSIVE_DATE_SEARCH`  | Enable extended date search in metadata extraction   | on              | Other       | settings.cfg       |
| `EXTERNAL_URLS`          | Include external URLs in sitemaps and feeds          | off             | Other       | settings.cfg       |

---

# References

- [`trafilatura/settings.cfg`](trafilatura/settings.cfg)
- [`trafilatura/settings.py`](trafilatura/settings.py:29-192)
- [Tests resources for config overrides](tests/resources/newsettings.cfg)
- [`use_config()` in `settings.py`](trafilatura/settings.py:30-46)
- [`Extractor` class in `settings.py`](trafilatura/settings.py:69-192)
- Tests demonstrating runtime `Extractor` usage: [tests/unit_tests.py:68-72]()

---

This detailed exposition on Trafilatura's configuration options helps developers and users understand and customize extraction behavior appropriately, ensuring efficient and accurate content retrieval guided by flexible parameters.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [HISTORY.md](HISTORY.md)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [trafilatura/__init__.py](trafilatura/__init__.py)

</details>



## Purpose and Scope

This guide provides an overview for developers working on the trafilatura codebase. It covers high-level information about the development setup, testing framework, continuous integration, and packaging workflows. Detailed technical coverage for testing is available under [Testing and Evaluation](#8.1), while build and release processes are described in [Building and Packaging](#8.2).

The goal is to familiarize contributors with the project's structure, tools, and automation pipelines, to facilitate code contributions, debugging, and maintenance.

---

## Development Environment Setup

### Python Version and Dependency Management

Trafilatura targets modern Python versions from 3.10 through 3.14, with all supported versions defined in the packaging metadata [`pyproject.toml:12-45`](). The project employs PEP 518/621 standards for build configuration and package metadata.

Development dependencies are organized as optional extras in `pyproject.toml`:

- **`dev` group:** includes linters, type checkers, test frameworks, and typing stubs.
- **`all` group:** includes optional runtime dependencies for advanced features like language detection, compression formats, and HTTP clients.

This modular dependency design allows users and developers to tailor installations depending on use cases.

```bash
# install development environment with testing and linting dependencies
pip install -e ".[dev]"

# install all optional dependencies (full feature set)
pip install -e ".[all]"
```

Sources: [`pyproject.toml:12-113`]().

---

## Project Structure and Configuration

### Repository Layout Overview

The codebase organizes core source code under the `trafilatura/` directory, with configurations and data resources alongside. Tests reside in the parallel `tests/` directory, which includes test scripts and resource data (excluding cached files).

The main configuration files impacting developer workflows are:

- `pyproject.toml`: build system, project metadata, dependencies, entry points.
- `MANIFEST.in`: explicit inclusion and exclusion rules for source distributions.
- `.coveragerc`: test coverage tool settings.
- CI workflows under `.github/workflows/`.

```mermaid
graph TB
  Root["Repo Root"]
  Root --> Source["trafilatura/"]
  Root --> Tests["tests/"]
  Root --> Config["Config files"]
  Root --> CI[".github/workflows/"]

  Config --> PyProject["pyproject.toml"]
  Config --> Manifest["MANIFEST.in"]
  Config --> Coverage[".coveragerc"]

  Source --> Core["core.py etc."]
  Source --> Data["data/ (tei_corpus.dtd)"]
  Source --> Settings["settings.cfg"]

  Tests --> TestScripts["*test*.py"]
  Tests --> TestData["resources/"]

  CI --> TestsWorkflow["tests.yml"]
  CI --> CodeQLWorkflow["codeql.yml"]
```

Sources: [`MANIFEST.in:1-14`]( ), [`pyproject.toml:1-113`]( )

---

## Testing Infrastructure

### Test Suite Overview

The test hierarchy is located in the `tests/` directory with pytest as the runner. Test files match `*test*.py` patterns configured in `pyproject.toml`.

Key testing files include:
- Unit and integration tests (e.g., `unit_tests.py`, `cli_tests.py`, `metadata_tests.py`, `xml_tei_tests.py`).
- Benchmark and evaluation scripts (`evaldata.py`, `evaluate.py`, `comparison_small.py`).
- Test data and cached fixtures under resource folders (not distributed).

Running the entire test suite with coverage reporting integrates with CI workflows and ensures code quality:

```bash
pytest --cov=trafilatura --cov-report=term-missing
```

Individual test files or directories can be targeted directly for rapid feedback.

Sources: [`tests/__init__.py`]( ), [`pyproject.toml:115-117`]( ), [`MANIFEST.in:6-10`]( )

---

## Continuous Integration

### GitHub Actions Pipelines

Trafilatura uses GitHub Actions to automate testing, linting, typing, and security analysis:

- **Tests workflow (`tests.yml`)** runs on multiple OSes, Python versions, and environment configurations (minimal or full deps).
- **CodeQL workflow (`codeql.yml`)** performs weekly and on-push static analysis for security vulnerabilities.

The CI pipeline is orchestrated as follows:

```mermaid
flowchart LR
  subgraph "Developer Commit"
    CodeChange["Code Changes"]
    LintCheck["flake8 Linting"]
    TypeCheck["mypy Type Checking"]
    UnitTests["pytest Unit Tests"]
  end
  CodeChange --> LintCheck
  CodeChange --> TypeCheck
  CodeChange --> UnitTests

  subgraph "GitHub Actions"
    Checkout["Checkout Code"]
    SetupPython["Setup Python"]
    InstallDeps["Install Dependencies"]
    RunLint["Run flake8"]
    RunType["Run mypy"]
    RunTests["Run pytest with coverage"]
    UploadCoverage["Upload coverage to Codecov"]
    CodeQL["Security Scan (CodeQL)"]
  end

  LintCheck --> Commit["Git Commit & Push"]
  TypeCheck --> Commit
  UnitTests --> Commit

  Commit --> Checkout
  Checkout --> SetupPython --> InstallDeps
  InstallDeps --> RunLint --> RunType --> RunTests --> UploadCoverage
  Commit --> CodeQL

  RunLint -->|Pass| End1["Proceed"]
  RunType -->|Pass| End1
  RunTests -->|Pass| End1
  CodeQL -->|Pass| End1
```

This multi-step process ensures changes meet quality and security standards before merging.

Sources: [`.github/workflows/tests.yml:1-98`]( ), [`.github/workflows/codeql.yml:1-62`]( )

---

## Build and Packaging

### Packaging Configuration

Trafilatura uses setuptools with a modern `pyproject.toml` build-system and declarative metadata. Key packaging elements include:

- Package data files such as `tei_corpus.dtd` and `settings.cfg` included via `[tool.setuptools.package-data]`.
- Console script entry point defined as `trafilatura = "trafilatura.cli:main"` enabling CLI usage after installation.
- Development, full, evaluation, and documentation optional dependencies configured under `[project.optional-dependencies]`.

### Source Distribution Manifest

`MANIFEST.in` specifies explicit file includes and excludes to create clean source archives:

- Includes code, documentation, configuration, type stubs, and tests (excluding real-world tests and test caches).
- Excludes bytecode and caches.

### Building Distributions

Typical build commands:

```bash
python -m build
```

Creates source tarball (`sdist`) and wheel package (`bdist_wheel`) ready for upload.

### Release Process and Versioning

Maintained in `HISTORY.md`, releases track major changes, fixes, and dependency updates. Versioning is single-sourced from `trafilatura.__version__` per PEP 621 standard in `pyproject.toml`.

Sources: [`pyproject.toml:1-92, 75-83, 81-83`]( ), [`MANIFEST.in:1-14`]( ), [`HISTORY.md:1-186`]( )

---

## Summary Diagrams Mapping Natural Language to Code Entities

### Overview of Developer Toolchain Components

```mermaid
flowchart TD
  Natural["Natural Language Concepts"]
  CodeEntities["Codebase Entities"]
  
  Natural -->|"Testing Framework"| CodeEntities
  Natural -->|Build System| CodeEntities
  Natural -->|CI/CD Pipeline| CodeEntities
  
  %% Testing
  Natural --> UT["Unit Tests"]
  UT --> TFiles["tests/*test*.py"]
  UT --> EvalFramework["evaluate.py / evaldata.py"]
  UT --> BenchmarkData["tests/eval/ and tests/cache/"]

  %% Build
  Natural --> BuildConfig["pyproject.toml"]
  Natural --> Manifest["MANIFEST.in"]
  Natural --> EntryPoint["trafilatura.cli:main"]

  %% CI
  Natural --> CIWorkflows["GitHub Actions workflows"]
  CIWorkflows --> TestsYML[".github/workflows/tests.yml"]
  CIWorkflows --> CodeQLYML[".github/workflows/codeql.yml"]
  
  %% Connect code entities groups
  TFiles -.-> UT
  EvalFramework -.-> UT
  BenchmarkData -.-> UT
  
  BuildConfig -.-> Manifest
  Manifest -.-> EntryPoint
  
  TestsYML -.-> UT
  CodeQLYML -.-> SecurityAnalysis["CodeQL"]
```

---

### Core Developer Workflow from Code to Release

```mermaid
flowchart LR
  DevLocal["Developer Local Environment"]
  VersionControl["Git & GitHub"]
  CI["Continuous Integration"]
  Release["Release & Packaging"]
  
  DevLocal --> Commit["Commit & Push Code"]
  Commit --> VersionControl
  VersionControl --> CI
  CI --> QualityChecks["Linting, Tests, Type Checks, CodeQL"]
  QualityChecks -->|Pass| Merge["Merge Pull Request"]
  Merge --> Release
  Release --> BuildDist["Build Distributions"]
  Release --> Publish["Publish to PyPI / GitHub"]
  
  %% Detail Dev Local
  DevLocal --> Setup["Setup virtualenv & install deps"]
  DevLocal --> Develop["Develop Features & Fixes"]
  DevLocal --> TestLocal["Run local tests (pytest)"]

  Setup --> Develop
  Develop --> TestLocal

  %% links
  BuildDist -.-> pyprojectTOML["pyproject.toml"]
  BuildDist -.-> ManifestIN["MANIFEST.in"]
  Publish -.-> HISTORYMD["HISTORY.md"]
```

Sources: [`pyproject.toml`]( ), [`MANIFEST.in`]( ), [`.github/workflows/tests.yml`]( ), [`.github/workflows/codeql.yml`]( ), [`HISTORY.md`]( )

---

## Further Reading

For detailed, technical deep dives into automated testing and evaluation frameworks, see [Testing and Evaluation](#8.1).

For comprehensive explanations of the packaging setup, dependency management, and CI/CD release pipeline, refer to [Building and Packaging](#8.2).

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [tests/README.rst](tests/README.rst)
- [tests/__init__.py](tests/__init__.py)
- [tests/comparison_small.py](tests/comparison_small.py)
- [tests/deduplication_tests.py](tests/deduplication_tests.py)
- [tests/eval/docs.docker.com.install.html](tests/eval/docs.docker.com.install.html)
- [tests/eval/geeks3d.com.hacklab.html](tests/eval/geeks3d.com.hacklab.html)
- [tests/eval/german.stackexchange.com.ausgeraubt.html](tests/eval/german.stackexchange.com.ausgeraubt.html)
- [tests/eval/github.com.yapapi.html](tests/eval/github.com.yapapi.html)
- [tests/eval/jodel.com.advertising.html](tests/eval/jodel.com.advertising.html)
- [tests/eval/telegraph.co.uk.plumber.html](tests/eval/telegraph.co.uk.plumber.html)
- [tests/eval/thebalance.com.coinbase.html](tests/eval/thebalance.com.coinbase.html)
- [tests/evaldata.json](tests/evaldata.json)
- [tests/evaldata.py](tests/evaldata.py)
- [tests/evaluate.py](tests/evaluate.py)
- [tests/filters_tests.py](tests/filters_tests.py)
- [tests/make_json.py](tests/make_json.py)
- [tests/xml_tei_tests.py](tests/xml_tei_tests.py)

</details>



This page documents the testing infrastructure and evaluation methodologies used in Trafilatura to ensure extraction quality and accuracy. It details the specialized test suites, the evaluation framework for benchmarking, and the deduplication and filtering tests.

## Overview of Testing Approach

Trafilatura uses a multi-layered testing approach to validate its extraction capabilities. The system combines standard unit tests for code logic with an evaluation framework that measures extraction performance (precision and recall) against a gold standard of real-world web pages.

The testing framework is designed to verify that the system correctly extracts main content while excluding navigation elements, advertisements, and other non-content parts.

Sources: [tests/evaldata.py:1-7](), [.coveragerc:1-15](), [tests/README.rst:1-24]()

## Test Suite Structure

The codebase includes several specialized test modules targeting different subsystems:

*   **`unit_tests.py`**: General logic and utility function tests.
*   **`cli_tests.py`**: Tests for the Command Line Interface functionality and argument parsing.
*   **`metadata_tests.py`**: Validates extraction of titles, authors, dates, and other metadata fields.
*   **`xml_tei_tests.py`**: Specifically tests the transformation of extracted content into TEI-compliant XML, including header construction and element nesting. [tests/xml_tei_tests.py:1-18]()
*   **`filters_tests.py`**: Tests for language detection, URL blacklisting, and tree size limits. [tests/filters_tests.py:21-42]()
*   **`deduplication_tests.py`**: Validates SimHash-based document and paragraph deduplication. [tests/deduplication_tests.py:1-17]()

### Code Entity Mapping: Test Components

```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        UT["unit_tests.py"]
        CT["cli_tests.py"]
        FT["filters_tests.py"]
        XT["xml_tei_tests.py"]
        DT["deduplication_tests.py"]
    end

    subgraph "Core Entities Tested"
        EX["trafilatura.extract()"]
        DP["trafilatura.deduplication.Simhash"]
        LF["trafilatura.utils.language_filter()"]
        TX["trafilatura.xml.check_tei()"]
        WH["trafilatura.xml.write_fullheader()"]
    end

    FT --> LF
    XT --> TX
    XT --> WH
    DT --> DP
    UT --> EX
    CT --> EX
```

Sources: [tests/filters_tests.py:11-12](), [tests/xml_tei_tests.py:10-17](), [tests/deduplication_tests.py:10-16]()

## Evaluation Framework

The evaluation framework allows Trafilatura to be benchmarked against other libraries and its own previous versions using a "Gold Standard" dataset.

### Benchmark Datasets
*   **`tests/eval/`**: Contains annotated HTML documents used for precision/recall testing. [tests/README.rst:61-65]()
*   **`tests/cache/`**: Stores additional archived versions of pages to test extraction consistency over time. [tests/README.rst:10-14]()

### Evaluation Scripts
1.  **`evaluate.py`**: A comprehensive benchmarking tool that compares Trafilatura against other libraries like `goose3`, `newspaper3k`, `justext`, and `readability-lxml`. It uses `tqdm` for progress tracking and `pandas` for results reporting. [tests/evaluate.py:12-41]()
2.  **`comparison_small.py`**: A lightweight script for quickly comparing Trafilatura's internal extraction modes (Precision vs. Recall vs. Fallback). [tests/comparison_small.py:1-24]()
3.  **`evaldata.py` / `evaldata.json`**: The core dataset definition containing URLs, associated local files, and "with/without" text snippets for validation. [tests/evaldata.py:1-31](), [tests/evaldata.json:1-13]()

### Precision and Recall Scoring
The evaluation logic uses a snippet-based approach rather than full-string matching to be cost-efficient.
*   **`with` list**: Snippets that *must* appear in the output (Recall). [tests/evaldata.py:5-6]()
*   **`without` list**: Snippets that *must not* appear in the output (Precision). [tests/evaldata.py:6-7]()

Sources: [tests/README.rst:31-57](), [tests/comparison_small.py:183-209](), [tests/evaldata.py:1-15]()

## Specialized Test Implementations

### XML and TEI Validation
The `xml_tei_tests.py` module ensures that the TEI output is structurally sound. It tests:
*   **Header Construction**: `write_fullheader()` is tested to ensure metadata like `sitename` or `hostname` is correctly mapped to the `<publisher>` tag in the TEI header. [tests/xml_tei_tests.py:48-60]()
*   **Structure Cleaning**: `check_tei()` is tested for its ability to handle unwanted siblings of `<div>` and nested elements. [tests/xml_tei_tests.py:110-120]()
*   **Text Handling**: `_handle_unwanted_tails()` ensures that tail text from elements is correctly merged into parent nodes during conversion. [tests/xml_tei_tests.py:20-33]()

Sources: [tests/xml_tei_tests.py:48-110]()

### Deduplication and Hashing
Tests in `deduplication_tests.py` verify the SimHash implementation:
*   **Fingerprinting**: `content_fingerprint()` is tested against Latin, Chinese, and mixed-language strings to ensure stable hash generation. [tests/deduplication_tests.py:38-55]()
*   **LRU Cache**: `LRUCache` and `duplicate_test()` are validated to ensure that identical paragraphs are flagged as duplicates across multiple extraction calls. [tests/deduplication_tests.py:90-113]()
*   **Token Sampling**: `sample_tokens()` and its fallback for non-Latin scripts are tested to ensure hashes are generated correctly regardless of the script. [tests/deduplication_tests.py:168-175]()

Sources: [tests/deduplication_tests.py:15-16](), [tests/deduplication_tests.py:38-126]()

### Language and Content Filtering
The `filters_tests.py` module validates:
*   **Language Detection**: Uses `language_filter()` to ensure content matches the `target_language`. [tests/filters_tests.py:21-34]()
*   **HTML Lang Attribute**: `check_html_lang()` is tested for its ability to parse `lang` attributes and `og:locale` meta tags. [tests/filters_tests.py:109-149]()
*   **Tree Size Limits**: Validates that the `max_tree_size` configuration correctly halts extraction on overly complex or malicious HTML trees. [tests/filters_tests.py:43-66]()

Sources: [tests/filters_tests.py:11-12](), [tests/filters_tests.py:21-66]()

## Data Flow: Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Data Sources"
        ED["evaldata.py (EVAL_PAGES)"]
        HTML["tests/eval/*.html"]
    end

    subgraph "Execution (evaluate.py / comparison_small.py)"
        LD["load_document_string()"]
        EX["trafilatura.extract()"]
        BS["trafilatura.baseline()"]
    end

    subgraph "Metrics Calculation"
        V_WITH["Verify 'with' snippets (Recall)"]
        V_WITHOUT["Verify 'without' snippets (Precision)"]
        SC["Scoring & Comparison"]
    end

    ED --> LD
    HTML --> LD
    LD --> EX
    LD --> BS
    EX --> V_WITH
    EX --> V_WITHOUT
    BS --> V_WITH
    BS --> V_WITHOUT
    V_WITH --> SC
    V_WITHOUT --> SC
```

Sources: [tests/comparison_small.py:68-91](), [tests/comparison_small.py:161-209](), [tests/evaluate.py:107-158]()

## Running Tests and Coverage

### Pytest Execution
The test suite is designed to be run with `pytest`. To run the full suite:
```bash
pytest
```

### Coverage Configuration
Coverage is managed via `.coveragerc`, which excludes the `tests/` directory and `setup.py` from the report to focus on core library logic. It also ignores lines marked with `pragma: no cover` and common `ImportError` blocks.

Sources: [.coveragerc:1-15]()

### Performance Benchmarking
To run the comparative evaluation against other libraries:
1.  Install evaluation dependencies: `pip install -e ".[eval]"`
2.  Run the evaluation script: `python3 tests/evaluate.py --small` (for Trafilatura components) or `--all` (for all supported libraries).

Sources: [tests/README.rst:31-53]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [HISTORY.md](HISTORY.md)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [trafilatura/__init__.py](trafilatura/__init__.py)

</details>



This document covers the process of building, packaging, and distributing the Trafilatura library. It explains the package structure, version management, dependency configuration, and the CI/CD pipelines used to ensure code quality and security.

## Package Structure

Trafilatura uses modern Python packaging based on the PyPA standards. The project structure follows a common layout with package metadata in the project root and implementation code in the `trafilatura` directory.

### Key Packaging Files

| File | Purpose |
|------|---------|
| `pyproject.toml` | Main package configuration file defining metadata, dependencies, and build settings [pyproject.toml:1-160](). |
| `MANIFEST.in` | Controls which files are included in source distributions [MANIFEST.in:1-14](). |
| `trafilatura/__init__.py` | Defines the package version and public API [trafilatura/__init__.py:6-33](). |
| `HISTORY.md` | Contains the changelog for tracking version changes [HISTORY.md:1-45](). |
| `.readthedocs.yaml` | Configuration for automated documentation builds [.readthedocs.yaml:1-39](). |

Sources: [pyproject.toml:1-160](), [MANIFEST.in:1-14](), [trafilatura/__init__.py:6-33](), [HISTORY.md:1-45](), [.readthedocs.yaml:1-39]()

## Version Management

Trafilatura follows semantic versioning with version numbers defined in a single location.

### Version Synchronization Diagram
```mermaid
flowchart TD
    A["trafilatura/__init__.py<br>__version__ = '2.1.0'"] -- "Source of Truth" --> B["pyproject.toml<br>dynamic = ['version']"]
    B -- "attr lookup" --> C["setuptools.build_meta"]
    C --> D["PyPI Distribution<br>trafilatura-2.1.0.tar.gz"]
    A --> E["Runtime Version Check<br>trafilatura.__version__"]
```

The version number is defined in `trafilatura/__init__.py` [trafilatura/__init__.py:10-10]() and imported dynamically by the build system. The `pyproject.toml` file references this version using setuptools' dynamic attribute system [pyproject.toml:71-72]().

Sources: [trafilatura/__init__.py:10-10](), [pyproject.toml:11-11](), [pyproject.toml:71-72]()

## Dependency Management

Trafilatura manages dependencies to balance functionality and installation footprint. It supports a "minimal" core and various "extras" for specific use cases.

### Core Dependencies
The core dependencies required for basic extraction are specified in the `dependencies` section [pyproject.toml:56-64]():
* `certifi`, `charset_normalizer >= 3.4.0`
* `courlan >= 1.4.0`
* `htmldate >= 1.10.0`
* `justext >= 3.0.2`
* `lxml >= 6.1.1`
* `urllib3 >= 1.26, < 3`

### Optional Extras
Trafilatura defines several optional dependency groups in `[project.optional-dependencies]` [pyproject.toml:91-135]():

| Extra | Purpose | Key Packages |
|-------|---------|--------------|
| `all` | Enhanced speed and formats | `brotli`, `faust-cchardet`, `py3langid`, `pycurl`, `zstandard` |
| `dev` | Development & Linting | `ruff`, `mypy`, `pytest`, `pytest-cov` |
| `eval` | Benchmarking | `pandas`, `beautifulsoup4`, `newspaper3k`, `readability-lxml` |
| `docs` | Documentation building | `sphinx`, `pydata-sphinx-theme` |

Sources: [pyproject.toml:56-64](), [pyproject.toml:91-135]()

## Build System and Entry Points

The build system is configured via `pyproject.toml` using `setuptools >= 61.0` [pyproject.toml:2-4](). 

### CLI Entry Point
The command-line interface is defined as a script entry point. When `trafilatura` is installed, the environment maps the command to the `main()` function in the `cli.py` module.

```toml
[project.scripts]
trafilatura = "trafilatura.cli:main"
```

Sources: [pyproject.toml:81-82]()

## CI/CD Pipeline (GitHub Actions)

Trafilatura uses GitHub Actions for continuous integration, covering linting, type checking, and cross-platform testing.

### Test Workflow (tests.yml)
The `tests.yml` workflow executes on every push and pull request to the `master` branch [.github/workflows/tests.yml:6-10]().

* **Matrix Strategy**: Tests are run on `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/tests.yml:15-30]().
* **Python Versions**: Currently tested against `3.10`, `3.12`, `3.13`, and `3.14` [.github/workflows/tests.yml:21-32]().
* **Dependency States**: The workflow tests both `MINIMAL` (core only) and full dependency sets [.github/workflows/tests.yml:22-24]().
* **Steps**:
    1. **Linting**: Uses `ruff` for formatting and code quality [.github/workflows/tests.yml:55-59]().
    2. **Type Checking**: Uses `mypy` for static analysis [.github/workflows/tests.yml:72-75]().
    3. **Testing**: Executes `pytest` with coverage reporting [.github/workflows/tests.yml:77-79]().
    4. **Coverage**: Uploads results to Codecov [.github/workflows/tests.yml:89-98]().

### Security Workflow (codeql.yml)
The `codeql.yml` workflow performs static analysis to identify vulnerabilities [.github/workflows/codeql.yml:1-62](). It runs on a schedule and on changes to the `master` branch.

Sources: [.github/workflows/tests.yml:1-98](), [.github/workflows/codeql.yml:1-62]()

## Distribution and Release Process

The distribution process is guided by the requirements in `MANIFEST.in`, which ensures that non-code assets like `tei_corpus.dtd` and `settings.cfg` are included in the final package [.github/workflows/tests.yml:75-79]().

### Code Entity to System Mapping
This diagram maps the high-level packaging concepts to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Packaging System"
        BP["Build Process"]
        DM["Dependency Management"]
        EP["Entry Point"]
        VS["Version Sync"]
    end

    subgraph "Code Entities"
        PYP["pyproject.toml"]
        MIN["MANIFEST.in"]
        INIT["trafilatura/__init__.py"]
        CLI["trafilatura.cli:main"]
        CFG["trafilatura/settings.cfg"]
    end

    BP --- PYP
    BP --- MIN
    DM --- PYP
    DM --- CFG
    EP --- CLI
    VS --- INIT
    INIT --- PYP
```

### Release Documentation
Releases are documented in `HISTORY.md`. This file tracks breaking changes, bug fixes, and maintenance updates. For example, version `2.0.0` introduced breaking changes such as deprecating Python 3.6/3.7 and migrating to `pyproject.toml` [HISTORY.md:45-80](). Version `2.1.0` focused on performance optimizations via XSLT and dependency updates [HISTORY.md:4-43]().

Sources: [MANIFEST.in:1-5](), [pyproject.toml:75-79](), [HISTORY.md:4-80](), [trafilatura/__init__.py:10-10]()

---

# Page: Tutorials and Use Cases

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

# Page: Web Corpus Gathering

# Web Corpus Gathering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/corpus-data.rst](docs/corpus-data.rst)
- [docs/crawls.rst](docs/crawls.rst)
- [docs/deduplication.rst](docs/deduplication.rst)
- [docs/docs_tests.py](docs/docs_tests.py)
- [docs/downloads.rst](docs/downloads.rst)
- [docs/sources.rst](docs/sources.rst)
- [docs/tests.rst](docs/tests.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [docs/tutorial-dwds.rst](docs/tutorial-dwds.rst)
- [docs/tutorial-epsilla.rst](docs/tutorial-epsilla.rst)
- [docs/tutorial0.rst](docs/tutorial0.rst)
- [docs/tutorial1.rst](docs/tutorial1.rst)
- [docs/tutorial2.rst](docs/tutorial2.rst)
- [docs/url-management.rst](docs/url-management.rst)
- [docs/usage-api.rst](docs/usage-api.rst)
- [docs/usage-gui.rst](docs/usage-gui.rst)
- [docs/usage.rst](docs/usage.rst)

</details>



## Purpose and Scope

This page provides a practical tutorial on gathering web corpora using Trafilatura. A web corpus is a structured collection of text documents gathered from the web for linguistic analysis, natural language processing, or other research purposes [docs/sources.rst:14-20](). This tutorial covers the complete workflow from URL discovery through final text extraction and storage [docs/tutorial0.rst:1-111]().

Trafilatura is designed as a modular tool that requires no database, making it ideal for creating text databases for research purposes [README.md:25-31](). It strikes a balance between limiting noise (precision) and including all valid parts (recall) [README.md:37-39]().

**Sources:** [docs/tutorial0.rst:1-111](), [README.md:23-45](), [docs/sources.rst:14-20]()

---

## Complete Corpus Gathering Workflow

The corpus gathering process consists of four main stages: URL discovery, URL filtering and management, batch download and extraction, and output organization [docs/tutorial0.rst:35-163]().

### Natural Language to Code Entity Mapping: Discovery and Processing

The following diagram maps high-level corpus gathering concepts to the specific code entities in the Trafilatura package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Discovery["URL Discovery"]
        Filtering["Link Filtering"]
        Downloading["Parallel Downloading"]
        Extraction["Text Extraction"]
    end

    subgraph "Code Entity Space"
        Discovery --> DiscoveryFuncs["trafilatura.sitemaps.sitemap_search()<br/>trafilatura.feeds.find_feed_urls()<br/>trafilatura.spider.focused_crawler()"]
        Filtering --> FilterLib["courlan.check_url()<br/>courlan.clean_url()"]
        Downloading --> DownloadLogic["trafilatura.downloads.load_download_buffer()<br/>trafilatura.downloads.buffered_downloads()"]
        Extraction --> ExtractCore["trafilatura.core.extract()<br/>trafilatura.core.bare_extraction()"]
    end

    DiscoveryFuncs -.->|Produces| URLList["List[str] / UrlStore"]
    URLList -.->|Input to| FilterLib
    FilterLib -.->|Populates| UrlStoreObj["trafilatura.downloads.add_to_compressed_dict()"]
    UrlStoreObj -.->|Orchestrates| DownloadLogic
    DownloadLogic -.->|Feeds| ExtractCore
```

**Figure 1: Mapping Research Concepts to Code Entities**

**Sources:** [docs/tutorial0.rst:35-217](), [trafilatura/downloads.py:377-618](), [trafilatura/core.py:100-226](), [trafilatura/spider.py:238-334]()

---

## URL Discovery Methods

Trafilatura supports three primary ways to gather links within a website: Sitemaps, Web feeds, and Web crawling [docs/tutorial0.rst:39-44]().

### Discovery Method Comparison

| Method | Speed | Coverage | Use Case | Implementation |
|--------|-------|----------|----------|----------|
| **Sitemaps** | Fast | High | Structured sites | `sitemaps.sitemap_search()` [trafilatura/sitemaps.py:196-245]() |
| **Feeds** | Fast | Recent | News/Blogs | `feeds.find_feed_urls()` [trafilatura/feeds.py:102-160]() |
| **Crawling** | Slow | Variable | Exploration | `spider.focused_crawler()` [trafilatura/spider.py:238-334]() |

**Sources:** [docs/tutorial0.rst:35-112](), [docs/crawls.rst:18-99]()

### Sitemap Discovery

Sitemaps are XML files listing whitelisted URLs for a site [docs/tutorial0.rst:53-59](). Trafilatura includes support for multilingual sitemaps [docs/tutorial0.rst:49-51]().

**Command-line usage:**
```bash
# List URLs from sitemaps
$ trafilatura --sitemap "https://www.example.org/" --list > urls.txt
```

**Python usage:**
```python
from trafilatura.sitemaps import sitemap_search
# Discover URLs from sitemaps with language filter
urls = sitemap_search("https://www.example.org/", target_lang="en")
```

**Sources:** [docs/tutorial0.rst:53-61](), [trafilatura/sitemaps.py:196-245]()

### Feed Discovery

Trafilatura supports XML-based feeds (Atom and RSS) [docs/tutorial0.rst:66-71](). It can discover feed links straight from a homepage using heuristics [docs/tutorial0.rst:85-88]().

**Command-line usage:**
```bash
# Search for feed links and list URLs
$ trafilatura --feed "https://www.dwds.de/" --list
```

**Sources:** [docs/tutorial0.rst:63-71](), [trafilatura/feeds.py:102-160]()

### Focused Crawling and Explore Mode

Focused crawling explores internal links by hopping from page to page [docs/tutorial0.rst:108-111](). The `--explore` mode combines sitemap discovery and crawling [docs/crawls.rst:120-123]().

```mermaid
graph TB
    subgraph "trafilatura.spider"
        Crawl["focused_crawler()"]
        NavCheck["is_still_navigation()"]
        LinkProc["process_links()"]
    end

    Start["Seed URL"] --> Crawl
    Crawl --> LinkProc
    LinkProc --> Filter["courlan filtering"]
    Filter --> NavCheck
    NavCheck -- "Has more nav pages" --> Crawl
    NavCheck -- "Limit reached" --> Done["to_visit, known_links"]
```

**Figure 2: Focused Crawler Flow in spider.py**

**Sources:** [docs/crawls.rst:56-111](), [trafilatura/spider.py:238-334]()

---

## URL Filtering and Management

Filtering is essential to remove unwanted content (PDFs, images) and make extraction more efficient [docs/tutorial0.rst:126-129]().

### Filtering with courlan and Unix Pipelines

The `courlan` package is installed with Trafilatura and handles URL normalization and adequacy checks [docs/tutorial0.rst:126-133]().

**Command-line pipeline example:**
```bash
# Filter for German, strict mode, and shuffle for random sampling
$ courlan --language de --strict --inputfile raw.txt --outputfile - | shuf > filtered.txt
```

**Unix Utility Integration:**
* `grep`: Filter patterns (e.g., `grep "/article/"`) [docs/tutorial0.rst:155-159]().
* `sort | uniq`: Deduplicate [docs/tutorial1.rst:73-76]().
* `shuf`: Randomize URL order for unbiased sampling [docs/tutorial0.rst:155-159]().

**Sources:** [docs/tutorial0.rst:116-163](), [docs/tutorial-dwds.rst:109-114]()

---

## Batch Processing Pipeline

Trafilatura uses domain-aware throttling and parallel threads for efficient batch processing [docs/downloads.rst:66-76]().

### Parallel Processing Architecture

```mermaid
graph LR
    Input["-i list.txt"] --> Store["add_to_compressed_dict()"]
    Store --> Buffer["load_download_buffer()"]
    Buffer --> Threads["buffered_downloads()"]
    
    subgraph "Per Thread"
        Fetch["fetch_url()"]
        Extract["extract()"]
    end
    
    Threads --> Fetch
    Fetch --> Extract
    Extract --> Output["-o output_dir/"]
```

**Figure 3: CLI Parallel Processing Pipeline**

**Sources:** [docs/downloads.rst:77-98](), [trafilatura/downloads.py:435-618]()

### Batch CLI Flags

* `-i, --input-file`: List of URLs to process [docs/tutorial1.rst:32-34]().
* `-o, --output-dir`: Directory for extracted files [docs/tutorial1.rst:32-34]().
* `--backup-dir`: Save a copy of raw HTML for archival [docs/downloads.rst:130-132]().
* `--precision / --recall`: Adjust the extraction tradeoff [docs/troubleshooting.rst:21-23]().

**Example:**
```bash
$ trafilatura -i list.txt -o txtfiles/ --backup-dir htmlbackup/
```

**Sources:** [docs/downloads.rst:123-132](), [docs/tutorial1.rst:44-48]()

---

## Case Study: DWDS Corpus Reproduction

The `Digitales Wörterbuch der deutschen Sprache` (DWDS) provides a model for using Trafilatura to replicate or build custom web corpora [docs/tutorial-dwds.rst:10-17]().

1. **Export Sources**: Obtain URLs from search results [docs/tutorial-dwds.rst:28-32]().
2. **Filter**: Use `courlan` to ensure text quality and language relevance [docs/tutorial-dwds.rst:111-114]().
3. **Download & Archive**: Use `--backup-dir` to store raw HTML for reproducibility [docs/tutorial-dwds.rst:115-118]().
4. **Tokenize**: Process extracted text with tools like `SoMaJo` for frequency analysis [docs/tutorial1.rst:17-20]().

**Sources:** [docs/tutorial-dwds.rst:1-122](), [docs/tutorial1.rst:57-71]()

---

# Page: Text Extraction Examples

# Text Extraction Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Trafilatura_Overview.ipynb](docs/Trafilatura_Overview.ipynb)
- [docs/conf.py](docs/conf.py)
- [docs/corpus-data.rst](docs/corpus-data.rst)
- [docs/deduplication.rst](docs/deduplication.rst)
- [docs/sources.rst](docs/sources.rst)
- [docs/tutorial-dwds.rst](docs/tutorial-dwds.rst)
- [docs/tutorial-epsilla.rst](docs/tutorial-epsilla.rst)
- [docs/tutorial0.rst](docs/tutorial0.rst)
- [docs/tutorial1.rst](docs/tutorial1.rst)
- [docs/tutorial2.rst](docs/tutorial2.rst)
- [docs/usage-api.rst](docs/usage-api.rst)
- [docs/usage-gui.rst](docs/usage-gui.rst)
- [docs/usage.rst](docs/usage.rst)

</details>



This document provides practical examples of text extraction workflows using Trafilatura. It demonstrates common extraction patterns, output format processing, text analysis pipelines, and integration scenarios with real code examples.

For information about gathering web corpora and URL discovery strategies, see [9.1 Web Corpus Gathering](). For configuration options and advanced extraction settings, see [7.3 Configuration Options]().

## Basic Extraction Workflows

### Single URL Extraction

The most straightforward extraction pattern uses `fetch_url()` to download content and `extract()` to process it:

```python
from trafilatura import fetch_url, extract

# Download and extract in one workflow
downloaded = fetch_url('https://example.org')
text = extract(downloaded)
```

The `extract()` function in [trafilatura/core.py:100-184]() serves as the primary entry point, accepting multiple parameters to control extraction behavior. The function returns plain text by default but supports multiple output formats through the `output_format` parameter.

### HTML to Text Conversion

For extracting all visible text without filtering, use the `html2txt()` function:

```python
from trafilatura import fetch_url, html2txt

downloaded = fetch_url('https://example.org')
# Extract all visible text including navigation, footers, etc.
full_text = html2txt(downloaded)
```

The `html2txt()` function in [trafilatura/core.py:47-62]() provides a simpler extraction method that converts HTML to text without applying content quality filters. This is useful when maximum recall is needed.

### Metadata Extraction

The `extract_metadata()` function extracts structured information about web pages:

```python
from trafilatura import fetch_url, extract_metadata

downloaded = fetch_url('https://example.org')
metadata = extract_metadata(downloaded)

# Access metadata fields
print(metadata.title)
print(metadata.author)
print(metadata.date)
print(metadata.sitename)
```

The metadata extraction pipeline in [trafilatura/metadata.py:364-502]() combines multiple sources including HTML meta tags, OpenGraph properties, JSON-LD structured data, and heuristics based on page structure.

**Extraction Workflow Diagram**

```mermaid
graph LR
    URL["URL String"] --> fetch_url["fetch_url()"]
    fetch_url --> HTML["HTML String"]
    LocalFile["Local HTML File"] --> HTML
    
    HTML --> extract["extract()"]
    HTML --> html2txt["html2txt()"]
    HTML --> extract_metadata["extract_metadata()"]
    
    extract --> Options{"output_format"}
    Options --> TXT["Plain Text"]
    Options --> XML["XML Output"]
    Options --> JSON["JSON Output"]
    Options --> TEI["TEI-XML Output"]
    Options --> MD["Markdown Output"]
    
    html2txt --> AllText["All Visible Text"]
    extract_metadata --> MetaObj["Document Object"]
    
    MetaObj --> Title["title"]
    MetaObj --> Author["author"]
    MetaObj --> Date["date"]
    MetaObj --> Site["sitename"]
```

Sources: [trafilatura/core.py:47-184](), [trafilatura/metadata.py:364-502](), [docs/quickstart.rst:14-91]()

## Output Format Examples

### XML and TEI Output

XML output preserves document structure including paragraphs, headings, lists, and quotes:

```python
from trafilatura import extract

# Basic XML output
xml_result = extract(downloaded, output_format='xml')

# XML with all metadata fields
xml_with_meta = extract(
    downloaded,
    output_format='xml',
    with_metadata=True,
    url='https://example.org'
)

# TEI-XML output (Text Encoding Initiative standard)
tei_result = extract(downloaded, output_format='xmltei')

# TEI with validation
tei_valid = extract(
    downloaded,
    output_format='xmltei',
    tei_validation=True
)
```

The XML building process occurs in [trafilatura/xml.py:30-169]() using the `build_xml_output()` function, which constructs an XML tree with separate `<main>` and `<comments>` sections. TEI output follows the same structure but uses TEI-compliant element names.

### JSON Output

JSON format provides structured data suitable for APIs and data processing:

```python
# JSON output with metadata
json_result = extract(
    downloaded,
    output_format='json',
    with_metadata=True
)
```

The `build_json_output()` function in [trafilatura/xml.py:286-318]() converts the XML representation to JSON format, preserving document structure and metadata.

### CSV Output

CSV format is useful for batch processing and data analysis:

```python
# CSV output (tab-separated)
csv_result = extract(downloaded, output_format='csv')
```

The CSV conversion in [trafilatura/xml.py:246-283]() uses `xmltocsv()` to flatten the XML tree into tab-separated fields.

**Output Format Decision Tree**

```mermaid
graph TD
    Start["extract() Function"] --> CheckFormat{"output_format Parameter"}
    
    CheckFormat -->|"txt" or None| PlainText["Return Plain Text"]
    CheckFormat -->|"xml"| XMLBuild["build_xml_output()"]
    CheckFormat -->|"xmltei"| TEIBuild["build_tei_output()"]
    CheckFormat -->|"json"| JSONBuild["build_json_output()"]
    CheckFormat -->|"csv"| CSVBuild["xmltocsv()"]
    CheckFormat -->|"markdown"| MDBuild["Export to Markdown"]
    
    XMLBuild --> XMLTree["XML Tree"]
    TEIBuild --> TEIValidate{"tei_validation=True?"}
    TEIValidate -->|Yes| ValidateTEI["validate_tei()"]
    TEIValidate -->|No| TEITree["TEI-XML Tree"]
    ValidateTEI --> TEITree
    
    XMLTree --> Serialize["Serialize to String"]
    TEITree --> Serialize
    JSONBuild --> JSONStr["JSON String"]
    CSVBuild --> CSVStr["CSV String"]
    MDBuild --> MDStr["Markdown String"]
    
    Serialize --> Return["Return Result"]
    JSONStr --> Return
    CSVStr --> Return
    MDStr --> Return
    PlainText --> Return
```

Sources: [trafilatura/xml.py:30-318](), [trafilatura/core.py:100-184](), [docs/tutorial2.rst:14-31]()

## Text Processing and Analysis

### Tokenization Pipeline with SoMaJo

Tokenization breaks text into words and sentences for linguistic analysis. The SoMaJo tokenizer is recommended for German and English.

```bash
# Extract text from multiple files
trafilatura -i urls.txt -o txtfiles/

# Concatenate all extracted text
cat txtfiles/*.txt > txtfiles/all.txt

# Tokenize using SoMaJo
somajo-tokenizer txtfiles/all.txt > tokens.txt
```

For XML input, SoMaJo can handle the structure directly:
```bash
# Tokenize XML files
somajo-tokenizer --xml xmlfiles/filename.xml
```

### Frequency and N-gram Analysis

After tokenization, compute word frequencies or n-grams using standard Unix utilities:

```bash
# Filter punctuation, convert to lowercase, and show top 20
cat tokens.txt | sed -e "s/[[:punct:]]//g" -e "/^$/d" -e "s/.*/\L\0/" | sort | uniq -c | sort -nrk1 | head -20

# Extract word bigrams
cat tokens-filtered.txt | tr "\n" " " | awk '{for (i=1; i<NF; i++) print $i, $(i+1)}' | sort | uniq -c | sort -nrk1 | head -20
```

Sources: [docs/tutorial1.rst:52-116]()

## TEI Validation Workflow

Trafilatura can produce and validate XML documents according to the TEI guidelines to ensure data integrity.

```python
from trafilatura.xml import validate_tei
from lxml import etree

# Validate an existing tree
mytree = etree.parse('document.xml')
is_valid = validate_tei(mytree)
```

The validation process in [trafilatura/xml.py:174-199]() uses the TEI RelaxNG schema. If `tei_validation=True` is passed to `extract()`, the process is triggered automatically during serialization [docs/tutorial2.rst:20-32]().

Sources: [trafilatura/xml.py:174-199](), [docs/tutorial2.rst:5-62]()

## DWDS Corpus Reproduction

The Digitales Wörterbuch der deutschen Sprache (DWDS) provides a tutorial for reproducing its web corpora.

1.  **Export URLs**: Use DWDS export functions to get TSV/CSV lists of URLs [docs/tutorial-dwds.rst:28-68]().
2.  **Filter Links**: Use `courlan` to filter for language and quality [docs/tutorial-dwds.rst:111-114]().
3.  **Batch Extraction**:
    ```bash
    trafilatura --input-file linkliste.txt --output-dir ausgabe/ --backup-dir html-quellen/
    ```

Sources: [docs/tutorial-dwds.rst:13-118]()

## Integration Scenarios

### R Integration via Reticulate

The `reticulate` package allows R users to access Trafilatura's Python API:

```r
library(reticulate)
trafilatura <- import("trafilatura")
downloaded <- trafilatura$fetch_url("https://example.org")
text <- trafilatura$extract(downloaded)
```

Sources: [docs/usage-r.rst:72-162]()

### Vector Database Integration (Epsilla)

For AI applications, extracted text can be embedded and stored in a vector database like Epsilla:

```python
from trafilatura import fetch_url, extract
from pyepsilla import vectordb

# 1. Extract
content = extract(fetch_url('https://example.org'))

# 2. Embed (using langchain/sentence_transformers)
# ... embedding logic ...

# 3. Store in Epsilla
client.insert(table_name="Trafilatura", records=[{"ID": 1, "Doc": content, "Embedding": vector}])
```

Sources: [docs/tutorial-epsilla.rst:60-130]()

## Advanced Configuration

The `Extractor` class in [trafilatura/settings.py:15-128]() provides fine-grained control:

```python
from trafilatura.settings import Extractor
options = Extractor()
options.include_comments = True
options.dedup = True
options.target_language = 'en'
```

**System Mapping: Natural Language to Code Entity**

```mermaid
graph TD
    subgraph "Natural Language Space"
        DUPE["Deduplication"]
        LANG["Language Filtering"]
        META["Metadata Extraction"]
        VAL["TEI Validation"]
    end

    subgraph "Code Entity Space"
        DUPE_F["trafilatura.deduplication.duplicate_test()"]
        LANG_F["trafilatura.filters.language_filter()"]
        META_F["trafilatura.metadata.extract_metadata()"]
        VAL_F["trafilatura.xml.validate_tei()"]
        SETTINGS["trafilatura.settings.Extractor"]
    end

    DUPE --- DUPE_F
    LANG --- LANG_F
    META --- META_F
    VAL --- VAL_F
    SETTINGS -.-> DUPE_F
    SETTINGS -.-> LANG_F
```

Sources: [trafilatura/settings.py:15-128](), [trafilatura/deduplication.py:45-55](), [trafilatura/metadata.py:364-370](), [trafilatura/xml.py:174-180]()

---

# Page: Glossary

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