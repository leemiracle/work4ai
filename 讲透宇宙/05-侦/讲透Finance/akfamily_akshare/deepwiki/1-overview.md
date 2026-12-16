<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [akshare/_version.py](akshare/_version.py)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/installation.md](docs/installation.md)
- [docs/introduction.md](docs/introduction.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



## Purpose and Scope

AKShare is an open-source Python financial data interface library designed to simplify the acquisition of financial data from public sources [docs/introduction.md:1-3](). It provides a unified, pandas-based interface to access real-time quotes, historical OHLCV data, fundamental data, and alternative datasets across multiple asset classes including stocks, futures, options, funds, bonds, foreign exchange, indices, and macroeconomic indicators [docs/index.rst:4-5](). 

The library operates under the philosophy of "Write less, get more!", abstracting the complexity of heterogeneous data sources into simple function calls that return standardized pandas DataFrame outputs [README.md:26-31](). AKShare targets academic research purposes, quantitative researchers, financial analysts, and data scientists requiring reliable access to Chinese and global financial markets data [docs/introduction.md:32-34]().

The core package version is defined in the version module [akshare/_version.py:1-1](). The ecosystem extends beyond pure Python via companion projects like AKTools, which provides HTTP API wrappers and Model Context Protocol (MCP) servers for AI assistants [README.md:37-79]().

Sources: [docs/introduction.md:1-54](), [akshare/_version.py:1-1](), [docs/index.rst:1-5](), [README.md:26-31]()

## System Architecture

The AKShare ecosystem provides multiple deployment and access patterns to serve diverse user needs, ranging from native Python scripting to containerized environments and cross-language HTTP clients [README.md:34-79]().

```mermaid
graph TB
    subgraph "Deployment Options"
        PYPI["pip install akshare<br/>Native Python Package"]
        AKTOOLS["AKTools HTTP API<br/>Non-Python Access"]
        MCP["MCP Server<br/>AI Assistants"]
    end
    
    subgraph "User Interfaces"
        PYTHON["Python Users<br/>import akshare as ak"]
        HTTP_USER["HTTP API Users<br/>R, MATLAB, etc."]
        AI_USER["AI Assistants<br/>Claude, Cursor"]
    end
    
    PYPI --> PYTHON
    AKTOOLS --> HTTP_USER
    MCP --> AI_USER
    
    subgraph "Core Package Modules"
        STOCK["Stock Market Data<br/>A-shares, HK, US"]
        FUTURES["Futures & Commodities<br/>SHFE, DCE, CZCE, CFFEX"]
        FUND["Fund Data<br/>ETF, LOF, Open-ended"]
        OTHER["Other Domains<br/>Options, Bonds, Macro"]
    end
    
    PYTHON --> STOCK
    PYTHON --> FUTURES
    PYTHON --> FUND
    PYTHON --> OTHER
    
    subgraph "Standardized Output"
        DF["pandas DataFrame<br/>Chinese Column Names"]
    end
    
    STOCK --> DF
    FUTURES --> DF
    FUND --> DF
    OTHER --> DF
```

**Design Philosophy**: AKShare fetches original data from authoritative public websites and leverages cross-validation across data sources to ensure data integrity [docs/introduction.md:33-35](). The codebase adheres to PEP8 standards with unified naming conventions [docs/introduction.md:39-42]().

Sources: [docs/introduction.md:32-48](), [README.md:34-79]()

---

## 1.1. Installation and Getting Started

AKShare requires Python 3.11 or higher (64-bit) and supports modern package management workflows via `uv` or `pip` [docs/installation.md:5-8](). Operating system requirements include 64-bit environments with compatible glibc versions [docs/installation.md:5-7](). Beyond native Python scripts, users can integrate AKShare into R via `reticulate` or MATLAB using `pyenv` configurations [docs/installation.md:62-162]().

For complete guides on environment setup, uv/pip commands, Docker deployment alternatives, cross-language bridges, and initial data retrieval examples, see [Installation and Getting Started](#1.1).

Sources: [docs/installation.md:1-210](), [README.md:28-36]()

---

## 1.2. Interface Discovery and Search

Because AKShare exposes over 1000 distinct data interfaces, discovering the right function name and parameters can be challenging [docs/index.rst:4-5](). The library ships with an offline interface registry (`akshare/registry.py` and `akshare/data/interfaces.json`) that catalogs every function's name, category, description, parameters, and usage examples without requiring network connectivity [README.md:138-142](). Users can query this registry directly inside Python using helper utilities like `ak.search`, `ak.interface_info`, and `ak.list_categories` [README.md:146-154]().

For detailed documentation on the offline registry layout, search query mechanics, metadata inspection functions, and how documentation generation scripts build the registry, see [Interface Discovery and Search](#1.2).

Sources: [README.md:138-154](), [docs/index.rst:35-40]()

---

