# Page: Overview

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

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive installation instructions for the Python SEO Analyzer tool, covering all supported installation methods and dependency requirements. For basic usage examples after installation, see [Basic Usage](#2.2). For Docker-specific configuration and advanced usage, see [Docker Usage](#2.3).

## Purpose and Scope

This page covers the installation of the `pyseoanalyzer` package and its dependencies through multiple methods: pip installation, Docker pre-built images, and local Docker builds. It includes prerequisite requirements, dependency management, and installation verification steps.

## Installation Methods Overview

The Python SEO Analyzer supports three primary installation approaches, each suited for different use cases and environments:

```mermaid
flowchart TD
    Start["Installation Decision"] --> Method{Choose Method}
    
    Method -->|"Simple Python Setup"| PipInstall["pip install pyseoanalyzer"]
    Method -->|"Containerized Environment"| DockerHub["docker pull sethblack/python-seo-analyzer"]
    Method -->|"Custom Docker Build"| LocalBuild["docker build -t my-seo-analyzer ."]
    
    PipInstall --> PipDeps["Install Python Dependencies"]
    DockerHub --> DockerRun["docker run --rm sethblack/python-seo-analyzer"]
    LocalBuild --> LocalRun["docker run --rm my-seo-analyzer"]
    
    PipDeps --> Verify["Verify Installation"]
    DockerRun --> Verify
    LocalRun --> Verify
    
    Verify --> CLI["python-seo-analyzer --version"]
    Verify --> API["from pyseoanalyzer import analyze"]
```

*Sources: [README.md:18-91]()*

## Prerequisites

### Python Requirements

For pip installation, Python 3.8 or higher is required. The Docker images use Python 3.13.2 as specified in the base image.

### System Dependencies

The following system-level dependencies are required for proper functionality:

| Dependency | Purpose | Installation Method |
|------------|---------|-------------------|
| `lxml` | HTML/XML parsing | Included in requirements |
| `libxml2` | XML processing | System package (handled by Docker) |
| `libxslt` | XSLT processing | System package (handled by Docker) |

*Sources: [requirements.txt:6](), [Dockerfile:1-4]()*

## Pip Installation

### Basic Installation

Install the package directly from PyPI:

```bash
pip install pyseoanalyzer
```

This installs the core package with all required dependencies as specified in the requirements file.

### Dependencies Installed

The pip installation automatically installs the following core dependencies:

```mermaid
graph TB
    pyseoanalyzer["pyseoanalyzer"] --> bs4["beautifulsoup4==4.13.3"]
    pyseoanalyzer --> jinja2["Jinja2==3.1.6"] 
    pyseoanalyzer --> langchain["langchain==0.3.22"]
    pyseoanalyzer --> anthropic["langchain-anthropic==0.3.10"]
    pyseoanalyzer --> lxml["lxml==5.3.1"]
    pyseoanalyzer --> markup["MarkupSafe==3.0.2"]
    pyseoanalyzer --> dotenv["python-dotenv==1.1.0"]
    pyseoanalyzer --> trafilatura["trafilatura==2.0.0"]
    pyseoanalyzer --> urllib3["urllib3==2.5.0"]
    pyseoanalyzer --> certifi["certifi==2025.1.31"]
    
    subgraph "Core Analysis"
        bs4
        lxml 
        trafilatura
    end
    
    subgraph "AI Features"
        langchain
        anthropic
    end
    
    subgraph "Output Generation"
        jinja2
        markup
    end
    
    subgraph "Configuration"
        dotenv
    end
    
    subgraph "HTTP Client"
        urllib3
        certifi
    end
```

*Sources: [requirements.txt:1-12]()*

## Docker Installation

### Using Pre-built Image from Docker Hub

The recommended approach for Docker users is to use the pre-built image:

```bash
# Pull the latest image
docker pull sethblack/python-seo-analyzer:latest

# Basic usage
docker run --rm sethblack/python-seo-analyzer http://example.com/
```

### Docker Build Process

The Docker image follows a multi-stage build process optimized for security and performance:

```mermaid
flowchart TB
    subgraph "Docker Build Pipeline"
        BaseImage["python:3.13.2-bookworm"] --> SysUpdate["apt-get update && upgrade"]
        SysUpdate --> PipUpgrade["pip3 install --upgrade pip"]
        PipUpgrade --> InstallUV["pip3 install uv"]
        
        InstallUV --> CopyReqs["COPY requirements.txt"]
        CopyReqs --> InstallDeps["uv pip install --system --requirement"]
        InstallDeps --> CacheClean["uv cache clean"]
        
        CacheClean --> CopySource["COPY . /python-seo-analyzer"]
        CopySource --> CreateUser["groupadd appgroup && useradd appuser"]
        CreateUser --> SetOwnership["chown -R appuser:appgroup"]
        
        SetOwnership --> InstallPkg["pip install /python-seo-analyzer"]
        InstallPkg --> SwitchUser["USER appuser"]
        SwitchUser --> SetWorkdir["WORKDIR /app"]
        SetWorkdir --> SetEntrypoint["ENTRYPOINT python-seo-analyzer"]
    end
    
    subgraph "Security Features"
        CreateUser
        SetOwnership
        SwitchUser
    end
    
    subgraph "Package Management"
        InstallUV
        InstallDeps
        CacheClean
    end
```

*Sources: [Dockerfile:1-32]()*

### Building Locally

To build the Docker image from source:

```bash
# Clone and build
git clone https://github.com/sethblack/python-seo-analyzer.git
cd python-seo-analyzer
docker build -t my-seo-analyzer .

# Run local build
docker run --rm my-seo-analyzer http://example.com/
```

## Installation Verification

### Command Line Verification

Verify the CLI installation:

```bash
python-seo-analyzer --version
```

### Python API Verification

Test the Python API import:

```python
from pyseoanalyzer import analyze

# Basic functionality test
result = analyze("http://example.com", follow_links=False)
print("Installation successful - analyze function available")
```

### Docker Verification

Test Docker installation:

```bash
docker run --rm sethblack/python-seo-analyzer --version
```

## Common Installation Issues

### SSL Certificate Issues

If encountering SSL errors during analysis, the issue is typically with the target website rather than the installation. The installation includes `certifi==2025.1.31` for certificate validation.

### Dependency Conflicts

The package pins specific versions to avoid conflicts. If experiencing issues with existing packages, consider using a virtual environment:

```bash
python -m venv seo-env
source seo-env/bin/activate  # On Windows: seo-env\Scripts\activate
pip install pyseoanalyzer
```

*Sources: [README.md:159-165](), [requirements.txt:1-12]()*

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyseoanalyzer/__main__.py](pyseoanalyzer/__main__.py)
- [test.py](test.py)

</details>



This page covers the fundamental ways to use the pyseoanalyzer tool for SEO analysis, including both command-line interface (CLI) and Python API usage patterns. For installation instructions, see [Installation](#2.1). For Docker-specific usage, see [Docker Usage](#2.3). For comprehensive API documentation, see [API Reference](#4).

## Command Line Interface

The primary way to use pyseoanalyzer is through the `python-seo-analyzer` command-line tool. The CLI provides access to all core functionality with simple command syntax.

### Basic Website Analysis

The simplest usage analyzes a website starting from its homepage:

```bash
python-seo-analyzer http://www.example.com/
```

This command invokes the CLI entry point defined in [pyseoanalyzer/__main__.py:13-87]() and ultimately calls the core `analyze` function with default parameters.

### Analysis with Sitemap

To analyze specific URLs from a sitemap rather than crawling from the homepage:

```bash
python-seo-analyzer http://www.example.com/ --sitemap path/to/sitemap.xml
```

The sitemap can be either a local file path or a URL to an XML sitemap.

### Output Format Options

By default, results are output as JSON to stdout. To generate HTML reports:

```bash
python-seo-analyzer http://www.example.com/ --output-format html
```

### Advanced Analysis Options

Additional analysis features can be enabled with specific flags:

```bash
# Analyze heading tags (h1-h6)
python-seo-analyzer http://www.example.com/ --analyze-headings

# Analyze additional HTML tags  
python-seo-analyzer http://www.example.com/ --analyze-extra-tags

# Disable following internal links (analyze only the provided URL)
python-seo-analyzer http://www.example.com/ --no-follow-links

# Enable AI-powered analysis (requires ANTHROPIC_API_KEY environment variable)
python-seo-analyzer http://www.example.com/ --run-llm-analysis
```

**Sources:** [README.md:97-111](), [pyseoanalyzer/__main__.py:13-87]()

## Python API Usage

The pyseoanalyzer library can be used programmatically through the `analyze` function, providing the same functionality as the CLI with more flexibility for integration into other Python applications.

### Basic API Usage

```python
from pyseoanalyzer import analyze

# Basic analysis
output = analyze(site="http://www.example.com/", sitemap=None)
print(output)
```

### API with Parameters

The `analyze` function accepts several optional parameters corresponding to CLI flags:

```python
from pyseoanalyzer import analyze

# Analysis with all optional features enabled
output = analyze(
    site="http://www.example.com/",
    sitemap="path/to/sitemap.xml",
    analyze_headings=True,
    analyze_extra_tags=True,
    follow_links=False,  # Only analyze the specified URL
    run_llm_analysis=True  # Requires ANTHROPIC_API_KEY
)

print(output)
```

**Sources:** [README.md:113-143](), [pyseoanalyzer/__main__.py:63-70](), [test.py:42]()

## CLI to API Parameter Mapping

The following diagram shows how CLI arguments map to the core `analyze` function parameters:

```mermaid
graph LR
    subgraph "CLI Arguments"
        site_arg["site (positional)"]
        sitemap_flag["--sitemap"]
        headings_flag["--analyze-headings"] 
        extra_flag["--analyze-extra-tags"]
        nofollow_flag["--no-follow-links"]
        llm_flag["--run-llm-analysis"]
        format_flag["--output-format"]
    end
    
    subgraph "analyze Function Parameters"
        site_param["site"]
        sitemap_param["sitemap"] 
        headings_param["analyze_headings"]
        extra_param["analyze_extra_tags"]
        follow_param["follow_links"]
        llm_param["run_llm_analysis"]
    end
    
    subgraph "Output Processing"
        json_output["JSON stdout"]
        html_template["Jinja2 template rendering"]
    end
    
    site_arg --> site_param
    sitemap_flag --> sitemap_param
    headings_flag --> headings_param
    extra_flag --> extra_param
    nofollow_flag --> follow_param
    llm_flag --> llm_param
    
    format_flag --> json_output
    format_flag --> html_template
```

**Sources:** [pyseoanalyzer/__main__.py:18-84]()

## Analysis Workflow

This diagram illustrates the basic flow from user input to analysis output:

```mermaid
graph TD
    CLI["python-seo-analyzer"] --> main_func["main()"]
    API["from pyseoanalyzer import analyze"] --> analyze_func["analyze()"]
    
    main_func --> arg_parse["argparse.ArgumentParser"]
    arg_parse --> analyze_func
    
    analyze_func --> website_crawl["Website crawling"]
    analyze_func --> page_analysis["Page analysis"] 
    analyze_func --> llm_analysis["LLM analysis (optional)"]
    
    website_crawl --> output_dict["Analysis results dict"]
    page_analysis --> output_dict
    llm_analysis --> output_dict
    
    output_dict --> json_render["JSON output"]
    output_dict --> html_render["HTML template rendering"]
    
    json_render --> stdout["stdout"]
    html_render --> stdout
```

**Sources:** [pyseoanalyzer/__main__.py:13-87](), [pyseoanalyzer/analyzer.py]()

## Common Parameters and Options

| Parameter | CLI Flag | API Parameter | Default | Description |
|-----------|----------|---------------|---------|-------------|
| Site URL | `site` (positional) | `site` | Required | Target website URL to analyze |
| Sitemap | `--sitemap` | `sitemap` | `None` | Path or URL to XML sitemap |
| Analyze Headings | `--analyze-headings` | `analyze_headings` | `False` | Include h1-h6 tag analysis |
| Extra Tags | `--analyze-extra-tags` | `analyze_extra_tags` | `False` | Analyze additional HTML tags |
| Follow Links | `--no-follow-links` (inverted) | `follow_links` | `True` | Crawl internal links vs single page |
| LLM Analysis | `--run-llm-analysis` | `run_llm_analysis` | `False` | Enable AI-powered analysis |
| Output Format | `--output-format` | N/A | `json` | Output format (`json` or `html`) |

**Sources:** [pyseoanalyzer/__main__.py:21-59]()

## Output Formats

### JSON Output

The default output format is structured JSON containing comprehensive analysis results. This format is ideal for programmatic processing and integration with other tools.

### HTML Output

HTML output uses Jinja2 templates to render a human-readable report. The template files are located in the templates directory and provide formatted visualization of the analysis results.

The HTML rendering process is handled in [pyseoanalyzer/__main__.py:72-81]() for the CLI and uses the template at [pyseoanalyzer/templates/index.html]().

**Sources:** [pyseoanalyzer/__main__.py:72-84](), [test.py:44-61]()

---

# Page: Docker Usage

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.docker.md](README.docker.md)
- [pyseoanalyzer/llm_analyst.py](pyseoanalyzer/llm_analyst.py)

</details>



This document provides comprehensive guidance for using the pyseoanalyzer tool through its Docker container. This covers container setup, environment configuration, volume mounting, and advanced usage patterns with AI features.

