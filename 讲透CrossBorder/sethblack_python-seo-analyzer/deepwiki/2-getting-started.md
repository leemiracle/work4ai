<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of how to begin using the Python SEO Analyzer tool for website analysis. It covers the basic installation, usage patterns, and configuration options to get you analyzing websites quickly.

The Python SEO Analyzer offers both traditional technical SEO analysis and AI-enhanced optimization features. For detailed installation instructions, see [Installation](#2.1). For specific Docker setup, see [Docker Usage](#2.3). For comprehensive API documentation, see [Python API](#4.1) and [Command Line Interface](#4.2).

## Overview of Usage Patterns

The tool provides three main interfaces for conducting SEO analysis:

| Interface | Entry Point | Use Case |
|-----------|-------------|----------|
| Command Line | `python-seo-analyzer` | Quick analysis, automation, CI/CD |
| Python API | `pyseoanalyzer.analyze()` | Integration into Python applications |
| Docker | `sethblack/python-seo-analyzer` | Containerized deployment, isolation |

### Entry Points and Code Mapping

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["python-seo-analyzer command"]
        API["analyze() function"]
        Docker["Docker container"]
    end
    
    subgraph "Code Entry Points"
        MainModule["pyseoanalyzer.__main__.main()"]
        AnalyzeFunc["pyseoanalyzer.analyze()"]
        DockerEntry["ENTRYPOINT in Dockerfile"]
    end
    
    subgraph "Core Processing"
        Website["website.py: Website class"]
        Page["page.py: Page class"] 
        LLM["llm_analyst.py: LLMSEOEnhancer"]
        Analyzer["analyzer.py: analysis functions"]
    end
    
    CLI --> MainModule
    API --> AnalyzeFunc
    Docker --> DockerEntry
    
    MainModule --> AnalyzeFunc
    DockerEntry --> MainModule
    
    AnalyzeFunc --> Website
    AnalyzeFunc --> LLM
    Website --> Page
    Website --> Analyzer
```

Sources: [README.md:92-165](), [pyproject.toml:52-53]()

## Basic Workflow

The analysis process follows a consistent pattern regardless of the interface used:

### Analysis Flow from Input to Output

```mermaid
flowchart LR
    Input["Website URL + Options"] --> Discovery["URL Discovery"]
    Discovery --> Crawl["Website Crawling"] 
    Crawl --> Extract["Content Extraction"]
    Extract --> Analysis["SEO Analysis"]
    
    subgraph "Optional AI Enhancement"
        AIKey["ANTHROPIC_API_KEY"] --> LLMAnalysis["LLM Analysis"]
        Analysis --> LLMAnalysis
    end
    
    Analysis --> Format{"Output Format"}
    LLMAnalysis --> Format
    
    Format -->|"--output-format json"| JSON["JSON Results"]
    Format -->|"--output-format html"| HTML["HTML Report"]
    
    subgraph "Code Components"
        Discovery --> WebsiteClass["Website.get_all_pages()"]
        Crawl --> PageClass["Page.__init__()"]
        Extract --> PageExtract["Page.word_count()"]
        Analysis --> AnalyzerMod["analyzer.py functions"]
        LLMAnalysis --> EnhancerClass["LLMSEOEnhancer.analyze()"]
    end
```

Sources: [README.md:113-124](), [README.md:151-154]()

## Quick Start Examples

### Command Line Usage

The simplest way to analyze a website:

```bash
python-seo-analyzer http://example.com/
```

With AI analysis enabled:

```bash
ANTHROPIC_API_KEY="your_key" python-seo-analyzer http://example.com/ --run-llm-analysis
```

Generate HTML report instead of JSON:

```bash
python-seo-analyzer http://example.com/ --output-format html
```

### Python API Usage

Basic analysis in Python code:

```python
from pyseoanalyzer import analyze

# Basic analysis
output = analyze("http://example.com/")
print(output)

# With additional options
output = analyze(
    "http://example.com/",
    sitemap="path/to/sitemap.xml",
    analyze_headings=True,
    follow_links=False
)
```

### Docker Usage

Pull and run the pre-built image:

```bash
# Basic analysis
docker run --rm sethblack/python-seo-analyzer http://example.com/

# With AI analysis
docker run --rm -e ANTHROPIC_API_KEY="your_key" \
  sethblack/python-seo-analyzer http://example.com/ --run-llm-analysis
```

Sources: [README.md:97-111](), [README.md:118-124](), [README.md:33-47]()

## Configuration Requirements

### Core Dependencies

The tool requires Python 3.8+ and installs these key dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `beautifulsoup4` | HTML parsing | 4.13.3 |
| `trafilatura` | Content extraction | 2.0.0 |
| `lxml` | XML processing | 5.3.1 |
| `urllib3` | HTTP client | 2.5.0 |
| `Jinja2` | HTML report templating | 3.1.6 |

### AI Enhancement Dependencies

For AI-powered analysis features:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `langchain` | LLM framework | 0.3.22 |
| `langchain-anthropic` | Anthropic integration | 0.3.10 |
| `python-dotenv` | Environment configuration | 1.1.0 |

### Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `ANTHROPIC_API_KEY` | For AI features | Anthropic Claude API authentication |

Sources: [requirements.txt:1-12](), [pyproject.toml:11-22](), [README.md:154]()

## Installation Methods

### Package Installation

Install from PyPI:

```bash
pip install pyseoanalyzer
```

This installs the package and creates the `python-seo-analyzer` command.

### Docker Installation

Use the pre-built Docker image:

```bash
docker pull sethblack/python-seo-analyzer:latest
```

Or build locally from source:

```bash
docker build -t my-seo-analyzer .
```

For detailed installation instructions and troubleshooting, see [Installation](#2.1).

Sources: [README.md:18-25](), [README.md:29-91](), [pyproject.toml:52-53]()

## Output Formats

The analyzer generates results in two formats:

### JSON Output (Default)

Structured data suitable for programmatic processing:
- Page-by-page analysis results
- Technical SEO metrics  
- Word counts and keyword analysis
- Link structure information
- AI analysis results (when enabled)

### HTML Output

Human-readable report with:
- Visual formatting and styling
- Organized sections and tables
- Charts and graphs (where applicable)
- Actionable recommendations

Specify format with `--output-format html` (CLI) or by processing the JSON results in your Python code.

Sources: [README.md:107-111](), [README.md:113-124]()

## Next Steps

- For detailed installation options and dependency management, see [Installation](#2.1)
- For comprehensive usage examples and command-line options, see [Basic Usage](#2.2)  
- For Docker-specific setup and volume mounting, see [Docker Usage](#2.3)
- For Python API integration details, see [Python API](#4.1)
- For AI enhancement configuration, see [AI Enhancement](#3.4)

---

