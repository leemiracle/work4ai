<!-- source: DeepWiki mcp.deepwiki.com · repo sethblack/python-seo-analyzer · page 4 API Reference · fetched 2026-11-17 -->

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

