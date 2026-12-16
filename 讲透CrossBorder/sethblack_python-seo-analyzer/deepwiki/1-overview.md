<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the pyseoanalyzer project, a Python-based SEO analysis tool that combines traditional technical optimization with AI-powered content evaluation. This page introduces the system's architecture, core components, and capabilities to help developers and users understand how the tool works and how its various parts fit together.

For specific usage instructions, see [Getting Started](#2). For detailed API documentation, see [API Reference](#4). For AI enhancement features specifically, see [AI Enhancement](#3.4).

## What is pyseoanalyzer

pyseoanalyzer is a modern SEO analysis tool that goes beyond traditional website crawling and structure analysis. It combines technical SEO auditing with AI-powered content evaluation to assess both technical optimization and authentic human value. The tool can analyze websites through sitemap processing or direct crawling, providing comprehensive reports in JSON or HTML formats.

The project consists of both a Python library (`pyseoanalyzer` package) and a command-line interface (`python-seo-analyzer`), with optional AI enhancement capabilities powered by Anthropic's Claude API.

**Sources:** [README.md:1-165](), [pyproject.toml:6-59]()

## System Architecture

The pyseoanalyzer system follows a modular architecture with clear separation between core analysis, web processing, AI enhancement, and user interfaces.

### Core System Components

```mermaid
graph TB
    subgraph "User_Interfaces" ["User Interfaces"]
        CLI["python-seo-analyzer CLI"]
        API["pyseoanalyzer.analyze() function"]
        TestWrapper["test.py wrapper script"]
    end
    
    subgraph "Core_Engine" ["Core Analysis Engine"]
        AnalyzeFunc["analyze() function"]
        WebsiteClass["Website class"]
        PageClass["Page class"]
        AnalyzerModule["analyzer module"]
    end
    
    subgraph "AI_Layer" ["AI Enhancement Layer"]
        LLMEnhancer["LLMSEOEnhancer class"]
        AnthropicAPI["Anthropic Claude API"]
        LangChainFramework["LangChain framework"]
    end
    
    subgraph "Web_Processing" ["Web Processing Stack"]
        HTTPClient["HTTP client (urllib3)"]
        BeautifulSoup["BeautifulSoup + lxml"]
        Trafilatura["trafilatura content extractor"]
        CrawlingEngine["Website crawling engine"]
    end
    
    subgraph "Output_System" ["Output & Reporting"]
        JSONReports["JSON report generation"]
        HTMLTemplates["HTML template system"]
        Jinja2Rendering["Jinja2 template rendering"]
    end
    
    CLI --> AnalyzeFunc
    API --> AnalyzeFunc
    TestWrapper --> API
    
    AnalyzeFunc --> WebsiteClass
    AnalyzeFunc --> AnalyzerModule
    WebsiteClass --> PageClass
    WebsiteClass --> CrawlingEngine
    
    AnalyzeFunc --> LLMEnhancer
    LLMEnhancer --> AnthropicAPI
    LLMEnhancer --> LangChainFramework
    
    PageClass --> HTTPClient
    PageClass --> BeautifulSoup
    PageClass --> Trafilatura
    
    AnalyzeFunc --> JSONReports
    AnalyzeFunc --> HTMLTemplates
    HTMLTemplates --> Jinja2Rendering
```

**Sources:** [README.md:18-165](), [pyproject.toml:11-22](), [pyproject.toml:52-53]()

### Data Flow and Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input_Sources" ["Input Sources"]
        WebsiteURL["Website URL"]
        SitemapXML["sitemap.xml file"]
        CLIArgs["CLI arguments/options"]
        APIKeys["ANTHROPIC_API_KEY"]
    end
    
    subgraph "Processing_Pipeline" ["Processing Pipeline"]
        URLDiscovery["URL discovery & crawling"]
        ContentExtraction["Content extraction"]
        TechnicalAnalysis["Technical SEO analysis"]
        AIEnhancement["AI enhancement analysis"]
        KeywordProcessing["Keyword & n-gram processing"]
        DuplicateDetection["Duplicate content detection"]
    end
    
    subgraph "Output_Generation" ["Output Generation"]
        JSONOutput["JSON report format"]
        HTMLOutput["HTML report format"]
        ErrorLogs["Error logs & warnings"]
        PerformanceMetrics["Performance metrics"]
    end
    
    WebsiteURL --> URLDiscovery
    SitemapXML --> URLDiscovery
    CLIArgs --> URLDiscovery
    
    URLDiscovery --> ContentExtraction
    ContentExtraction --> TechnicalAnalysis
    ContentExtraction --> KeywordProcessing
    
    APIKeys --> AIEnhancement
    ContentExtraction --> AIEnhancement
    
    TechnicalAnalysis --> JSONOutput
    AIEnhancement --> JSONOutput
    KeywordProcessing --> JSONOutput
    DuplicateDetection --> JSONOutput
    
    JSONOutput --> HTMLOutput
    TechnicalAnalysis --> ErrorLogs
    URLDiscovery --> PerformanceMetrics
```

**Sources:** [README.md:95-149](), [README.md:151-154]()

## Key Components

### Core Analysis Components

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `analyze()` function | Main entry point for analysis | Orchestrates crawling, analysis, and reporting |
| `Website` class | Website-level operations | Sitemap processing, URL discovery, crawling coordination |
| `Page` class | Individual page analysis | Content extraction, SEO metrics, technical checks |
| `analyzer` module | Analysis logic coordination | Aggregates results, handles output formatting |

### AI Enhancement Components

| Component | Purpose | Integration |
|-----------|---------|-------------|
| `LLMSEOEnhancer` | AI-powered content analysis | Uses Anthropic Claude API via LangChain |
| Entity analysis | Identifies expertise signals | Evaluates content authority and credibility |
| Conversational analysis | Assesses engagement potential | Analyzes content for user interaction value |
| Platform analysis | Cross-platform presence evaluation | Reviews multi-channel content strategy |

### Web Processing Components

| Component | Library | Purpose |
|-----------|---------|---------|
| HTTP client | `urllib3` | Website requests and response handling |
| HTML parser | `beautifulsoup4` + `lxml` | DOM parsing and element extraction |
| Content extractor | `trafilatura` | Main content isolation from HTML |
| Template engine | `Jinja2` | HTML report generation |

**Sources:** [README.md:113-143](), [pyproject.toml:11-22]()

## Main Features

### Traditional SEO Analysis
- **Website crawling**: Comprehensive site traversal starting from homepage or sitemap
- **Technical SEO auditing**: Structure analysis, meta tags, headings, internal linking
- **Content analysis**: Word counting, keyword density, content quality metrics
- **Duplicate detection**: Identification of duplicate content across pages
- **Performance monitoring**: Crawl statistics and error reporting

### AI-Enhanced Analysis
- **Expertise evaluation**: AI assessment of content authority and credibility signals
- **Conversational potential**: Analysis of content's engagement and interaction value
- **Cross-platform presence**: Evaluation of multi-channel content strategy
- **Enhanced recommendations**: AI-generated suggestions for SEO improvements

### Output and Reporting
- **JSON format**: Structured data output for programmatic processing
- **HTML format**: Human-readable reports with formatted presentation
- **Flexible configuration**: Customizable analysis depth and scope
- **Error handling**: Comprehensive error reporting and SSL fallback options

**Sources:** [README.md:7-10](), [README.md:107-111](), [README.md:125-143](), [README.md:151-154]()

## Technology Stack

### Core Dependencies

| Category | Technologies | Purpose |
|----------|-------------|---------|
| **Web Processing** | `beautifulsoup4`, `lxml`, `trafilatura`, `urllib3` | HTML parsing, content extraction, HTTP handling |
| **AI Integration** | `langchain`, `langchain-anthropic` | LLM framework and Anthropic API integration |
| **Templating** | `Jinja2`, `MarkupSafe` | HTML report generation and template rendering |
| **Configuration** | `python-dotenv` | Environment variable management |
| **Security** | `certifi` | SSL certificate handling |

### Deployment Options

| Method | Description | Use Case |
|--------|-------------|----------|
| **PyPI Package** | `pip install pyseoanalyzer` | Local development, CI/CD integration |
| **Docker Container** | Pre-built image on Docker Hub | Containerized deployments, cloud environments |
| **Source Installation** | Direct GitHub repository cloning | Development, customization |

### Interface Options

| Interface | Command/Import | Target Audience |
|-----------|----------------|-----------------|
| **CLI** | `python-seo-analyzer` | System administrators, DevOps, automation |
| **Python API** | `from pyseoanalyzer import analyze` | Developers, data analysts, integration projects |
| **Script Module** | `python -m seoanalyzer` | Development testing, debugging |

**Sources:** [pyproject.toml:11-22](), [pyproject.toml:52-53](), [README.md:18-90](), [README.md:113-149]()

---