For installation instructions without Docker, see [Installation](#2.1). For basic command-line usage examples, see [Basic Usage](#2.2).

## Container Architecture

The Docker container provides a self-contained environment for running the `python-seo-analyzer` CLI tool without requiring local Python installation or dependency management.

### Docker Container Structure

```mermaid
graph TB
    subgraph "Docker Container"
        BaseImage["python:3.13.2-bookworm"]
        SystemDeps["System Dependencies<br/>(apt packages)"]
        PythonDeps["Python Dependencies<br/>(requirements.txt)"]
        AppCode["Application Code<br/>(/python-seo-analyzer)"]
        NonRootUser["appuser (non-root)"]
        Workdir["/app (working directory)"]
        Entrypoint["python-seo-analyzer CLI"]
    end
    
    subgraph "Host System"
        EnvVars["Environment Variables<br/>(ANTHROPIC_API_KEY)"]
        OutputFiles["Output Files<br/>(HTML/JSON reports)"]
        InputData["Input Data<br/>(URLs, sitemaps)"]
    end
    
    BaseImage --> SystemDeps
    SystemDeps --> PythonDeps
    PythonDeps --> AppCode
    AppCode --> NonRootUser
    NonRootUser --> Workdir
    Workdir --> Entrypoint
    
    EnvVars --> Entrypoint
    InputData --> Entrypoint
    Entrypoint --> OutputFiles
```

The container is built using a multi-stage process defined in [Dockerfile:1-32]() with security best practices including a non-root user execution environment.

**Sources:** `Dockerfile`, `README.docker.md`

## Building the Image

While pre-built images are available at `sethblack/python-seo-analyzer:latest`, you can build the image locally if needed:

```bash
docker build -t python-seo-analyzer .
```

The build process follows these steps as defined in [Dockerfile:1-32]():

| Step | Action | Purpose |
|------|--------|---------|
| Base Image | `FROM python:3.13.2-bookworm` | Provides Python 3.13 runtime |
| System Update | `apt-get update && upgrade` | Security updates |
| Python Tools | `pip install uv` | Fast Python package installer |
| Dependencies | `uv pip install --requirement requirements.txt` | Install Python dependencies |
| Code Copy | `COPY . /python-seo-analyzer` | Add application code |
| User Setup | Create `appuser` non-root user | Security hardening |
| Install | `pip install /python-seo-analyzer` | System-wide package installation |
| Configuration | Set working directory `/app` | Execution environment |

The [.dockerignore:1-14]() file excludes development files, tests, and sensitive data from the build context.

**Sources:** `Dockerfile`, `.dockerignore`

## Running Basic Analysis

The container uses [Dockerfile:30-31]() to set `python-seo-analyzer` as the entrypoint with `--version` as the default command.

### Default Version Check

```bash
docker run --rm sethblack/python-seo-analyzer:latest
```

### Basic Website Analysis

```bash
# JSON output (default)
docker run --rm sethblack/python-seo-analyzer:latest https://example.com

# HTML report output
docker run --rm sethblack/python-seo-analyzer:latest https://example.com -f html

# Using sitemap for URL discovery
docker run --rm sethblack/python-seo-analyzer:latest https://example.com -s https://example.com/sitemap.xml
```

### Analysis Options

| Option | Description | Default |
|--------|-------------|---------|
| `-f, --output-format` | Output format: `json` or `html` | `json` |
| `-s, --sitemap` | Sitemap URL for crawling | None |
| `--analyze-headings` | Enable heading tag analysis | `False` |
| `--analyze-extra-tags` | Enable additional tag analysis | `False` |
| `--no-follow-links` | Disable internal link following | `False` |
| `--run-llm-analysis` | Enable AI-powered analysis | `False` |

**Sources:** `README.docker.md`

## Environment Variables and LLM Features

The AI enhancement features in [pyseoanalyzer/llm_analyst.py:59-68]() require API key configuration through environment variables.

### LLM Configuration

The `LLMSEOEnhancer` class uses the Anthropic Claude API, configured via:

```bash
docker run --rm \
  -e ANTHROPIC_API_KEY=your_api_key_here \
  sethblack/python-seo-analyzer:latest \
  https://example.com --run-llm-analysis
```

### Environment Variable Loading

The [pyseoanalyzer/llm_analyst.py:1,13]() module uses `python-dotenv` to load environment variables, but in Docker contexts, explicit `-e` flags are recommended for security and clarity.

### AI Analysis Components

When `--run-llm-analysis` is enabled, the system performs enhanced analysis using multiple specialized chains:

```mermaid
graph LR
    CLI["python-seo-analyzer CLI"] --> LLMEnhancer["LLMSEOEnhancer"]
    
    subgraph "Analysis Chains"
        EntityChain["entity_chain<br/>(EntityAnalysis)"]
        CredibilityChain["credibility_chain<br/>(CredibilityAnalysis)"]
        ConversationChain["conversation_chain<br/>(ConversationAnalysis)"]
        PlatformChain["platform_chain<br/>(PlatformPresence)"]
        RecommendationChain["recommendations_chain<br/>(SEORecommendations)"]
    end
    
    subgraph "External Service"
        ClaudeAPI["ChatAnthropic<br/>(claude-3-sonnet-20240229)"]
    end
    
    LLMEnhancer --> EntityChain
    LLMEnhancer --> CredibilityChain
    LLMEnhancer --> ConversationChain
    LLMEnhancer --> PlatformChain
    
    EntityChain --> ClaudeAPI
    CredibilityChain --> ClaudeAPI
    ConversationChain --> ClaudeAPI
    PlatformChain --> ClaudeAPI
    
    EntityChain --> RecommendationChain
    CredibilityChain --> RecommendationChain
    ConversationChain --> RecommendationChain
    PlatformChain --> RecommendationChain
    
    RecommendationChain --> ClaudeAPI
```

Each analysis chain is defined in [pyseoanalyzer/llm_analyst.py:70-222]() using LangChain's runnable pattern with structured Pydantic output parsers.

**Sources:** `pyseoanalyzer/llm_analyst.py`, `README.docker.md`

## Volume Mounting and File Output

For persistent output files, especially HTML reports, volume mounting is essential since the container runs with a non-root user in the `/app` working directory [Dockerfile:28]().

### Saving HTML Reports

```bash
# Direct output redirection
docker run --rm sethblack/python-seo-analyzer:latest \
  https://example.com -f html > analysis_report.html

# Volume mounting approach
docker run --rm \
  -v $(pwd)/reports:/app/reports \
  sethblack/python-seo-analyzer:latest \
  https://example.com -f html > reports/analysis.html
```

### Working Directory Structure

The container's working directory setup in [Dockerfile:28]() allows for predictable file operations:

```
/app (working directory)
├── reports/ (mounted volume)
└── [analysis output files]
```

**Sources:** `Dockerfile`, `README.docker.md`

## Docker Run Workflow

This diagram shows the complete execution flow when running the Docker container:

```mermaid
flowchart TD
    Start["docker run command"] --> EnvCheck{"Environment<br/>Variables Set?"}
    
    EnvCheck -->|No| BasicMode["Basic SEO Analysis"]
    EnvCheck -->|Yes| LLMCheck{"--run-llm-analysis<br/>flag present?"}
    
    LLMCheck -->|No| BasicMode
    LLMCheck -->|Yes| LLMMode["AI-Enhanced Analysis"]
    
    BasicMode --> Entrypoint["python-seo-analyzer<br/>(entrypoint)"]
    LLMMode --> Entrypoint
    
    Entrypoint --> ParseArgs["Parse CLI Arguments"]
    ParseArgs --> InitAnalyzer["Initialize analyze()<br/>function"]
    
    InitAnalyzer --> WebsiteClass["Website class<br/>initialization"]
    WebsiteClass --> CrawlProcess["Web crawling process"]
    
    CrawlProcess --> LLMDecision{"LLM analysis<br/>enabled?"}
    LLMDecision -->|No| BasicOutput["Standard JSON/HTML output"]
    LLMDecision -->|Yes| LLMProcess["LLMSEOEnhancer.<br/>enhance_seo_analysis()"]
    
    LLMProcess --> AnthropicAPI["ChatAnthropic API calls"]
    AnthropicAPI --> EnhancedOutput["Enhanced analysis output"]
    
    BasicOutput --> OutputFormat{"Output format<br/>selection"}
    EnhancedOutput --> OutputFormat
    
    OutputFormat -->|JSON| JSONOut["JSON to stdout"]
    OutputFormat -->|HTML| HTMLOut["HTML to stdout"]
    
    JSONOut --> ContainerExit["Container exit"]
    HTMLOut --> ContainerExit
```

The workflow integrates the core analysis engine from the `analyze` function with optional LLM enhancement through the `LLMSEOEnhancer` class [pyseoanalyzer/llm_analyst.py:224-261]().

**Sources:** `Dockerfile`, `pyseoanalyzer/llm_analyst.py`, `README.docker.md`

## Common Usage Patterns

### Development and Testing

```bash
# Quick version check
docker run --rm sethblack/python-seo-analyzer:latest

# Test site with full analysis
docker run --rm sethblack/python-seo-analyzer:latest \
  https://example.com --analyze-headings --analyze-extra-tags
```

### Production Analysis with AI

```bash
# Environment file approach (recommended)
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# Run with environment file
docker run --rm --env-file .env \
  sethblack/python-seo-analyzer:latest \
  https://production-site.com --run-llm-analysis -f html > report.html
```

### Batch Processing

```bash
# Create output directory
mkdir -p ./seo-reports

# Process multiple sites
for site in site1.com site2.com site3.com; do
  docker run --rm \
    -v $(pwd)/seo-reports:/app/reports \
    sethblack/python-seo-analyzer:latest \
    https://$site -f html > seo-reports/${site}_report.html
done
```

### Sitemap-Based Analysis

```bash
# Large site analysis using sitemap
docker run --rm \
  -e ANTHROPIC_API_KEY=your_key \
  sethblack/python-seo-analyzer:latest \
  https://large-site.com \
  -s https://large-site.com/sitemap.xml \
  --run-llm-analysis \
  --no-follow-links
```

**Sources:** `README.docker.md`

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Permission denied on output files | Non-root user `appuser` | Use volume mounting or output redirection |
| LLM analysis fails | Missing `ANTHROPIC_API_KEY` | Set environment variable with `-e` flag |
| Container fails to start | Invalid entrypoint | Check that arguments are valid for `python-seo-analyzer` |
| Out of memory | Large site analysis | Use `--no-follow-links` to limit crawling scope |

### Debug Mode

```bash
# Enable verbose logging
docker run --rm \
  sethblack/python-seo-analyzer:latest \
  https://example.com --verbose
```

### Container Inspection

```bash
# Inspect the built image
docker run --rm -it --entrypoint /bin/bash sethblack/python-seo-analyzer:latest

# Check installed packages
docker run --rm sethblack/python-seo-analyzer:latest pip list
```

**Sources:** `Dockerfile`, `README.docker.md`

---

# Page: Core Components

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

# Page: Analysis Engine

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/analyzer.py](pyseoanalyzer/analyzer.py)
- [pyseoanalyzer/http.py](pyseoanalyzer/http.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the core analysis engine that orchestrates the entire SEO analysis process. The analysis engine is the primary entry point for performing SEO analysis and coordinates all other components in the system.

For information about individual page processing, see [Page Analysis](#3.3). For details about website crawling and URL discovery, see [Website Crawling](#3.2). For AI-enhanced analysis features, see [AI Enhancement](#3.4).

## Overview

The Analysis Engine is implemented as the `analyze` function in [pyseoanalyzer/analyzer.py:10-87]() and serves as the main orchestrator for the entire SEO analysis workflow. It takes a website URL and various configuration options, then coordinates the crawling, content extraction, data processing, and report generation phases.

The engine performs these primary responsibilities:

- **Configuration Management**: Accepts and validates analysis parameters
- **Component Orchestration**: Creates and configures Website objects with appropriate settings  
- **Data Processing**: Aggregates keywords, detects duplicate content, and processes crawl results
- **Report Generation**: Formats analysis results into structured output
- **Performance Tracking**: Measures and reports total analysis time

Sources: [pyseoanalyzer/analyzer.py:10-87](), [tests/test_analyzer.py:1-200]()

## Core Function Architecture

The `analyze` function follows a straightforward orchestration pattern where it delegates specialized tasks to other components while maintaining control over the overall workflow.

### Function Signature and Parameters

The main entry point accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | Required | Base URL to analyze |
| `sitemap_url` | str | None | Optional sitemap URL for guided crawling |
| `analyze_headings` | bool | False | Enable heading tag analysis |
| `analyze_extra_tags` | bool | False | Enable additional HTML tag analysis |
| `follow_links` | bool | True | Enable link following during crawl |
| `run_llm_analysis` | bool | False | Enable AI-powered analysis features |

Sources: [pyseoanalyzer/analyzer.py:10-16](), [tests/test_analyzer.py:149-167]()

### Analysis Engine Flow

```mermaid
flowchart TD
    Start["analyze() function called"] --> Init["Initialize output structure and start timer"]
    Init --> CreateWebsite["Create Website object with configuration"]
    CreateWebsite --> Crawl["site.crawl()"]
    Crawl --> ProcessPages["Process crawled_pages into output"]
    ProcessPages --> DetectDuplicates["Generate duplicate_pages from content_hashes"]
    DetectDuplicates --> ProcessWords["Sort and filter wordcount > 4"]
    ProcessWords --> ProcessBigrams["Sort and filter bigrams > 4"] 
    ProcessBigrams --> ProcessTrigrams["Sort and filter trigrams > 4"]
    ProcessTrigrams --> SortKeywords["Final sort of keywords by count"]
    SortKeywords --> CalcTime["Calculate total_time using calc_total_time()"]
    CalcTime --> Return["Return structured output dictionary"]

    subgraph "Output Structure"
        OutputDict["output = {<br/>pages: [],<br/>keywords: [],<br/>errors: [],<br/>total_time: 0,<br/>duplicate_pages: []<br/>}"]
    end

    Init --> OutputDict
```

**analyze() Function Orchestration Flow**

Sources: [pyseoanalyzer/analyzer.py:18-87](), [tests/test_analyzer.py:38-86]()

## Website Component Integration

The Analysis Engine creates and configures a `Website` object that handles the actual crawling and content processing. This represents a clear separation of concerns where the engine focuses on orchestration while delegating specialized tasks.

```mermaid
graph LR
    subgraph "analyze() Function"
        AnalyzeFunc["analyze()"]
        ConfigParams["Configuration Parameters"]
        OutputFormat["Output Processing"]
    end

    subgraph "Website Object"
        WebsiteConstructor["Website(base_url, sitemap, analyze_headings, analyze_extra_tags, follow_links, run_llm_analysis)"]
        CrawlMethod["site.crawl()"]
        CrawledPages["site.crawled_pages"]
        ContentHashes["site.content_hashes"]
        Wordcount["site.wordcount"]
        Bigrams["site.bigrams"] 
        Trigrams["site.trigrams"]
    end

    AnalyzeFunc --> ConfigParams
    ConfigParams --> WebsiteConstructor
    WebsiteConstructor --> CrawlMethod
    CrawlMethod --> CrawledPages
    CrawlMethod --> ContentHashes
    CrawlMethod --> Wordcount
    CrawlMethod --> Bigrams
    CrawlMethod --> Trigrams
    
    CrawledPages --> OutputFormat
    ContentHashes --> OutputFormat
    Wordcount --> OutputFormat
    Bigrams --> OutputFormat
    Trigrams --> OutputFormat
    OutputFormat --> AnalyzeFunc
```

**Website Object Integration and Data Flow**

Sources: [pyseoanalyzer/analyzer.py:27-36](), [tests/test_analyzer.py:56-63]()

## Data Processing and Aggregation

The Analysis Engine performs several data processing operations on the results returned by the Website component:

### Page Data Processing

Each crawled page is converted to a dictionary representation using the `as_dict()` method and added to the output pages array [pyseoanalyzer/analyzer.py:38-39]().

### Duplicate Detection

The engine identifies duplicate pages by examining content hashes. Pages with identical content hashes are grouped together as duplicates [pyseoanalyzer/analyzer.py:41-45]().

```python
output["duplicate_pages"] = [
    list(site.content_hashes[p])
    for p in site.content_hashes
    if len(site.content_hashes[p]) > 1
]
```

### Keyword Processing

The engine processes three types of keywords with identical filtering and sorting logic:

1. **Single Words**: From `site.wordcount` dictionary
2. **Bigrams**: From `site.bigrams` dictionary  
3. **Trigrams**: From `site.trigrams` dictionary

All keywords undergo the same processing pipeline:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Sort by count (descending) | Prioritize high-frequency terms |
| 2 | Filter count > 4 | Remove low-frequency noise |
| 3 | Add to keywords array | Standardize format |
| 4 | Final sort by count | Ensure consistent ordering |

Sources: [pyseoanalyzer/analyzer.py:47-83](), [tests/test_analyzer.py:172-199]()

## Performance Tracking

The Analysis Engine includes built-in performance measurement using a simple timing mechanism:

```mermaid
sequenceDiagram
    participant A as "analyze()"
    participant T as "calc_total_time()"
    
    A->>A: "start_time = time.time()"
    Note over A: Analysis operations execute
    A->>T: "calc_total_time(start_time)"
    T->>T: "return time.time() - start_time"
    T-->>A: elapsed_seconds
    A->>A: "output['total_time'] = elapsed_seconds"
```

**Performance Timing Flow**

The `calc_total_time` function [pyseoanalyzer/analyzer.py:6-7]() provides a simple utility for measuring elapsed time that is tested to ensure accuracy within reasonable bounds [tests/test_analyzer.py:10-16]().

Sources: [pyseoanalyzer/analyzer.py:6-7](), [pyseoanalyzer/analyzer.py:18](), [pyseoanalyzer/analyzer.py:85](), [tests/test_analyzer.py:10-16]()

## Output Structure

The Analysis Engine returns a structured dictionary with the following schema:

| Key | Type | Description |
|-----|------|-------------|
| `pages` | List[Dict] | Array of page analysis results from `page.as_dict()` |
| `keywords` | List[Dict] | Sorted keywords with word and count fields |
| `errors` | List | Error messages from crawling process |
| `duplicate_pages` | List[List[str]] | Groups of URLs with identical content |
| `total_time` | float | Total analysis time in seconds |

Each keyword entry follows this structure:
```python
{
    "word": str | tuple,  # Single word or n-gram tuple
    "count": int          # Occurrence frequency
}
```

Sources: [pyseoanalyzer/analyzer.py:20-25](), [tests/test_analyzer.py:67-85]()

---

# Page: Website Crawling

# Website Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/website.py](pyseoanalyzer/website.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



## Purpose and Scope

This document covers the website crawling functionality implemented in the `Website` class, which orchestrates the discovery and processing of web pages for SEO analysis. The crawling system handles sitemap parsing, URL queue management, link following, and content aggregation across multiple pages.

For information about individual page analysis and content extraction, see [Page Analysis](#3.3). For details about the HTTP client used during crawling, see [HTTP Client and Utilities](#3.5). For the overall analysis orchestration that uses website crawling, see [Analysis Engine](#3.1).

## Website Class Architecture

The `Website` class serves as the central coordinator for crawling operations, managing the discovery and processing of URLs within a website. It maintains crawling state, aggregates content statistics, and coordinates with individual `Page` instances.

```mermaid
classDiagram
    class Website {
        +String base_url
        +String sitemap
        +Boolean analyze_headings
        +Boolean analyze_extra_tags
        +Boolean follow_links
        +Boolean run_llm_analysis
        +List crawled_pages
        +Set crawled_urls
        +List page_queue
        +Counter wordcount
        +Counter bigrams
        +Counter trigrams
        +defaultdict content_hashes
        +__init__(base_url, sitemap, analyze_headings, analyze_extra_tags, follow_links, run_llm_analysis)
        +crawl()
        +check_dns(url_to_check)
        +get_text_from_xml(nodelist)
    }
    
    class Page {
        +String url
        +String base_domain
        +Boolean analyze_headings
        +Boolean analyze_extra_tags
        +Boolean run_llm_analysis
        +analyze()
        +List links
        +Counter wordcount
        +Counter bigrams
        +Counter trigrams
        +String content_hash
    }
    
    class http {
        +get(url)
    }
    
    Website --> Page : "creates and manages"
    Website --> http : "uses for sitemap fetching"
    Page --> http : "uses for content fetching"
```

The `Website` class is initialized with configuration parameters that control crawling behavior and analysis depth. Key initialization parameters include the base URL, optional sitemap URL, and various analysis flags that are passed through to individual page instances.

**Sources:** [pyseoanalyzer/website.py:10-33](), [tests/test_analyzer.py:38-63]()

## Crawling Process Flow

The crawling process follows a queue-based approach, starting with sitemap discovery and proceeding through URL processing with optional link following.

```mermaid
flowchart TD
    Start["crawl() method called"] --> CheckSitemap{"sitemap provided?"}
    
    CheckSitemap -->|Yes| FetchSitemap["http.get(sitemap)"]
    CheckSitemap -->|No| AddBaseURL["page_queue.append(base_url)"]
    
    FetchSitemap --> ParseSitemap{"sitemap format?"}
    ParseSitemap -->|XML| ParseXML["minidom.parseString()"]
    ParseSitemap -->|TXT| ParseTXT["split by newlines"]
    
    ParseXML --> ExtractURLs["getElementsByTagName('loc')"]
    ParseTXT --> ExtractURLs
    ExtractURLs --> AddBaseURL
    
    AddBaseURL --> ProcessQueue["for url in page_queue"]
    ProcessQueue --> CheckCrawled{"url in crawled_urls?"}
    
    CheckCrawled -->|Yes| NextURL["continue to next URL"]
    CheckCrawled -->|No| CreatePage["Page(url, base_domain, ...)"]
    
    CreatePage --> CheckDomain{"page.parsed_url.netloc == page.base_domain.netloc?"}
    CheckDomain -->|No| NextURL
    CheckDomain -->|Yes| AnalyzePage["page.analyze()"]
    
    AnalyzePage --> CheckSuccess{"analysis_successful?"}
    CheckSuccess -->|Yes| UpdateCounters["Update wordcount, bigrams, trigrams"]
    CheckSuccess -->|No| CheckFollowLinks{"follow_links enabled?"}
    
    UpdateCounters --> AddToResults["crawled_pages.append(page)"]
    AddToResults --> UpdateCrawled["crawled_urls.add(page.url)"]
    UpdateCrawled --> CheckFollowLinks
    
    CheckFollowLinks -->|Yes AND analysis successful| AddLinks["page_queue.extend(page.links)"]
    CheckFollowLinks -->|No OR follow_links=False| CheckContinue{"follow_links enabled?"}
    AddLinks --> CheckContinue
    
    CheckContinue -->|No| End["Stop crawling"]
    CheckContinue -->|Yes| NextURL
    NextURL --> ProcessQueue
    
    End --> Return["Return crawled data"]
```

The crawling process includes error handling and domain validation to ensure pages belong to the target website. DNS checking is performed through the `check_dns()` method using socket operations.

**Sources:** [pyseoanalyzer/website.py:50-103](), [pyseoanalyzer/website.py:34-40]()

## Sitemap Processing

The crawling system supports both XML and TXT sitemap formats, with automatic format detection based on file extension.

### XML Sitemap Processing

XML sitemaps are parsed using the `minidom` library, extracting URLs from `<loc>` elements:

```mermaid
flowchart LR
    XMLSitemap["XML Sitemap"] --> HTTPGet["http.get(sitemap)"]
    HTTPGet --> ParseString["minidom.parseString()"]
    ParseString --> GetLoc["getElementsByTagName('loc')"]
    GetLoc --> ExtractText["get_text_from_xml()"]
    ExtractText --> QueueURL["page_queue.append(url)"]
```

### TXT Sitemap Processing

TXT sitemaps are processed by splitting content on newlines:

| Processing Step | Implementation |
|---|---|
| Fetch Content | `http.get(self.sitemap)` |
| Decode Response | `page.data.decode("utf-8")` |
| Split URLs | `.split("\n")` |
| Queue URLs | `self.page_queue.append(url)` |

The `get_text_from_xml()` method extracts text content from XML nodes by filtering for `TEXT_NODE` types and concatenating their data.

**Sources:** [pyseoanalyzer/website.py:52-63](), [pyseoanalyzer/website.py:42-48]()

## Link Following and Queue Management

The crawling system maintains a queue-based approach to URL discovery and processing, with configurable link following behavior.

### Queue Management

The `page_queue` list manages URLs to be processed, with the base URL always added regardless of sitemap presence. The `crawled_urls` set prevents duplicate processing of the same URL.

### Link Following Logic

When `follow_links` is enabled, the system extends the queue with links discovered on successfully analyzed pages:

```mermaid
graph TD
    AnalyzePage["page.analyze() successful"] --> CheckFollow{"follow_links == True?"}
    CheckFollow -->|Yes| ExtractLinks["page.links extracted"]
    CheckFollow -->|No| SinglePage["Process single page only"]
    
    ExtractLinks --> ExtendQueue["page_queue.extend(page.links)"]
    ExtendQueue --> ContinueCrawl["Continue processing queue"]
    
    SinglePage --> StopCrawl["Break after first page"]
```

### Domain Validation

The system ensures crawled pages belong to the target domain by comparing netloc values between the page URL and base domain:

```python
if page.parsed_url.netloc != page.base_domain.netloc:
    continue
```

**Sources:** [pyseoanalyzer/website.py:66-100](), [pyseoanalyzer/website.py:78-79]()

## Content Aggregation

The `Website` class aggregates content statistics from all successfully analyzed pages using `Counter` objects for efficient counting operations.

### Statistics Collection

| Statistic Type | Counter Object | Source Data |
|---|---|---|
| Word Counts | `self.wordcount` | `page.wordcount` |
| Bigrams | `self.bigrams` | `page.bigrams` |
| Trigrams | `self.trigrams` | `page.trigrams` |

### Content Hash Tracking

The system tracks content hashes using a `defaultdict(set)` to identify duplicate content across pages:

```mermaid
graph LR
    PageAnalysis["page.analyze()"] --> ContentHash["page.content_hash"]
    ContentHash --> UpdateHashes["content_hashes[hash].add(page.url)"]
    UpdateHashes --> DuplicateDetection["Identify duplicate content"]
```

This aggregation enables the analysis engine to generate site-wide keyword statistics and identify duplicate content patterns.

**Sources:** [pyseoanalyzer/website.py:86-89](), [pyseoanalyzer/website.py:32]()

## Integration with Page Analysis

The crawling system creates and configures `Page` instances for each URL, passing through analysis configuration parameters:

### Page Creation

Each page is instantiated with the following parameters:

| Parameter | Source | Purpose |
|---|---|---|
| `url` | Queue item | Target URL to analyze |
| `base_domain` | `self.base_url` | Domain validation reference |
| `analyze_headings` | `self.analyze_headings` | Heading analysis flag |
| `analyze_extra_tags` | `self.analyze_extra_tags` | Extended tag analysis flag |
| `run_llm_analysis` | `self.run_llm_analysis` | AI enhancement flag |

### Analysis Success Handling

The crawling system only processes pages with successful analysis results, ensuring data integrity:

```mermaid
flowchart TD
    CreatePage["Page(url, base_domain, ...)"] --> CallAnalyze["analysis_successful = page.analyze()"]
    CallAnalyze --> CheckResult{"analysis_successful?"}
    
    CheckResult -->|True| ProcessSuccess["Update counters and add to results"]
    CheckResult -->|False| ProcessFailure["Skip content aggregation"]
    
    ProcessSuccess --> UpdateStats["content_hashes, wordcount, bigrams, trigrams"]
    ProcessSuccess --> AddToCrawled["crawled_pages.append(page)"]
    
    ProcessFailure --> CheckLinks{"follow_links enabled?"}
    UpdateStats --> CheckLinks
    AddToCrawled --> CheckLinks
```

This integration ensures that crawling statistics reflect only successfully processed content while maintaining crawling continuity for link following scenarios.

**Sources:** [pyseoanalyzer/website.py:70-96](), [pyseoanalyzer/website.py:82-85]()

---

# Page: Page Analysis

# Page Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/page.py](pyseoanalyzer/page.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



The Page Analysis system handles the processing of individual web pages within the SEO analysis workflow. This component is responsible for extracting content, performing SEO validation checks, calculating text metrics, and generating warnings for optimization opportunities. The `Page` class serves as the core container that orchestrates content extraction, analysis, and reporting for each URL discovered during website crawling.

For information about the overall analysis orchestration, see [Analysis Engine](#3.1). For website-level crawling and URL discovery, see [Website Crawling](#3.2).

## Page Class Architecture

The `Page` class in [pyseoanalyzer/page.py:59-112]() serves as the primary container for individual page analysis. Each page instance manages its own analysis state, content extraction, and SEO validation results.

### Core Components

```mermaid
graph TB
    subgraph "Page Class Core"
        Page["Page.__init__()"]
        Config["Configuration Attributes"]
        State["Analysis State"]
    end
    
    subgraph "Content Processing"
        Http["HTTP Client"]
        Trafilatura["trafilatura.extract()"]
        BeautifulSoup["BeautifulSoup Parser"]
        ContentHash["hashlib.sha1()"]
    end
    
    subgraph "Analysis Modules"
        SEOValidation["SEO Validation Methods"]
        TextProcessing["Text Processing"]
        LinkExtraction["Link Extraction"]
        LLMAnalysis["LLM Enhancement"]
    end
    
    subgraph "Output Generation"
        AsDict["as_dict()"]
        Warnings["warnings[]"]
        Keywords["keywords{}"]
        Metrics["Word Counts & N-grams"]
    end
    
    Page --> Config
    Page --> State
    Page --> Http
    Http --> Trafilatura
    Http --> BeautifulSoup
    Trafilatura --> ContentHash
    BeautifulSoup --> SEOValidation
    Trafilatura --> TextProcessing
    BeautifulSoup --> LinkExtraction
    TextProcessing --> LLMAnalysis
    
    SEOValidation --> Warnings
    TextProcessing --> Keywords
    TextProcessing --> Metrics
    LLMAnalysis --> AsDict
    Keywords --> AsDict
    Metrics --> AsDict
    Warnings --> AsDict
```

**Sources:** [pyseoanalyzer/page.py:59-112](), [pyseoanalyzer/page.py:113-143]()

## Content Extraction Workflow

The page analysis follows a structured workflow that combines multiple content extraction libraries to gather comprehensive page data.

### Extraction Pipeline

```mermaid
flowchart TD
    Start["Page.analyze()"] --> URLValidation["URL Protocol Validation"]
    URLValidation --> HTTPRequest["http.get(url)"]
    HTTPRequest --> EncodingDetection["Content-Type Encoding Detection"]
    
    EncodingDetection --> ContentHash["hashlib.sha1() Content Hash"]
    ContentHash --> TrafilaturaMetadata["trafilatura.extract_metadata()"]
    ContentHash --> TrafilaturaContent["trafilatura.extract()"]
    
    TrafilaturaMetadata --> MetadataFields["title, author, description, etc."]
    TrafilaturaContent --> JSONContent["JSON Content Structure"]
    
    JSONContent --> CommentRemoval["HTML Comment Removal"]
    CommentRemoval --> BeautifulSoupLower["BeautifulSoup(html.lower())"]
    CommentRemoval --> BeautifulSoupOriginal["BeautifulSoup(html)"]
    
    BeautifulSoupLower --> SEOAnalysis["SEO Validation Methods"]
    BeautifulSoupOriginal --> LinkExtraction["analyze_a_tags()"]
    JSONContent --> TextProcessing["process_text()"]
    
    SEOAnalysis --> ConditionalAnalysis["Conditional Analysis"]
    ConditionalAnalysis --> HeadingAnalysis["analyze_heading_tags()"]
    ConditionalAnalysis --> ExtraTagAnalysis["analyze_additional_tags()"]
    ConditionalAnalysis --> LLMAnalysis["use_llm_analyzer()"]
    
    TextProcessing --> Complete["Analysis Complete"]
    LinkExtraction --> Complete
    HeadingAnalysis --> Complete
    ExtraTagAnalysis --> Complete
    LLMAnalysis --> Complete
```

**Sources:** [pyseoanalyzer/page.py:173-285](), [pyseoanalyzer/page.py:219-258]()

## SEO Validation Features

The Page class implements multiple SEO validation checks that generate warnings for optimization opportunities.

### Validation Methods

| Method | Purpose | Validation Rules |
|--------|---------|------------------|
| `analyze_title()` | Title tag validation | Length 10-70 characters |
| `analyze_description()` | Meta description validation | Length 140-255 characters |
| `analyze_og()` | Open Graph validation | Requires og:title, og:description, og:image |
| `analyze_img_tags()` | Image accessibility | Alt text required for all images |
| `analyze_h1_tags()` | Heading structure | At least one H1 tag required |
| `analyze_a_tags()` | Link optimization | Title attributes, avoid generic anchor text |

### SEO Analysis Architecture

```mermaid
graph LR
    subgraph "SEO Validators"
        TitleValidator["analyze_title()"]
        DescValidator["analyze_description()"]
        OGValidator["analyze_og()"]
        ImageValidator["analyze_img_tags()"]
        H1Validator["analyze_h1_tags()"]
        LinkValidator["analyze_a_tags()"]
    end
    
    subgraph "BeautifulSoup Parsers"
        BSLower["soup_lower (lowercase)"]
        BSOriginal["soup_unmodified (original case)"]
    end
    
    subgraph "Warning System"
        WarnMethod["warn() method"]
        WarningsList["self.warnings[]"]
    end
    
    BSLower --> OGValidator
    BSLower --> ImageValidator
    BSLower --> H1Validator
    BSOriginal --> LinkValidator
    
    TitleValidator --> WarnMethod
    DescValidator --> WarnMethod
    OGValidator --> WarnMethod
    ImageValidator --> WarnMethod
    H1Validator --> WarnMethod
    LinkValidator --> WarnMethod
    
    WarnMethod --> WarningsList
```

**Sources:** [pyseoanalyzer/page.py:357-506](), [pyseoanalyzer/page.py:269-285]()

## Text Processing and Metrics

The Page class performs comprehensive text analysis to extract keywords, calculate word frequencies, and generate n-grams for SEO insights.

### Text Processing Pipeline

The `process_text()` method [pyseoanalyzer/page.py:322-356]() implements a multi-stage text processing pipeline:

1. **Tokenization**: Uses `TOKEN_REGEX` pattern `(?u)\b\w\w+\b` to extract words
2. **Stop Word Filtering**: Removes common English stop words from `ENGLISH_STOP_WORDS`
3. **N-gram Generation**: Creates bigrams and trigrams using `getngrams()` method
4. **Frequency Distribution**: Counts word occurrences and maintains stem-to-word mapping

### Metrics Collection

```mermaid
graph TB
    subgraph "Input Text"
        PageText["content['text']"]
    end
    
    subgraph "Tokenization"
        RawTokens["raw_tokenize() - All Tokens"]
        FilteredTokens["tokenize() - Filtered Tokens"]
    end
    
    subgraph "N-gram Processing"
        Bigrams["getngrams(tokens, 2)"]
        Trigrams["getngrams(tokens, 3)"]
    end
    
    subgraph "Frequency Counters"
        WordCount["self.wordcount Counter"]
        BigramCount["self.bigrams Counter"]
        TrigramCount["self.trigrams Counter"]
        KeywordsCount["self.keywords Counter"]
    end
    
    subgraph "Metrics Output"
        TotalWords["total_word_count"]
        StemMapping["stem_to_word mapping"]
        FreqDist["sort_freq_dist()"]
    end
    
    PageText --> RawTokens
    PageText --> FilteredTokens
    
    RawTokens --> TotalWords
    RawTokens --> Bigrams
    RawTokens --> Trigrams
    
    FilteredTokens --> WordCount
    FilteredTokens --> KeywordsCount
    
    Bigrams --> BigramCount
    Trigrams --> TrigramCount
    
    WordCount --> StemMapping
    KeywordsCount --> FreqDist
```

**Sources:** [pyseoanalyzer/page.py:322-356](), [pyseoanalyzer/page.py:295-321]()

## LLM Integration

When `run_llm_analysis=True` is configured, the Page class integrates with the LLM enhancement system to provide AI-powered SEO insights.

### LLM Analysis Flow

The `use_llm_analyzer()` method [pyseoanalyzer/page.py:287-293]() implements asynchronous LLM analysis:

```python
def use_llm_analyzer(self):
    llm_enhancer = LLMSEOEnhancer()
    return asyncio.run(llm_enhancer.enhance_seo_analysis(self.content))
```

The analysis is triggered conditionally during the main `analyze()` workflow and results are stored in the `llm_analysis` dictionary for inclusion in the output.

**Sources:** [pyseoanalyzer/page.py:282-293](), [pyseoanalyzer/page.py:104-105](), [pyseoanalyzer/page.py:140-141]()

## Output Format

The `as_dict()` method [pyseoanalyzer/page.py:113-143]() generates the structured output that integrates with the broader analysis results.

### Core Output Structure

| Field | Source | Description |
|-------|--------|-------------|
| `url` | Constructor parameter | Page URL |
| `title` | Trafilatura metadata | Page title |
| `description` | Trafilatura metadata | Meta description |
| `author` | Trafilatura metadata | Content author |
| `word_count` | `total_word_count` | Total word count |
| `keywords` | `sort_freq_dist()` | Top 5 keywords with frequencies |
| `warnings` | `warnings[]` | SEO validation warnings |
| `content_hash` | `hashlib.sha1()` | Content uniqueness hash |

### Conditional Output Extensions

Additional fields are included based on configuration flags:

- **`analyze_headings=True`**: Adds `headings` field with H1-H6 tag contents
- **`analyze_extra_tags=True`**: Adds `additional_info` field with metadata tags  
- **`run_llm_analysis=True`**: Adds `llm_analysis` field with AI insights

**Sources:** [pyseoanalyzer/page.py:113-143](), [pyseoanalyzer/page.py:134-142]()

---

# Page: AI Enhancement

# AI Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [pyseoanalyzer/llm_analyst.py](pyseoanalyzer/llm_analyst.py)
- [tests/test_llm_analyst.py](tests/test_llm_analyst.py)

</details>



This section documents the AI-powered enhancement layer that extends the core SEO analysis with advanced insights using large language models. The AI Enhancement system provides entity optimization analysis, credibility assessment, conversational search readiness evaluation, and cross-platform presence analysis.

For information about the core SEO analysis functionality, see [Analysis Engine](#3.1). For details on configuration and API keys required for AI features, see [Configuration and Dependencies](#4.3).

## Architecture Overview

The AI Enhancement system is built around the `LLMSEOEnhancer` class which integrates with the Anthropic Claude API through LangChain to provide structured, AI-powered SEO insights that complement the traditional technical SEO analysis.

```mermaid
graph TB
    subgraph "Core Analysis Layer"
        CoreAnalysis["analyze()"]
        SEOData["SEO Analysis Results"]
    end
    
    subgraph "AI Enhancement Layer"
        LLMSEOEnhancer["LLMSEOEnhancer"]
        EntityChain["entity_chain"]
        CredibilityChain["credibility_chain"] 
        ConversationChain["conversation_chain"]
        PlatformChain["platform_chain"]
        RecommendationsChain["recommendations_chain"]
    end
    
    subgraph "External Services"
        AnthropicAPI["Anthropic Claude API"]
        LangChain["LangChain Framework"]
    end
    
    subgraph "Structured Output Models"
        EntityAnalysis["EntityAnalysis"]
        CredibilityAnalysis["CredibilityAnalysis"]
        ConversationAnalysis["ConversationAnalysis"] 
        PlatformPresence["PlatformPresence"]
        SEORecommendations["SEORecommendations"]
    end
    
    CoreAnalysis --> SEOData
    SEOData --> LLMSEOEnhancer
    
    LLMSEOEnhancer --> EntityChain
    LLMSEOEnhancer --> CredibilityChain
    LLMSEOEnhancer --> ConversationChain
    LLMSEOEnhancer --> PlatformChain
    
    EntityChain --> EntityAnalysis
    CredibilityChain --> CredibilityAnalysis
    ConversationChain --> ConversationAnalysis
    PlatformChain --> PlatformPresence
    
    EntityAnalysis --> RecommendationsChain
    CredibilityAnalysis --> RecommendationsChain
    ConversationAnalysis --> RecommendationsChain
    PlatformPresence --> RecommendationsChain
    
    RecommendationsChain --> SEORecommendations
    
    LLMSEOEnhancer --> LangChain
    LangChain --> AnthropicAPI
```

**Sources:** [pyseoanalyzer/llm_analyst.py:59-311]()

## Core Components

### LLMSEOEnhancer Class

The `LLMSEOEnhancer` class serves as the primary interface for AI-powered SEO analysis. It initializes the Claude API connection and sets up multiple analysis chains for different SEO aspects.

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `ChatAnthropic` | LLM client for Claude API | model: `claude-3-sonnet-20240229`, temperature: 0 |
| Analysis Chains | Structured analysis workflows | 5 specialized chains for different SEO aspects |
| Pydantic Models | Structured output parsing | Type-safe analysis results |

The class is initialized with specific Claude API configuration optimized for analytical tasks:

[pyseoanalyzer/llm_analyst.py:61-67]()

**Sources:** [pyseoanalyzer/llm_analyst.py:59-68]()

### Pydantic Output Models

The system uses five Pydantic models to ensure structured, type-safe output from the AI analysis:

```mermaid
graph LR
    subgraph "Analysis Models"
        EntityAnalysis["EntityAnalysis<br/>• entity_assessment<br/>• knowledge_panel_readiness<br/>• key_improvements"]
        CredibilityAnalysis["CredibilityAnalysis<br/>• credibility_assessment<br/>• neeat_scores<br/>• trust_signals"]
        ConversationAnalysis["ConversationAnalysis<br/>• conversation_readiness<br/>• query_patterns<br/>• engagement_score"]
        PlatformPresence["PlatformPresence<br/>• platform_coverage<br/>• visibility_scores<br/>• optimization_opportunities"]
        SEORecommendations["SEORecommendations<br/>• strategic_recommendations<br/>• quick_wins<br/>• priority_matrix"]
    end
```

Each model defines specific fields with validation and descriptions to ensure consistent AI output structure.

**Sources:** [pyseoanalyzer/llm_analyst.py:16-57]()

## Analysis Workflow

The AI enhancement follows a parallel processing workflow where multiple analysis chains run concurrently to provide comprehensive SEO insights:

```mermaid
graph TD
    SEOInput["SEO Analysis Data"] --> DataPrep["JSON String Conversion"]
    
    DataPrep --> ParallelAnalysis["Parallel Analysis Execution"]
    
    subgraph "Concurrent Analysis Chains"
        EntityChain["entity_chain<br/>Entity optimization analysis"]
        CredibilityChain["credibility_chain<br/>N-E-E-A-T-T assessment"]
        ConversationChain["conversation_chain<br/>Conversational search readiness"]
        PlatformChain["platform_chain<br/>Cross-platform presence"]
    end
    
    ParallelAnalysis --> EntityChain
    ParallelAnalysis --> CredibilityChain
    ParallelAnalysis --> ConversationChain
    ParallelAnalysis --> PlatformChain
    
    EntityChain --> CombinedResults["Combined Analysis Results"]
    CredibilityChain --> CombinedResults
    ConversationChain --> CombinedResults
    PlatformChain --> CombinedResults
    
    CombinedResults --> RecommendationsChain["recommendations_chain<br/>Strategic recommendations"]
    
    RecommendationsChain --> FinalOutput["Formatted Analysis Output"]
```

The workflow is implemented in the `enhance_seo_analysis` method using `asyncio.gather()` for parallel execution:

[pyseoanalyzer/llm_analyst.py:231-239]()

**Sources:** [pyseoanalyzer/llm_analyst.py:224-261]()

## LangChain Integration

Each analysis chain is built using modern LangChain runnable patterns with the pipe (`|`) syntax for composing processing steps:

### Chain Structure Pattern

```mermaid
graph LR
    InputData["Input Data"] --> PromptTemplate["PromptTemplate<br/>with instructions"]
    PromptTemplate --> LLMModel["ChatAnthropic<br/>Claude API"]
    LLMModel --> OutputParser["PydanticOutputParser<br/>Structured output"]
    OutputParser --> TypedResult["Typed Analysis Result"]
```

Each chain follows this pattern:
1. **Input Processing**: Convert data and format instructions
2. **Prompt Template**: Structured prompts with specific analysis instructions  
3. **LLM Processing**: Claude API call with temperature=0 for consistency
4. **Output Parsing**: Pydantic model validation and type conversion

Example chain setup for entity analysis:

[pyseoanalyzer/llm_analyst.py:92-100]()

**Sources:** [pyseoanalyzer/llm_analyst.py:70-222]()

## Analysis Types

### Entity Analysis
Evaluates entity optimization and knowledge panel readiness by analyzing:
- Entity understanding and validation
- Brand credibility signals
- Entity relationships and mentions
- Schema markup effectiveness

### Credibility Analysis  
Assesses content credibility using N-E-E-A-T-T principles:
- **N**ewness - Content freshness
- **E**xpertise - Author credentials
- **E**xperience - Practical experience signals
- **A**uthoritativeness - Domain authority
- **T**rustborthiness - Trust signals
- **T**ransparency - Clear authorship and sourcing

### Conversational Analysis
Evaluates readiness for conversational search and AI platforms:
- Query pattern matching
- Intent coverage across the funnel
- Natural language understanding
- Follow-up content availability

### Platform Presence Analysis
Analyzes visibility across different platforms:
- Search engines (Google, Bing)
- Knowledge graphs
- AI platforms (ChatGPT, Bard)
- Social platforms

**Sources:** [pyseoanalyzer/llm_analyst.py:75-190]()

## Output Structure

The AI enhancement returns a structured output with multiple levels of detail:

| Section | Content | Source |
|---------|---------|---------|
| `summary` | Aggregated scores across all analysis types | Calculated from individual analysis results |
| `detailed_analysis` | Complete results from all analysis chains | Raw analysis outputs with recommendations |
| `quick_wins` | Immediate actionable items | Generated by recommendations chain |
| `strategic_recommendations` | Long-term strategy recommendations | Generated by recommendations chain |

The output formatting is handled by the `_format_output` method which calculates summary scores and organizes results:

[pyseoanalyzer/llm_analyst.py:263-289]()

**Sources:** [pyseoanalyzer/llm_analyst.py:263-289]()

## Integration with Main Analysis

The AI enhancement integrates with the core analysis system through the `enhanced_modern_analyze` function, which wraps the standard `analyze` function and conditionally adds AI insights:

[pyseoanalyzer/llm_analyst.py:293-310]()

The integration requires:
- `ANTHROPIC_API_KEY` environment variable for Claude API access
- `python-dotenv` for environment variable loading
- Async execution context for parallel analysis chains

When an API key is provided, the system:
1. Runs the standard SEO analysis
2. Passes results to `LLMSEOEnhancer` for AI enhancement
3. Returns combined results with both technical and AI-powered insights

**Sources:** [pyseoanalyzer/llm_analyst.py:1-13](), [pyseoanalyzer/llm_analyst.py:293-310]()

---

# Page: HTTP Client and Utilities

# HTTP Client and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/analyzer.py](pyseoanalyzer/analyzer.py)
- [pyseoanalyzer/http.py](pyseoanalyzer/http.py)
- [pyseoanalyzer/stopwords.py](pyseoanalyzer/stopwords.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_http.py](tests/test_http.py)

</details>



This document covers the HTTP client implementation and supporting utilities that handle web requests and text processing within the pyseoanalyzer system. The HTTP client provides robust, configured web request capabilities, while utilities like stopwords filtering support text analysis operations.

For information about how the HTTP client integrates with page content extraction and analysis, see [Page Analysis](#3.3). For details about website crawling that uses these HTTP capabilities, see [Website Crawling](#3.2).

## HTTP Client Implementation

The core HTTP functionality is implemented through the `Http` class in [pyseoanalyzer/http.py:6-21](). This class provides a configured `urllib3.PoolManager` with appropriate timeouts, SSL certificate verification, and user agent headers.

### HTTP Client Architecture

```mermaid
graph TB
    subgraph "HTTP Client Layer"
        HttpClass["Http class"]
        HttpInstance["http singleton"]
        PoolManager["urllib3.PoolManager"]
    end
    
    subgraph "Configuration"
        Timeouts["Timeout(connect=2.0, read=7.0)"]
        SSL["SSL cert verification"]
        UserAgent["Mozilla User-Agent"]
        CertStore["certifi.where()"]
    end
    
    subgraph "External Dependencies"
        Urllib3["urllib3"]
        Certifi["certifi"]
    end
    
    HttpClass --> HttpInstance
    HttpInstance --> PoolManager
    PoolManager --> Timeouts
    PoolManager --> SSL
    PoolManager --> UserAgent
    SSL --> CertStore
    
    PoolManager --> Urllib3
    CertStore --> Certifi
```

Sources: [pyseoanalyzer/http.py:1-21]()

The `Http` class constructor configures several critical settings:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Connect Timeout | 2.0 seconds | Fast failure for unreachable hosts |
| Read Timeout | 7.0 seconds | Reasonable time for content download |
| SSL Verification | Required | Security compliance |
| Certificate Store | certifi bundle | Trusted CA certificates |
| User Agent | Mozilla/5.0 | Standard browser identification |

The implementation creates a singleton instance `http` at the module level [pyseoanalyzer/http.py:21](), making it readily available throughout the application.

### HTTP Request Interface

The `Http` class exposes a simple `get` method [pyseoanalyzer/http.py:17-18]() that wraps the underlying `PoolManager.request` call:

```python
def get(self, url):
    return self.http.request("GET", url)
```

This method returns a `urllib3.HTTPResponse` object containing the response data, headers, and status information.

Sources: [pyseoanalyzer/http.py:17-18]()

## System Integration

The HTTP client integrates into the broader SEO analysis system through several pathways:

```mermaid
graph LR
    subgraph "Analysis Components"
        Website["Website class"]
        Page["Page class"]
        Analyzer["analyzer.analyze()"]
    end
    
    subgraph "HTTP Layer"
        HttpSingleton["http singleton"]
        HttpClass["Http class"]
        PoolManager["PoolManager"]
    end
    
    subgraph "Content Processing"
        BeautifulSoup["BeautifulSoup parsing"]
        Trafilatura["trafilatura extraction"]
        ContentAnalysis["Content analysis"]
    end
    
    Website --> HttpSingleton
    Page --> HttpSingleton
    HttpSingleton --> HttpClass
    HttpClass --> PoolManager
    
    PoolManager --> BeautifulSoup
    PoolManager --> Trafilatura
    BeautifulSoup --> ContentAnalysis
    Trafilatura --> ContentAnalysis
```

Sources: [pyseoanalyzer/http.py:21](), [pyseoanalyzer/analyzer.py:27-34]()

The `http` singleton is imported and used by components that need to fetch web content. The standardized configuration ensures consistent behavior across all HTTP requests made by the system.

## Text Processing Utilities

The `stopwords` module provides English language stopwords filtering capabilities essential for keyword analysis and text processing.

### Stopwords Implementation

The `ENGLISH_STOP_WORDS` constant [pyseoanalyzer/stopwords.py:4-323]() contains a comprehensive set of 317 common English words that are typically filtered out during text analysis:

```mermaid
graph TB
    subgraph "Text Processing Pipeline"
        RawText["Raw page content"]
        TokenSplit["Word tokenization"]
        StopwordFilter["Stopword filtering"]
        KeywordAnalysis["Keyword counting"]
    end
    
    subgraph "Stopword Data"
        StopwordSet["ENGLISH_STOP_WORDS"]
        GlasgowSource["Glasgow IR Group source"]
    end
    
    RawText --> TokenSplit
    TokenSplit --> StopwordFilter
    StopwordFilter --> KeywordAnalysis
    StopwordFilter --> StopwordSet
    StopwordSet --> GlasgowSource
```

Sources: [pyseoanalyzer/stopwords.py:1-4](), [pyseoanalyzer/stopwords.py:4-323]()

The stopwords list is sourced from the Glasgow Information Retrieval Group and includes common articles, prepositions, pronouns, and other non-content words like:

- Articles: "a", "an", "the"
- Prepositions: "in", "on", "at", "by", "for"
- Pronouns: "he", "she", "it", "they"
- Conjunctions: "and", "or", "but"
- Common verbs: "is", "was", "have", "do"

The implementation uses a `frozenset` for optimal lookup performance during text processing operations.

## Error Handling and Reliability

The HTTP client includes several reliability features:

### Timeout Configuration
- **Connect timeout** (2 seconds): Prevents hanging on unreachable hosts
- **Read timeout** (7 seconds): Allows sufficient time for content download while preventing indefinite waits

### SSL Security
- **Certificate verification**: Required for all HTTPS requests
- **Certificate store**: Uses the `certifi` package's trusted CA bundle
- **Security by default**: No option to disable certificate verification

Sources: [pyseoanalyzer/http.py:10-14]()

## Testing and Validation

The HTTP client functionality is validated through unit tests:

```mermaid
graph LR
    subgraph "Test Suite"
        TestHttp["test_http()"]
        TestUrl["sethserver.com/tests/utf8.html"]
        HttpInstance["http.http.get()"]
    end
    
    TestHttp --> HttpInstance
    HttpInstance --> TestUrl
```

Sources: [tests/test_http.py:4-5]()

The test validates that the HTTP client can successfully fetch content from a UTF-8 encoded test page, ensuring both connectivity and character encoding handling work correctly.

## Usage Patterns

The HTTP client and utilities are designed for the following usage patterns:

### Direct HTTP Usage
Components import the singleton and make requests directly:
```python
from pyseoanalyzer.http import http
response = http.get(url)
```

### Stopword Filtering
Text processing components filter common words:
```python
from pyseoanalyzer.stopwords import ENGLISH_STOP_WORDS
content_words = [w for w in tokens if w.lower() not in ENGLISH_STOP_WORDS]
```

### Integration Points
- **Page content fetching**: Primary use case for HTTP client
- **Sitemap retrieval**: Used by website crawling functionality  
- **Keyword analysis**: Stopwords filtering improves content analysis quality
- **N-gram processing**: Stopwords are filtered from bigram and trigram analysis

Sources: [pyseoanalyzer/http.py:21](), [pyseoanalyzer/stopwords.py:4](), [pyseoanalyzer/analyzer.py:47-78]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyseoanalyzer/__init__.py](pyseoanalyzer/__init__.py)
- [pyseoanalyzer/__main__.py](pyseoanalyzer/__main__.py)

</details>



This document provides a comprehensive reference for all public APIs, configuration options, and interfaces available in the pyseoanalyzer project. It covers both the Python programmatic API and the command-line interface, as well as configuration parameters and environment variables.

For detailed usage examples and getting started guides, see [Getting Started](#2). For information about the internal architecture and components, see [Core Components](#3).

## API Overview

The pyseoanalyzer project provides two primary interfaces for users: a Python API centered around the `analyze` function, and a command-line interface. Both interfaces provide access to the same underlying SEO analysis capabilities.

```mermaid
graph TB
    subgraph "Public APIs"
        PythonAPI["analyze() Function"]
        CLI["python-seo-analyzer CLI"]
        ModuleCLI["python -m pyseoanalyzer"]
    end
    
    subgraph "Core Parameters"
        Site["site: str (required)"]
        Sitemap["sitemap: str (optional)"]
        AnalyzeHeadings["analyze_headings: bool"]
        AnalyzeExtra["analyze_extra_tags: bool"]
        FollowLinks["follow_links: bool"]
        RunLLM["run_llm_analysis: bool"]
    end
    
    subgraph "Output Options"
        JSONOutput["JSON Output"]
        HTMLOutput["HTML Output (Jinja2)"]
    end
    
    subgraph "Configuration"
        EnvVars["Environment Variables"]
        APIKeys["ANTHROPIC_API_KEY"]
    end
    
    PythonAPI --> Site
    CLI --> Site
    ModuleCLI --> Site
    
    PythonAPI --> Sitemap
    CLI --> Sitemap
    ModuleCLI --> Sitemap
    
    PythonAPI --> AnalyzeHeadings
    CLI --> AnalyzeHeadings
    ModuleCLI --> AnalyzeHeadings
    
    PythonAPI --> AnalyzeExtra
    CLI --> AnalyzeExtra
    ModuleCLI --> AnalyzeExtra
    
    PythonAPI --> FollowLinks
    CLI --> FollowLinks
    ModuleCLI --> FollowLinks
    
    PythonAPI --> RunLLM
    CLI --> RunLLM
    ModuleCLI --> RunLLM
    
    PythonAPI --> JSONOutput
    CLI --> JSONOutput
    CLI --> HTMLOutput
    ModuleCLI --> JSONOutput
    ModuleCLI --> HTMLOutput
    
    RunLLM --> APIKeys
    APIKeys --> EnvVars
```

Sources: [pyseoanalyzer/__init__.py:25](), [pyseoanalyzer/__main__.py:9-70](), [README.md:113-165]()

## Core API Structure

The API is built around a single main function that orchestrates the entire SEO analysis process, with different interfaces providing access to the same underlying functionality.

```mermaid
graph LR
    subgraph "Entry Points"
        AnalyzeFunc["analyze()"]
        MainModule["__main__.main()"]
        CLIEntry["python-seo-analyzer"]
    end
    
    subgraph "Parameter Processing"
        SiteParam["site: str"]
        SitemapParam["sitemap: Optional[str]"]
        HeadingsParam["analyze_headings: bool = False"]
        ExtraParam["analyze_extra_tags: bool = False"]
        LinksParam["follow_links: bool = True"]
        LLMParam["run_llm_analysis: bool = False"]
    end
    
    subgraph "Output Processing"
        ResultDict["Dict[str, Any]"]
        JSONFormatter["json.dumps()"]
        HTMLFormatter["jinja2.Template.render()"]
    end
    
    MainModule --> AnalyzeFunc
    CLIEntry --> MainModule
    
    AnalyzeFunc --> SiteParam
    AnalyzeFunc --> SitemapParam
    AnalyzeFunc --> HeadingsParam
    AnalyzeFunc --> ExtraParam
    AnalyzeFunc --> LinksParam
    AnalyzeFunc --> LLMParam
    
    AnalyzeFunc --> ResultDict
    ResultDict --> JSONFormatter
    ResultDict --> HTMLFormatter
```

Sources: [pyseoanalyzer/__init__.py:25](), [pyseoanalyzer/__main__.py:63-84]()

## Parameter Reference

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `site` | `str` | Required | URL of the website to analyze |
| `sitemap` | `Optional[str]` | `None` | URL or path to sitemap.xml file |
| `analyze_headings` | `bool` | `False` | Enable analysis of heading tags (h1-h6) |
| `analyze_extra_tags` | `bool` | `False` | Enable analysis of additional HTML tags |
| `follow_links` | `bool` | `True` | Follow internal links for comprehensive analysis |
| `run_llm_analysis` | `bool` | `False` | Enable AI-powered content analysis |

### CLI-Specific Parameters

| Flag | Long Form | Type | Description |
|------|-----------|------|-------------|
| `-s` | `--sitemap` | `str` | Sitemap URL or file path |
| `-f` | `--output-format` | `str` | Output format: `json` or `html` |
| | `--analyze-headings` | `flag` | Enable heading tag analysis |
| | `--analyze-extra-tags` | `flag` | Enable extra tag analysis |
| | `--no-follow-links` | `flag` | Disable link following (inverted logic) |
| | `--run-llm-analysis` | `flag` | Enable LLM analysis |
| | `--version` | `flag` | Display version information |

Sources: [pyseoanalyzer/__main__.py:18-60](), [README.md:118-143]()

## Environment Variables

The analyzer supports configuration through environment variables, particularly for AI features:

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `ANTHROPIC_API_KEY` | API key for Anthropic Claude AI service | LLM analysis features |

Sources: [README.md:154]()

## Version Information

The package version is dynamically determined using Python's `importlib.metadata` system, reading from the installed package metadata rather than hardcoded values.

```mermaid
graph LR
    subgraph "Version Resolution"
        ImportLib["importlib.metadata"]
        PackageName["__package__ = 'pyseoanalyzer'"]
        VersionVar["__version__"]
        Fallback["'0.0.0-unknown'"]
    end
    
    ImportLib --> PackageName
    PackageName --> VersionVar
    PackageName --> Fallback
    
    subgraph "Usage Points"
        CLIVersion["--version flag"]
        PythonVersion["pyseoanalyzer.__version__"]
    end
    
    VersionVar --> CLIVersion
    VersionVar --> PythonVersion
```

Sources: [pyseoanalyzer/__init__.py:6-23](), [pyseoanalyzer/__main__.py:19]()

## API Interface Details

For comprehensive documentation of specific API components:

- **Python API**: See [Python API](#4.1) for detailed function signatures, parameter descriptions, and usage examples
- **Command Line Interface**: See [Command Line Interface](#4.2) for complete CLI reference with all options and usage patterns  
- **Configuration**: See [Configuration and Dependencies](#4.3) for environment variables, dependency requirements, and advanced configuration options

## Return Value Structure

The `analyze` function returns a dictionary containing the complete analysis results. The structure includes website metadata, page-level analysis, SEO metrics, and optional AI insights when enabled.

Sources: [README.md:116-124](), [pyseoanalyzer/__main__.py:63-84]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/__init__.py](pyseoanalyzer/__init__.py)
- [pyseoanalyzer/analyzer.py](pyseoanalyzer/analyzer.py)
- [pyseoanalyzer/http.py](pyseoanalyzer/http.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This page documents the Python API for the pyseoanalyzer library, which provides programmatic access to SEO analysis functionality. The Python API centers around the `analyze` function that performs comprehensive SEO analysis of websites and returns structured data.

For command-line usage, see [Command Line Interface](#4.2). For configuration options and environment variables, see [Configuration and Dependencies](#4.3).

## Installation and Import

The library is available via pip and exposes its main functionality through a single import:

```python
from pyseoanalyzer import analyze
```

The `analyze` function is the primary entry point exported from [pyseoanalyzer/__init__.py:25]() and implemented in [pyseoanalyzer/analyzer.py:10-87]().

## Core Function Signature

The `analyze` function provides the complete SEO analysis capability:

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

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | `str` | Required | Base URL of the website to analyze |
| `sitemap_url` | `str` | `None` | Optional sitemap XML URL for comprehensive crawling |
| `analyze_headings` | `bool` | `False` | Enable detailed heading structure analysis |
| `analyze_extra_tags` | `bool` | `False` | Include analysis of additional HTML meta tags |
| `follow_links` | `bool` | `True` | Whether to crawl internal links found on pages |
| `run_llm_analysis` | `bool` | `False` | Enable AI-powered SEO insights using LLM |

Sources: [pyseoanalyzer/analyzer.py:10-17](), [tests/test_analyzer.py:149-168]()

## Return Data Structure

The `analyze` function returns a dictionary with the following structure:

```python
{
    "pages": [],           # List of analyzed page dictionaries
    "keywords": [],        # Sorted keyword frequency data
    "errors": [],          # Any errors encountered during analysis
    "total_time": 0.0,     # Analysis execution time in seconds
    "duplicate_pages": []  # Groups of pages with identical content
}
```

### Page Data Structure

Each page in the `pages` list contains data from the `Page.as_dict()` method, including:
- `url`: Page URL
- `title`: Page title
- `description`: Meta description
- `word_count`: Content word count
- Additional fields based on analysis options

Sources: [pyseoanalyzer/analyzer.py:38-39](), [tests/test_analyzer.py:27-33]()

## Basic Usage Examples

### Simple Website Analysis

```python
from pyseoanalyzer import analyze

# Basic analysis with link following
result = analyze("https://example.com")
print(f"Analyzed {len(result['pages'])} pages")
print(f"Found {len(result['keywords'])} high-frequency keywords")
```

### Single Page Analysis

```python
# Analyze only the specified URL
result = analyze("https://example.com", follow_links=False)
```

### Comprehensive Analysis with Sitemap

```python
# Full analysis using sitemap
result = analyze(
    "https://example.com",
    sitemap_url="https://example.com/sitemap.xml",
    analyze_headings=True,
    analyze_extra_tags=True,
    run_llm_analysis=True
)
```

Sources: [tests/test_analyzer.py:39-86](), [tests/test_analyzer.py:149-168]()

## API Function Flow Diagram

```mermaid
flowchart TD
    Start["`analyze() called`"] --> Timer["`start_time = time.time()`"]
    Timer --> InitOutput["`Initialize output dict`"]
    InitOutput --> CreateWebsite["`Website() constructor`"]
    CreateWebsite --> Crawl["`site.crawl()`"]
    Crawl --> ProcessPages["`Extract page.as_dict()`"]
    ProcessPages --> FindDuplicates["`Process content_hashes`"]
    FindDuplicates --> ExtractKeywords["`Sort wordcount, bigrams, trigrams`"]
    ExtractKeywords --> FilterKeywords["`Filter counts > 4`"]
    FilterKeywords --> CalcTime["`calc_total_time(start_time)`"]
    CalcTime --> Return["`Return output dict`"]
    
    subgraph "Website Processing"
        CreateWebsite --> WebsiteParams["`base_url, sitemap, analyze_headings,
        analyze_extra_tags, follow_links, run_llm_analysis`"]
    end
    
    subgraph "Keyword Processing"
        ExtractKeywords --> SortWords["`sorted_words`"]
        ExtractKeywords --> SortBigrams["`sorted_bigrams`"] 
        ExtractKeywords --> SortTrigrams["`sorted_trigrams`"]
    end
```

Sources: [pyseoanalyzer/analyzer.py:18-87]()

## Code Entity Integration Diagram

```mermaid
graph TB
    subgraph "Python API Layer"
        AnalyzeFunc["`analyze() function
        pyseoanalyzer/analyzer.py:10`"]
        CalcTimeFunc["`calc_total_time() function
        pyseoanalyzer/analyzer.py:6`"]
    end
    
    subgraph "Core Classes"
        WebsiteClass["`Website class
        pyseoanalyzer/website.py`"]
        PageClass["`Page class  
        pyseoanalyzer/page.py`"]
    end
    
    subgraph "Data Processing"
        CrawledPages["`site.crawled_pages`"]
        ContentHashes["`site.content_hashes`"]
        WordCount["`site.wordcount`"]
        Bigrams["`site.bigrams`"] 
        Trigrams["`site.trigrams`"]
        PageAsDict["`page.as_dict()`"]
    end
    
    subgraph "Output Structure"
        OutputPages["`output['pages']`"]
        OutputKeywords["`output['keywords']`"]
        OutputErrors["`output['errors']`"]
        OutputTime["`output['total_time']`"]
        OutputDupes["`output['duplicate_pages']`"]
    end
    
    AnalyzeFunc --> WebsiteClass
    WebsiteClass --> PageClass
    WebsiteClass --> CrawledPages
    WebsiteClass --> ContentHashes
    WebsiteClass --> WordCount
    WebsiteClass --> Bigrams
    WebsiteClass --> Trigrams
    
    PageClass --> PageAsDict
    CrawledPages --> OutputPages
    ContentHashes --> OutputDupes
    WordCount --> OutputKeywords
    Bigrams --> OutputKeywords
    Trigrams --> OutputKeywords
    
    CalcTimeFunc --> OutputTime
```

Sources: [pyseoanalyzer/analyzer.py:10-87](), [tests/test_analyzer.py:38-86]()

## Keyword Processing

The API automatically processes text content to generate keyword frequency data:

- **Word filtering**: Only keywords with count > 4 are included
- **N-gram analysis**: Includes unigrams, bigrams, and trigrams
- **Sorting**: Results sorted by frequency in descending order
- **Data format**: Each keyword entry contains `word` and `count` fields

The processing logic extracts from three data sources and combines them:

```python
sorted_words = sorted(site.wordcount.items(), key=itemgetter(1), reverse=True)
sorted_bigrams = sorted(site.bigrams.items(), key=itemgetter(1), reverse=True) 
sorted_trigrams = sorted(site.trigrams.items(), key=itemgetter(1), reverse=True)
```

Sources: [pyseoanalyzer/analyzer.py:47-83](), [tests/test_analyzer.py:172-200]()

## Duplicate Content Detection

The API automatically identifies pages with identical content hashes:

- **Detection method**: Uses content hash comparison from `site.content_hashes`
- **Output format**: Groups of URLs sharing the same content hash
- **Threshold**: Only groups with more than one URL are reported

Example duplicate detection result:
```python
"duplicate_pages": [
    ["https://example.com/page1", "https://example.com/page2"],
    ["https://example.com/about", "https://example.com/about-us"]
]
```

Sources: [pyseoanalyzer/analyzer.py:41-45](), [tests/test_analyzer.py:92-136]()

## Error Handling

Errors encountered during crawling and analysis are captured in the `errors` field of the output. These typically include:

- Network connectivity issues
- Invalid URLs or redirects  
- Content parsing errors
- Access denied or rate limiting

The errors list provides debugging information without stopping the overall analysis process.

Sources: [pyseoanalyzer/analyzer.py:23]()

## Performance Timing

The API includes automatic performance timing:

- **Start time**: Captured at function entry with `time.time()`
- **End calculation**: Uses `calc_total_time(start_time)` helper function
- **Resolution**: Floating point seconds with sub-second precision
- **Coverage**: Includes entire analysis pipeline from Website creation to final output

Sources: [pyseoanalyzer/analyzer.py:6-7](), [pyseoanalyzer/analyzer.py:18](), [pyseoanalyzer/analyzer.py:85](), [tests/test_analyzer.py:10-16]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyseoanalyzer/__main__.py](pyseoanalyzer/__main__.py)
- [test.py](test.py)

</details>



This document covers the command-line interface (CLI) for the pyseoanalyzer tool, including all available commands, arguments, and usage patterns. The CLI provides direct access to the core SEO analysis functionality through terminal commands.

For information about using the Python API directly, see [Python API](#4.1). For Docker-specific usage patterns, see [Docker Usage](#2.3).

## CLI Entry Points

The pyseoanalyzer package provides multiple command-line entry points for different use cases:

| Command | File | Purpose |
|---------|------|---------|
| `python-seo-analyzer` | [pyseoanalyzer/__main__.py:13-87]() | Primary CLI entry point with full feature set |
| `seoanalyze` | [pyseoanalyzer/__main__.py:13-87]() | Alias for primary CLI (used in Docker) |
| `python -m pyseoanalyzer` | [pyseoanalyzer/__main__.py:86-87]() | Module execution entry point |
| `test.py` | [test.py:1-62]() | Development CLI wrapper with file output |

### CLI Architecture Flow

```mermaid
flowchart TD
    CLI["python-seo-analyzer"] --> ArgParser["argparse.ArgumentParser"]
    Module["python -m pyseoanalyzer"] --> ArgParser
    TestCLI["test.py"] --> TestParser["Test Argument Parser"]
    
    ArgParser --> SiteArg["site (required)"]
    ArgParser --> SitemapArg["--sitemap"]
    ArgParser --> FormatArg["--output-format"]
    ArgParser --> HeadingArg["--analyze-headings"]
    ArgParser --> ExtraArg["--analyze-extra-tags"]
    ArgParser --> LinksArg["--no-follow-links"]
    ArgParser --> LLMArg["--run-llm-analysis"]
    ArgParser --> VersionArg["--version"]
    
    TestParser --> TestSiteArg["site (required)"]
    TestParser --> TestSitemapArg["--sitemap"]
    TestParser --> TestFormatArg["--output-format"]
    TestParser --> DiskArg["--disk"]
    
    SiteArg --> AnalyzeCall["analyze() function"]
    SitemapArg --> AnalyzeCall
    HeadingArg --> AnalyzeCall
    ExtraArg --> AnalyzeCall
    LinksArg --> AnalyzeCall
    LLMArg --> AnalyzeCall
    
    TestSiteArg --> TestAnalyzeCall["analyze() function"]
    TestSitemapArg --> TestAnalyzeCall
    
    AnalyzeCall --> OutputHandler["Output Processing"]
    TestAnalyzeCall --> TestOutputHandler["Test Output Processing"]
    
    FormatArg --> OutputHandler
    OutputHandler --> JSONOut["JSON to stdout"]
    OutputHandler --> HTMLOut["HTML via Jinja2"]
    
    TestFormatArg --> TestOutputHandler
    DiskArg --> TestOutputHandler
    TestOutputHandler --> TestJSONOut["JSON output"]
    TestOutputHandler --> TestHTMLOut["HTML output"]
    TestOutputHandler --> FileOut["File output"]
```

Sources: [pyseoanalyzer/__main__.py:13-87](), [test.py:1-62]()

## Command Line Arguments

### Required Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `site` | string | URL of the website to analyze (positional argument) |

### Optional Arguments

| Short | Long | Type | Default | Description |
|-------|------|------|---------|-------------|
| `-s` | `--sitemap` | string | None | URL or path to sitemap.xml to seed crawler |
| `-f` | `--output-format` | choice | `json` | Output format: `json` or `html` |
| | `--analyze-headings` | flag | False | Analyze heading tags (h1-h6) |
| | `--analyze-extra-tags` | flag | False | Analyze additional HTML tags |
| | `--no-follow-links` | flag | True | Disable following internal links |
| | `--run-llm-analysis` | flag | False | Enable AI-powered analysis |
| | `--version` | flag | - | Show version information |

### Test CLI Additional Arguments

The `test.py` wrapper includes an additional argument not available in the main CLI:

| Short | Long | Type | Default | Description |
|-------|------|------|---------|-------------|
| `-d` | `--disk` | choice | `y` | Save output to disk: `y` or `n` |

## Argument Processing Flow

```mermaid
flowchart TD
    Start["CLI Invocation"] --> ParseArgs["arg_parser.parse_args()"]
    
    ParseArgs --> ValidateArgs["Argument Validation"]
    ValidateArgs --> BuildParams["Build analyze() Parameters"]
    
    subgraph "Parameter Mapping"
        BuildParams --> SiteParam["site: args.site"]
        BuildParams --> SitemapParam["sitemap: args.sitemap"]
        BuildParams --> HeadingsParam["analyze_headings: args.analyze_headings"]
        BuildParams --> ExtraParam["analyze_extra_tags: args.analyze_extra_tags"]
        BuildParams --> LinksParam["follow_links: args.no_follow_links"]
        BuildParams --> LLMParam["run_llm_analysis: args.run_llm_analysis"]
    end
    
    SiteParam --> CallAnalyze["analyze() function call"]
    SitemapParam --> CallAnalyze
    HeadingsParam --> CallAnalyze
    ExtraParam --> CallAnalyze
    LinksParam --> CallAnalyze
    LLMParam --> CallAnalyze
    
    CallAnalyze --> ProcessOutput["Output Processing"]
    
    subgraph "Output Handling"
        ProcessOutput --> CheckFormat{"args.output_format"}
        CheckFormat -->|"json"| JSONOutput["json.dumps() to stdout"]
        CheckFormat -->|"html"| HTMLProcess["Jinja2 Template Processing"]
        HTMLProcess --> HTMLOutput["HTML to stdout"]
    end
```

Sources: [pyseoanalyzer/__main__.py:15-84](), [test.py:13-61]()

## Output Formats

### JSON Output (Default)

The default output format produces structured JSON data written to stdout:

```bash
python-seo-analyzer https://example.com/ --output-format json
```

The JSON output includes:
- Site metadata and analysis results
- Page-by-page analysis data  
- SEO recommendations
- Error information if applicable

The JSON formatting uses [pyseoanalyzer/__main__.py:83]() with `indent=4` and `separators=(",", ": ")` for readable output.

### HTML Output

HTML output generates a formatted report using Jinja2 templates:

```bash
python-seo-analyzer https://example.com/ --output-format html
```

The HTML generation process:
1. Loads Jinja2 environment from [pyseoanalyzer/__main__.py:76-77]()
2. Uses template from `templates/index.html`
3. Renders analysis results into HTML format
4. Outputs complete HTML document to stdout

## Usage Examples

### Basic Website Analysis

```bash
# Analyze a single website
python-seo-analyzer https://example.com/

# Analyze with sitemap
python-seo-analyzer https://example.com/ --sitemap https://example.com/sitemap.xml
```

### Enhanced Analysis Options

```bash
# Enable heading analysis
python-seo-analyzer https://example.com/ --analyze-headings

# Enable additional tag analysis
python-seo-analyzer https://example.com/ --analyze-extra-tags

# Disable link following for faster analysis
python-seo-analyzer https://example.com/ --no-follow-links
```

### AI-Enhanced Analysis

```bash
# Run with LLM analysis (requires ANTHROPIC_API_KEY environment variable)
export ANTHROPIC_API_KEY="your-api-key"
python-seo-analyzer https://example.com/ --run-llm-analysis
```

### Output Redirection

```bash
# Save JSON output to file
python-seo-analyzer https://example.com/ > analysis.json

# Save HTML output to file  
python-seo-analyzer https://example.com/ --output-format html > report.html
```

### Module Execution

```bash
# Run as Python module
python -m pyseoanalyzer https://example.com/ -f html > results.html
```

## Docker Integration

The CLI integrates seamlessly with Docker containers. The Docker image uses `seoanalyze` as the entry point command:

```bash
# Basic Docker usage
docker run --rm sethblack/python-seo-analyzer https://example.com/

# With AI analysis
docker run --rm -e ANTHROPIC_API_KEY="key" sethblack/python-seo-analyzer https://example.com/ --run-llm-analysis

# Output to host filesystem
docker run --rm -v "$(pwd):/app/output" sethblack/python-seo-analyzer \
  /bin/sh -c "seoanalyze https://example.com/ --output-format html > /app/output/results.html"
```

## Error Handling

The CLI implements standard error handling patterns:

- Invalid URLs result in connection errors
- Missing required arguments show usage help
- Invalid output format choices are rejected by argparse
- SSL errors are handled gracefully with fallback suggestions
- Missing AI API keys are handled by the underlying analysis engine

Version information is available via [pyseoanalyzer/__main__.py:19]() using the `--version` flag.

Sources: [README.md:92-165](), [pyseoanalyzer/__main__.py:13-87](), [test.py:1-62]()

---

# Page: Configuration and Dependencies

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document covers the configuration options, dependency requirements, and environment setup for the pyseoanalyzer tool. It details how dependencies are managed, what configuration methods are available, and how to properly set up the environment for different use cases.

For information about installation procedures, see [Installation](#2.1). For development environment setup, see [Development Environment](#6.3).

## Overview

The pyseoanalyzer tool uses a carefully managed set of dependencies and supports multiple configuration methods to accommodate different deployment scenarios, from local development to containerized production environments. Configuration primarily handles API keys for AI features and runtime behavior settings.

## Dependency Architecture

The project uses a tiered dependency structure with core analysis functionality, web processing capabilities, AI enhancement features, and development/testing tools.

### Dependency Categories

```mermaid
graph TB
    subgraph "Core Analysis Dependencies"
        BS4["beautifulsoup4==4.13.3"]
        LXML["lxml==5.3.1"]
        TRAF["trafilatura==2.0.0"]
        URLLIB3["urllib3==2.5.0"]
        CERTIFI["certifi==2025.1.31"]
    end
    
    subgraph "AI Enhancement Dependencies" 
        LC["langchain==0.3.22"]
        LCA["langchain-anthropic==0.3.10"]
        DOTENV["python-dotenv==1.1.0"]
    end
    
    subgraph "Template and Output Dependencies"
        JINJA["Jinja2==3.1.6"]
        MARKUP["MarkupSafe==3.0.2"]
    end
    
    subgraph "Development Dependencies"
        PYTEST["pytest==8.3.2"]
        PYTEST_MOCK["pytest-mock==3.14.0"]
    end
    
    BS4 --> WebCrawling["Website.crawl()"]
    LXML --> ContentExtraction["Page.analyze()"]
    TRAF --> ContentExtraction
    URLLIB3 --> HTTPClient["HTTP requests"]
    
    LC --> AIAnalysis["LLMSEOEnhancer"]
    LCA --> AIAnalysis
    DOTENV --> ConfigLoading["Environment config"]
    
    JINJA --> ReportGeneration["HTML reports"]
    MARKUP --> ReportGeneration
    
    PYTEST --> TestSuite["Test execution"]
    PYTEST_MOCK --> TestSuite
```

Sources: [requirements.txt:1-12](), [pyproject.toml:11-22]()

### Dependency Mapping to System Components

| Dependency | Version | Component Usage | Purpose |
|------------|---------|-----------------|---------|
| `beautifulsoup4` | 4.13.3 | `Website`, `Page` classes | HTML/XML parsing and DOM manipulation |
| `lxml` | 5.3.1 | `Page.analyze()` | Fast XML/HTML parsing backend |
| `trafilatura` | 2.0.0 | `Page` content extraction | Clean text extraction from web pages |
| `urllib3` | 2.5.0 | HTTP client utilities | Low-level HTTP connection handling |
| `certifi` | 2025.1.31 | TLS/SSL verification | Certificate authority bundle |
| `langchain` | 0.3.22 | `LLMSEOEnhancer` | LLM abstraction framework |
| `langchain-anthropic` | 0.3.10 | `LLMSEOEnhancer` | Anthropic Claude API integration |
| `Jinja2` | 3.1.6 | Report generation | HTML template rendering |
| `MarkupSafe` | 3.0.2 | Template security | Safe markup handling |
| `python-dotenv` | 1.1.0 | Configuration loading | Environment variable management |

Sources: [requirements.txt:1-12](), [pyproject.toml:11-22]()

## Configuration Methods

The pyseoanalyzer supports multiple configuration approaches depending on the deployment context and user preferences.

### Configuration Hierarchy

```mermaid
graph TB
    CLIArgs["CLI Arguments"] --> ConfigMerge["Configuration Merge"]
    EnvVars["Environment Variables"] --> ConfigMerge
    DotEnv[".env Files"] --> ConfigMerge
    Defaults["Default Values"] --> ConfigMerge
    
    ConfigMerge --> AnalyzeFunction["analyze() function"]
    ConfigMerge --> LLMEnhancer["LLMSEOEnhancer initialization"]
    ConfigMerge --> HTTPConfig["HTTP client configuration"]
    
    subgraph "Priority Order (Highest to Lowest)"
        P1["1. CLI Arguments"]
        P2["2. Environment Variables"] 
        P3["3. .env File Values"]
        P4["4. Default Values"]
    end
```

Sources: [pyproject.toml:52-53]()

### Environment Variables

The primary configuration method for API keys and runtime settings uses environment variables:

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `ANTHROPIC_API_KEY` | Anthropic Claude API authentication | For AI features | None |
| `DOTENV_PATH` | Custom .env file location | No | `.env` |

### CLI Configuration

The command-line interface accepts configuration through arguments processed by the `python-seo-analyzer` entry point defined in [pyproject.toml:52-53]().

### Dotenv File Support

The `python-dotenv==1.1.0` dependency enables loading configuration from `.env` files, providing a convenient method for local development and testing environments.

## Project Metadata and Build Configuration

### Package Configuration

The project uses modern Python packaging standards with `pyproject.toml` as the primary configuration file:

```mermaid
graph LR
    subgraph "Build System"
        Hatchling["hatchling build backend"] 
        PyprojectToml["pyproject.toml"]
    end
    
    subgraph "Package Metadata"
        Name["pyseoanalyzer"]
        Version["2025.4.3"]
        Author["Seth Black"]
        License["BSD License"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI Repository"]
        Scripts["CLI Entry Points"]
        Dependencies["Dependency Specification"]
    end
    
    PyprojectToml --> Hatchling
    PyprojectToml --> Name
    PyprojectToml --> Version
    PyprojectToml --> Author
    PyprojectToml --> License
    
    Hatchling --> PyPI
    Name --> Scripts
    Dependencies --> PyPI
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:5-10](), [pyproject.toml:52-53]()

### Python Version Requirements

The project requires Python 3.8 or higher as specified in [pyproject.toml:23](). This ensures compatibility with modern Python features while maintaining broad deployment compatibility.

### Package Classification

The project is classified for search engine optimization, web crawling, and developer tools usage:

- Development Status: Production/Stable
- Environment: Console application  
- Intended Audience: Developers
- License: BSD License
- Topics: Web indexing, text processing, HTTP tools

Sources: [pyproject.toml:37-50]()

## Dependency Management Strategy

### Version Pinning

All dependencies use exact version pinning to ensure reproducible builds and deployments. This strategy prevents unexpected behavior from dependency updates:

```mermaid
graph TB
    subgraph "Version Management Strategy"
        ExactPin["Exact Version Pinning"]
        Requirements["requirements.txt"]
        Pyproject["pyproject.toml dependencies"]
    end
    
    subgraph "Benefits"
        Reproducible["Reproducible Builds"]
        Stability["Runtime Stability"] 
        Testing["Predictable Testing"]
    end
    
    subgraph "Maintenance"
        Updates["Regular Updates"]
        Security["Security Patches"]
        Compatibility["Compatibility Testing"]
    end
    
    ExactPin --> Requirements
    ExactPin --> Pyproject
    
    Requirements --> Reproducible
    Pyproject --> Stability
    ExactPin --> Testing
    
    Reproducible --> Updates
    Stability --> Security
    Testing --> Compatibility
```

Sources: [requirements.txt:1-12](), [pyproject.toml:11-22]()

### Development vs Production Dependencies

The project separates testing dependencies from production requirements:

**Production Dependencies**: All dependencies in [pyproject.toml:11-22]() are required for runtime operation.

**Development Dependencies**: Testing tools like `pytest==8.3.2` and `pytest-mock==3.14.0` are specified in [requirements.txt:8-9]() for development environments.

## Package Distribution Configuration

### Manifest Configuration

The `MANIFEST.in` file controls which additional files are included in the distribution package:

- Documentation: `README.md`
- Legal: `LICENSE` 
- Templates: All files in `seoanalyzer/templates/`

Sources: [MANIFEST.in:1-3]()

### Entry Points

The package provides a console entry point `python-seo-analyzer` that maps to `pyseoanalyzer.__main__:main` for CLI usage.

Sources: [pyproject.toml:52-53]()

This configuration enables users to run the tool directly after installation without needing to know internal module paths.

---

# Page: Output and Reporting

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyseoanalyzer/templates/index.html](pyseoanalyzer/templates/index.html)
- [test.py](test.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the output formats, report structures, and reporting mechanisms used by the python-seo-analyzer tool. It explains how analysis results are formatted, rendered, and delivered to users through various output channels.

For information about running the analysis itself, see [Core Components](#3). For API details on the `analyze` function, see [Python API](#4.1).

## Output Formats

The python-seo-analyzer supports two primary output formats: JSON and HTML. The format selection determines how analysis results are presented and consumed.

### JSON Output Format

JSON is the default and primary output format, designed for programmatic consumption and integration with other tools. The `analyze` function in [pyseoanalyzer/analyzer.py]() returns a structured dictionary that can be serialized to JSON.

```mermaid
flowchart TD
    subgraph "JSON Output Generation"
        analyze["analyze()"]
        website["Website.crawled_pages"]
        pages["page.as_dict()"]
        keywords["Website.wordcount/bigrams/trigrams"]
        duplicates["Website.content_hashes"]
    end
    
    subgraph "JSON Structure"
        json_output["JSON Output"]
        pages_array["pages[]"]
        keywords_array["keywords[]"] 
        duplicates_array["duplicate_pages[]"]
        metadata["total_time, errors"]
    end
    
    analyze --> json_output
    website --> pages_array
    pages --> pages_array
    keywords --> keywords_array
    duplicates --> duplicates_array
    analyze --> metadata
    
    json_output --> pages_array
    json_output --> keywords_array
    json_output --> duplicates_array
    json_output --> metadata
```

*Sources: [tests/test_analyzer.py:67-85](), [pyseoanalyzer/analyzer.py]()*

### HTML Output Format

HTML output provides a web-based, interactive report suitable for human consumption. The HTML format is generated using Jinja2 templates that render the same underlying JSON data structure.

```mermaid
flowchart LR
    subgraph "HTML Generation Pipeline"
        json_data["JSON Output"]
        jinja_env["Jinja2.Environment"]
        template_loader["FileSystemLoader"]
        html_template["templates/index.html"]
        rendered_html["Rendered HTML"]
    end
    
    subgraph "Template Components"
        bootstrap["Bootstrap CSS/JS"]
        jquery["jQuery"]
        page_table["Page Analysis Table"]
        keyword_table["Keyword Analysis Table"]
        error_display["Error Display"]
    end
    
    json_data --> jinja_env
    template_loader --> jinja_env
    html_template --> jinja_env
    jinja_env --> rendered_html
    
    html_template --> bootstrap
    html_template --> jquery
    html_template --> page_table
    html_template --> keyword_table
    html_template --> error_display
```

*Sources: [test.py:44-55](), [pyseoanalyzer/templates/index.html]()*

## Report Structure

### JSON Report Schema

The JSON output follows a consistent schema with the following top-level structure:

| Field | Type | Description |
|-------|------|-------------|
| `pages` | Array | Individual page analysis results |
| `keywords` | Array | Keyword frequency analysis |
| `duplicate_pages` | Array | Groups of pages with identical content |
| `total_time` | Number | Analysis execution time in seconds |
| `errors` | Array | Error messages encountered during analysis |

*Sources: [tests/test_analyzer.py:68-85]()*

### Page Analysis Results

Each page in the `pages` array contains the following structure returned by the `as_dict()` method of the Page class:

```mermaid
graph TB
    subgraph "Page Analysis Data Flow"
        page_obj["Page Object"]
        analyze_page["Page.analyze()"]
        content_extraction["Content Extraction"]
        seo_analysis["SEO Analysis"]
        llm_analysis["LLM Analysis (Optional)"]
        as_dict["Page.as_dict()"]
    end
    
    subgraph "Page Output Fields"
        url["url"]
        title["title"] 
        description["description"]
        word_count["word_count"]
        content_hash["content_hash"]
        warnings["warnings[]"]
        links["links[]"]
        keywords["keywords{}"]
        llm_data["llm_analysis{}"]
    end
    
    page_obj --> analyze_page
    analyze_page --> content_extraction
    analyze_page --> seo_analysis
    analyze_page --> llm_analysis
    analyze_page --> as_dict
    
    as_dict --> url
    as_dict --> title
    as_dict --> description
    as_dict --> word_count
    as_dict --> content_hash
    as_dict --> warnings
    as_dict --> links
    as_dict --> keywords
    as_dict --> llm_data
```

*Sources: [tests/test_analyzer.py:22-34](), [tests/test_page.py:33-43]()*

### Keyword Analysis Results

Keywords are extracted from the Website's aggregated word frequency data and filtered based on occurrence thresholds:

```mermaid
graph LR
    subgraph "Keyword Processing"
        wordcount["Website.wordcount"]
        bigrams["Website.bigrams"]
        trigrams["Website.trigrams"]
        filter["Count > 4 Filter"]
        sort["Sort by Count DESC"]
        keyword_output["keywords[]"]
    end
    
    wordcount --> filter
    bigrams --> filter
    trigrams --> filter
    filter --> sort
    sort --> keyword_output
    
    subgraph "Keyword Entry"
        word_field["word"]
        count_field["count"]
    end
    
    keyword_output --> word_field
    keyword_output --> count_field
```

*Sources: [tests/test_analyzer.py:172-199]()*

### Duplicate Page Detection

Duplicate pages are identified by comparing content hashes and grouped for reporting:

| Field | Type | Description |
|-------|------|-------------|
| `duplicate_pages` | Array of Arrays | Each sub-array contains URLs with identical content |
| Content Hash | String | Used internally to group identical pages |

*Sources: [tests/test_analyzer.py:92-135]()*

## Report Generation Process

### CLI Report Generation

The `test.py` script demonstrates the complete report generation workflow:

```mermaid
flowchart TD
    subgraph "CLI Report Generation"
        args["argparse Arguments"]
        analyze_call["analyze(site, sitemap)"]
        format_check["output_format Check"]
        json_path["JSON Path"]
        html_path["HTML Path"]
        disk_output["Disk Output"]
        console_output["Console Output"]
    end
    
    subgraph "HTML Generation"
        jinja_env["Environment + FileSystemLoader"]
        template["templates/index.html"]
        render["template.render(result)"]
    end
    
    args --> analyze_call
    analyze_call --> format_check
    format_check -->|"json"| json_path
    format_check -->|"html"| html_path
    
    html_path --> jinja_env
    jinja_env --> template
    template --> render
    
    json_path --> disk_output
    html_path --> disk_output
    json_path --> console_output
    html_path --> console_output
```

*Sources: [test.py:40-61]()*

### Template Processing

The HTML template uses Jinja2 for dynamic content rendering:

| Template Section | Purpose | Data Source |
|------------------|---------|-------------|
| Total Time Display | Shows analysis duration | `result['total_time']` |
| Error Display | Lists encountered errors | `result['errors']` |
| Page Analysis Table | Interactive page details | `result['pages']` |
| Keyword Analysis Table | Sortable keyword frequencies | `result['keywords']` |

*Sources: [pyseoanalyzer/templates/index.html:27-106]()*

## Output Customization

### Disk vs Console Output

The CLI supports both file output and console output through the `-d/--disk` parameter:

```mermaid
graph LR
    subgraph "Output Routing"
        disk_param["--disk Parameter"]
        json_format["JSON Format"]
        html_format["HTML Format"]
        file_json["test.json"]
        file_html["test.html"]
        console["stdout"]
    end
    
    disk_param -->|"y"| file_json
    disk_param -->|"y"| file_html
    disk_param -->|"n"| console
    
    json_format --> file_json
    json_format --> console
    html_format --> file_html
    html_format --> console
```

*Sources: [test.py:29-61]()*

### Interactive HTML Features

The HTML template includes JavaScript functionality for enhanced user experience:

- **Collapsible Page Details**: Click to expand/collapse page-specific warnings and metadata
- **Sortable Tables**: Click column headers to sort keyword analysis results
- **Navigation Links**: Quick jump navigation between report sections
- **External Links**: Direct links to analyzed pages for verification

*Sources: [pyseoanalyzer/templates/index.html:110-153]()*

### LLM Analysis Integration

When LLM analysis is enabled, additional fields are included in the page output:

| Field | Content | Availability |
|-------|---------|--------------|
| `llm_analysis` | AI-generated insights and recommendations | When `run_llm_analysis=True` |
| `summary` | Page content summary | Included in LLM analysis |

*Sources: [tests/test_page.py:33-43]()*

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.gitignore](.gitignore)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the development workflow, testing framework, build processes, and code organization for the pyseoanalyzer project. It provides guidelines for contributors and developers who want to extend or modify the codebase.

For information about running tests specifically, see [Testing](#6.1). For build and distribution processes, see [Building and Distribution](#6.2). For setting up a development environment, see [Development Environment](#6.3).

## Development Workflow Overview

The pyseoanalyzer project follows a standard Python development workflow with automated testing, CI/CD pipelines, and multiple distribution channels. The development process centers around the core analysis engine while supporting both Docker and PyPI distribution methods.

### Development File Organization

```mermaid
graph TB
    subgraph "Source Code"
        A["pyseoanalyzer/analyzer.py"]
        B["pyseoanalyzer/website.py"] 
        C["pyseoanalyzer/page.py"]
        D["pyseoanalyzer/llm_analyst.py"]
        E["pyseoanalyzer/"]
    end
    
    subgraph "Testing Framework"
        F["tests/test_analyzer.py"]
        G["tests/test_page.py"]
        H["tests/"]
    end
    
    subgraph "CI/CD Infrastructure"
        I[".github/workflows/docker-build-push.yml"]
        J[".github/workflows/pypi-publish.yml"]
        K[".github/workflows/"]
    end
    
    subgraph "Development Configuration"
        L[".gitignore"]
        M["setup.py"]
        N["requirements.txt"]
        O["Dockerfile"]
    end
    
    subgraph "Distribution Artifacts"
        P["dist/"]
        Q["build/"]
        R["output/"]
    end
    
    A --> F
    C --> G
    I --> O
    J --> M
    L --> P
    L --> Q
    L --> R
    
    classDef source fill:#e1f5fe
    classDef test fill:#f3e5f5
    classDef cicd fill:#fff3e0
    classDef config fill:#e8f5e8
    classDef artifact fill:#fce4ec
    
    class A,B,C,D,E source
    class F,G,H test
    class I,J,K cicd
    class L,M,N,O config
    class P,Q,R artifact
```

**Sources:** [.gitignore:1-59](), [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44](), [.github/workflows/docker-build-push.yml:1-75](), [.github/workflows/pypi-publish.yml:1-34]()

## Testing Architecture

The project uses `pytest` as the primary testing framework with extensive mocking for external dependencies. Tests are organized to validate core functionality while isolating external dependencies.

### Test Structure and Key Components

```mermaid
graph TB
    subgraph "Test Framework"
        A["pytest"]
        B["unittest.mock"]
        C["MagicMock"]
    end
    
    subgraph "Core Test Files"
        D["test_analyzer.py"]
        E["test_page.py"]
        F["test_website.py"]
    end
    
    subgraph "Test Functions in test_analyzer.py"
        G["test_calc_total_time()"]
        H["test_analyze_basic()"]
        I["test_analyze_duplicates()"]
        J["test_analyze_arguments_passthrough()"]
        K["test_analyze_keyword_filtering()"]
    end
    
    subgraph "Test Functions in test_page.py"
        L["test_page_init()"]
        M["test_analyze()"]
        N["test_analyze_with_llm()"]
    end
    
    subgraph "Mocked Components"
        O["Website"]
        P["Page"]
        Q["create_mock_page()"]
    end
    
    A --> D
    A --> E
    B --> C
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    E --> L
    E --> M
    E --> N
    H --> O
    H --> Q
    I --> O
    J --> O
    K --> O
```

**Sources:** [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44]()

### Test Coverage Areas

The testing framework covers several critical areas:

| Test Area | Test Files | Key Functions | Purpose |
|-----------|------------|---------------|---------|
| Core Analysis | `test_analyzer.py` | `test_analyze_basic()`, `test_analyze_duplicates()` | Validates main `analyze()` function behavior |
| Timing Functions | `test_analyzer.py` | `test_calc_total_time()` | Tests performance measurement utilities |
| Page Processing | `test_page.py` | `test_analyze()`, `test_analyze_with_llm()` | Tests `Page` class functionality |
| Mock Utilities | `test_analyzer.py` | `create_mock_page()` | Helper functions for test setup |
| Argument Handling | `test_analyzer.py` | `test_analyze_arguments_passthrough()` | Validates parameter passing |
| Keyword Filtering | `test_analyzer.py` | `test_analyze_keyword_filtering()` | Tests keyword extraction logic |

**Sources:** [tests/test_analyzer.py:4-200](), [tests/test_page.py:4-44]()

## Build and Deployment Pipeline

The project uses GitHub Actions for automated building and deployment to both Docker Hub and PyPI. The pipeline supports manual triggering and includes security features like image signing.

### CI/CD Workflow Architecture

```mermaid
graph LR
    subgraph "Triggers"
        A["workflow_dispatch"]
        B["Manual Trigger"]
    end
    
    subgraph "Docker Build Pipeline"
        C["docker-build-push.yml"]
        D["checkout@v4"]
        E["docker/login-action@v3"]
        F["docker/build-push-action@v5"]
        G["cosign signing"]
    end
    
    subgraph "PyPI Build Pipeline"
        H["pypi-publish.yml"]
        I["setup-python@v4"]
        J["python -m build"]
        K["gh-action-pypi-publish@release/v1"]
    end
    
    subgraph "Deployment Targets"
        L["sethblack/python-seo-analyzer"]
        M["PyPI Registry"]
    end
    
    subgraph "Security Features"
        N["cosign-installer@v3.5.0"]
        O["SBOM generation"]
        P["Provenance attestation"]
    end
    
    A --> C
    A --> H
    C --> D
    C --> E
    C --> F
    C --> G
    H --> I
    H --> J
    H --> K
    F --> L
    K --> M
    G --> N
    F --> O
    F --> P
```

**Sources:** [.github/workflows/docker-build-push.yml:1-75](), [.github/workflows/pypi-publish.yml:1-34]()

### Docker Build Configuration

The Docker build workflow includes several advanced features:

- **Image Tagging**: Uses both commit SHA and `latest` tags via `docker/metadata-action@v5` [.github/workflows/docker-build-push.yml:39-48]()
- **Multi-platform Support**: Configured with `docker/setup-buildx-action@v3` [.github/workflows/docker-build-push.yml:34-35]()
- **Security Attestation**: Generates SBOM and provenance data [.github/workflows/docker-build-push.yml:62-64]()
- **Image Signing**: Uses Cosign with ephemeral certificates [.github/workflows/docker-build-push.yml:68-74]()

**Sources:** [.github/workflows/docker-build-push.yml:25-75]()

## Code Organization and Development Standards

### Version Control Configuration

The `.gitignore` file excludes standard Python development artifacts and IDE files:

| Category | Excluded Items | Purpose |
|----------|----------------|---------|
| Virtual Environments | `venv`, `env`, `.env` | Local Python environments |
| IDE Files | `.vscode`, `.idea`, `.project` | Editor configurations |
| Python Artifacts | `*.py[cod]`, `__pycache__` | Compiled bytecode |
| Build Artifacts | `dist`, `build`, `*.egg-info` | Package build outputs |
| Test Results | `.coverage`, `.tox`, `nosetests.xml` | Test execution artifacts |
| Output Directory | `output/` | Analysis results |

**Sources:** [.gitignore:1-59]()

### Mock Testing Strategy

The testing framework employs sophisticated mocking strategies to isolate core functionality:

```python
# Mock Page creation helper
def create_mock_page(url, title, description, word_count, content_hash):
    page = MagicMock()
    page.url = url
    page.content_hash = content_hash
    page.as_dict.return_value = {
        "url": url,
        "title": title,
        "description": description,
        "word_count": word_count,
    }
    return page
```

The `@patch("pyseoanalyzer.analyzer.Website")` decorator is used throughout tests to mock the `Website` class, allowing isolated testing of the `analyze()` function logic [tests/test_analyzer.py:38-39](), [tests/test_analyzer.py:92-93](), [tests/test_analyzer.py:138-139]().

**Sources:** [tests/test_analyzer.py:22-35](), [tests/test_analyzer.py:38-200]()

### Core Development Dependencies

Based on the test imports and workflow configurations, key development dependencies include:

- **Testing**: `pytest`, `unittest.mock`
- **Build Tools**: `build`, `twine` (for PyPI)
- **Container Tools**: Docker, cosign
- **CI/CD**: GitHub Actions workflows

**Sources:** [tests/test_analyzer.py:2-4](), [tests/test_page.py:1](), [.github/workflows/pypi-publish.yml:22-24](), [.github/workflows/docker-build-push.yml:25-35]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/test_analyzer.py](tests/test_analyzer.py)
- [tests/test_http.py](tests/test_http.py)
- [tests/test_llm_analyst.py](tests/test_llm_analyst.py)
- [tests/test_page.py](tests/test_page.py)

</details>



This document covers the testing infrastructure, test execution procedures, and guidelines for writing tests in the pyseoanalyzer project. The test suite validates core SEO analysis functionality, AI enhancement features, web crawling capabilities, and HTTP operations.

For information about setting up the development environment, see [Development Environment](#6.3). For details about building and distribution processes, see [Building and Distribution](#6.2).

## Test Structure and Organization

The test suite is organized in the `tests/` directory with focused test modules for each major component:

```mermaid
graph TB
    TestsDir["tests/"]
    
    TestsDir --> AnalyzerTests["test_analyzer.py"]
    TestsDir --> PageTests["test_page.py"] 
    TestsDir --> LLMTests["test_llm_analyst.py"]
    TestsDir --> HTTPTests["test_http.py"]
    TestsDir --> InitFile["__init__.py"]
    
    AnalyzerTests --> AnalyzeFunc["analyze()"]
    AnalyzerTests --> CalcTime["calc_total_time()"]
    AnalyzerTests --> WebsiteMock["Website class mocking"]
    
    PageTests --> PageInit["Page.__init__()"]
    PageTests --> PageAnalyze["Page.analyze()"]
    PageTests --> PageLLM["LLM analysis integration"]
    
    LLMTests --> LLMInit["LLMSEOEnhancer.__init__()"]
    LLMTests --> LLMEnhance["enhance_seo_analysis()"]
    LLMTests --> AsyncTests["Async test patterns"]
    
    HTTPTests --> HTTPGet["http.get() functionality"]
```

**Test Module Responsibilities**

| Test Module | Primary Focus | Key Components Tested |
|-------------|---------------|----------------------|
| `test_analyzer.py` | Core analysis engine | `analyze()`, `calc_total_time()`, Website integration |
| `test_page.py` | Individual page processing | `Page` class, content extraction, LLM analysis |
| `test_llm_analyst.py` | AI enhancement features | `LLMSEOEnhancer`, async analysis, Claude integration |
| `test_http.py` | HTTP operations | HTTP client functionality |

Sources: [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44](), [tests/test_llm_analyst.py:1-38](), [tests/test_http.py:1-6]()

## Test Framework and Dependencies

The test suite uses `pytest` as the primary testing framework with additional testing utilities:

### Core Testing Stack

```mermaid
graph TB
    PyTest["pytest"]
    MockLib["unittest.mock"]
    AsyncIO["asyncio"]
    
    PyTest --> TestRunner["Test Discovery & Execution"]
    PyTest --> Fixtures["pytest.fixture"]
    PyTest --> Markers["pytest.mark.asyncio"]
    
    MockLib --> Patch["@patch decorator"]
    MockLib --> MagicMock["MagicMock objects"]
    
    AsyncIO --> AsyncTests["Async test execution"]
    
    TestRunner --> AnalyzerTests["test_analyzer.py"]
    TestRunner --> PageTests["test_page.py"]
    TestRunner --> LLMTests["test_llm_analyst.py"]
    TestRunner --> HTTPTests["test_http.py"]
    
    Fixtures --> SEOData["seo_data fixture"]
    Markers --> LLMAsync["LLM async tests"]
```

**Key Testing Patterns**
- Mock-based unit testing with `unittest.mock.patch`
- Fixture-based test data management
- Async test execution for LLM functionality
- Integration testing with real HTTP requests

Sources: [tests/test_analyzer.py:2-4](), [tests/test_llm_analyst.py:1-7](), [tests/test_page.py:1-2]()

## Running Tests

### Basic Test Execution

Run the complete test suite:
```bash
pytest tests/
```

Run specific test modules:
```bash
pytest tests/test_analyzer.py
pytest tests/test_page.py
pytest tests/test_llm_analyst.py
pytest tests/test_http.py
```

Run individual test functions:
```bash
pytest tests/test_analyzer.py::test_analyze_basic
pytest tests/test_llm_analyst.py::test_enhance_seo_analysis
```

### Test Execution with Options

Generate coverage reports:
```bash
pytest --cov=pyseoanalyzer tests/
```

Run with verbose output:
```bash
pytest -v tests/
```

Run async tests specifically:
```bash
pytest -k "async" tests/
```

## Core Test Components

### Analyzer Module Testing

The `test_analyzer.py` module provides comprehensive testing of the main analysis engine:

```mermaid
graph TB
    AnalyzerModule["pyseoanalyzer.analyzer"]
    TestModule["test_analyzer.py"]
    
    subgraph "Functions Under Test"
        AnalyzeFunc["analyze()"]
        CalcTimeFunc["calc_total_time()"]
    end
    
    subgraph "Test Functions"
        BasicTest["test_analyze_basic()"]
        DuplicatesTest["test_analyze_duplicates()"]
        ArgsTest["test_analyze_arguments_passthrough()"]
        FilterTest["test_analyze_keyword_filtering()"]
        TimeTest["test_calc_total_time()"]
    end
    
    subgraph "Mock Strategy"
        WebsiteMock["@patch('pyseoanalyzer.analyzer.Website')"]
        MockPage["create_mock_page() helper"]
        MockInstance["mock_site_instance"]
    end
    
    AnalyzeFunc --> BasicTest
    AnalyzeFunc --> DuplicatesTest
    AnalyzeFunc --> ArgsTest
    AnalyzeFunc --> FilterTest
    CalcTimeFunc --> TimeTest
    
    WebsiteMock --> BasicTest
    WebsiteMock --> DuplicatesTest
    WebsiteMock --> ArgsTest
    WebsiteMock --> FilterTest
    
    MockPage --> MockInstance
```

**Key Test Scenarios**
- Basic analysis workflow validation [tests/test_analyzer.py:38-86]()
- Duplicate page detection [tests/test_analyzer.py:92-136]()
- Parameter passthrough verification [tests/test_analyzer.py:138-169]()
- Keyword filtering logic [tests/test_analyzer.py:171-200]()
- Timing calculation accuracy [tests/test_analyzer.py:10-17]()

Sources: [tests/test_analyzer.py:1-200]()

### Page Class Testing

The `test_page.py` module validates individual page processing functionality:

```mermaid
graph TB
    PageClass["pyseoanalyzer.page.Page"]
    
    subgraph "Test Cases"
        InitTest["test_page_init()"]
        AnalyzeTest["test_analyze()"]
        LLMTest["test_analyze_with_llm()"]
    end
    
    subgraph "Page Properties Tested"
        URLProps["url, base_domain"]
        ContentProps["title, description, keywords"]
        AnalysisProps["warnings, links, llm_analysis"]
    end
    
    subgraph "Real Endpoints"
        TestURL["https://www.sethserver.com/"]
        SitemapURL["https://www.sethserver.com/sitemap.xml"]
    end
    
    PageClass --> InitTest
    PageClass --> AnalyzeTest
    PageClass --> LLMTest
    
    InitTest --> URLProps
    AnalyzeTest --> ContentProps
    LLMTest --> AnalysisProps
    
    AnalyzeTest --> TestURL
    LLMTest --> TestURL
    InitTest --> SitemapURL
```

**Test Validation Points**
- Page initialization with URL parsing [tests/test_page.py:4-21]()
- Content extraction and analysis [tests/test_page.py:23-31]()
- LLM analysis integration [tests/test_page.py:33-44]()

Sources: [tests/test_page.py:1-44]()

### LLM Analysis Testing

The `test_llm_analyst.py` module tests AI enhancement functionality:

```mermaid
graph TB
    LLMEnhancer["LLMSEOEnhancer"]
    
    subgraph "Test Infrastructure"
        Fixture["seo_data fixture"]
        AsyncMark["@pytest.mark.asyncio"]
        InitTest["test_init()"]
        EnhanceTest["test_enhance_seo_analysis()"]
    end
    
    subgraph "LLM Configuration"
        ClaudeModel["ChatAnthropic"]
        ModelName["claude-3-sonnet-20240229"]
        Temperature["temperature=0"]
    end
    
    subgraph "Analysis Results"
        Summary["summary"]
        EntityAnalysis["entity_analysis"]
        CredibilityAnalysis["credibility_analysis"]
        ConversationAnalysis["conversation_analysis"]
        CrossPlatform["cross_platform_presence"]
        Recommendations["recommendations"]
    end
    
    LLMEnhancer --> InitTest
    LLMEnhancer --> EnhanceTest
    
    InitTest --> ClaudeModel
    ClaudeModel --> ModelName
    ClaudeModel --> Temperature
    
    EnhanceTest --> AsyncMark
    EnhanceTest --> Fixture
    
    EnhanceTest --> Summary
    EnhanceTest --> EntityAnalysis
    EnhanceTest --> CredibilityAnalysis
    EnhanceTest --> ConversationAnalysis
    EnhanceTest --> CrossPlatform
    EnhanceTest --> Recommendations
```

**LLM Test Coverage**
- Initialization and configuration [tests/test_llm_analyst.py:19-24]()
- Async analysis execution [tests/test_llm_analyst.py:26-37]()
- Analysis result structure validation

Sources: [tests/test_llm_analyst.py:1-38]()

## Mock Testing Strategy

### Website Class Mocking

The test suite uses comprehensive mocking to isolate the analysis engine from web crawling dependencies:

```mermaid
graph TB
    subgraph "Production Code"
        AnalyzeFunc["analyze()"]
        WebsiteClass["Website"]
        PageClass["Page"]
    end
    
    subgraph "Test Mocks"
        WebsiteMock["@patch('pyseoanalyzer.analyzer.Website')"]
        MockInstance["mock_site_instance"]
        MockPage["create_mock_page()"]
    end
    
    subgraph "Mock Data Structure"
        CrawledPages["crawled_pages = [mock_page1, mock_page2]"]
        ContentHashes["content_hashes = {'hash1': ['url1', 'url2']}"]
        WordCount["wordcount = {'word': 5, 'test': 6}"]
        Bigrams["bigrams = {('bigram', 'test'): 5}"]
        Trigrams["trigrams = {('trigram', 'test', 'word'): 5}"]
    end
    
    AnalyzeFunc --> WebsiteClass
    WebsiteMock --> MockInstance
    MockInstance --> CrawledPages
    MockInstance --> ContentHashes
    MockInstance --> WordCount
    MockInstance --> Bigrams
    MockInstance --> Trigrams
    
    MockPage --> CrawledPages
```

**Mock Helper Functions**
- `create_mock_page()` generates consistent page mock objects [tests/test_analyzer.py:22-34]()
- Mock data includes all required Website attributes for analysis
- Constructor argument validation through mock assertions

Sources: [tests/test_analyzer.py:22-50](), [tests/test_analyzer.py:94-113]()

## Test Data Patterns

### Fixture-Based Test Data

LLM tests use pytest fixtures for consistent test data:

```python
@pytest.fixture
def seo_data():
    return {
        "title": "Test Title",
        "description": "Test Description", 
        "keywords": ["test", "seo"],
        "content": "This is a test content.",
    }
```

### Mock Page Construction

Analyzer tests use helper functions for mock page creation:

```python
def create_mock_page(url, title, description, word_count, content_hash):
    page = MagicMock()
    page.url = url
    page.content_hash = content_hash
    page.as_dict.return_value = {
        "url": url,
        "title": title,
        "description": description,
        "word_count": word_count,
    }
    return page
```

Sources: [tests/test_llm_analyst.py:9-16](), [tests/test_analyzer.py:22-34]()

## Writing New Tests

### Test Function Naming

Follow the `test_<functionality>_<scenario>` pattern:
- `test_analyze_basic` - Basic functionality test
- `test_analyze_duplicates` - Duplicate detection scenario
- `test_analyze_arguments_passthrough` - Parameter validation
- `test_enhance_seo_analysis` - LLM enhancement testing

### Mock Patterns

For analyzer tests, use the established Website mocking pattern:

```python
@patch("pyseoanalyzer.analyzer.Website")
def test_new_analyzer_feature(MockWebsite):
    mock_site_instance = MockWebsite.return_value
    # Setup mock data
    mock_site_instance.crawled_pages = [...]
    # Execute test
    output = analyze("http://example.com")
    # Verify behavior
    MockWebsite.assert_called_once_with(...)
```

### Async Test Patterns

For LLM and async functionality, use pytest async markers:

```python
@pytest.mark.asyncio
async def test_async_functionality():
    enhancer = LLMSEOEnhancer()
    result = await enhancer.enhance_seo_analysis(test_data)
    assert "expected_field" in result
```

Sources: [tests/test_analyzer.py:38-50](), [tests/test_llm_analyst.py:26-29]()

## Test Coverage Areas

### Core Analysis Engine
- URL parameter processing and validation
- Website crawling orchestration
- Page data aggregation and processing
- Duplicate detection algorithms
- Keyword extraction and filtering
- Output format consistency

### Page Processing
- URL parsing and domain validation
- Content extraction from HTML
- SEO metadata analysis
- Link discovery and validation
- Error handling and warnings

### AI Enhancement
- LLM initialization and configuration
- Async analysis execution
- Response parsing and validation
- Integration with core analysis data

### HTTP Operations
- Request handling and response processing
- Error handling for network issues
- Content encoding and parsing

Sources: [tests/test_analyzer.py:1-200](), [tests/test_page.py:1-44](), [tests/test_llm_analyst.py:1-38](), [tests/test_http.py:1-6]()

---

# Page: Building and Distribution

# Building and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the build processes, continuous integration/continuous deployment (CI/CD) pipelines, and distribution channels for the pyseoanalyzer project. It covers package configuration, automated builds, and deployment to PyPI and Docker Hub registries.

For information about setting up the development environment, see [Development Environment](#6.3). For testing procedures, see [Testing](#6.1).

## Build System Configuration

The project uses the modern Python packaging standard with `pyproject.toml` as the central configuration file. The build system is configured using Hatchling as the build backend.

### Core Build Configuration

The build system configuration defines the package metadata, dependencies, and entry points:

| Configuration Section | Purpose | Key Elements |
|----------------------|---------|--------------|
| `[build-system]` | Defines build tools | `hatchling` backend |
| `[project]` | Package metadata | Name, version, dependencies |
| `[project.scripts]` | CLI entry points | `python-seo-analyzer` command |
| `[project.urls]` | Repository links | Homepage, issues, repository |

The package is configured with fixed dependency versions to ensure reproducible builds. All dependencies are pinned to specific versions in [pyproject.toml:11-22]().

### Distribution Workflow Overview

```mermaid
graph TB
    subgraph "Source Code"
        A["pyproject.toml"]
        B["pyseoanalyzer/"]
        C["requirements.txt"]
        D["Dockerfile"]
    end
    
    subgraph "Build Processes"
        E["python -m build"]
        F["docker build"]
        G["hatchling build"]
    end
    
    subgraph "Distribution Channels"
        H["PyPI Repository"]
        I["Docker Hub Registry"]
    end
    
    subgraph "CI/CD Workflows"
        J[".github/workflows/pypi-publish.yml"]
        K[".github/workflows/docker-build-push.yml"]
    end
    
    A --> G
    B --> G
    G --> E
    E --> H
    
    C --> F
    D --> F
    F --> I
    
    J --> E
    K --> F
    
    H --> L["pip install pyseoanalyzer"]
    I --> M["docker run sethblack/python-seo-analyzer"]
```

Sources: [pyproject.toml:1-59](), [.github/workflows/pypi-publish.yml:1-34](), [.github/workflows/docker-build-push.yml:1-75](), [Dockerfile:1-32]()

## PyPI Distribution

The project is distributed through the Python Package Index (PyPI) using automated GitHub Actions workflows.

### Package Build Process

The PyPI build process uses the standard Python packaging tools:

1. **Build Environment**: Ubuntu latest with Python 3.x
2. **Build Tools**: `pip`, `build`, `twine`
3. **Build Command**: `python -m build`
4. **Publishing**: PyPA GitHub Action with API token authentication

### PyPI Workflow Configuration

```mermaid
graph LR
    subgraph "Manual Trigger"
        A["workflow_dispatch"]
    end
    
    subgraph "Build Steps"
        B["checkout@v4"]
        C["setup-python@v4"]
        D["install dependencies"]
        E["python -m build"]
        F["pypa/gh-action-pypi-publish@release/v1"]
    end
    
    subgraph "Authentication"
        G["PYPI_API_TOKEN secret"]
    end
    
    subgraph "Output"
        H["PyPI package"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> H
    G --> F
```

The workflow is manually triggered and requires the `PYPI_API_TOKEN` secret for authentication. The built package includes all files specified in the `pyproject.toml` configuration.

Sources: [.github/workflows/pypi-publish.yml:1-34]()

## Docker Distribution

The Docker distribution provides a containerized version of the SEO analyzer with all dependencies pre-installed.

### Docker Image Configuration

The Docker image is based on `python:3.13.2-bookworm` and includes several security and optimization features:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Package management | `uv` for fast installs | Performance optimization |
| Security | Non-root user execution | Container security |
| Dependencies | System-wide pip install | Global accessibility |
| Entry point | `python-seo-analyzer` CLI | Direct command execution |

### Docker Build Architecture

```mermaid
graph TB
    subgraph "Base Image"
        A["python:3.13.2-bookworm"]
    end
    
    subgraph "System Setup"
        B["apt-get update && upgrade"]
        C["pip3 install uv"]
        D["uv pip install requirements"]
    end
    
    subgraph "Application Install"
        E["COPY . /python-seo-analyzer"]
        F["pip install /python-seo-analyzer"]
    end
    
    subgraph "Security Configuration"
        G["groupadd appgroup"]
        H["useradd appuser"]
        I["chown appuser:appgroup"]
        J["USER appuser"]
    end
    
    subgraph "Runtime Configuration"
        K["WORKDIR /app"]
        L["ENTRYPOINT python-seo-analyzer"]
        M["CMD --version"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

Sources: [Dockerfile:1-32]()

### Docker Registry Workflow

The Docker build and push workflow includes advanced features for security and attestation:

- **Image signing**: Uses Cosign for cryptographic signing
- **Attestations**: Generates SBOM and provenance metadata
- **Multi-architecture**: Uses Docker Buildx
- **Tagging strategy**: SHA-based and latest tags

The workflow pushes to Docker Hub registry `sethblack/python-seo-analyzer` with both commit-based and latest tags.

Sources: [.github/workflows/docker-build-push.yml:25-74]()

## CI/CD Pipeline Architecture

Both distribution channels use GitHub Actions for automation with manual triggering via `workflow_dispatch`.

### Workflow Security Configuration

```mermaid
graph TB
    subgraph "GitHub Permissions"
        A["contents: read"]
        B["packages: write"]
        C["id-token: write"]
    end
    
    subgraph "Authentication Secrets"
        D["DOCKERHUB_USERNAME"]
        E["DOCKERHUB_TOKEN"] 
        F["PYPI_API_TOKEN"]
    end
    
    subgraph "Security Features"
        G["cosign signing"]
        H["SBOM generation"]
        I["provenance attestation"]
        J["non-root container user"]
    end
    
    A --> K["Repository access"]
    B --> L["Container registry push"]
    C --> M["OIDC token generation"]
    
    D --> N["Docker Hub authentication"]
    E --> N
    F --> O["PyPI authentication"]
    
    G --> P["Image verification"]
    H --> Q["Software Bill of Materials"]
    I --> Q
    J --> R["Runtime security"]
```

Sources: [.github/workflows/docker-build-push.yml:6-11](), [.github/workflows/pypi-publish.yml:6-8]()

## Package Dependencies and Metadata

The project maintains strict dependency management with pinned versions for reproducibility.

### Dependency Structure

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Web scraping | `beautifulsoup4`, `lxml`, `trafilatura` | HTML parsing and content extraction |
| HTTP client | `urllib3`, `certifi` | Web requests and SSL handling |
| AI integration | `langchain`, `langchain-anthropic` | LLM-powered analysis |
| Templating | `Jinja2`, `MarkupSafe` | Report generation |
| Configuration | `python-dotenv` | Environment variable management |

### Package Metadata Configuration

The `pyproject.toml` defines comprehensive package metadata for PyPI distribution:

- **Classifiers**: Development status, programming language, environment
- **Keywords**: SEO-related terms for discoverability  
- **URLs**: Repository, homepage, and issue tracker links
- **Scripts**: CLI entry point mapping to `pyseoanalyzer.__main__:main`
- **Python version**: Requires Python >= 3.8

The version string follows a date-based scheme (e.g., `2025.4.3`) defined in [pyproject.toml:7]().

Sources: [pyproject.toml:5-59]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [pyseoanalyzer/llm_analyst.py](pyseoanalyzer/llm_analyst.py)
- [requirements.txt](requirements.txt)

</details>



This document covers setting up a local development environment for the pyseoanalyzer project, including Python environment configuration, dependency management, IDE setup, and development workflows. For information about testing procedures, see [Testing](#6.1). For build and distribution processes, see [Building and Distribution](#6.2).

## Environment Setup Overview

The pyseoanalyzer project requires a Python development environment with specific dependencies and optional AI integration capabilities. The development setup supports both traditional SEO analysis features and the optional AI-enhanced analysis through the `LLMSEOEnhancer` class.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Local Development Setup"
        PythonEnv["Python 3.8+ Environment"]
        VirtualEnv["Virtual Environment (venv/env)"]
        Requirements["requirements.txt Dependencies"]
        EnvFile[".env Configuration"]
    end
    
    subgraph "Development Tools"
        IDE["IDE/Editor (.vscode ignored)"]
        Git["Git Version Control"]
        Pytest["pytest Test Runner"] 
        Docker["Docker (Optional)"]
    end
    
    subgraph "Core Dependencies"
        BS4["beautifulsoup4==4.13.3"]
        Jinja["Jinja2==3.1.6"]
        LangChain["langchain==0.3.22"]
        Anthropic["langchain-anthropic==0.3.10"]
        Trafilatura["trafilatura==2.0.0"]
        Dotenv["python-dotenv==1.1.0"]
    end
    
    subgraph "Code Structure"
        AnalyzeFunc["analyze() function"]
        WebsiteClass["Website class"]
        PageClass["Page class"]
        LLMClass["LLMSEOEnhancer class"]
    end
    
    PythonEnv --> VirtualEnv
    VirtualEnv --> Requirements
    Requirements --> BS4
    Requirements --> Jinja
    Requirements --> LangChain
    Requirements --> Anthropic
    Requirements --> Trafilatura
    Requirements --> Dotenv
    
    IDE --> VirtualEnv
    Git --> VirtualEnv
    Pytest --> VirtualEnv
    Docker --> VirtualEnv
    
    EnvFile --> LLMClass
    BS4 --> PageClass
    Jinja --> AnalyzeFunc
    LangChain --> LLMClass
    Anthropic --> LLMClass
    Trafilatura --> PageClass
    Dotenv --> LLMClass
```

Sources: [requirements.txt:1-13](), [.gitignore:1-59](), [pyseoanalyzer/llm_analyst.py:1-13]()

## Python Environment Setup

### Virtual Environment Creation

Create an isolated Python environment to avoid dependency conflicts:

```bash
# Create virtual environment
python -m venv venv

# Activate on Unix/macOS
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

The project's `.gitignore` explicitly excludes virtual environment directories (`venv`, `env`) from version control.

### Dependency Installation

Install all required dependencies using the project's requirements file:

```bash
pip install -r requirements.txt
```

### Core Dependencies Overview

| Package | Version | Purpose |
|---------|---------|---------|
| `beautifulsoup4` | 4.13.3 | HTML parsing and DOM traversal |
| `Jinja2` | 3.1.6 | Template rendering for reports |
| `langchain` | 0.3.22 | AI framework for LLM integration |
| `langchain-anthropic` | 0.3.10 | Anthropic Claude API integration |
| `trafilatura` | 2.0.0 | Content extraction from web pages |
| `python-dotenv` | 1.1.0 | Environment variable management |
| `pytest` | 8.3.2 | Test framework |
| `pytest-mock` | 3.14.0 | Mocking utilities for tests |

Sources: [requirements.txt:1-12]()

## IDE and Tooling Configuration

### Ignored Development Files

The project excludes several development-specific files and directories from version control:

```mermaid
graph LR
    subgraph "Ignored IDE Files"
        VSCode[".vscode/"]
        PyCharm[".idea/*"]
        IPython["*.ipynb, .ipynb_checkpoints/*"]
    end
    
    subgraph "Ignored Build Artifacts" 
        PyCache["*/__pycache__/*"]
        EggInfo["*.egg, *.egg-info"]
        DistBuild["dist/, build/"]
    end
    
    subgraph "Ignored Runtime Files"
        EnvFiles[".env"]
        OutputDir["output/"]
        LogFiles["pip-log.txt"]
    end
    
    subgraph "Git Configuration"
        GitIgnore[".gitignore"]
        DockerIgnore[".dockerignore"]
    end
    
    GitIgnore --> VSCode
    GitIgnore --> PyCharm
    GitIgnore --> IPython
    GitIgnore --> PyCache
    GitIgnore --> EggInfo
    GitIgnore --> DistBuild
    GitIgnore --> EnvFiles
    GitIgnore --> OutputDir
    GitIgnore --> LogFiles
    
    DockerIgnore --> EnvFiles
    DockerIgnore --> VSCode
    DockerIgnore --> PyCache
```

Sources: [.gitignore:1-59](), [.dockerignore:1-14]()

### Recommended IDE Settings

The project supports various IDEs and editors. Common configurations to consider:

- **Python Path**: Point to virtual environment Python executable
- **Test Framework**: Configure pytest as the test runner
- **Linting**: Enable Python linting for code quality
- **Formatting**: Consider using black or similar formatters

## Environment Variables and Configuration

### AI Enhancement Configuration

The `LLMSEOEnhancer` class requires environment configuration for AI features:

```mermaid
graph TB
    subgraph "Environment Setup"
        EnvFile[".env file"]
        LoadDotenv["load_dotenv()"]
        OsEnviron["os.environ.get()"]
    end
    
    subgraph "LLMSEOEnhancer Configuration"
        LLMInit["LLMSEOEnhancer.__init__()"]
        ChatAnthropic["ChatAnthropic model"]
        APIKey["ANTHROPIC_API_KEY"]
    end
    
    subgraph "LLM Parameters"
        Model["claude-3-sonnet-20240229"]
        Temperature["temperature=0"]
        Timeout["timeout=30"]
        Retries["max_retries=3"]
    end
    
    EnvFile --> LoadDotenv
    LoadDotenv --> OsEnviron
    OsEnviron --> APIKey
    
    LLMInit --> ChatAnthropic
    APIKey --> ChatAnthropic
    ChatAnthropic --> Model
    ChatAnthropic --> Temperature
    ChatAnthropic --> Timeout
    ChatAnthropic --> Retries
```

### Required Environment Variables

Create a `.env` file in the project root for AI functionality:

```bash
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

The `python-dotenv` package automatically loads these variables when the `LLMSEOEnhancer` is initialized.

Sources: [pyseoanalyzer/llm_analyst.py:1-13](), [pyseoanalyzer/llm_analyst.py:60-68]()

## Development Workflow

### Local Development Commands

Common development commands for the project:

```bash
# Install in development mode
pip install -e .

# Run tests
pytest

# Run specific test file
pytest tests/test_specific.py

# Run with coverage
pytest --cov=pyseoanalyzer

# Build Docker image (optional)
docker build -t pyseoanalyzer .
```

### File Structure Awareness

Key development files and their purposes:

| File/Directory | Purpose | Development Notes |
|---------------|---------|-------------------|
| `requirements.txt` | Production dependencies | Update when adding new packages |
| `.gitignore` | Version control exclusions | Excludes `venv/`, `.env`, IDE files |
| `.dockerignore` | Docker build exclusions | Excludes test files, dev environments |
| `pyseoanalyzer/` | Main package source | Core implementation |
| `tests/` | Test suite | Excluded from Docker builds |
| `output/` | Analysis results | Ignored by git |

## Testing Environment Setup

### Test Dependencies

The project includes testing-specific dependencies in `requirements.txt`:

- `pytest==8.3.2`: Primary test framework
- `pytest-mock==3.14.0`: Mocking utilities for unit tests

### Test Configuration

Tests are located in the `tests/` directory, which is excluded from Docker builds but included in the development environment. The pytest configuration allows for:

- Unit testing of individual components
- Mocking external dependencies (HTTP requests, API calls)
- Coverage reporting
- Isolated test execution

Sources: [requirements.txt:8-9](), [.dockerignore:12]()

## Docker Development Environment

### Docker Setup for Development

While primarily for deployment, Docker can be used for development consistency:

```bash
# Build development image
docker build -t pyseoanalyzer-dev .

# Run with volume mount for live development
docker run -v $(pwd):/app -it pyseoanalyzer-dev bash
```

The `.dockerignore` file ensures that development artifacts are excluded from the Docker context, keeping images clean and builds fast.

Sources: [.dockerignore:1-14]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)

</details>



This document provides comprehensive information about the python-seo-analyzer project's governance, legal framework, and contribution guidelines. It covers licensing terms, community standards, and processes for participating in the project development.

For technical development setup and build processes, see [Development](#6). For specific API usage and configuration, see [API Reference](#4).

## Project Overview

The python-seo-analyzer project is an open-source SEO analysis tool with AI capabilities, maintained primarily by Seth Black. The project operates under a BSD-style license and follows standard open-source development practices with formal contribution guidelines and community standards.

### Project Governance Structure

```mermaid
graph TB
    subgraph "Project Leadership"
        Owner["Seth Black (Project Owner)"]
        Maintainers["Project Maintainers"]
    end
    
    subgraph "Community Participation"
        Contributors["Contributors"]
        IssueReporters["Issue Reporters"]
        Users["End Users"]
    end
    
    subgraph "Governance Documents"
        License["LICENSE"]
        CodeOfConduct["CODE_OF_CONDUCT.md"]
        IssueTemplates[".github/ISSUE_TEMPLATE/*"]
    end
    
    subgraph "Communication Channels"
        Email["seth@sethserver.com"]
        GitHub["GitHub Issues"]
        PullRequests["Pull Requests"]
    end
    
    Owner --> Maintainers
    Maintainers --> Contributors
    Contributors --> GitHub
    Contributors --> PullRequests
    IssueReporters --> GitHub
    Users --> IssueReporters
    
    License --> Owner
    CodeOfConduct --> Maintainers
    IssueTemplates --> GitHub
    
    GitHub --> Email
```

**Sources:** [LICENSE:1-27](), [CODE_OF_CONDUCT.md:57-62](), [.github/ISSUE_TEMPLATE/bug_report.md:1-38](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Licensing

The project is licensed under a BSD-style license with specific terms and conditions. The copyright is held by Seth Black from 2012 to 2025.

### License Terms

| Aspect | Details |
|--------|---------|
| **License Type** | BSD-style License |
| **Copyright Holder** | Seth Black |
| **Copyright Years** | 2012-2025 |
| **Commercial Use** | Permitted with conditions |
| **Modification** | Permitted with attribution |
| **Distribution** | Permitted with license inclusion |

### Key License Conditions

The license requires:

1. **Source Code Redistribution**: Must retain copyright notice, conditions, and disclaimer ([LICENSE:7-8]())
2. **Binary Redistribution**: Must reproduce copyright notice in documentation ([LICENSE:10-12]())
3. **Endorsement Restriction**: Seth Black's name cannot be used for product endorsement without permission ([LICENSE:14-15]())

### Disclaimer and Liability

The software is provided "AS IS" without warranties, and contributors are not liable for damages arising from its use ([LICENSE:17-26]()).

**Sources:** [LICENSE:1-27]()

## Contributing Guidelines

The project welcomes contributions through a structured process that includes issue reporting, feature requests, and code contributions.

### Contribution Workflow

```mermaid
flowchart TD
    subgraph "Contribution Types"
        BugReport["Bug Report"]
        FeatureRequest["Feature Request"]
        CodeContribution["Code Contribution"]
    end
    
    subgraph "GitHub Templates"
        BugTemplate[".github/ISSUE_TEMPLATE/bug_report.md"]
        FeatureTemplate[".github/ISSUE_TEMPLATE/feature_request.md"]
    end
    
    subgraph "Review Process"
        IssueReview["Issue Review"]
        CodeReview["Code Review"]
        Testing["Testing & Validation"]
    end
    
    subgraph "Integration"
        Merge["Merge to Main"]
        Release["Release Process"]
    end
    
    BugReport --> BugTemplate
    FeatureRequest --> FeatureTemplate
    BugTemplate --> IssueReview
    FeatureTemplate --> IssueReview
    
    CodeContribution --> CodeReview
    CodeReview --> Testing
    IssueReview --> CodeContribution
    Testing --> Merge
    Merge --> Release
    
    subgraph "Community Standards"
        CodeOfConduct["CODE_OF_CONDUCT.md"]
        CommunityGuidelines["Community Guidelines"]
    end
    
    BugReport --> CodeOfConduct
    FeatureRequest --> CodeOfConduct
    CodeContribution --> CodeOfConduct
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-38](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21](), [CODE_OF_CONDUCT.md:1-77]()

### Issue Reporting Process

#### Bug Reports

When reporting bugs, contributors should use the provided template which requires:

| Field | Description | Template Reference |
|-------|-------------|-------------------|
| **Bug Description** | Clear description of the issue | [.github/ISSUE_TEMPLATE/bug_report.md:10-11]() |
| **Reproduction Steps** | Step-by-step reproduction guide | [.github/ISSUE_TEMPLATE/bug_report.md:13-18]() |
| **Expected Behavior** | What should happen instead | [.github/ISSUE_TEMPLATE/bug_report.md:20-21]() |
| **Environment Details** | OS, browser, version information | [.github/ISSUE_TEMPLATE/bug_report.md:26-35]() |
| **Additional Context** | Screenshots, logs, other details | [.github/ISSUE_TEMPLATE/bug_report.md:37-38]() |

#### Feature Requests

Feature requests follow a structured template requiring:

- **Problem Description**: Clear explanation of the issue being addressed ([.github/ISSUE_TEMPLATE/feature_request.md:10-11]())
- **Proposed Solution**: Detailed description of the desired functionality ([.github/ISSUE_TEMPLATE/feature_request.md:13-14]())
- **Alternative Approaches**: Other solutions considered ([.github/ISSUE_TEMPLATE/feature_request.md:16-17]())
- **Additional Context**: Supporting information and use cases ([.github/ISSUE_TEMPLATE/feature_request.md:19-20]())

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:10-38](), [.github/ISSUE_TEMPLATE/feature_request.md:10-20]()

## Community Standards

The project follows the Contributor Covenant Code of Conduct version 1.4, establishing standards for community participation and behavior.

### Code of Conduct Framework

```mermaid
graph TB
    subgraph "Community Pledge"
        Pledge["Harassment-free environment for all participants"]
        Diversity["Regardless of personal characteristics"]
    end
    
    subgraph "Positive Standards"
        WelcomingLanguage["Welcoming and inclusive language"]
        RespectfulViewpoints["Respectful of differing viewpoints"]
        ConstructiveCriticism["Gracefully accepting criticism"]
        CommunityFocus["Focus on community benefit"]
        Empathy["Empathy towards members"]
    end
    
    subgraph "Unacceptable Behavior"
        SexualizedContent["Sexualized language or imagery"]
        Trolling["Trolling and personal attacks"]
        Harassment["Public or private harassment"]
        PrivateInfo["Publishing private information"]
        InappropriateConduct["Other inappropriate conduct"]
    end
    
    subgraph "Enforcement"
        MaintainerResponsibility["Maintainer clarification of standards"]
        CorrectiveAction["Fair corrective action"]
        ContentRemoval["Remove inappropriate contributions"]
        BanningAuthority["Temporary or permanent bans"]
    end
    
    subgraph "Reporting"
        ContactEmail["seth@sethserver.com"]
        Investigation["Review and investigation"]
        Confidentiality["Reporter confidentiality"]
        Response["Appropriate response"]
    end
    
    Pledge --> Diversity
    Diversity --> WelcomingLanguage
    WelcomingLanguage --> RespectfulViewpoints
    RespectfulViewpoints --> ConstructiveCriticism
    ConstructiveCriticism --> CommunityFocus
    CommunityFocus --> Empathy
    
    SexualizedContent --> MaintainerResponsibility
    Trolling --> MaintainerResponsibility
    Harassment --> MaintainerResponsibility
    PrivateInfo --> MaintainerResponsibility
    InappropriateConduct --> MaintainerResponsibility
    
    MaintainerResponsibility --> CorrectiveAction
    CorrectiveAction --> ContentRemoval
    ContentRemoval --> BanningAuthority
    
    BanningAuthority --> ContactEmail
    ContactEmail --> Investigation
    Investigation --> Confidentiality
    Confidentiality --> Response
```

**Sources:** [CODE_OF_CONDUCT.md:1-77]()

### Enforcement and Contact

Violations of the code of conduct should be reported to `seth@sethserver.com`. The project team commits to:

- Reviewing and investigating all complaints ([CODE_OF_CONDUCT.md:58-59]())
- Maintaining confidentiality regarding incident reporters ([CODE_OF_CONDUCT.md:60-61]())
- Providing appropriate responses to circumstances ([CODE_OF_CONDUCT.md:59-60]())
- Ensuring maintainers who violate the code face consequences ([CODE_OF_CONDUCT.md:64-66]())

**Sources:** [CODE_OF_CONDUCT.md:57-66]()

## Project Contact Information

### Primary Contact

- **Email**: `seth@sethserver.com`
- **Purpose**: Code of conduct violations, project governance, general inquiries

### Development Communication

- **GitHub Issues**: Technical discussions, bug reports, feature requests
- **Pull Requests**: Code review and contribution discussions
- **Issue Templates**: Structured reporting for bugs and features

### Repository Information

- **Main Repository**: https://github.com/sethblack/python-seo-analyzer
- **Issue Tracking**: GitHub Issues with provided templates
- **Documentation**: Wiki-based documentation system

**Sources:** [CODE_OF_CONDUCT.md:58](), [.github/ISSUE_TEMPLATE/bug_report.md:1-8](), [.github/ISSUE_TEMPLATE/feature_request.md:1-7]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal licensing terms for the pyseoanalyzer project, including usage rights, redistribution requirements, and legal obligations for users, contributors, and distributors of the software.

## License Type and Overview

The pyseoanalyzer project is released under a BSD-style license with specific terms established by Seth Black, the copyright holder. This is a permissive open-source license that allows both commercial and non-commercial use with minimal restrictions.

**License Structure**
```mermaid
graph TB
    subgraph "BSD-Style License"
        A["Copyright Holder: Seth Black"]
        B["Source Code Distribution"]
        C["Binary Distribution"] 
        D["Usage Rights"]
        E["Obligations"]
        F["Restrictions"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    B --> E
    C --> E
    A --> F
    
    D --> G["Commercial Use Permitted"]
    D --> H["Modification Permitted"]
    D --> I["Private Use Permitted"]
    D --> J["Distribution Permitted"]
    
    E --> K["Retain Copyright Notice"]
    E --> L["Include License Text"]
    E --> M["Reproduce in Documentation"]
    
    F --> N["No Endorsement Without Permission"]
    F --> O["No Warranty"]
```

Sources: [LICENSE:1-27]()

## Copyright and Term

The software is copyrighted from 2012-2025 by Seth Black, with all rights reserved under the license terms. The copyright notice establishes Seth Black as the original author and primary rights holder for the codebase.

| Aspect | Details |
|--------|---------|
| Copyright Holder | Seth Black |
| Copyright Period | 2012-2025 |
| Rights Status | All rights reserved under license terms |

Sources: [LICENSE:1-2]()

## Redistribution Rights and Requirements

The license permits redistribution in both source and binary forms, subject to specific conditions that must be met by anyone distributing the software.

**Redistribution Requirements Flow**
```mermaid
flowchart TD
    A["Redistribute pyseoanalyzer"] --> B{"Source or Binary?"}
    
    B -->|Source Code| C["Source Distribution Requirements"]
    B -->|Binary/Compiled| D["Binary Distribution Requirements"]
    
    C --> E["Retain copyright notice"]
    C --> F["Include full license text"]
    C --> G["Keep disclaimer intact"]
    
    D --> H["Reproduce copyright notice"]
    D --> I["Include license in documentation"]
    D --> J["Provide disclaimer to users"]
    
    E --> K["Distribution Permitted"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

### Source Code Distribution Requirements

When redistributing source code, you must:

1. **Retain Copyright Notice**: Keep the original copyright notice intact [LICENSE:7-8]()
2. **Preserve License Terms**: Include the complete list of license conditions [LICENSE:8]()
3. **Maintain Disclaimer**: Keep the warranty disclaimer visible [LICENSE:8]()

### Binary Distribution Requirements

When distributing compiled or binary forms, you must:

1. **Reproduce Copyright Notice**: Include the copyright notice in documentation [LICENSE:10-11]()
2. **Include License Text**: Provide the full license disclaimer [LICENSE:11-12]()
3. **Documentation Requirement**: Ensure license terms appear in materials provided with the distribution [LICENSE:12]()

Sources: [LICENSE:4-12]()

## Usage Restrictions and Obligations

### Name Usage Restriction

The license specifically prohibits using Seth Black's name to endorse or promote derivative products without explicit written permission. This prevents unauthorized commercial endorsements while allowing normal attribution.

| Prohibited | Permitted |
|------------|-----------|
| Product endorsement using "Seth Black" name | Standard copyright attribution |
| Marketing claims of Seth Black's approval | Academic or technical citations |
| Implied sponsorship or support | Open source project credits |

Sources: [LICENSE:14-15]()

### Warranty and Liability Disclaimer

The software is provided "AS IS" without any warranties, and the copyright holders disclaim liability for damages. This is standard for open-source licenses and protects contributors from legal claims.

**Liability Protection Structure**
```mermaid
graph TB
    A["Software Usage"] --> B["No Warranties"]
    B --> C["Express Warranties Disclaimed"]
    B --> D["Implied Warranties Disclaimed"]
    
    C --> E["MERCHANTABILITY"]
    C --> F["FITNESS FOR PURPOSE"]
    D --> E
    D --> F
    
    A --> G["No Liability"]
    G --> H["Direct Damages"]
    G --> I["Indirect Damages"] 
    G --> J["Consequential Damages"]
    G --> K["Business Interruption"]
    
    H --> L["Loss of Use"]
    I --> L
    J --> L
    K --> L
    
    L --> M["User Assumes Risk"]
```

The disclaimer covers all types of damages including:
- Direct, indirect, incidental, special, exemplary, or consequential damages
- Loss of use, data, or profits
- Business interruption
- Any theory of liability (contract, strict liability, or tort)

Sources: [LICENSE:17-26]()

## Practical Implications for Different Users

### For End Users
- **Commercial Use**: Permitted without licensing fees
- **Modification**: Allowed for personal or commercial purposes  
- **Risk**: No warranty provided; use at your own risk
- **Attribution**: Must retain copyright notices if redistributing

### For Developers and Contributors
- **Code Integration**: Can integrate into proprietary projects
- **Derivative Works**: Permitted with proper attribution
- **Commercial Products**: Can be included in commercial offerings
- **License Compatibility**: Compatible with most other open-source licenses

### For Distributors and Packagers
- **Package Distribution**: Must include license text and copyright notice
- **Binary Packages**: Require documentation with license terms
- **Docker Images**: Should include license in image metadata or documentation
- **PyPI Distribution**: License properly declared in package metadata

Sources: [LICENSE:1-27]()

## Integration with Project Distribution

The license terms are automatically enforced through the project's distribution mechanisms:

- **PyPI Package**: License declared in package metadata for automatic compliance
- **Docker Container**: License file included in container filesystem 
- **GitHub Repository**: License prominently displayed for contributor awareness
- **CI/CD Pipeline**: Automated inclusion of license in build artifacts

This ensures that all distribution channels properly communicate the license terms to users and maintain compliance with the redistribution requirements.

Sources: [LICENSE:1-27]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

</details>



This document provides comprehensive guidelines for contributing to the python-seo-analyzer project, including development workflows, code standards, testing requirements, and community guidelines. For information about setting up your development environment, see [Development Environment](#6.3). For details about building and distribution processes, see [Building and Distribution](#6.2).

## Purpose and Scope

The python-seo-analyzer project welcomes contributions from the community. This guide covers all aspects of contributing, from reporting bugs and requesting features to submitting code changes and participating in project governance. The project maintains high standards for code quality, testing, and documentation to ensure reliable SEO analysis capabilities.

## Types of Contributions

The project accepts several types of contributions that help improve the SEO analysis capabilities:

| Contribution Type | Description | Entry Point |
|-------------------|-------------|-------------|
| Bug Reports | Issues with existing functionality | GitHub Issues |
| Feature Requests | New SEO analysis capabilities | GitHub Issues |
| Code Contributions | Core analyzer improvements, new features | Pull Requests |
| Documentation | Wiki pages, API docs, examples | Pull Requests |
| Testing | Unit tests, integration tests, test data | Pull Requests |
| AI Enhancement | LLM analysis improvements | Pull Requests |

### Bug Reports and Feature Requests

The project uses GitHub issue templates to standardize bug reports and feature requests. These templates ensure consistent information collection for efficient issue resolution.

```mermaid
flowchart TD
    User["User Identifies Issue"] --> Choice{"Issue Type"}
    
    Choice -->|"Bug"| BugTemplate["Bug Report Template"]
    Choice -->|"Enhancement"| FeatureTemplate["Feature Request Template"]
    
    BugTemplate --> BugInfo["Bug Information Collection"]
    FeatureTemplate --> FeatureInfo["Feature Information Collection"]
    
    BugInfo --> BugFields["• Description<br/>• Reproduction Steps<br/>• Expected Behavior<br/>• Environment Details<br/>• Screenshots"]
    
    FeatureInfo --> FeatureFields["• Problem Statement<br/>• Proposed Solution<br/>• Alternative Approaches<br/>• Additional Context"]
    
    BugFields --> Submission["GitHub Issue Submission"]
    FeatureFields --> Submission
    
    Submission --> Triage["Maintainer Triage"]
    Triage --> Resolution["Issue Resolution"]
```

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-39](), [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Development Workflow

Contributing code follows a structured workflow that integrates with the project's core components and testing infrastructure.

```mermaid
flowchart TB
    subgraph "Development Environment"
        Fork["Fork Repository"]
        Clone["Clone Fork"]
        Branch["Create Feature Branch"]
    end
    
    subgraph "Code Development"
        Analyze["pyseoanalyzer.analyze"]
        Website["website.py"]
        Page["page.py"] 
        LLMEnhancer["llm_analyst.py"]
        Tests["Test Suite"]
    end
    
    subgraph "Quality Assurance"
        UnitTests["Run Unit Tests"]
        Integration["Integration Testing"]
        Linting["Code Linting"]
        DocUpdate["Update Documentation"]
    end
    
    subgraph "Submission Process"
        PR["Create Pull Request"]
        Review["Code Review"]
        CI["GitHub Actions CI/CD"]
        Merge["Merge to Main"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Analyze
    Branch --> Website
    Branch --> Page
    Branch --> LLMEnhancer
    
    Analyze --> Tests
    Website --> Tests
    Page --> Tests
    LLMEnhancer --> Tests
    
    Tests --> UnitTests
    UnitTests --> Integration
    Integration --> Linting
    Linting --> DocUpdate
    
    DocUpdate --> PR
    PR --> Review
    Review --> CI
    CI --> Merge
```

**Sources:** Analysis based on project structure and standard GitHub workflows

### Development Setup Requirements

Contributors must set up a development environment that supports the full SEO analysis stack:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.8+ | Core runtime |
| beautifulsoup4 + lxml | Latest stable | HTML parsing |
| trafilatura | Latest stable | Content extraction |
| langchain + langchain-anthropic | Latest stable | AI enhancement |
| pytest | Latest stable | Testing framework |
| Docker | Latest stable | Containerized testing |

## Code Standards and Guidelines

### Core Component Modifications

When contributing to core SEO analysis components, follow these patterns:

**Analysis Engine Contributions** (`pyseoanalyzer/analyze.py`):
- Maintain backward compatibility with existing `analyze()` function signature
- Add new analysis capabilities through modular extensions
- Ensure proper error handling and logging

**Website Crawling Enhancements** (`pyseoanalyzer/website.py`):
- Follow existing `Website` class patterns for URL discovery
- Implement proper sitemap parsing extensions
- Maintain crawling efficiency and politeness

**Page Analysis Extensions** (`pyseoanalyzer/page.py`):
- Extend `Page` class methods for new SEO metrics
- Maintain consistent data structure in page analysis results
- Ensure content extraction reliability

**AI Enhancement Improvements** (`pyseoanalyzer/llm_analyst.py`):
- Follow existing `LLMSEOEnhancer` patterns
- Implement proper API rate limiting and error handling
- Maintain prompt engineering best practices

### Testing Requirements

All contributions must include comprehensive tests:

```mermaid
flowchart LR
    subgraph "Test Categories"
        Unit["Unit Tests"]
        Integration["Integration Tests"]
        System["System Tests"]
        AI["AI Component Tests"]
    end
    
    subgraph "Test Coverage Areas"
        AnalyzerTests["analyze() Function"]
        WebsiteTests["Website Class"]
        PageTests["Page Class"]
        LLMTests["LLMSEOEnhancer"]
        UtilityTests["Utility Functions"]
    end
    
    subgraph "Test Infrastructure"
        Pytest["pytest Framework"]
        MockData["Mock Test Data"]
        APIStubs["API Stubs"]
        Docker["Docker Testing"]
    end
    
    Unit --> AnalyzerTests
    Unit --> WebsiteTests
    Unit --> PageTests
    Unit --> UtilityTests
    
    Integration --> WebsiteTests
    Integration --> LLMTests
    
    System --> Docker
    AI --> LLMTests
    AI --> APIStubs
    
    AnalyzerTests --> Pytest
    WebsiteTests --> MockData
    PageTests --> MockData
    LLMTests --> APIStubs
```

**Sources:** Based on testing patterns typical for Python SEO analysis tools

## Community Guidelines

The project maintains a welcoming environment for all contributors through established community standards.

### Code of Conduct

All participants must adhere to the Contributor Covenant Code of Conduct, which establishes standards for respectful collaboration:

**Core Principles:**
- Use welcoming and inclusive language
- Respect differing viewpoints and experiences
- Accept constructive criticism gracefully
- Focus on community benefit
- Show empathy toward other community members

**Enforcement:**
- Issues reported to: seth@sethserver.com
- Confidential investigation process
- Appropriate corrective action
- Appeal process available

**Sources:** [CODE_OF_CONDUCT.md:1-77]()

### Communication Channels

| Channel | Purpose | Audience |
|---------|---------|----------|
| GitHub Issues | Bug reports, feature requests | All contributors |
| Pull Requests | Code review, technical discussion | Developers |
| Email | Code of conduct violations | Project maintainers |

## Submission Process

### Pull Request Requirements

All code contributions must meet these requirements before merge:

1. **Functionality**: Changes work as intended without breaking existing features
2. **Testing**: Comprehensive test coverage for new code
3. **Documentation**: Updated documentation for new features
4. **Code Quality**: Passes linting and follows project conventions
5. **Backward Compatibility**: Maintains existing API contracts

### Review Process

The project maintains code quality through systematic review:

1. **Initial Review**: Automated CI/CD checks via GitHub Actions
2. **Technical Review**: Maintainer code review focusing on:
   - Integration with existing `analyze()` workflow
   - Proper use of `Website` and `Page` classes
   - AI enhancement integration patterns
   - Error handling and edge cases
3. **Final Approval**: Project maintainer approval for merge

### Integration Testing

All contributions undergo integration testing to ensure compatibility with the complete SEO analysis pipeline:

- CLI interface testing via `python-seo-analyzer`
- Python API testing via `analyze()` function
- Docker container functionality
- AI enhancement integration with `LLMSEOEnhancer`
- Output format validation for JSON and HTML reports

**Sources:** Based on standard open source project practices and project architecture analysis