# Page: Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [docs/trade.md](docs/trade.md)
- [docs/tutorial.md](docs/tutorial.md)
- [docs/uv.md](docs/uv.md)

</details>



This page provides a comprehensive guide for installing AKShare, configuring your environment across Python, R, and MATLAB, verifying your setup, performing first data retrievals, and leveraging built-in interface discovery and AI assistant (MCP) integrations.

---

## System Requirements and Prerequisites

AKShare requires a 64-bit operating system and a modern Python runtime. 

| Requirement | Specification |
|------------|---------------|
| Python Version | Python 3.11 or higher (Python 3.13 recommended) |
| Architecture | 64-bit (x86_64, Apple Silicon M-series, Raspberry Pi 64-bit) |
| OS Compatibility | Windows 10/11, macOS, Linux (glibc $\ge$ 2.27, e.g., Ubuntu 18.04+, Debian 10+, CentOS 8+) |

Sources: [docs/installation.md:5-7](), [docs/uv.md:39-40]()

---

## Installation Methods

### 1. Installation via `uv` (Recommended)

`uv` is an extremely fast Python package and project manager developed by Astral, which handles Python toolchains and virtual environments natively [docs/uv.md:5](). 

To install or upgrade AKShare in an active `uv` environment:
```bash
uv pip install akshare --upgrade
```
For users in mainland China, specify the Tsinghua PyPI mirror for faster downloads:
```bash
uv pip install akshare --upgrade --default-index https://pypi.tuna.tsinghua.edu.cn/simple
```
Sources: [docs/installation.md:14-26](), [docs/uv.md:71-81]()

### 2. Standard Installation via `pip`

If you are using standard Python virtual environments, use `pip`:
```bash
pip install akshare --upgrade
```
With a mirror:
```bash
pip install akshare --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```
Sources: [docs/installation.md:28-38]()

### 3. Containerized Deployment via Docker

For server deployments or microservices, AKShare can be packaged or deployed using container architectures. The codebase provides container integration patterns [Dockerfile]().
```bash
# Build local image
docker build -t akshare-api .

# Run the container service (commonly bound to AKTools HTTP API)
docker run -p 8080:8080 akshare-api
```
Sources: [Dockerfile:1-16](), [docs/installation.md:9]()

---

## Package Architecture and First Data Retrieval

When AKShare is imported (`import akshare as ak`), public functions exposed in `akshare/__init__.py` provide access to functional modules spanning stocks, futures, funds, bonds, and macroeconomic indicators.

```mermaid
graph TB
    subgraph "Code Entity Space"
        subgraph "Initialization"
            Init["akshare/__init__.py"]
        end
        subgraph "Modules"
            StockMod["akshare.stock"]
            MacroMod["akshare.economic"]
            FundMod["akshare.fund"]
        end
        subgraph "Core Functions"
            HistFunc["ak.stock_zh_a_hist_tx()"]
            CpiFunc["ak.macro_china_cpi()"]
        end
    end

    Init --> StockMod
    Init --> MacroMod
    Init --> FundMod
    StockMod --> HistFunc
    MacroMod --> CpiFunc
```
Sources: [docs/tutorial.md:28-51](), [pyproject.toml:81-84]()

### First Data Retrieval Examples

All functions return data as standard `pandas.DataFrame` objects, allowing seamless integration with data science workflows.

```python
import akshare as ak

# 1. Retrieve historical A-share daily quotes
stock_df = ak.stock_zh_a_hist_tx(
    symbol="sz000001", start_date="20261020", end_date="20261027", adjust="qfq"
)
print(stock_df)

# 2. Retrieve macroeconomic indicators (e.g., China CPI)
cpi_df = ak.macro_china_cpi()
print(cpi_df.head())
```
Sources: [docs/tutorial.md:27-53]()

---

## Offline Interface Discovery and Search

Because AKShare contains over 1,000 data interfaces, the library embeds an offline interface registry (`akshare/registry.py` backed by `akshare/data/interfaces.json`) that enables zero-network interface lookups.

```python
import akshare as ak

# Search interfaces by keyword (returns local DataFrame)
search_results = ak.search("可转债 实时行情", limit=5)
print(search_results)

# Inspect exact parameter signatures, output columns, and usage examples
metadata = ak.interface_info("bond_zh_hs_cov_min")
print(metadata)

# Enumerate all available top-level categories
categories = ak.list_categories()
print(categories)
```

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["\"可转债 实时行情\""]
    end

    subgraph "Code Entity Space"
        Search["ak.search()"]
        Info["ak.interface_info()"]
        Cat["ak.list_categories()"]
        Registry["interfaces.json"]
    end

    NL --> Search
    Search --> Registry
    Info --> Registry
    Cat --> Registry
```
Sources: [docs/tutorial.md:68-85](), [README.md:136-154]()

---

## Cross-Language Bridges (R and MATLAB)

### R Language Integration
R users can invoke AKShare via the `reticulate` package by linking to a Python virtual environment [docs/installation.md:95-113]().

```R
library(reticulate)
use_virtualenv("~/ak_test/.venv", required = TRUE)  # Point to uv virtual environment
ak <- import("akshare")
stock_df <- ak$stock_zh_a_hist()
head(stock_df)
```
Sources: [docs/installation.md:95-122]()

### MATLAB Integration
MATLAB supports embedding Python engines via `pyenv`. Ensure your MATLAB version aligns with the Python runtime version (e.g., MATLAB R2026a+ supports Python 3.13) [docs/installation.md:141-146]().

```matlab
% Configure Python environment path
pyenv(Version="C:\Users\Username\ak_test\.venv\Scripts\python.exe");

% Verify execution
pyenv

% Call AKShare functions directly
py.akshare.stock_zh_a_hist()
```
Sources: [docs/installation.md:155-180]()

---

## AI Assistants and MCP Integration

AKShare data can be accessed via AI coding assistants (such as Claude Code, Claude Desktop, and Cursor) using the Model Context Protocol (MCP) server provided by AKShare's companion project, **AKTools** (`io.github.akfamily/aktools`) [README.md:37-44]().

Configure your MCP client configuration file:
```json
{
  "mcpServers": {
    "aktools": {
      "command": "uvx",
      "args": ["--from", "aktools", "aktools-mcp"]
    }
  }
}
```
The MCP server exposes three primitive tools for LLM tool-calling chains:
1. `search_interfaces`: Locate interface identifiers via natural language query keywords.
2. `describe_interface`: Inspect parameters and output schema.
3. `get_data`: Execute the underlying function and return tabular rows.

Sources: [README.md:37-75]()

---

## Troubleshooting Common Installation Issues

1. **64-bit Enforcement**: 32-bit Python runtimes are unsupported and will fail during dependency resolution [docs/installation.md:5]().
2. **Namespace Collisions**: Ensure user script files are never named `akshare.py`, which shadows the package import [docs/installation.md:40-42]().
3. **Environment Isolation**: Always verify virtual environment activation prior to running package upgrades or test scripts (`python -c "import akshare as ak; print(ak.__version__)"`) [docs/uv.md:83-87]().

Sources: [docs/installation.md:3-42](), [docs/uv.md:133-157]()

---

# Page: Interface Discovery and Search

# Interface Discovery and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/data/interfaces.json](akshare/data/interfaces.json)
- [docs/_templates/ak-navbar.html](docs/_templates/ak-navbar.html)
- [docs/aktools.md](docs/aktools.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/search.md](docs/search.md)
- [docs/tutorial.md](docs/tutorial.md)
- [llms.txt](llms.txt)
- [scripts/build_registry.py](scripts/build_registry.py)
- [tests/test_build_registry.py](tests/test_build_registry.py)

</details>



## Purpose and Scope

This document details AKShare's offline interface discovery, search, and introspection subsystem. AKShare provides over a thousand financial data interfaces, making dynamic discovery crucial for both developers and automated AI agents. The discovery subsystem operates completely offline via a bundled registry file (`akshare/data/interfaces.json`) and a query engine (`akshare/registry.py`), eliminating network overhead and token requirements during searches. 

Sources: [llms.txt:98-112](), [docs/search.md:1-17]()

---

## 1. Offline Interface Registry Architecture

The interface registry bridges human or machine search queries with executable Python code entities in AKShare. It consists of two primary components distributed with the package:

1. **The Registry Data Store (`akshare/data/interfaces.json`)**: A pre-compiled JSON file containing structured metadata for all documented interfaces.
2. **The Query Engine (`akshare/registry.py`)**: Implements local search ranking, metadata extraction, category listing, and typo correction.

### Data Structure of `interfaces.json`

Each entry in `akshare/data/interfaces.json` corresponds to a documented public data interface and exposes the following schema fields:

* `category`: Asset class or functional group (e.g., `stock`, `fund`, `futures`, `macro`) [akshare/data/interfaces.json:1]()
* `name`: The exact Python function name exported at top-level (e.g., `air_city_table`) [akshare/data/interfaces.json:1]()
* `module`: The absolute internal module path where the function is defined (e.g., `akshare.alternative.alternative_air_zhenqi`) [akshare/data/interfaces.json:1]()
* `desc`: Natural language description of the interface [akshare/data/interfaces.json:1]()
* `url`: Upstream data provider URL [akshare/data/interfaces.json:1]()
* `limit_desc`: Description of volume, pagination, or date constraints [akshare/data/interfaces.json:1]()
* `documented`: Boolean flag indicating documentation coverage [akshare/data/interfaces.json:1]()
* `params`: List of input parameter dictionaries, each containing `name`, `type`, and `desc` [akshare/data/interfaces.json:1]()
* `outputs`: List of output column dictionaries, each containing `name`, `type`, and `desc` [akshare/data/interfaces.json:1]()
* `example`: Python snippet demonstrating usage [akshare/data/interfaces.json:1]()

```mermaid
graph TD
    sub5["CodeEntitySpace"]
    sub4["NaturalLanguageSpace"]
    sub4 --> sub5
    sub4["NaturalLanguageSpace"]:::no-color
    sub5["CodeEntitySpace"]:::no-color
    
    A["UserQuery: \"可转债 实时行情\""] --> B["ak.search(query)"]
    B --> C["akshare/registry.py"]
    C --> D["akshare/data/interfaces.json"]
    D --> E["MatchResult: DataFrame"]
    E --> F["ak.interface_info(\"bond_zh_hs_cov_min\")"]
    F --> G["MetadataDict"]
    G --> H["Execution: ak.bond_zh_hs_cov_min()"]
    
    classDef no-color fill:none,stroke:#000,stroke-width:1px;
```

Sources: [akshare/data/interfaces.json:1](), [docs/search.md:85-115]()

---

## 2. Search and Introspection APIs

The query engine defined in `akshare/registry.py` exposes three public functions accessible directly from the top-level package namespace: `ak.search`, `ak.interface_info`, and `ak.list_categories`.

### Keyword Search: `ak.search`

`ak.search(query, limit=20, category=None, documented_only=False)` performs local substring and token matching across interface names, descriptions, categories, and output columns [docs/search.md:27-34]().

* **Exact Match Boosting**: When a query matches an interface name exactly, that interface is prioritized and pinned to the top of the result set [docs/search.md:30]().
* **Token Splitting**: Spaces or commas separate multi-token queries. Unspaced queries fall back to bigram-level recall [docs/search.md:30](), [docs/search.md:228-229]().
* **Output**: Returns a `pandas.DataFrame` containing columns `接口名` (Interface Name), `类目` (Category), `描述` (Description), `有无文档` (Documented), and `匹配分` (Match Score) [docs/search.md:35-43]().

### Metadata Inspection: `ak.interface_info`

`ak.interface_info(name)` retrieves the complete metadata dictionary for a specific interface by its string name [docs/search.md:87-114](). 

* If an unknown interface name is provided, the function raises an `InvalidParameterError` and automatically computes string edit distances to append the closest matching candidate function names to the exception message [docs/search.md:97](), [docs/search.md:150-164]().

### Category Enumeration: `ak.list_categories`

`ak.list_categories()` aggregates all registered categories and computes their corresponding interface counts, returning a summary `pandas.DataFrame` useful for constraining subsequent searches [docs/search.md:166-186]().

```mermaid
graph TD
    sub7["CodeEntitySpace"]
    sub6["NaturalLanguageSpace"]
    sub6 --> sub7
    sub6["NaturalLanguageSpace"]:::no-color
    sub7["CodeEntitySpace"]:::no-color

    I["UserQuery / Invalid Name"] --> J["ak.interface_info(name)"]
    J --> K{"Exists in registry?"}
    K -- "Yes" --> L["Return Metadata Dict"]
    K -- "No" --> M["Raise InvalidParameterError"]
    M --> N["Compute Closest Candidates"]
    N --> O["Include Suggestions in Exception Message"]

    classDef no-color fill:none,stroke:#000,stroke-width:1px;
```

Sources: [docs/search.md:18-235](), [llms.txt:98-112]()

---

## 3. Build-Time Registry Generation Pipeline

The bundled registry file `akshare/data/interfaces.json` is not maintained manually. It is automatically generated during the release and build process by `scripts/build_registry.py` [scripts/build_registry.py:3-6]().

### Pipeline Execution Flow

1. **Markdown Documentation Parsing**: The script recursively scans the `docs/data/` directory for Markdown files [scripts/build_registry.py:83-93]().
2. **Block Extraction**: Using compiled regular expressions (`BLOCK_RE = re.compile(r"^接口[:：]\s*(\S+)\s*$", re.M)`), it locates interface definition blocks, tolerating both half-width and full-width colons [scripts/build_registry.py:51-56]().
3. **Table & Field Extraction**: `parse_table()` extracts Markdown tables for input parameters and output columns while enforcing row boundary rules (stopping at blank lines to prevent table contamination) [scripts/build_registry.py:16-48](), [tests/test_build_registry.py:80-84](). `parse_segment()` extracts fields such as description (`描述`), target URL (`目标地址`), and limitations (`限量`) [scripts/build_registry.py:59-80]().
4. **API Export Validation**: It analyzes `akshare/__init__.py` via `ast` parsing (`collect_exports()`) to map public names to internal modules, filtering out internal exceptions and administrative helpers defined in `EXCLUDE` [scripts/build_registry.py:139-188]().
5. **Serialization**: The consolidated records are compiled and written out to `akshare/data/interfaces.json`.

```mermaid
graph TD
    sub3["CodeEntitySpace"]
    sub2["NaturalLanguageSpace"]
    sub2 --> sub3
    sub2["NaturalLanguageSpace"]:::no-color
    sub3["CodeEntitySpace"]:::no-color

    P["docs/data/*.md"] --> Q["scripts/build_registry.py"]
    R["akshare/__init__.py"] --> Q
    Q --> S["parse_segment() & parse_table()"]
    S --> T["collect_doc_records()"]
    T --> U["akshare/data/interfaces.json"]

    classDef no-color fill:none,stroke:#000,stroke-width:1px;
```

Sources: [scripts/build_registry.py:1-218](), [tests/test_build_registry.py:1-102]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/__init__.py](akshare/__init__.py)
- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/request.py](akshare/request.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [akshare/utils/http.py](akshare/utils/http.py)
- [akshare/utils/request.py](akshare/utils/request.py)
- [docs/changelog.md](docs/changelog.md)
- [docs/faq.md](docs/faq.md)

</details>



## Purpose and Scope

This document describes the core system architecture, module organization, and cross-cutting design patterns used across AKShare. AKShare is structured as a financial data aggregation library that retrieves data from over 20 heterogeneous external sources and standardizes them into unified `pandas.DataFrame` structures [docs/changelog.md:5-15, akshare/__init__.py:1-9]().

For deep technical details on specific components, refer to the child pages:
- [Data Source Integration](#2.1) — Integration mechanics for exchanges, financial portals, and government agencies.
- [Configuration and Constants](#2.2) — The `cons.py` pattern for URLs, headers, symbol mappings, and JS decode blobs.
- [HTTP Request Layer, Timeouts and Proxies](#2.3) — Centralized request wrappers, retries, rate-limit handling, TLS verification, and proxy configuration.
- [Data Standardization and Processing](#2.4) — Raw payload parsing, cleaning, type conversion, and DataFrame formatting.
- [Utilities and Common Patterns](#2.5) — Helper utilities for pagination, date handling, trading calendar validation, and datasets packaging.

---

## Overall System Architecture

AKShare follows a modular architecture where the top-level package namespace (`akshare/__init__.py`) exposes all public data-retrieval functions [akshare/__init__.py:1-12](). Domain-specific modules handle data retrieval, relying on centralized HTTP utilities and configuration files.

Title: System Architecture and Execution Flow
```mermaid
graph TB
    subgraph "Natural Language & User Space"
        USER["User Python Script<br/>ak.stock_zh_a_hist()"]
        INIT["Package Entrypoint<br/>akshare/__init__.py"]
    end
    
    subgraph "Code Entity Space: Core Subsystems"
        HTTP["HTTP Wrapper<br/>akshare/utils/http.py"]
        REQ["Checked Request<br/>akshare/request.py"]
        CONS_STOCK["Stock Config<br/>akshare/stock/cons.py"]
        CONS_FUTURES["Futures Config<br/>akshare/futures/cons.py"]
    end
    
    subgraph "External Providers"
        EXCHANGE["Exchanges & Portals<br/>Eastmoney / Sina / 100ppi"]
    end
    
    USER --> INIT
    INIT --> REQ
    REQ --> HTTP
    HTTP --> EXCHANGE
    CONS_STOCK -.-> HTTP
    CONS_FUTURES -.-> HTTP
```
Sources: `akshare/__init__.py:1-12`, `akshare/utils/http.py:1-50`, `akshare/request.py:1-20`, `akshare/stock/cons.py:1-24`

---

## 2.1. Data Source Integration

AKShare integrates with over 20 distinct data sources, including stock exchanges (SSE, SZSE), futures exchanges (SHFE, DCE, CZCE, CFFEX, INE, GFEX), financial media portals (Sina Finance, Eastmoney, Xueqiu), and statistical agencies. Because each provider enforces unique rate limits, authentication schemes, or anti-scraping measures, integration logic is tailored per source.

For details, see [Data Source Integration](#2.1).
Sources: `docs/changelog.md:75-87`, `akshare/futures/cons.py:145-239`

---

## 2.2. Configuration and Constants

Hardcoded URLs, default HTTP payloads, exchange-specific symbol tables, and JavaScript decryption routines are separated from business logic into `cons.py` configuration files located within each domain directory (e.g., `akshare/stock/cons.py`, `akshare/futures/cons.py`) [akshare/stock/cons.py:1-64, akshare/futures/cons.py:1-100]().

Title: Configuration and Symbol Mapping Relationships
```mermaid
graph TB
    subgraph "Code Entity Space: Configuration Modules"
        STOCK_CONS["akshare/stock/cons.py<br/>zh_sina_a_stock_url<br/>xq_a_token"]
        FUTURES_CONS["akshare/futures/cons.py<br/>market_exchange_symbols<br/>futures_inventory_em_symbol_dict"]
    end
    
    subgraph "Domain Modules & Functions"
        STOCK_MOD["Stock Modules"]
        FUTURES_MOD["Futures Modules<br/>akshare/futures/futures_basis.py"]
    end
    
    STOCK_CONS --> STOCK_MOD
    FUTURES_CONS --> FUTURES_MOD
```
Sources: `akshare/stock/cons.py:1-64`, `akshare/futures/cons.py:1-100`, `akshare/futures/futures_basis.py:24-30`

For details, see [Configuration and Constants](#2.2).

---

## 2.3. HTTP Request Layer, Timeouts and Proxies

All network transactions are routed through `akshare/utils/http.py` and `akshare/request.py`. These modules implement robust HTTP retry logic with exponential backoff (`http.request_with_retry`), rate-limit detection (such as `Push2RateLimitError` for Eastmoney push2 servers), strict TLS verification, and global timeout/proxy settings (`ak.set_timeout`, `ak.set_proxies`, `ProxyContext`) [akshare/utils/http.py:1-85, akshare/request.py:1-44, docs/faq.md:46-64](). Ruff linting rules prohibit direct use of raw `requests` or `curl_cffi` calls outside this layer.

For details, see [HTTP Request Layer, Timeouts and Proxies](#2.3).
Sources: `akshare/utils/http.py:1-100`, `akshare/request.py:1-50`, `docs/faq.md:46-65`

---

## 2.4. Data Standardization and Processing

Data processing follows a uniform pipeline: raw responses (JSON payloads, HTML tables via `pandas_read_html_link`, JSONP strings, or JS-decoded blobs) are ingested, parsed, cleaned, type-converted, and assigned standardized Chinese column headers before returning a clean `pandas.DataFrame` [akshare/futures/futures_basis.py:120-170, akshare/request.py:46-68]().

For details, see [Data Standardization and Processing](#2.4).
Sources: `akshare/futures/futures_basis.py:110-140`, `akshare/request.py:46-68`

---

## 2.5. Utilities and Common Patterns

AKShare provides shared helper functions for common operational needs, including pagination loops, date format normalization, trading calendar validation (`cons.get_calendar()`), token generation, and the Pro client interface [akshare/futures/futures_basis.py:28]().

For details, see [Utilities and Common Patterns](#2.5).
Sources: `akshare/futures/futures_basis.py:28`, `akshare/utils/http.py:1-50`

---

# Page: Data Source Integration

# Data Source Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)
- [akshare/macro/macro_china.py](akshare/macro/macro_china.py)
- [akshare/stock/quote/stock_zh_a_sina.py](akshare/stock/quote/stock_zh_a_sina.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)
- [tests/test_stock_zh_a_daily.py](tests/test_stock_zh_a_daily.py)

</details>



## Overview and Scope

This document describes how AKShare integrates with over 20 heterogeneous data sources to provide unified access to Chinese financial market data, macroeconomic indicators, exchange statistics, and alternative data. The integration layer handles diverse protocols, authentication mechanisms, custom encryption/decryption routines, TLS security constraints, and response parsing while presenting a consistent pandas DataFrame interface to users.

**Scope**: This page covers data source connectivity, exchange-specific protocol mappings, financial portal scrapers, government and macro agency adapters, and underlying network configurations. For data standardization, cleaning, and transformation pipelines, see [Data Standardization and Processing](#2.4). For centralized HTTP wrappers, timeouts, and proxy contexts, see [HTTP Request Layer, Timeouts and Proxies](#2.3).

Sources: `[akshare/stock/quote/stock_zh_a_sina.py:1-7]()`, `[akshare/macro/macro_china.py:1-6]()`

---

## Data Source Architecture

AKShare integrates data sources across three primary tiers: official exchanges, financial portals, and government/research agencies. 

```mermaid
graph TB
    subgraph Official["Official Exchanges - Authoritative Sources"]
        SSE[""SSE Exchange"<br/>query.sse.com.cn"]
        SZSE[""SZSE Exchange"<br/>fund.szse.cn"]
        SHFE[""SHFE Futures"<br/>shfe.com.cn"]
        DCE[""DCE Futures"<br/>dce.com.cn"]
        CZCE[""CZCE Futures"<br/>czce.com.cn"]
        CFFEX[""CFFEX Futures"<br/>cffex.com.cn"]
        INE[""INE Energy"<br/>ine.cn"]
        GFEX[""GFEX Futures"<br/>gfex.com.cn"]
    end
    
    subgraph Portals["Financial Portals - Aggregated Data"]
        SINA[""Sina Finance"<br/>finance.sina.com.cn"]
        EM[""Eastmoney & Fund"<br/>eastmoney.com"]
        XQ[""Xueqiu"<br/>stock.xueqiu.com"]
    end
    
    subgraph Govt["Government and External APIs"]
        PBOC[""PBOC / NBS Macro"<br/>datacenter-api.jin10.com"]
        CS[""Currency Beacon / Scoop"<br/>currencyscoop.com"]
    end
    
    SSE -->|"HTTP JSON API"| API_Layer[""Central Request & Parsing Layer"<br/>akshare.utils.http"]
    SZSE -->|"Excel / JSON Reports"| API_Layer
    SHFE -->|"DAT / JSON"| API_Layer
    DCE -->|"HTML / JSON"| API_Layer
    CZCE -->|"TXT / HTML"| API_Layer
    CFFEX -->|"ZIP Archives"| API_Layer
    INE -->|"JSON API"| API_Layer
    GFEX -->|"JSON API"| API_Layer
    
    SINA -->|"JSONP / JS Decode"| API_Layer
    EM -->|"Redis / JSON Push APIs"| API_Layer
    XQ -->|"Token-authenticated JSON"| API_Layer
    
    PBOC --> API_Layer
    CS --> API_Layer
    
    API_Layer --> ResponseParser[""Data Transformation Pipeline"<br/>jsonish & py_mini_racer"]
    ResponseParser --> DataFrames["Standardized pandas.DataFrame"]
```

Sources: `[akshare/stock/quote/stock_zh_a_sina.py:17-31]`, `[akshare/fund/fund_em.py:25-32]`, `[akshare/macro/macro_china.py:15-24]()`

---

## Natural Language Space to Code Entity Mapping

To bridge natural language requests with the underlying codebase, the following diagram maps public-facing financial data domains to their concrete implementation functions and modules within AKShare.

Title: Natural Language Space to Code Entity Space

```mermaid
graph LR
    subgraph NLSpace["Natural Language Space"]
        NL1[""A-Share Realtime & Historical Quotes""]
        NL2[""Exchange ETF Scale & NAV Data""]
        NL3[""Commodity Futures Daily Bars""]
        NL4[""Macroeconomic Goods & FDI Indices""]
    end
    
    subgraph CodeSpace["Code Entity Space"]
        CE1[""stock_zh_a_spot() & stock_zh_a_daily()"<br/>akshare/stock/quote/stock_zh_a_sina.py:49,134"]
        CE2[""fund_etf_scale_sse() & fund_etf_scale_szse()"<br/>akshare/fund/fund_etf_sse.py:14<br/>akshare/fund/fund_etf_szse.py:16"]
        CE3[""futures_hist_em() & futures_hist_table_em()"<br/>akshare/futures/futures_hist_em.py:78,92"]
        CE4[""macro_china_qyspjg() & macro_china_fdi()"<br/>akshare/macro/macro_china.py:107,201"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    
    CE1 --> HTTP[""http.get() / jsonish.loads()""]
    CE2 --> HTTP
    CE3 --> HTTP
    CE4 --> HTTP
```

Sources: `[akshare/stock/quote/stock_zh_a_sina.py:49-134]`, `[akshare/fund/fund_etf_sse.py:14-66]`, `[akshare/fund/fund_etf_szse.py:16-64]`, `[akshare/futures/futures_hist_em.py:78-185]`, `[akshare/macro/macro_china.py:107-217]()`

---

## Exchange Data Integration

### Stock Exchanges

AKShare integrates with major Chinese stock exchanges (SSE, SZSE, BSE) and financial aggregators to capture spot quotes, historical bars, margin trading statistics, and fund share scales.

- **Shanghai Stock Exchange (SSE)**: Provides ETF scale and margin statistics via endpoints such as `https://query.sse.com.cn/commonQuery.do` using custom headers with required `Referer` values `[akshare/fund/fund_etf_sse.py:24-40]()`.
- **Shenzhen Stock Exchange (SZSE)**: Delivers ETF fund share data via binary Excel reports (`SHOWTYPE: "xlsx"`) queried through `https://fund.szse.cn/api/report/ShowReport`, which are parsed via `pd.read_excel(..., engine="openpyxl")` `[akshare/fund/fund_etf_szse.py:23-38]`.

Sources: `[akshare/fund/fund_etf_sse.py:14-41]`, `[akshare/fund/fund_etf_szse.py:16-38]()`

### Futures Exchanges

AKShare supports all six major Chinese futures and commodity exchanges, covering contract specifications, trading hours, and daily bar data.

| Exchange Name | Code | Contract Suffix | Integration Endpoint / Protocol |
|---|---|---|---|
| 中国金融期货交易所 | CFFEX | `.CFX` | CSV data in ZIP archives |
| 上海期货交易所 | SHFE | `.SHF` | DAT / JSON daily settlement files |
| 上海国际能源交易中心 | INE | `.INE` | JSON push & historical endpoints |
| 郑州商品交易所 | CZCE | `.ZCE` | TXT / HTML / Excel feeds |
| 大连商品交易所 | DCE | `.DCE` | JSON / HTML clearing feeds |
| 广州期货交易所 | GFEX | `.GFEX` | JSON API endpoints |

Sources: `[docs/data/futures/futures.md:7-16]()`

### Options Exchanges

Options data integration covers commodity options (SHFE, DCE, CZCE, GFEX) and financial options (SSE, SZSE, CFFEX), retrieving Greeks, volatility indices (QVIX), and option chain depth.

Sources: `[docs/data/option/option.md:7-20]()`

---

## Financial Portal Integration

### Sina Finance Integration

Sina Finance provides extensive A-share spot and historical data. For instance, `stock_zh_a_spot` fetches paginated JSON endpoints via `_get_zh_a_page_count()` and `stock_zh_a_daily` retrieves historical quotes requiring JavaScript decryption via `py_mini_racer` running `hk_js_decode` scripts `[akshare/stock/quote/stock_zh_a_sina.py:34-193]`.

```mermaid
graph LR
    subgraph SinaPipeline["Sina Data Pipeline"]
        SinaAPI[""stock_zh_a_daily() HTTP Get"<br/>akshare/stock/quote/stock_zh_a_sina.py:184"] --> Resp[""HTTP Response with JS Payload""]
        Resp --> MiniRacer[""py_mini_racer.MiniRacer"<br/>akshare/stock/quote/stock_zh_a_sina.py:189"]
        MiniRacer --> Eval[""hk_js_decode script execution"<br/>akshare/stock/quote/stock_zh_a_sina.py:190"]
        Eval --> JSONParse[""jsonish.loads() parsing"<br/>akshare/stock/quote/stock_zh_a_sina.py:218"]
        JSONParse --> DataFrame[""Standardized DataFrame Output""]
    end
```

Sources: `[akshare/stock/quote/stock_zh_a_sina.py:34-222]`, `[tests/test_stock_zh_a_daily.py:48-73]()`

### Eastmoney and Tiantian Fund Integration

Eastmoney supplies comprehensive mutual fund, ETF spot quotes, and futures history. 
- **ETF Spot Quotes**: `fund_etf_spot_em` queries `https://push2delay.eastmoney.com/api/qt/clist/get` using paginated fetch helpers `[akshare/fund/fund_etf_em.py:51-72]`.
- **Futures History**: `futures_hist_em` resolves contract symbol mappings via `__get_exchange_symbol_map()` before querying `https://push2his.eastmoney.com/api/qt/stock/kline/get` `[akshare/futures/futures_hist_em.py:92-136]`.

Sources: `[akshare/fund/fund_etf_em.py:51-72]`, `[akshare/futures/futures_hist_em.py:92-138]()`

---

## Government, Macro, and External API Sources

### Macroeconomic Data and TLS Adapters

Macroeconomic indicators (such as Enterprise Goods Price Indices via `macro_china_qyspjg` and Foreign Direct Investment via `macro_china_fdi`) communicate with Eastmoney and Jin10 data centers `[akshare/macro/macro_china.py:44-114]`. 

Certain legacy or government endpoints require customized SSL cipher negotiation to bypass strict security blocks. AKShare implements a custom `TLSAdapter` subclassing `HTTPAdapter` to force `DEFAULT@SECLEVEL=1` and `TLSv1.2` handshakes `[akshare/macro/macro_china.py:26-42]`.

Sources: `[akshare/macro/macro_china.py:26-197]()`

### Energy, Carbon Emissions, and Currency Exchanges

- **Carbon Emissions**: Interfaces such as `energy_carbon_bj`, `energy_carbon_sz`, and `energy_carbon_hb` pull historical carbon trading data from Beijing, Shenzhen, and Hubei carbon emission rights exchange portals `[docs/data/energy/energy.md:8-183]`.
- **Foreign Exchange**: Interfaces like `currency_latest`, `currency_history`, and `currency_time_series` integrate with external currency APIs (e.g., Currencyscoop / Currencybeacon) requiring user API keys `[docs/data/currency/currency.md:4-147]`.

Sources: `[docs/data/energy/energy.md:1-240]`, `[docs/data/currency/currency.md:1-147]()`

---

# Page: Configuration and Constants

# Configuration and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bond/bond_cbond.py](akshare/bond/bond_cbond.py)
- [akshare/bond/cons.py](akshare/bond/cons.py)
- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/option/cons.py](akshare/option/cons.py)
- [akshare/option/option_commodity.py](akshare/option/option_commodity.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)

</details>



## Purpose and Scope

This document describes AKShare's configuration and constants management system, which centralizes API endpoints, HTTP headers, symbol mappings, JavaScript decode blobs, trading calendars, and data schema definitions across all data retrieval modules. Each major data category (stocks, futures, options, bonds) maintains its own `cons.py` configuration module that provides domain-specific settings and utility functions.

For information about how these configurations are used in actual data retrieval, see [Stock Market Data](#3.1). For details on data standardization patterns that consume these constants, see [Data Standardization and Processing](#2.4).

## Configuration Architecture

The configuration system follows a distributed pattern where each subsystem maintains its own `cons.py` module containing:

1.  **URL Catalogs**: Endpoints for external data providers (Sina Finance, Exchange websites, Hexun, ChinaBond).
2.  **HTTP Headers**: User-Agent strings, cookies, and authentication tokens.
3.  **Symbol Mappings**: Translation dictionaries for commodity/stock codes and exchange routing.
4.  **JavaScript Decode Blobs**: Embedded JS code snippets (e.g., `js_hash_text`, `hk_js_decode`) used to unpack proprietary response payload formats.
5.  **Schema Constants**: Column name definitions and type mappings.
6.  **Utility Functions**: Date conversion, calendar validation, and path resolution.

```mermaid
graph TB
    subgraph "Configuration_Modules"
        STOCK_CONS["akshare/stock/cons.py<br/>Stock Configuration"]
        FUTURES_CONS["akshare/futures/cons.py<br/>Futures Configuration"]
        OPTION_CONS["akshare/option/cons.py<br/>Options Configuration"]
        BOND_CONS["akshare/bond/cons.py<br/>Bond Configuration"]
    end
    
    subgraph "Configuration_Categories"
        URLS["URL Catalogs<br/>zh_sina_a_stock_url<br/>CZCE_DAILY_OPTION_URL_3<br/>SHFE_DAILY_URL_20250630"]
        HEADERS["HTTP Headers<br/>hq_sina_spot_headers<br/>shfe_headers<br/>hk_headers"]
        SYMBOLS["Symbol Mappings<br/>market_exchange_symbols<br/>INDEX_MAPPING<br/>futures_inventory_em_symbol_dict"]
        CALENDAR["Trading Calendar<br/>get_calendar()<br/>convert_date()<br/>last_trading_day()"]
        SCHEMA["Schema Constants<br/>OUTPUT_COLUMNS<br/>SHFE_COLUMNS<br/>key_col_map"]
        TOKENS["Authentication Tokens<br/>xq_a_token"]
        JS_BLOBS["JS Decode Blobs<br/>js_hash_text<br/>hk_js_decode"]
    end
    
    subgraph "Consumer_Modules"
        STOCK_MODULES["Stock Data Modules<br/>stock_xq.py<br/>stock_margin_sse.py"]
        FUTURES_MODULES["Futures Data Modules<br/>futures_daily_bar.py<br/>receipt.py"]
        OPTION_MODULES["Options Data Modules<br/>option_commodity.py<br/>option_current_szse.py"]
        BOND_MODULES["Bond Data Modules<br/>bond_cbond.py"]
    end
    
    STOCK_CONS --> URLS
    STOCK_CONS --> HEADERS
    STOCK_CONS --> TOKENS
    STOCK_CONS --> JS_BLOBS
    
    FUTURES_CONS --> URLS
    FUTURES_CONS --> HEADERS
    FUTURES_CONS --> SYMBOLS
    FUTURES_CONS --> CALENDAR
    FUTURES_CONS --> SCHEMA
    
    OPTION_CONS --> URLS
    OPTION_CONS --> HEADERS
    OPTION_CONS --> CALENDAR
    
    BOND_CONS --> SYMBOLS
    
    URLS -.provides.-> STOCK_MODULES
    HEADERS -.provides.-> STOCK_MODULES
    TOKENS -.provides.-> STOCK_MODULES
    JS_BLOBS -.provides.-> STOCK_MODULES
    
    URLS -.provides.-> FUTURES_MODULES
    HEADERS -.provides.-> FUTURES_MODULES
    SYMBOLS -.provides.-> FUTURES_MODULES
    CALENDAR -.provides.-> FUTURES_MODULES
    SCHEMA -.provides.-> FUTURES_MODULES
    
    URLS -.provides.-> OPTION_MODULES
    HEADERS -.provides.-> OPTION_MODULES
    CALENDAR -.provides.-> OPTION_MODULES
    
    SYMBOLS -.provides.-> BOND_MODULES
```

**Sources**: [akshare/stock/cons.py:1-227](), [akshare/futures/cons.py:1-260](), [akshare/option/cons.py:1-153](), [akshare/bond/cons.py:1-129]()

## Stock Configuration Module

The stock configuration module (`akshare/stock/cons.py`) centralizes settings for accessing multiple stock data providers including Sina Finance, Xueqiu, and Tencent.

### Authentication Tokens

The primary authentication mechanism uses the Xueqiu token for accessing snowball API endpoints. This token is defined as a constant and imported by modules requiring authenticated session headers.

```python
xq_a_token = "8726c7e17a6d858f8961ce2aa3ca13dfe5169baa"
```

**Sources**: [akshare/stock/cons.py:8](), [akshare/stock/stock_xq.py:46-49]()

### URL Catalogs by Data Provider

#### Sina Finance URLs

| URL Constant | Purpose | Example |
|-------------|---------|---------|
| `zh_sina_a_stock_url` | A-share market center data | http://vip.stock.finance.sina.com.cn/quotes_service/api/json_v2.php/Market_Center.getHQNodeData |
| `zh_sina_a_stock_hist_url` | Historical price data | https://finance.sina.com.cn/realstock/company/{}/hisdata_klc2/klc_kl.js |
| `zh_sina_a_stock_hfq_url` | Forward adjustment factors | https://finance.sina.com.cn/realstock/company/{}/hfq.js |
| `zh_sina_a_stock_qfq_url` | Backward adjustment factors | https://finance.sina.com.cn/realstock/company/{}/qfq.js |
| `us_sina_stock_hist_url` | US stock historical data | https://finance.sina.com.cn/us_stock/company/hisdata/klc_kl_{}.js |
| `hk_sina_stock_hist_url` | Hong Kong stock historical data | https://finance.sina.com.cn/stock/hkstock/{}/klc2_kl.js |

**Sources**: [akshare/stock/cons.py:40-62](), [akshare/stock/cons.py:69-71](), [akshare/stock/cons.py:144]()

### JavaScript Decoding Blobs

The configuration module includes embedded JavaScript blocks used for decoding proprietary data responses from Sina Finance (`js_hash_text`, `hk_js_decode`). These snippets handle bitwise operations and base64-like custom encodings applied to financial records before JSON parsing.

- `js_hash_text`: Hash function for data validation and request signing [akshare/stock/cons.py:84-140]().
- `hk_js_decode`: Proprietary decryption logic for Hong Kong stock data packets [akshare/stock/cons.py:205-227]().

**Sources**: [akshare/stock/cons.py:84-140](), [akshare/stock/cons.py:205-227]()

## Futures Configuration Module

The futures configuration module (`akshare/futures/cons.py`) supports six Chinese futures exchanges with extensive symbol mapping and calendar utilities.

### Exchange Symbol Mappings

The `market_exchange_symbols` dictionary maps exchange codes to their traded varieties. This is used to route generic requests to exchange-specific logic.

```python
market_exchange_symbols = {
    "cffex": ["IF", "IC", "IM", "IH", "T", "TF", "TS", "TL"],
    "dce": ["C", "CS", "A", "B", "M", "Y", "P", "FB", "BB", "JD", "L", "V", "PP", "J", "JM", "I", "EG", "RR", "EB", "PG", "LH", "LG", "BZ"],
    "czce": ["WH", "PM", "CF", "SR", "TA", "OI", "RI", "MA", "ME", "FG", "RS", "RM", "ZC", "JR", "LR", "SF", "SM", ...],
    "shfe": ["CU", "AL", "ZN", "PB", "NI", "SN", "AU", "AG", "RB", "WR", "HC", "FU", "BU", "RU", "SC", "NR", "SP", "SS", "LU", "BC", "AO", "BR", "EC", "AD", "OP"],
    "gfex": ["SI", "LC", "PS"],
}
```

**Sources**: [akshare/futures/cons.py:145-239]()

### Inventory Symbol Translation

The `futures_inventory_em_symbol_dict` provides mapping between internal symbols and Eastmoney's display conventions for warehouse receipt data.

```python
futures_inventory_em_symbol_dict = {
    "a": "A",      # 豆一
    "ag": "AG",    # 沪银
    "al": "AL",    # 沪铝
    "ec": "ec",    # 集运欧线
    # ... mappings for 90+ commodities
}
```

**Sources**: [akshare/futures/cons.py:15-96]()

### HTTP Headers Configuration

Different exchanges and portals require specific headers for successful scraping:

| Header Constant | Provider | Key Characteristics |
|----------------|----------|---------------------|
| `hq_sina_spot_headers` | Sina Finance | Standard browser headers for futures spot data [akshare/futures/cons.py:98-111]() |
| `zh_sina_spot_headers` | Sina HQ | Standard browser headers for Sina HQ JS API [akshare/futures/cons.py:129-142]() |
| `headers` | CZCE | AJAX headers with custom User-Agent and Referer [akshare/futures/cons.py:244-256]() |
| `shfe_headers` | SHFE | Simple User-Agent for SHFE requests [akshare/futures/cons.py:258]() |

**Sources**: [akshare/futures/cons.py:98-111](), [akshare/futures/cons.py:129-142](), [akshare/futures/cons.py:244-256](), [akshare/futures/cons.py:258]()

### Trading Calendar System

The trading calendar is a core dependency for futures and options data, used to validate if a specific date is a valid market day.

```mermaid
graph LR
    subgraph "Calendar_Data_Source"
        JSON["calendar.json<br/>Pickled Trading Days"]
    end
    
    subgraph "Utility_Functions"
        GET_CAL["get_calendar()<br/>Returns: list of YYYYMMDD"]
        CONVERT["convert_date(date)<br/>Normalizes date formats"]
        LAST_DAY["last_trading_day(day)<br/>Finds previous trade day"]
    end
    
    subgraph "Consumer_Logic"
        BAR["futures_basis.py<br/>futures_spot_price()"]
        RECEIPT["receipt.py<br/>get_dce_receipt()"]
        OPT_HIST["option_commodity.py<br/>option_hist_dce()"]
    end
    
    JSON --> GET_CAL
    GET_CAL --> CONVERT
    GET_CAL --> LAST_DAY
    
    GET_CAL -.imported by.-> BAR
    GET_CAL -.imported by.-> RECEIPT
    GET_CAL -.imported by.-> OPT_HIST
    
    BAR -.checks.-> TRADING_DAY["if date in calendar"]
```

**Sources**: [akshare/option/cons.py:96-104](), [akshare/futures/futures_basis.py:28](), [akshare/option/option_commodity.py:66]()

## Options Configuration Module

The options configuration module (`akshare/option/cons.py`) provides specific endpoints for financial and commodity options.

### Exchange URL Patterns

| Exchange | Constant | Target |
|----------|----------|--------|
| CFFEX | `CFFEX_OPTION_URL_300` | CSI 300 Index Options [akshare/option/cons.py:16]() |
| SSE | `SH_OPTION_URL_50` | 50ETF Options [akshare/option/cons.py:24]() |
| SZSE | `SZ_OPTION_URL_300` | 300ETF Options [akshare/option/cons.py:20]() |
| CZCE | `CZCE_DAILY_OPTION_URL_3` | Commodity Options [akshare/option/cons.py:56-58]() |

**Sources**: [akshare/option/cons.py:16-58]()

### Shared Utilities

The options module replicates key utility functions to maintain independence:

- `convert_date(date)`: Normalizes strings like "2023-01-01" or "20230101" to `datetime.date` [akshare/option/cons.py:66-82]().
- `get_calendar()`: Loads the `calendar.json` file via `get_data_file` [akshare/option/cons.py:96-104]().

**Sources**: [akshare/option/cons.py:66-104]()

## Bond Configuration Module

The bond configuration module (`akshare/bond/cons.py`) maps index categories to ChinaBond API IDs.

### Index Mapping Constants

`INDEX_MAPPING` dictionary associates human-readable bond index names with their internal GUID identifiers used by the ChinaBond endpoints.

```python
INDEX_MAPPING: dict[str, str] = {
    "新综合指数": "8a8b2ca0332abed20134ea76d8885831",
    "高等级科技创新债券综合指数": "4d4aa3607fb4ba663b4587de4a624b24",
    # ... over 100 index mappings
}
```

**Sources**: [akshare/bond/cons.py:8-129]()

## Configuration Usage Patterns

```mermaid
graph TB
    subgraph "Import_Phase"
        MODULE["Data Retrieval Module"]
        IMPORT["from akshare.submodule import cons"]
        MODULE --> IMPORT
    end
    
    subgraph "Execution_Phase"
        VAL["1. Validate Date<br/>cons.get_calendar()"]
        MAP["2. Map Input Symbol<br/>cons.option_code_map[symbol]"]
        URL["3. Build URL<br/>CZCE_DAILY_OPTION_URL_3.format(...)"]
        HEAD["4. Set Headers<br/>cons.SHFE_HEADERS"]
        CLEAN["5. Standardize DF<br/>__option_czce_daily_convert_numeric_columns"]
    end
    
    IMPORT --> VAL
    VAL --> MAP
    MAP --> URL
    URL --> HEAD
    HEAD --> CLEAN
```

**Sources**: [akshare/option/option_commodity.py:66-81](), [akshare/option/option_commodity.py:149-183]()

### Example: Commodity Options Retrieval

The `option_hist_dce` function demonstrates the full lifecycle of constant usage:

```python
from akshare.option.cons import get_calendar, convert_date

# 1. Date Validation
calendar = get_calendar()
day = convert_date(trade_date) if trade_date is not None else datetime.date.today()
if day.strftime("%Y%m%d") not in calendar:
    warnings.warn("%s非交易日" % day.strftime("%Y%m%d"))
    return pd.DataFrame()

# 2. URL and Payload Setup
url = "http://www.dce.com.cn/dcereport/publicweb/dailystat/dayQuotes"
payload = {
    "contractId": "",
    "lang": "zh",
    "optionSeries": "",
    "statisticsType": 0,
    "tradeDate": f"{trade_date}",
    "tradeType": "2",
    "varietyId": f"{option_code_map[symbol]}",
}
r = http.post(url, json=payload)
```

**Sources**: [akshare/option/option_commodity.py:66-82]()

## Configuration Discovery Reference

### All Configuration Constants by Category

#### Stock Configuration (`akshare/stock/cons.py`)
- **Authentication**: `xq_a_token`
- **Sina A-Share**: `zh_sina_a_stock_url`, `zh_sina_a_stock_payload`, `zh_sina_a_stock_hist_url`, `zh_sina_a_stock_hfq_url`
- **Sina US/HK**: `us_sina_stock_hist_url`, `hk_sina_stock_hist_url`, `hk_headers`
- **Tencent HK**: `hk_url`, `hk_payload`, `hk_headers`
- **Decoders**: `js_hash_text`, `hk_js_decode`

**Sources**: [akshare/stock/cons.py:1-227]()

#### Futures Configuration (`akshare/futures/cons.py`)
- **Mappings**: `futures_inventory_em_symbol_dict`, `market_exchange_symbols`, `contract_symbols`
- **Headers**: `hq_sina_spot_headers`, `zh_sina_spot_headers`, `headers`, `shfe_headers`
- **Schemas**: `OUTPUT_COLUMNS`

**Sources**: [akshare/futures/cons.py:1-260]()

#### Options Configuration (`akshare/option/cons.py`)
- **Endpoints**: `CFFEX_OPTION_URL_300`, `SZ_OPTION_URL_300`, `SH_OPTION_URL_50`, `CZCE_DAILY_OPTION_URL_3`
- **Headers**: `SHFE_HEADERS`
- **Utilities**: `convert_date`, `get_calendar`, `last_trading_day`, `get_latest_data_date`

**Sources**: [akshare/option/cons.py:1-153]()

#### Bond Configuration (`akshare/bond/cons.py`)
- **Mappings**: `INDEX_MAPPING`

**Sources**: [akshare/bond/cons.py:1-129]()

---

# Page: HTTP Request Layer, Timeouts and Proxies

# HTTP Request Layer, Timeouts and Proxies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [akshare/futures/futures_daily_bar.py](akshare/futures/futures_daily_bar.py)
- [akshare/futures/requests_fun.py](akshare/futures/requests_fun.py)
- [akshare/futures/symbol_var.py](akshare/futures/symbol_var.py)
- [akshare/index/index_research_sw.py](akshare/index/index_research_sw.py)
- [akshare/request.py](akshare/request.py)
- [akshare/research/research_fred_md.py](akshare/research/research_fred_md.py)
- [akshare/utils/http.py](akshare/utils/http.py)
- [akshare/utils/request.py](akshare/utils/request.py)
- [docs/faq.md](docs/faq.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_http_retry.py](tests/test_http_retry.py)
- [tests/test_tls_verify.py](tests/test_tls_verify.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This section documents the centralized HTTP request layer in AKShare, implemented primarily in `akshare/utils/http.py` [akshare/utils/http.py:1-10] and legacy helpers in `akshare/utils/request.py` [akshare/utils/request.py:1-6]. It covers global proxy and timeout configurations, the exponential retry/backoff mechanism, specialized rate-limit detection for financial portals (such as Eastmoney `push2`), TLS verification policies, and the Ruff linting rules (`TID251`) that enforce architectural compliance across all data source modules [akshare/utils/http.py:4-10], [pyproject.toml:157-188].

---

## 1. Centralized Request Architecture & Ruff Enforcement
AKShare enforces a strict architectural rule: all data extraction modules must route external HTTP traffic through the centralized wrappers defined in `akshare/utils/http.py` rather than directly invoking `requests` or `curl_cffi` [akshare/utils/http.py:4-10]. 

This centralization is automatically enforced by Ruff linting rules via `pyproject.toml`, specifically under `[tool.ruff.lint.flake8-tidy-imports.banned-api]` [pyproject.toml:170-188]. Direct calls to methods like `requests.get`, `requests.post`, `requests.Session`, or `curl_cffi.requests.get` trigger build/lint errors, guiding developers to adopt the corresponding wrappers (`http.get`, `http.post`, `http.Session`, `http.curl_get`, etc.) [akshare/utils/http.py:4-10], [pyproject.toml:170-188].

```mermaid
graph TD
    sub5[""Natural Language Space: User Interface / API Caller""]
    sub6[""Code Entity Space: Modules & Wrappers""]

    A["Data Interface Call"] --> B["akshare/utils/http.py"]
    B --> C["http.get() / http.post()"]
    B --> D["http.curl_get() / CurlSession"]
    B --> E["http.request_with_retry()"]
    
    sub5 --> A
    sub6 --> B
    sub6 --> C
    sub6 --> D
    sub6 --> E
```
*Figure 1: Request Layer Architecture bridging interface calls to centralized HTTP wrappers.*

Sources: `akshare/utils/http.py` [akshare/utils/http.py:4-10], `pyproject.toml` [pyproject.toml:170-188].

---

## 2. Global Timeouts and Proxies
Timeouts and proxies are managed globally through `akshare.utils.context.config` [akshare/utils/http.py:24]. When an HTTP method is invoked without explicit `timeout` or `proxies` keyword arguments, `_apply_defaults` automatically injects the values stored in the active configuration context [akshare/utils/http.py:77-81].

* **Timeouts**: Default to a connection timeout of 10 seconds and a read timeout of 60 seconds (totaling 70 seconds upper bound for `curl_cffi`-backed requests) [docs/faq.md:44, 65]. Users can adjust these globally using `ak.set_timeout()` or contextually using `ProxyContext` [docs/faq.md:48-62].
* **Proxies**: Controlled via `ak.set_proxies()` and read from environment variables (`HTTP_PROXY`, `HTTPS_PROXY`) when unset [docs/faq.md:62].

Sources: `akshare/utils/http.py` [akshare/utils/http.py:24, 77-81], `docs/faq.md` [docs/faq.md:44-65].

---

## 3. Retry Mechanism, Exponential Backoff, and Rate-Limit Handling
Transient network failures, socket timeouts, and specific server-side rate limits are handled robustly inside `akshare/utils/http.py` via `request_with_retry` [akshare/utils/http.py:158-208].

### Retry and Backoff Logic
When requests encounter transient exceptions (`requests.exceptions.ConnectionError`, `requests.exceptions.Timeout`, `requests.exceptions.ChunkedEncodingError`) or retryable HTTP status codes (`429`, `500`, `502`, `503`, `504`), the utility calculates an exponential backoff delay with random jitter [akshare/utils/http.py:37-43, 199-206]:
$$\text{Delay} = \text{base\_delay} \times 2^{\text{attempt}} + \text{random.uniform}(0, \text{base\_delay})$$

### Eastmoney `push2` Rate-Limit Detection
Eastmoney's `push2` real-time quotation servers (`_PUSH2_HOST`) frequently drop connections (`RemoteDisconnected`) when bombarded with high-frequency pagination requests [akshare/utils/http.py:26-35, 53-75]. 
* `_raise_if_push2_ban` inspects exception chains for `RemoteDisconnected` or `ConnectionResetError` on `push2` endpoints [akshare/utils/http.py:53-75].
* Rather than blindly retrying (which extends the IP ban duration), the wrapper immediately halts execution and raises a `Push2RateLimitError` (which subclasses both `RateLimitError` and `requests.exceptions.ConnectionError`) [akshare/utils/http.py:46-50, 71-75].

```mermaid
graph TD
    sub1[""Natural Language Space: Network Error Analysis""]
    sub2[""Code Entity Space: Exception & Retry Workflow""]

    A["HTTP Request Sent"] --> B{"Response Received?"}
    B -- "No: ConnectionError / Timeout" --> C{"Is Eastmoney push2 Host?"}
    C -- "Yes & RemoteDisconnected" --> D["raise Push2RateLimitError"]
    C -- "No or Other Error" --> E["_RETRY_EXCEPTIONS Check"]
    E --> F["Apply Exponential Backoff with Jitter"]
    F --> A
    B -- "Yes: Status Code" --> G{"Status in _RETRY_STATUS?"}
    G -- "Yes (429, 50x)" --> F
    G -- "No (2xx, 404)" --> H["Return Response Object"]

    sub1 --> A
    sub2 --> B
```
*Figure 2: State machine for `request_with_retry` and rate-limit interception.*

Sources: `akshare/utils/http.py` [akshare/utils/http.py:26-75, 158-208], `tests/test_http_retry.py` [tests/test_http_retry.py:32-109].

---

## 4. Specialized HTTP Backends & TLS Verification
Certain data sources require specialized handling for TLS fingerprints or misconfigured certificate chains.

### `curl_cffi` Integration
For endpoints requiring browser TLS fingerprint emulation (e.g., Baidu股市通, selected Eastmoney interfaces), `akshare/utils/http.py` exposes `curl_get`, `curl_post`, and `CurlSession` [akshare/utils/http.py:8, 210-254]. These leverage `curl_cffi` while still respecting global timeout and proxy configurations.

### TLS Verification Policy
By default, all AKShare network calls enforce strict SSL/TLS certificate verification (`verify=True`) [tests/test_tls_verify.py:26]. Ruff's Bandit security rule `S501` prohibits setting `verify=False` globally [pyproject.toml:153-155]. 

The single permitted exception is for Shenwan Hongyuan Research (`www.swsresearch.com`), which fails standard validation because its server omits intermediate TLS certificates [akshare/index/index_research_sw.py:18-30]. This is isolated to a cached session helper (`_sw_session`) and verified by unit tests (`tests/test_tls_verify.py`) [akshare/index/index_research_sw.py:18-30], [tests/test_tls_verify.py:24-36].

Sources: `akshare/utils/http.py` [akshare/utils/http.py:8, 210-254], `akshare/index/index_research_sw.py` [akshare/index/index_research_sw.py:18-30], `tests/test_tls_verify.py` [tests/test_tls_verify.py:1-36], `pyproject.toml` [pyproject.toml:153-155].

---

# Page: Data Standardization and Processing

# Data Standardization and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [akshare/stock/quote/stock_hk_sina.py](akshare/stock/quote/stock_hk_sina.py)
- [akshare/stock/quote/stock_zh_b_sina.py](akshare/stock/quote/stock_zh_b_sina.py)
- [akshare/utils/func.py](akshare/utils/func.py)
- [akshare/utils/params.py](akshare/utils/params.py)
- [tests/test_ffill_to_index.py](tests/test_ffill_to_index.py)

</details>



## Purpose and Scope

This document specifies the data transformation pipeline within AKShare, covering the architectural layers responsible for transforming raw, heterogeneous responses from over 20 external providers into unified, analysis-ready pandas `DataFrame` structures. It details parsing strategies (including non-standard JSON and embedded JavaScript execution), parameter type coercion, time-series alignment for corporate actions/factors, column renaming, and schema standardization.

Sources: [akshare/utils/func.py:1-102](), [akshare/utils/params.py:1-61](), [akshare/stock/quote/stock_zh_b_sina.py:71-124]()

## Overview

AKShare ingests data from web endpoints, exchange bulletins, JSONP callbacks, and obfuscated JavaScript scripts. Because upstream APIs lack consistent schemas, the standardization layer acts as a normalization boundary. 

Key architectural components of this pipeline include:
- **Parameter Preprocessing**: Normalizing user inputs via strict type coercers (`to_int`, `to_bool`) in `akshare/utils/params.py`.
- **Payload Parsing**: Utilizing standard `json`, custom `jsonish.loads`, and `py_mini_racer` execution blocks for JS-encoded time series.
- **Time-Series Alignment**: Safely aligning asynchronous event data (such as share capital changes or adjustment factors) onto trading calendars using `ffill_to_index()` in `akshare/utils/func.py`.
- **DataFrame Normalization**: Enforcing consistent column naming schemes, numeric coercions (`pd.to_numeric(..., errors='coerce')`), and datetime conversions.

Sources: [akshare/utils/func.py:72-102](), [akshare/utils/params.py:19-61](), [akshare/stock/quote/stock_zh_b_sina.py:177-205]()

## Data Transformation Pipeline

The following diagram bridges the natural language conceptual space to the concrete code entities handling data parsing and standardization across AKShare modules.

```mermaid
graph TB
    subgraph "Raw Ingestion Space"
        SINA_RESP["Sina JS/JSONP Response<br/>akshare/stock/quote/stock_zh_b_sina.py"]
        EM_RESP["Eastmoney Paginated JSON<br/>akshare/utils/func.py"]
    end

    subgraph "Parsing & Decoding Space"
        JSONISH["jsonish.loads()<br/>akshare/utils/jsonish.py"]
        MINIRACER["py_mini_racer.MiniRacer<br/>akshare/stock/cons.py:hk_js_decode"]
    end

    subgraph "Standardization & Alignment Space"
        PARAMS["to_int() / to_bool()<br/>akshare/utils/params.py"]
        FFILL["ffill_to_index()<br/>akshare/utils/func.py"]
        COLS["set_df_columns()<br/>akshare/utils/func.py"]
    end

    subgraph "Normalized Output"
        DF["Cleaned pd.DataFrame"]
    end

    SINA_RESP --> JSONISH
    SINA_RESP --> MINIRACER
    EM_RESP --> JSONISH
    JSONISH --> COls_Space[DataFrames]
    MINIRACER --> FFILL
    PARAMS --> COls_Space
    FFILL --> DF
    COLS --> DF
```

**Data Transformation Architecture and Code Entity Mapping**

Sources: [akshare/utils/func.py:29-102](), [akshare/utils/params.py:19-61](), [akshare/stock/quote/stock_zh_b_sina.py:72-182]()

---

## Parsing Engine: JSON, JSONish, and JS Execution

Many financial portals (e.g., Sina Finance, Eastmoney) return data encapsulated in JSONP wrappers, malformed JSON structures, or proprietary client-side compression algorithms.

### 1. JSONish and Loose Parsing
When endpoints return dictionaries wrapped in JavaScript variable assignments or loose quote formats, AKShare uses `akshare.utils.jsonish` [akshare/stock/quote/stock_zh_b_sina.py:72]():
- Strips variable prefix declarations (e.g., `var KKE_ShareAmount... = {...}`).
- Parses unquoted keys or single-quoted JSON variants into valid Python data structures.

### 2. JavaScript Engine Decoding
Sina historical stock datasets for A-shares, B-shares, and Hong Kong stocks are often encoded using a proprietary bitwise compression function `d(s)` defined in `akshare/stock/cons.py` [akshare/stock/cons.py:84-140]() and referenced as `hk_js_decode` [akshare/stock/cons.py:205-227]().

```mermaid
graph LR
    subgraph "Code Execution Flow"
        HTTP_GET["http.get(url)<br/>stock_zh_b_daily()"]
        EVAL["MiniRacer.eval(hk_js_decode)"]
        CALL["MiniRacer.call('d', raw_text)"]
        PD_DF["pd.DataFrame(dict_list)"]
    end

    HTTP_GET --> EVAL --> CALL --> PD_DF
```

**JavaScript Decoding Pipeline for Sina Historical Quotes**

In `stock_zh_b_daily` [akshare/stock/quote/stock_zh_b_sina.py:177-182]() and `stock_hk_daily` [akshare/stock/quote/stock_hk_sina.py:123-128](), this is implemented as:
```python
r = http.get(zh_sina_a_stock_hist_url.format(symbol))
js_code = py_mini_racer.MiniRacer()
js_code.eval(hk_js_decode)
dict_list = js_code.call("d", r.text.split("=")[1].split(";")[0].replace('"', ""))
data_df = pd.DataFrame(dict_list)
```

Sources: [akshare/stock/cons.py:84-227](), [akshare/stock/quote/stock_zh_b_sina.py:177-182](), [akshare/stock/quote/stock_hk_sina.py:123-128]()

---

## Parameter Preprocessing and Type Coercion

API parameters passed via HTTP queries, MCP servers, or CLI wrappers often arrive as strings (e.g., `page="-1"`, `is_active="true"`). AKShare provides a dedicated parameter standardization module in `akshare/utils/params.py` [akshare/utils/params.py:1-61]() to enforce strict typing.

### Core Coercion Functions
- **`to_int(value: Any, name: str) -> int`**: Converts integer-like strings or floats to integers, explicitly checking for boolean inputs and rejecting non-integer floats [akshare/utils/params.py:19-40]().
- **`to_bool(value: Any, name: str) -> bool`**: Evaluates truthy string literals (`"true"`, `"1"`, `"yes"`, `"y"`, `"on"`) and falsy literals (`"false"`, `"0"`, `"no"`, `"n"`, `"off"`) into native booleans [akshare/utils/params.py:14-61]().

```python
from akshare.utils import params

# Usage pattern across interfaces
page_num = params.to_int(page, "page")
include_detail = params.to_bool(adjust, "adjust")
```

Sources: [akshare/utils/params.py:1-61]()

---

## DataFrame Alignment and Time-Series Interpolation (`ffill_to_index`)

When combining daily OHLCV price series with infrequent corporate actions (such as share capital changes or adjustment factors recorded on specific effective dates), naive outer-joins can introduce spurious rows or drop valid trading days where price metrics match previous entries (`#7477`) [tests/test_ffill_to_index.py:1-5]().

AKShare implements `ffill_to_index()` in `akshare/utils/func.py` [akshare/utils/func.py:72-86]() to align sparse records onto a continuous trading index:

```python
def ffill_to_index(df: pd.DataFrame, index: pd.Index) -> pd.DataFrame:
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df.reindex(df.index.union(index)).ffill().reindex(index)
```

This ensures:
1. Records are deduplicated, keeping the latest entry for any given date [akshare/utils/func.py:84]().
2. Data is forward-filled across the union of source and target trading dates [akshare/utils/func.py:85]().
3. Non-trading day artifacts are purged by reindexing strictly to the target `index` [akshare/utils/func.py:85]().

Sources: [akshare/utils/func.py:72-86](), [tests/test_ffill_to_index.py:1-73]()

---

## Column Naming, Cleaning, and Standardization

### Column Renaming & Schema Enforcement
To handle empty query responses gracefully without raising attribute errors, AKShare uses `set_df_columns()` in `akshare/utils/func.py` [akshare/utils/func.py:88-102]():
```python
def set_df_columns(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    if df.shape == (0, 0):
        return pd.DataFrame(data=[], columns=cols)
    else:
        df.columns = cols
        return df
```

### Type Conversion and Coercion Patterns
- **Numeric Conversion**: Standardized across modules using `pd.to_numeric(..., errors="coerce")` to convert strings containing commas or missing values (`"--"`, `"N/A"`) into `NaN` floats [akshare/stock/quote/stock_zh_b_sina.py:113-123]().
- **Datetime Parsing**: Timestamps and date columns are normalized via `pd.to_datetime(..., errors="coerce")` [akshare/stock/quote/stock_zh_b_sina.py:186]().

Sources: [akshare/utils/func.py:88-102](), [akshare/stock/quote/stock_zh_b_sina.py:113-124]()

---

## Summary of Standardization Approach

| Pipeline Stage | Module / Function | Purpose |
|----------------|------------------|---------|
| **Parameter Coercion** | `akshare/utils/params.py` (`to_int`, `to_bool`) | Standardizes string/numeric/boolean query arguments [akshare/utils/params.py:19-61]() |
| **Payload Parsing** | `akshare/utils/jsonish.py` & `py_mini_racer` | Decodes loose JSON and obfuscated JS payloads [akshare/stock/quote/stock_zh_b_sina.py:72-182]() |
| **Time-Series Alignment** | `akshare/utils/func.py` (`ffill_to_index`) | Aligns factors/shares to trading calendars without row loss [akshare/utils/func.py:72-86]() |
| **Schema enforcement** | `akshare/utils/func.py` (`set_df_columns`) | Guarantees expected column headers for empty datasets [akshare/utils/func.py:88-102]() |

Sources: [akshare/utils/func.py:72-102](), [akshare/utils/params.py:1-61](), [akshare/stock/quote/stock_zh_b_sina.py:72-182]()

---

# Page: Utilities and Common Patterns

# Utilities and Common Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/datasets.py](akshare/datasets.py)
- [akshare/macro/macro_china_nbs.py](akshare/macro/macro_china_nbs.py)
- [akshare/pro/client.py](akshare/pro/client.py)
- [akshare/stock/quote/stock_hk_sina.py](akshare/stock/quote/stock_hk_sina.py)
- [akshare/stock/quote/stock_zh_b_sina.py](akshare/stock/quote/stock_zh_b_sina.py)
- [akshare/utils/baidu_finance.py](akshare/utils/baidu_finance.py)
- [akshare/utils/func.py](akshare/utils/func.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_ffill_to_index.py](tests/test_ffill_to_index.py)

</details>



This page explains the core utility helpers, design patterns, and cross-cutting helpers used across AKShare. These modules handle recurring operational requirements such as automated pagination, robust date alignment for corporate actions and financial statements, dataset packaging via `importlib.resources`, Pro client authentication tokens, progress tracking, and DataFrame standardization.

---

## Purpose and Scope

AKShare aggregates data from over 20 heterogeneous sources, requiring uniform internal utilities to reduce boilerplate code and enforce robust data processing. The utilities documented here reside primarily in `akshare/utils/` and `akshare/pro/`, serving as the foundational toolkit for individual data modules.

Sources: [akshare/utils/func.py:1-102](), [akshare/datasets.py:1-68](), [akshare/pro/client.py:1-75]()

---

## Pagination Utilities

Data sources frequently split large result sets across multiple pages. AKShare provides centralized pagination helpers to iterate through pages, merge results, and handle network anomalies.

### Automated Pagination (`fetch_paginated_data`)

The `fetch_paginated_data` function in `akshare/utils/func.py` automates the extraction of paginated JSON APIs (specifically targeting Eastmoney structures) by inspecting the total record count on the first request and looping through subsequent pages [akshare/utils/func.py:29-69]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL[FetchPaginatedDataset]
    end
    subgraph "CodeEntitySpace"
        Start["fetch_paginated_data(url, base_params)"]
        GetPage["_get_page(url, params)"]
        ParseJSON["data_json = r.json()"]
        CalcTotal["total_page = math.ceil(total / per_page)"]
        TqdmLoop["tqdm(range(2, total_page + 1))"]
        Concat["pd.concat(temp_list, ignore_index=True)"]
        
        Start --> GetPage
        GetPage --> ParseJSON
        ParseJSON --> CalcTotal
        CalcTotal --> TqdmLoop
        TqdmLoop --> Concat
    end
    NL -.-> Start
```

Sources: [akshare/utils/func.py:29-69]()

The helper uses `_get_page` to instantiate fresh sessions per page, mitigating connection pool exhaustion:

```python
def _get_page(url: str, params: Dict):
    r = http.request_with_retry("get", url, params=params, fresh_session=True)
    r.raise_for_status()
    return r
```

Sources: [akshare/utils/func.py:18-26]()

| Function / Helper | File Path | Description |
|-------------------|-----------|-------------|
| `_get_page()` | `akshare/utils/func.py:18-26` | Fetches a single page with retry logic and fresh session. |
| `fetch_paginated_data()` | `akshare/utils/func.py:29-69` | Orchestrates multi-page collection, rate-limiting delays, and Pandas concatenation. |

Sources: [akshare/utils/func.py:18-69]()

---

## Date Alignment and Indexing (`ffill_to_index`)

Financial metrics such as share capital, outstanding shares, and adjustment factors (`qfq_factor`, `hfq_factor`) are recorded on irregular corporate action dates rather than every trading day. Aligning these items directly to daily price indices without care can introduce look-ahead bias or drop valid price rows.

### Index Alignment Pipeline

The `ffill_to_index` function handles this alignment by taking a DataFrame indexed by irregular dates and reindexing it against a continuous trading date index using forward-fill semantics [akshare/utils/func.py:72-85]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL[AlignIrregularDatesToTradingDays]
    end
    subgraph "CodeEntitySpace"
        Input["ffill_to_index(df, index)"]
        Dedup["df[~df.index.duplicated(keep='last')].sort_index()"]
        Union["df.index.union(index)"]
        Ffill[".ffill()"]
        Reindex[".reindex(index)"]
        
        Input --> Dedup
        Dedup --> Union
        Union --> Ffill
        Ffill --> Reindex
    end
    NL -.-> Input
```

Sources: [akshare/utils/func.py:72-85](), [tests/test_ffill_to_index.py:1-73]()

| Test Case Name | Target Behavior Verified | Source File |
|----------------|--------------------------|-------------|
| `test_takes_latest_value_on_or_before_each_date` | Assures each calendar date takes the latest recorded value on or before that date. | `tests/test_ffill_to_index.py:16-24` |
| `test_change_on_non_trading_day_applies_from_next_trading_day` | Handles weekend/non-trading day updates correctly without spawning extra rows. | `tests/test_ffill_to_index.py:26-34` |
| `test_identical_rows_on_different_dates_are_kept` | Prevents erroneous row deduplication when consecutive trading days share identical price/volume metrics (fixes issue #7477). | `tests/test_ffill_to_index.py:64-74` |

Sources: [akshare/utils/func.py:72-85](), [tests/test_ffill_to_index.py:1-73]()

---

## Datasets Packaging and Resource Resolution

AKShare embeds static files (such as JavaScript decode blobs, calendars, and crypto zip archives) inside the package. The `akshare/datasets.py` module exposes platform-agnostic file path resolvers using `importlib.resources` [akshare/datasets.py:8-19]().

### Resource Resolution Mechanism

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL[AccessEmbeddedDataFiles]
    end
    subgraph "CodeEntitySpace"
        Call["get_data_file(file)"]
        Internal["_data_path(file)"]
        Res["resources.files('akshare.data')"]
        Join["joinpath(file)"]
        Path["pathlib.Path(str(...))"]
        
        Call --> Internal
        Internal --> Res
        Res --> Join
        Join --> Path
    end
    NL -.-> Call
```

Sources: [akshare/datasets.py:12-48]()

| Helper Function | Default File Target | Return Type | Source File |
|-----------------|---------------------|-------------|-------------|
| `get_ths_js()` | `"ths.js"` | `pathlib.Path` | [akshare/datasets.py:22-28]() |
| `get_crypto_info_csv()` | `"crypto_info.zip"` | `pathlib.Path` | [akshare/datasets.py:31-37]() |
| `get_registry_json()` | `"interfaces.json"` | `pathlib.Path` | [akshare/datasets.py:51-57]() |
| `get_data_file()` | Custom filename | `pathlib.Path` | [akshare/datasets.py:40-48]() |

Sources: [akshare/datasets.py:12-57]()

---

## Pro Client and Token Management

The `akshare/pro/client.py` module implements the `DataApi` client class, which provides authenticated access to remote Pro endpoints via API tokens [akshare/pro/client.py:16-72]().

### Pro Client Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL[AuthenticateAndQueryProAPI]
    end
    subgraph "CodeEntitySpace"
        Init["DataApi(token, timeout)"]
        Attr["__getattr__(name)"]
        Partial["partial(self.query, name)"]
        Query["query(api_name, fields, **kwargs)"]
        Header["headers = {'X-Token': self.__token}"]
        Req["http.get(url, headers=headers, timeout=timeout)"]
        Resp["pd.DataFrame(data_json)"]
        
        Init --> Attr
        Attr --> Partial
        Partial --> Query
        Query --> Header
        Header --> Req
        Req --> Resp
    end
    NL -.-> Init
```

Sources: [akshare/pro/client.py:16-72]()

Key behaviors of `DataApi`:
- **Token Injection**: Automatically injects the `X-Token` header into requests [akshare/pro/client.py:42-44]().
- **Dynamic Method Binding**: Uses `__getattr__` to map arbitrary method calls directly to API route names via `functools.partial` [akshare/pro/client.py:70-71]().
- **JSON to DataFrame Transformation**: Converts API responses into `pandas.DataFrame` structures, with special-case dictionary unwrapping for endpoints like `variety_all_positions` [akshare/pro/client.py:50-68]().

Sources: [akshare/pro/client.py:16-72]()

---

## Progress Tracking and DataFrame Helpers

### Tqdm Progress Integration

AKShare modules use `akshare.utils.tqdm.get_tqdm()` to obtain progress bar iterators for long-running loops across various terminal environments [akshare/utils/func.py:15]().

### DataFrame Column Standardization

When API requests return empty datasets, downstream code can fail due to missing column headers. The `set_df_columns` utility guarantees that an empty DataFrame receives the expected schema [akshare/utils/func.py:88-102]().

```python
def set_df_columns(df: pd.DataFrame, cols: List[str]) -> pd.DataFrame:
    if df.shape == (0, 0):
        return pd.DataFrame(data=[], columns=cols)
    else:
        df.columns = cols
        return df
```

Sources: [akshare/utils/func.py:88-102]()

---

## Summary of Key Utilities

| Utility Module | Key Functions/Classes | Primary Responsibility | Source File |
|----------------|-----------------------|------------------------|-------------|
| `akshare.utils.func` | `fetch_paginated_data`, `ffill_to_index`, `set_df_columns` | Pagination, date alignment, empty DF schema handling. | [akshare/utils/func.py:1-102]() |
| `akshare.datasets` | `get_data_file`, `get_registry_json`, `get_ths_js` | Resolving embedded package resources via `importlib.resources`. | [akshare/datasets.py:1-68]() |
| `akshare.pro.client` | `DataApi` | Token-based authentication, dynamic method binding, Pro endpoint queries. | [akshare/pro/client.py:1-75]() |

Sources: [akshare/utils/func.py:1-102](), [akshare/datasets.py:1-68](), [akshare/pro/client.py:1-75]()

---

# Page: Data Categories

# Data Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/calendar/calendar.md](docs/data/calendar/calendar.md)
- [docs/data/crypto/crypto.md](docs/data/crypto/crypto.md)
- [docs/data/high_freq/high_freq.md](docs/data/high_freq/high_freq.md)
- [docs/data/index.rst](docs/data/index.rst)
- [docs/data/interest_rate/interest_rate.md](docs/data/interest_rate/interest_rate.md)
- [docs/data/macro/macro.md](docs/data/macro/macro.md)
- [docs/data/migration/migration.md](docs/data/migration/migration.md)
- [docs/data/stock/stock.md](docs/data/stock/stock.md)

</details>



## Purpose and Scope

This page provides an overview of all financial data categories available through AKShare. It describes the organizational structure of data domains, their relative priorities, and how they map to code modules and interface functions. AKShare functions as a comprehensive data aggregation library, primarily returning standardized `pandas.DataFrame` objects with Chinese column names [akshare/__init__.py:1-7]().

For detailed information about specific data categories, see:
- Stock market data interfaces: [Stock Market Data](#3.1)
- Futures and commodities interfaces: [Futures and Commodities](#3.2)
- Options data interfaces: [Options Data](#3.3)
- Fund data interfaces: [Fund Data](#3.4)
- Foreign exchange interfaces: [Foreign Exchange](#3.5)
- Bond and fixed income interfaces: [Bonds and Fixed Income](#3.6)
- Index data interfaces: [Indices](#3.7)
- Macroeconomic indicators: [Macroeconomic Data](#3.8)
- News and Alternative Data: [News and Alternative Data](#3.9)
- Research, QDII and Migration Datasets: [Research, QDII and Migration Datasets](#3.10)

## Data Category Hierarchy

AKShare organizes financial data into several primary domains. The library's evolution has expanded from basic futures data to a full-spectrum financial data suite including stocks, bonds, and alternative data like carbon emissions and sentiment [akshare/__init__.py:12-450]().

```mermaid
graph TB
    subgraph Priority["Data Categories by Priority"]
        STOCK["Stock Data<br/>★★★ Highest Priority<br/>Functions: 200+<br/>Coverage: A-shares, HK, US"]
        FUTURES["Futures Data<br/>★★★ High Priority<br/>Functions: 50+<br/>Coverage: 6 CN Exchanges"]
        FUND["Fund Data<br/>★★ Medium Priority<br/>Functions: 40+<br/>Coverage: ETF, Open-end, Money Market"]
        OPTION["Options Data<br/>★★ Medium Priority<br/>Functions: 20+<br/>Coverage: Commodity & Financial"]
        FOREX["Foreign Exchange<br/>★ Standard Priority<br/>Functions: 10+<br/>Coverage: Spot, Swap, Sentiment"]
        BOND["Bond Data<br/>★ Standard Priority<br/>Functions: 30+<br/>Coverage: Interbank, Exchange"]
        MACRO["Macro & Alternative<br/>★ Standard Priority<br/>Functions: 100+<br/>Coverage: CN, US, EU, Global"]
    end
    
    STOCK --> OUTPUT["Unified Output:<br/>pandas.DataFrame<br/>Chinese column names"]
    FUTURES --> OUTPUT
    FUND --> OUTPUT
    OPTION --> OUTPUT
    FOREX --> OUTPUT
    BOND --> OUTPUT
    MACRO --> OUTPUT
```

**Data Category Priority Breakdown**

| Category | Priority | Key Modules / Scopes | Primary Sources |
|----------|----------|----------------------|-----------------|
| Stock | ★★★ | `stock_zh_a`, `stock_hk`, `stock_us` | Eastmoney, Sina, Tencent |
| Futures | ★★★ | `futures_zh`, `futures_foreign` | 6 CN Exchanges, Sina |
| Fund | ★★ | `fund_etf`, `fund_open` | Eastmoney, Sina |
| Options | ★★ | `option_hist`, `option_finance` | DCE, CZCE, SHFE, GFEX, CFFEX |
| Forex | ★ | `fx_spot`, `fx_swap` | CFETS, Eastmoney |
| Bond | ★ | `bond_zh`, `bond_china` | CFETS, SSE, SZSE |
| Macro | ★ | `macro_china`, `macro_usa` | Jin10, Official Statistics |

Sources: [docs/tutorial.md:10-103](), [akshare/__init__.py:1-450]()

## Code Module Organization

AKShare data categories map to Python module structures. The library uses a flat namespace for public functions while maintaining organized internal modules.

```mermaid
graph LR
    subgraph Modules["AKShare Internal Logic"]
        STOCK_MOD["akshare/stock_feature/<br/>stock_zh_a_hist_em<br/>stock_finance_sina<br/>stock_info"]
        
        FUTURES_MOD["akshare/futures/<br/>futures_daily_bar<br/>cot<br/>receipt"]
        
        FUND_MOD["akshare/fund/<br/>fund_em<br/>fund_public"]
        
        OPTION_MOD["akshare/option/<br/>option_dce<br/>option_cffex"]
        
        MACRO_MOD["akshare/economic/<br/>macro_china<br/>macro_usa"]
    end
    
    subgraph Functions["Public API Entities"]
        STOCK_FUNC["stock_zh_a_spot_em()<br/>stock_zh_a_hist()<br/>stock_financial_abstract()"]
        
        FUTURES_FUNC["get_futures_daily()<br/>get_receipt()<br/>get_rank_sum_daily()"]
        
        FUND_FUNC["fund_etf_spot_em()<br/>fund_open_fund_daily_em()"]
        
        OPTION_FUNC["option_hist_dce()<br/>option_finance_board()"]
        
        MACRO_FUNC["macro_china_gdp_yearly()<br/>macro_usa_non_farm()"]
    end
    
    STOCK_MOD -.-> STOCK_FUNC
    FUTURES_MOD -.-> FUTURES_FUNC
    FUND_MOD -.-> FUND_FUNC
    OPTION_MOD -.-> OPTION_FUNC
    MACRO_MOD -.-> MACRO_FUNC
```

Sources: [docs/tutorial.md:10-103](), [akshare/__init__.py:1-450]()

## 3.1. Stock Market Data

The stock data category covers A-shares, Hong Kong, and US markets, including real-time quotes, historical data, financial statements, market summaries, and company information [docs/data/stock/stock.md:1-19](). For details, see [Stock Market Data](#3.1).

### Key Interfaces
- **Real-time Quotes:** Real-time stock prices, trading volume, and market depth from multiple sources.
- **Historical Price Data:** OHLCV data with support for different frequencies, adjustment types (QFQ/HFQ), and date ranges [docs/tutorial.md:103]().
- **Financial Statements and Fundamentals:** Access to balance sheets, income statements, cash flow statements, and financial ratios [docs/tutorial.md:103]().
- **Market Summaries and Rankings:** Market overviews, sector/board summaries, hot stock rankings, and dragon-tiger lists.
- **Company Information and Special Events:** Company profiles, shareholder data, margin trading, restricted stock releases, research reports, and corporate actions.

Sources: [docs/data/stock/stock.md:1-19](), [docs/tutorial.md:85-103](), [akshare/__init__.py:230-260]()

## 3.2. Futures and Commodities

The futures category handles data from the six Chinese exchanges (SHFE, DCE, CZCE, CFFEX, INE, and GFEX), covering daily trading, warehouse receipts, position rankings, contract specifications, and spot prices [docs/data/index.rst:10](). For details, see [Futures and Commodities](#3.2).

### Key Interfaces
- **Daily Bar Data:** OHLCV data, settlement prices, and trading volumes [docs/tutorial.md:21]().
- **Warehouse Receipts:** Inventory and warehouse receipt data from exchange warehouses [docs/tutorial.md:25-37]().
- **Position Rankings and Member Data:** Position rankings, member holdings, and COT (Commitment of Traders) data [docs/tutorial.md:23]().
- **Contract Specifications and Trading Rules:** Contract details, trading hours, margin requirements, commission rates, and continuous contract / roll yield definitions.
- **Inventory and Spot Prices:** Spot-futures basis data, inventory levels from multiple sources, commodity indices, and foreign futures quotes.

Sources: [docs/data/index.rst:10](), [docs/tutorial.md:10-38](), [akshare/__init__.py:12-93]()

## 3.3. Options Data

Covers commodity options from DCE, CZCE, SHFE, and GFEX, as well as financial options from SSE, SZSE, and CFFEX [docs/data/index.rst:12](). For details, see [Options Data](#3.3).

### Key Interfaces
- **Commodity Options:** Commodity options data including OHLC, Greeks, and trading volume.
- **Financial Options and Greeks:** Stock index and stock options including risk indicators (Delta, Gamma, Theta, Vega, Rho), margins, and QVIX [docs/tutorial.md:81,103]().

Sources: [docs/data/index.rst:12](), [docs/tutorial.md:50-57](), [akshare/__init__.py:141-150]()

## 3.4. Fund Data

Includes mutual fund, ETF, LOF, open-ended, and money market fund data [docs/data/index.rst:17-18](). For details, see [Fund Data](#3.4).

### Key Interfaces
- **ETF and LOF Funds:** Real-time quotes, historical prices, PCF lists, and share scale data [docs/tutorial.md:103]().
- **Open-ended and Money Market Funds:** NAV data, money market fund yields, AUM, and announcements.
- **Fund Holdings and Portfolio Analysis:** Portfolio holdings, asset allocation, industry concentration, manager information, and AMAC private fund data [docs/tutorial.md:103]().
- **Fund Ratings and Performance Analysis:** Fund ratings, rankings, risk-adjusted returns, and performance comparisons.
- **Fund Dividends and Fees:** Dividend distribution history, fund fees, and subscription/redemption status.

Sources: [docs/data/index.rst:17-18](), [docs/tutorial.md:103](), [akshare/__init__.py:95-96]()

## 3.5. Foreign Exchange

Provides spot rates, forward rates, swap curves, SAFE data, and currency pair data for major currencies [docs/data/index.rst:13-14](). For details, see [Foreign Exchange](#3.5).

### Key Interfaces
- `fx_spot_quote`: CFETS RMB spot quotes [docs/tutorial.md:62,103]().
- `fx_swap_quote`: RMB forward/swap quotes [docs/tutorial.md:63,103]().
- `fx_pair_quote`: Global currency pair spot quotes [docs/tutorial.md:64,103]().

Sources: [docs/data/index.rst:13-14](), [docs/tutorial.md:61-64](), [akshare/__init__.py:153-154]()

## 3.6. Bonds and Fixed Income

Covers government bonds, corporate bonds, convertible bonds, repo rates, interbank rates, and yield curve data [docs/data/index.rst:11](). For details, see [Bonds and Fixed Income](#3.6).

### Key Interfaces
- **Spot Bonds:** Interbank market quotes [docs/tutorial.md:59]().
- **Convertible Bonds:** `bond_zh_cov` and `bond_cb_jsl` for detailed CB data [docs/tutorial.md:103,103]().
- **Yield Curves:** Government bond yield curves and close return data [docs/tutorial.md:103]().

Sources: [docs/data/index.rst:11](), [docs/tutorial.md:49, 58-60](), [akshare/__init__.py:68-70, 424-425]()

## 3.7. Indices

Provides stock indices including CNI, CSI, SW, and global indices with constituent data and adjustment history [docs/data/index.rst:19](). For details, see [Indices](#3.7).

### Key Interfaces
- **Stock Indices:** `stock_zh_index_spot_em` and `stock_zh_index_daily` [docs/tutorial.md:103]().
- **Commodity Indices:** `futures_index_ccidx` and Nanhua indices [docs/tutorial.md:103,103]().
- **Constituents:** `index_stock_cons_csindex` for index member data [docs/tutorial.md:103]().

Sources: [docs/data/index.rst:19](), [docs/tutorial.md:103](), [akshare/__init__.py:298-300, 329-330]()

## 3.8. Macroeconomic Data

Global macroeconomic indicators for China, US, EU, and other countries including GDP, CPI, PMI, trade data, and central bank interest rate decisions [docs/data/macro/macro.md:1-14](). For details, see [Macroeconomic Data](#3.8).

### Key Interfaces
- **China Macro:** `macro_china_gdp_yearly`, `macro_china_cpi_yearly` [docs/tutorial.md:103,103]().
- **US Macro:** `macro_usa_non_farm`, `macro_usa_unemployment_rate` [docs/tutorial.md:103,103]().
- **Interest Rates:** `macro_bank_usa_interest_rate`, `macro_bank_euro_interest_rate` [docs/data/interest_rate/interest_rate.md:5-64]().

Sources: [docs/data/macro/macro.md:1-14](), [docs/data/interest_rate/interest_rate.md:1-115](), [akshare/__init__.py:159-198]()

## 3.9. News and Alternative Data

Includes financial news, stock comments, sentiment/NLP interfaces, air quality, movie box office, Fortune rankings, crypto, energy/carbon, and other alternative datasets [docs/data/index.rst:21, 27, 29](). For details, see [News and Alternative Data](#3.9).

### Key Interfaces
- **Crypto:** `crypto_js_spot` and `crypto_bitcoin_hold_report` [docs/data/crypto/crypto.md:1-96]().
- **Sentiment & News:** `stock_js_weibo_report`, `js_news` (Jin10 real-time news) [docs/tutorial.md:103,103]().
- **Alternative:** `energy_carbon_domestic` (Carbon emissions), `air_quality_hist` (Environmental data) [docs/tutorial.md:103,103]().

Sources: [docs/data/index.rst:21, 27, 29](), [docs/data/crypto/crypto.md:1-100](), [docs/tutorial.md:103,103]()

## 3.10. Research, QDII and Migration Datasets

Covers research datasets (FRED-MD/QD, realized volatility), QDII fund data, high-frequency series, calendar, and population migration interfaces [docs/data/index.rst:23, 26, 30](). For details, see [Research, QDII and Migration Datasets](#3.10).

### Key Interfaces
- **Migration:** `migration_area_baidu` and `migration_scale_baidu` for population movement tracking [docs/data/migration/migration.md:1-110]().
- **High-Frequency:** Minute-level datasets like `hf_sp_500` [docs/data/high_freq/high_freq.md:1-35]().
- **Calendar:** `tool_trade_date_hist_sina` for trading calendar lookup [docs/data/calendar/calendar.md:1-33]().

Sources: [docs/data/index.rst:23, 26, 30](), [docs/data/migration/migration.md:1-112](), [docs/data/high_freq/high_freq.md:1-52](), [docs/data/calendar/calendar.md:1-51]()

---

# Page: Stock Market Data

# Stock Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/macro/macro_china.py](akshare/macro/macro_china.py)
- [akshare/stock/quote/stock_zh_a_sina.py](akshare/stock/quote/stock_zh_a_sina.py)
- [docs/data/interest_rate/interest_rate.md](docs/data/interest_rate/interest_rate.md)
- [docs/data/macro/macro.md](docs/data/macro/macro.md)
- [docs/data/stock/stock.md](docs/data/stock/stock.md)
- [tests/test_stock_zh_a_daily.py](tests/test_stock_zh_a_daily.py)

</details>



## Purpose and Scope

This document covers AKShare's comprehensive stock market data retrieval capabilities, focusing on Chinese equity markets (A-shares, Hong Kong stocks, and US stocks listed on Chinese platforms). The module provides access to real-time quotes, historical OHLCV data, company fundamentals, market statistics, and metadata from multiple authoritative sources including exchanges and financial portals.

For details on specific sub-topics, see:
- [Real-time Market Quotes](#3.1.1)
- [Historical Price Data](#3.1.2)
- [Financial Statements and Fundamentals](#3.1.3)
- [Market Summaries and Rankings](#3.1.4)
- [Company Information and Special Events](#3.1.5)

## Market Coverage and Data Types

AKShare's stock data module provides extensive coverage across multiple Chinese exchanges and international markets accessible through Chinese platforms:

```mermaid
graph TB
    subgraph "StockMarkets"
        SSE["ShanghaiStockExchange<br/>MainBoard, STARBoard"]
        SZSE["ShenzhenStockExchange<br/>MainBoard, SMEBoard, ChiNext"]
        BSE["BeijingStockExchange<br/>InnovationLayer"]
        HK["HongKongStocks<br/>via Xueqiu, Sina"]
        US["USStocks<br/>via Xueqiu, Sina"]
    end
    
    subgraph "DataCategories"
        RT["RealTimeQuotes<br/>stock_zh_a_spot_em()<br/>stock_sh_a_spot_em()<br/>stock_sz_a_spot_em()<br/>stock_bj_a_spot_em()"]
        HIST["HistoricalPrices<br/>stock_zh_a_daily()<br/>stock_zh_a_minute()"]
        SUMM["MarketStatistics<br/>stock_sse_summary()<br/>stock_szse_summary()<br/>stock_sse_deal_daily()"]
        INFO["CompanyInformation<br/>stock_individual_info_em()<br/>stock_individual_basic_info_xq()"]
        SPOT["IndividualStockQuotes<br/>stock_individual_spot_xq()<br/>stock_bid_ask_em()"]
    end
    
    SSE --> RT
    SSE --> SUMM
    SZSE --> RT
    SZSE --> SUMM
    BSE --> RT
    HK --> HIST
    HK --> INFO
    US --> HIST
    US --> INFO
    
    SSE -.->|exchangeAPI| SUMM
    SZSE -.->|exchangeAPI| SUMM
```

**Sources:** [docs/data/stock/stock.md:1-19](), [akshare/stock/quote/stock_zh_a_sina.py:49-131]()

## Data Source Integration Architecture

The stock data module integrates with multiple data providers through different access patterns.

### System Mapping: Data Sources to Code Entities

The following diagram bridges the natural language concepts of financial data providers to the specific code modules and functions that implement their logic.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SINA_SRC["SinaFinance"]
        XQ_SRC["XueqiuSnowball"]
        SSE_SRC["ShanghaiExchange"]
        SZSE_SRC["ShenzhenExchange"]
        EM_SRC["EastMoney"]
    end

    subgraph "CodeEntitySpace"
        SINA_MOD["stock_zh_a_sina.py"]
        XQ_MOD["stock_xq.py"]
        SUMM_MOD["stock_summary.py"]
        CONS["cons.py"]
    end

    SINA_SRC --> SINA_MOD
    XQ_SRC --> XQ_MOD
    SSE_SRC --> SUMM_MOD
    SZSE_SRC --> SUMM_MOD
    
    SINA_MOD -.->|usesURLs| CONS
    XQ_MOD -.->|usesTokens| CONS
    
    SINA_MOD ==>|"stock_zh_a_spot()"| OUT["DataFrameOutput"]
    XQ_MOD ==>|"stock_individual_spot_xq()"| OUT
    SUMM_MOD ==>|"stock_sse_summary()"| OUT
```

**Key configuration patterns:**

| Source | Configuration Module | Authentication | Response Format |
|--------|---------------------|----------------|-----------------|
| East Money | N/A | None required | JSON |
| Sina Finance | [akshare/stock/quote/stock_zh_a_sina.py:17-26]() | None required | JSONP with JS encryption |
| Xueqiu | [akshare/stock/quote/stock_zh_a_sina.py:17-26]() | Token via query parameters | JSON |
| SSE API | N/A | Referer header required | JSON |
| SZSE API | N/A | None required | Excel (XLSX) or JSON |

**Sources:** [akshare/stock/quote/stock_zh_a_sina.py:17-31](), [docs/data/stock/stock.md:1-19]()

## Real-time Market Quotes

AKShare provides real-time market snapshots from multiple providers. The `stock_zh_a_spot_em` series from East Money is the most commonly used for A-shares, providing standardized columns including price, change, and volume. For individual stock depth, `stock_individual_spot_xq` retrieves metrics from Xueqiu, including P/E ratios and 52-week highs.

**Core Real-time Entities:**

```mermaid
graph TD
    subgraph "CodeEntities"
        SINA_SPOT["stock_zh_a_spot()"]
        XQ_SPOT["stock_individual_spot_xq()"]
        TX_SPOT["stock_zh_a_spot_tx()"]
    end

    subgraph "Functionality"
        SINA_SPOT ---|"PaginatesAllAShares"| SINA_LOGIC["stock_zh_a_sina.py"]
        XQ_SPOT ---|"DetailedSingleStockQuote"| XQ_LOGIC["stock_xq.py"]
        TX_SPOT ---|"TencentRankAPI"| TX_LOGIC["stock_zh_a_tx.py"]
    end
```

For details, see [Real-time Market Quotes](#3.1.1).

**Sources:** [akshare/stock/quote/stock_zh_a_sina.py:49-131]()

## Historical Price Data

Historical data retrieval supports OHLCV (Open, High, Low, Close, Volume) format with multiple adjustment (split/dividend) options. The function `stock_zh_a_daily` in [akshare/stock/quote/stock_zh_a_sina.py:134-153]() is the primary interface for A-share historical data.

- **Adjustment Types**: Supports "qfq" (Forward), "hfq" (Backward), and raw unadjusted data [akshare/stock/quote/stock_zh_a_sina.py:134-153]().
- **Frequency**: Supports daily and minute-level data.
- **Decryption**: Uses `py_mini_racer` to execute JavaScript decoders like `hk_js_decode` for Sina data [akshare/stock/quote/stock_zh_a_sina.py:189-193]().

For details, see [Historical Price Data](#3.1.2).

**Sources:** [akshare/stock/quote/stock_zh_a_sina.py:134-222](), [tests/test_stock_zh_a_daily.py:1-121]()

## Financial Statements and Fundamentals

Fundamental data covers company financials and business analysis. Functions such as those in the financial module retrieve balance sheets, income statements, cash flow statements, and main business composition indicators from financial portals and exchanges.

For details, see [Financial Statements and Fundamentals](#3.1.3).

**Sources:** [docs/data/stock/stock.md:1-19]()

## Market Summaries and Rankings

This section provides macro-level views of the exchanges and market-wide rankings.
- **SSE Summary**: `stock_sse_summary()` provides total market cap, P/E ratios, and listed company counts for the Shanghai exchange.
- **SZSE Summary**: `stock_szse_summary()` breaks down the Shenzhen market by security category.
- **Rankings**: Hot stock rankings, sector board summaries, and dragon-tiger lists (`LHB`).

For details, see [Market Summaries and Rankings](#3.1.4).

**Sources:** [docs/data/stock/stock.md:1-19]()

## Company Information and Special Events

Beyond prices, AKShare retrieves metadata and corporate action data.
- **Company Profiles**: Basic info, listing dates, and industry classifications.
- **Special Events**: Shareholder data, margin trading statistics, restricted stock releases, research reports, and corporate actions.

For details, see [Company Information and Special Events](#3.1.5).

**Sources:** [docs/data/stock/stock.md:1-19]()

---

# Page: Real-time Market Quotes

# Real-time Market Quotes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_roll_yield.py](akshare/futures/futures_roll_yield.py)
- [akshare/stock/board/stock_pankou_em.py](akshare/stock/board/stock_pankou_em.py)
- [akshare/stock/finance/stock_finance_us_em.py](akshare/stock/finance/stock_finance_us_em.py)
- [akshare/stock/quote/stock_hist_em.py](akshare/stock/quote/stock_hist_em.py)
- [akshare/stock/quote/stock_us_famous.py](akshare/stock/quote/stock_us_famous.py)
- [akshare/stock/quote/stock_zh_a_tick_tx.py](akshare/stock/quote/stock_zh_a_tick_tx.py)
- [akshare/stock/valuation/stock_a_pe_and_pb.py](akshare/stock/valuation/stock_a_pe_and_pb.py)
- [tests/test_iteration_order.py](tests/test_iteration_order.py)
- [tests/test_params.py](tests/test_params.py)

</details>



## Purpose and Scope

This section documents AKShare's real-time market quote retrieval functions for Chinese and global stock markets. Real-time quotes provide current trading information including latest price, volume, bid-ask spreads, tick-by-tick records, market depth, and intraday market statistics for stocks, updated during trading hours.

This page covers:
- Market-wide and exchange-specific real-time quote functions (`akshare/stock/quote/stock_hist_em.py`, `akshare/stock/quote/stock_us_famous.py`)
- Individual stock tick-by-tick and depth retrieval (`akshare/stock/quote/stock_zh_a_tick_tx.py`)
- Intraday board changes and volume anomalies (`akshare/stock/board/stock_pankou_em.py`)
- Exchange-level market summaries and statistics

For historical price data, see section 3.1.2. For financial fundamentals, see section 3.1.3.

---

## Data Source Architecture

AKShare aggregates real-time quote data from several primary API endpoints, using centralized HTTP wrappers and pagination utilities.

**Natural Language to Code Entity Space: Data Flow**
```mermaid
graph TB
    subgraph "External Data Sources"
        EM["East Money API<br/>82.push2.eastmoney.com"]
        EM_EX["East Money Push2Ex<br/>push2ex.eastmoney.com"]
        TX_API["Tencent Finance API<br/>stock.gtimg.cn"]
    end
    
    subgraph "AKShare Core Functions"
        EM_SPOT["stock_zh_a_spot_em()<br/>akshare/stock/quote/stock_hist_em.py"]
        SH_SPOT["stock_sh_a_spot_em()<br/>akshare/stock/quote/stock_hist_em.py"]
        US_FAMOUS["stock_us_famous_spot_em()<br/>akshare/stock/quote/stock_us_famous.py"]
        CHANGES["stock_changes_em()<br/>akshare/stock/board/stock_pankou_em.py"]
        TICK["stock_zh_a_tick_tx_js()<br/>akshare/stock/quote/stock_zh_a_tick_tx.py"]
    end
    
    subgraph "Data Transformation"
        DF["pandas.DataFrame<br/>Standardized Types and Columns"]
    end
    
    EM --> EM_SPOT
    EM --> SH_SPOT
    EM --> US_FAMOUS
    EM_EX --> CHANGES
    TX_API --> TICK
    
    EM_SPOT --> DF
    SH_SPOT --> DF
    US_FAMOUS --> DF
    CHANGES --> DF
    TICK --> DF
```

**East Money (Primary Source)**: Handles comprehensive market-wide spot quotes via paginated API requests (`fetch_paginated_data`) [akshare/stock/quote/stock_hist_em.py:11-36](). Also provides specialized feeds like famous US stock quotes and board changes [akshare/stock/quote/stock_us_famous.py:31-45](), [akshare/stock/board/stock_pankou_em.py:25-58]().

**Tencent Finance (Tick Data)**: Provides raw tick-by-tick trade records and transaction details via text/JavaScript string parsing [akshare/stock/quote/stock_zh_a_tick_tx.py:32-47]().

Sources: [akshare/stock/quote/stock_hist_em.py:11-146](), [akshare/stock/quote/stock_us_famous.py:31-47](), [akshare/stock/board/stock_pankou_em.py:25-60](), [akshare/stock/quote/stock_zh_a_tick_tx.py:32-47]()

---

## Market-Wide Real-Time Quote Functions

### Function: stock_zh_a_spot_em()

**Purpose**: Retrieve real-time quotes for all Shanghai, Shenzhen, and Beijing A-shares in a single call using East Money's clustering endpoint.

**Implementation Details**:
- **Target URL**: `https://82.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_hist_em.py:22]()
- **Pagination**: Uses `fetch_paginated_data` to automatically iterate through pages [akshare/stock/quote/stock_hist_em.py:36]()
- **Data Casting**: Converts fields such as latest price, volume, turnover, P/E ratios, and market cap to numeric types via `pd.to_numeric(..., errors="coerce")` [akshare/stock/quote/stock_hist_em.py:99-120]()

### Function: stock_sh_a_spot_em()

**Purpose**: Retrieve real-time quotes restricted specifically to the Shanghai A-share market.

**Implementation Details**:
- **Target URL**: `https://82.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_hist_em.py:131]()
- **Filter Parameters**: Uses `fs: "m:1 t:2,m:1 t:23"` to target Shanghai-only boards [akshare/stock/quote/stock_hist_em.py:141]()

### Function: stock_us_famous_spot_em()

**Purpose**: Retrieve real-time spot quotes for famous US stocks categorized by sectors (technology, finance, medical, etc.).

**Implementation Details**:
- **Target URL**: `https://69.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_us_famous.py:31]()
- **Parameters**: Maps sector names like `"科技类"` to market identifiers (`0216`) using `market_map` [akshare/stock/quote/stock_hist_em.py:23-30](), [akshare/stock/quote/stock_us_famous.py:23-30]()

Sources: [akshare/stock/quote/stock_hist_em.py:15-146](), [akshare/stock/quote/stock_us_famous.py:14-112]()

---

## Individual Stock Tick and Depth Functions

### Function: stock_zh_a_tick_tx_js()

**Purpose**: Fetch historical tick-by-tick trade details for a given stock code from Tencent Finance.

**Implementation Details**:
- **Target URL**: `http://stock.gtimg.cn/data/index.php` [akshare/stock/quote/stock_zh_a_tick_tx.py:32]()
- **Parsing Logic**: Iterates through page indices, parses the response text using string slicing and `ast.literal_eval`, and maps transaction properties (`S` to 卖盘, `B` to 买盘, `M` to 中性盘) [akshare/stock/quote/stock_zh_a_tick_tx.py:30-68]()

Sources: [akshare/stock/quote/stock_zh_a_tick_tx.py:18-79]()

---

## Popularity, Board Changes, and Sentiment Rankings

AKShare provides real-time tracking of trading anomalies and board-level movements.

**Code Entity Space: Board Changes and Anomalies**
```mermaid
graph LR
    subgraph "Board and Changes Module"
        CHANGES["stock_changes_em(symbol)<br/>akshare/stock/board/stock_pankou_em.py"]
        BK_CHANGES["stock_board_change_em()<br/>akshare/stock/board/stock_pankou_em.py"]
    end
    
    subgraph "API Endpoints"
        URL1["push2ex.eastmoney.com/getAllStockChanges"]
        URL2["push2ex.eastmoney.com/getAllBKChanges"]
    end
    
    CHANGES --> |"GET"| URL1
    BK_CHANGES --> |"GET"| URL2
```

### Function: stock_changes_em()

**Purpose**: Monitor intraday stock anomaly events such as rocket launches (`火箭发射`), rapid rebounds (`快速反弹`), large buy orders (`大笔买入`), and hitting limit-up/down boards (`封涨停板`, `封跌停板`).

**Implementation Details**:
- **Target URL**: `https://push2ex.eastmoney.com/getAllStockChanges` [akshare/stock/board/stock_pankou_em.py:25]()
- **Mapping**: Translates natural language event names (e.g., `"大笔买入"`) to numeric type codes (`"8193"`) using `symbol_map` [akshare/stock/board/stock_pankou_em.py:26-49]()

### Function: stock_board_change_em()

**Purpose**: Retrieve real-time board/sector anomaly change summaries and active stock leaders.

**Implementation Details**:
- **Target URL**: `https://push2ex.eastmoney.com/getAllBKChanges` [akshare/stock/board/stock_pankou_em.py:91]()
- **Data Transformation**: Extracts nested dictionaries (`ms`) to map the most active stocks, direction of trade, and total occurrence counts [akshare/stock/board/stock_pankou_em.py:100-139]()

Sources: [akshare/stock/board/stock_pankou_em.py:14-140]()

---

## Data Processing Pipeline

All real-time quote functions adhere to the library's data normalization pipeline:
1. **Request Execution**: Centralized HTTP request handling via `akshare.utils.http.get()` [akshare/stock/quote/stock_hist_em.py:11]().
2. **Parsing**: JSON responses or raw string blocks are unpacked and converted into initial `pd.DataFrame` structures [akshare/stock/quote/stock_hist_em.py:36](), [akshare/stock/quote/stock_zh_a_tick_tx.py:40]().
3. **Type Coercion**: Numeric columns undergo explicit conversion using `pd.to_numeric(..., errors="coerce")` to ensure downstream analytical safety [akshare/stock/quote/stock_hist_em.py:99-120]().

Sources: [akshare/stock/quote/stock_hist_em.py:11-121](), [akshare/stock/quote/stock_zh_a_tick_tx.py:15-79]()

---

# Page: Historical Price Data

# Historical Price Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_receipt.py](akshare/futures/futures_receipt.py)
- [akshare/index/index_stock_zh.py](akshare/index/index_stock_zh.py)
- [akshare/macro/macro_china.py](akshare/macro/macro_china.py)
- [akshare/stock/issue/stock_finance_sina.py](akshare/stock/issue/stock_finance_sina.py)
- [akshare/stock/quote/stock_hist_tx.py](akshare/stock/quote/stock_hist_tx.py)
- [akshare/stock/quote/stock_us_sina.py](akshare/stock/quote/stock_us_sina.py)
- [akshare/stock/quote/stock_zh_a_sina.py](akshare/stock/quote/stock_zh_a_sina.py)
- [akshare/stock/quote/stock_zh_kcb_sina.py](akshare/stock/quote/stock_zh_kcb_sina.py)
- [docs/data/stock/stock_quote.md](docs/data/stock/stock_quote.md)
- [tests/test_index_stock_zh.py](tests/test_index_stock_zh.py)
- [tests/test_stock_hist_tx.py](tests/test_stock_hist_tx.py)
- [tests/test_stock_zh_a_daily.py](tests/test_stock_zh_a_daily.py)

</details>



## Purpose and Scope

This document describes AKShare's technical architecture and implementation for retrieving historical OHLCV (Open, High, Low, Close, Volume) price data across asset classes, focusing on Chinese A-shares, Sci-Tech Innovation Board (KCB) stocks, and US equities. Historical price data supports quantitative backtesting, technical analysis, and econometric research. This page details multi-provider failovers, frequency handling, corporate action adjustments (forward/backward adjustment factors), date parsing, and robust edge-case management (such as delisted equities).

For real-time market quotes, see [Real-time Market Quotes](#4.1.1). For company fundamentals, see [Financial Statements and Fundamentals](#4.1.3).

Sources: [akshare/stock/quote/stock_zh_a_sina.py:1-7](), [akshare/stock/quote/stock_hist_tx.py:1-7]()

## Overview and Multi-Provider Strategy

AKShare implements historical price data retrieval through multiple upstream financial portals to maximize availability and resilience:
- **Sina Finance**: Provides primary A-share daily bars (`stock_zh_a_daily`), KCB daily bars (`stock_zh_kcb_daily`), and US stock daily bars (`stock_us_daily`), complete with JSON-decoded payloads and adjustment factors (`qfq`, `hfq`) [akshare/stock/quote/stock_zh_a_sina.py:134-150](), [akshare/stock/quote/stock_zh_kcb_sina.py:124-134](), [akshare/stock/quote/stock_us_sina.py:118-131]().
- **Tencent Securities**: Serves as a robust alternative data source for A-shares (`stock_zh_a_hist_tx`), utilizing multi-year window chunking (`_TX_YEARS_PER_REQUEST = 2`) and symbol normalization (`_normalize_tx_symbol`) [akshare/stock/quote/stock_hist_tx.py:19-75]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-180](), [akshare/stock/quote/stock_hist_tx.py:19-75]()

## Data Source Architecture and Entity Mapping

The following diagram bridges natural language data requirements with the specific Python functions and modules responsible for execution.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AShareDaily["AShare Daily History"]
        KcbDaily["Sci-Tech Board History"]
        UsStockHist["US Stock History"]
        TencentHist["Tencent A-Share History"]
    end
    
    subgraph "CodeEntitySpace"
        SinaDailyFunc["stock_zh_a_daily()<br/>akshare/stock/quote/stock_zh_a_sina.py"]
        KcbDailyFunc["stock_zh_kcb_daily()<br/>akshare/stock/quote/stock_zh_kcb_sina.py"]
        UsDailyFunc["stock_us_daily()<br/>akshare/stock/quote/stock_us_sina.py"]
        TxDailyFunc["stock_zh_a_hist_tx()<br/>akshare/stock/quote/stock_hist_tx.py"]
        NormSymFunc["_normalize_tx_symbol()<br/>akshare/stock/quote/stock_hist_tx.py"]
    end

    AShareDaily --> SinaDailyFunc
    KcbDaily --> KcbDailyFunc
    UsStockHist --> UsDailyFunc
    TencentHist --> TxDailyFunc
    TxDailyFunc --> NormSymFunc
```
Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-150](), [akshare/stock/quote/stock_hist_tx.py:54-96](), [akshare/stock/quote/stock_zh_kcb_sina.py:124-134](), [akshare/stock/quote/stock_us_sina.py:118-131]()

## Core Functions and Implementation Details

### A-Share Historical Data (`stock_zh_a_daily`)
Defined in `akshare/stock/quote/stock_zh_a_sina.py`, `stock_zh_a_daily` queries Sina's historical endpoint, executes JS payload decryption via `py_mini_racer` and `hk_js_decode`, and joins outstanding share and turnover data [akshare/stock/quote/stock_zh_a_sina.py:184-215](). 

- **Parameters**: `symbol` (str), `start_date` (str), `end_date` (str), `adjust` (str: `""`, `"qfq"`, `"hfq"`, `"hfq-factor"`, `"qfq-factor"`).
- **Factor Handling**: When `adjust` specifies factor endpoints, `_fq_factor()` parses JSON-wrapped factor arrays from Sina [akshare/stock/quote/stock_zh_a_sina.py:155-180]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-215]()

### Tencent Historical Data (`stock_zh_a_hist_tx`)
Defined in `akshare/stock/quote/stock_hist_tx.py`, this function normalizes symbols using `_normalize_tx_symbol()` and validates date bounds with `_parse_tx_date()` [akshare/stock/quote/stock_hist_tx.py:32-75]().

- **Time-Window Chunking**: Requests are split into 2-year increments (`_TX_YEARS_PER_REQUEST = 2`) to prevent response truncation [akshare/stock/quote/stock_hist_tx.py:19-118]().
- **Unit Normalization**: Volume values are scaled to shares (multiplying by 100 for non-SSE688/index symbols), turnover is divided by 100, and amounts are scaled to RMB Yuan [akshare/stock/quote/stock_hist_tx.py:141-145]().

Sources: [akshare/stock/quote/stock_hist_tx.py:32-151]()

### Sci-Tech Innovation Board (`stock_zh_kcb_daily`)
Retrieved via `akshare/stock/quote/stock_zh_kcb_sina.py`, KCB historical bars combine K-line JSON data with equity amount endpoints, computing turnover and applying forward/backward adjustment factors [akshare/stock/quote/stock_zh_kcb_sina.py:124-212]().

Sources: [akshare/stock/quote/stock_zh_kcb_sina.py:124-212]()

### US Equities Historical Data (`stock_us_daily`)
Retrieved via `akshare/stock/quote/stock_us_sina.py`, US historical data extracts static data wrappers, decodes payloads via `zh_js_decode`, and applies forward adjustment (`qfq`) factors [akshare/stock/quote/stock_us_sina.py:118-192]().

Sources: [akshare/stock/quote/stock_us_sina.py:118-192]()

## Robustness and Edge Case Handling

AKShare includes robust test coverage in `tests/` for abnormal market conditions, verified via offline monkeypatching:

- **Delisted Equities**: Delisted stocks (e.g., `sh600001`) return valid historical price bars, but their share amount endpoints return `(null)`. AKShare catches this condition, emits a warning, and returns price data with `NaN` for outstanding shares and turnover rather than throwing a `JSONDecodeError` [akshare/stock/quote/stock_zh_a_sina.py:215-220](), [tests/test_stock_zh_a_daily.py:86-97]().
- **Unknown Symbols**: If an API request results in a `404` status code, an `InvalidParameterError` is raised with a descriptive message [akshare/stock/quote/stock_zh_a_sina.py:184-188](), [tests/test_stock_zh_a_daily.py:99-102]().
- **Date Validation**: Invalid date formats or start dates occurring after end dates trigger explicit `InvalidParameterError` exceptions [akshare/stock/quote/stock_hist_tx.py:97-103](), [tests/test_stock_hist_tx.py:97-111]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:184-220](), [tests/test_stock_zh_a_daily.py:76-102](), [tests/test_stock_hist_tx.py:97-111]()

## Data Flow and Normalization Pipeline

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Module as "stock_zh_a_daily()<br/>stock_zh_a_sina.py"
    participant HTTP as "http.get()"
    participant Parser as "jsonish / py_mini_racer"
    
    Client->>Module: "stock_zh_a_daily(symbol, start_date, end_date, adjust)"
    Module->>HTTP: "GET historical payload URL"
    HTTP-->>Module: "Raw response text"
    Module->>Parser: "Decrypt JS & parse JSON"
    Parser-->>Module: "Dict list of bars"
    Module->>Module: "Merge outstanding shares & compute turnover"
    Module->>Module: "Apply qfq / hfq adjustment factors if requested"
    Module-->>Client: "Standardized pandas.DataFrame"
```
Sources: [akshare/stock/quote/stock_zh_a_sina.py:184-212](), [tests/test_stock_zh_a_daily.py:62-84]()

---

# Page: Financial Statements and Fundamentals

# Financial Statements and Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fx/fx_c_swap_cm.py](akshare/fx/fx_c_swap_cm.py)
- [akshare/fx/fx_quote_baidu.py](akshare/fx/fx_quote_baidu.py)
- [akshare/interest_rate/interest_rate_central_bank.py](akshare/interest_rate/interest_rate_central_bank.py)
- [akshare/stock/finance/stock_three_report_em.py](akshare/stock/finance/stock_three_report_em.py)
- [docs/data/bond/bond.md](docs/data/bond/bond.md)
- [docs/data/fund/fund_private.md](docs/data/fund/fund_private.md)
- [docs/data/fx/fx.md](docs/data/fx/fx.md)
- [docs/data/macro/macro_china.md](docs/data/macro/macro_china.md)
- [docs/data/macro/macro_global.md](docs/data/macro/macro_global.md)
- [docs/data/macro/macro_other.md](docs/data/macro/macro_other.md)
- [docs/data/macro/macro_usa.md](docs/data/macro/macro_usa.md)
- [docs/data/stock/stock_board.md](docs/data/stock/stock_board.md)
- [docs/data/stock/stock_finance.md](docs/data/stock/stock_finance.md)
- [docs/data/stock/stock_flow.md](docs/data/stock/stock_flow.md)
- [docs/data/stock/stock_holder.md](docs/data/stock/stock_holder.md)
- [docs/data/stock/stock_valuation.md](docs/data/stock/stock_valuation.md)

</details>



## Overview and Scope

This document covers the retrieval of financial statements and fundamental analysis data for stocks through AKShare. Financial fundamentals include balance sheets, income statements, cash flow statements, financial ratios, dividend histories, shareholder information, and IPO details.

The fundamental data system supports:
- **A-shares**: Complete financial statements and indicators from Sina Finance, Eastmoney, and Xueqiu.
- **HK stocks**: Financial statements and indicators from Eastmoney and basic information from Xueqiu.
- **US stocks**: Financial statements and indicators from Eastmoney and basic information from Xueqiu.

For real-time market quotes, see Real-time Market Quotes. For historical price data, see Historical Price Data.

Sources: [akshare/stock_fundamental/stock_finance_sina.py:1-12](), [akshare/stock_fundamental/stock_finance_us_em.py:1-7](), [akshare/stock_fundamental/stock_finance_hk_em.py:1-7]()

## System Architecture

### Data Source Integration

Financial fundamental data in AKShare is retrieved from three primary sources, each specializing in different data types and markets. The routing from natural language concepts to concrete code entities is managed across specialized modules.

**Diagram: Fundamental Data Source and Code Entity Architecture**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SINA[""Sina Finance 新浪财经""]
        EM[""Eastmoney 东方财富""]
        XQ[""Xueqiu 雪球""]
    end
    
    subgraph "CodeEntitySpace"
        FINANCE_SINA[""stock_finance_sina.py<br/>stock_financial_report_sina()<br/>stock_financial_abstract()""]
        FINANCE_EM[""stock_three_report_em.py<br/>stock_balance_sheet_by_report_em()<br/>stock_profit_sheet_by_report_em()""]
        FINANCE_HK[""stock_finance_hk_em.py<br/>stock_financial_hk_report_em()""]
        FINANCE_US[""stock_finance_us_em.py<br/>stock_financial_us_report_em()""]
    end
    
    subgraph "DataOutputSpace"
        STMT[""Financial Statements<br/>资产负债表/利润表/现金流量表""]
        IND[""Financial Indicators<br/>财务指标/主要指标""]
        DIV[""Dividend & Distribution<br/>分红配股/增发""]
    end
    
    SINA --> FINANCE_SINA
    EM --> FINANCE_EM
    EM --> FINANCE_HK
    EM --> FINANCE_US
    XQ --> FINANCE_SINA
    
    FINANCE_SINA --> STMT
    FINANCE_SINA --> IND
    FINANCE_SINA --> DIV
    
    FINANCE_EM --> STMT
    FINANCE_EM --> IND
    
    FINANCE_HK --> STMT
    FINANCE_US --> STMT
```

Sources: [akshare/stock_fundamental/stock_finance_sina.py:24-103](), [akshare/stock_feature/stock_three_report_em.py:35-188](), [akshare/stock_fundamental/stock_finance_hk_em.py:13-106](), [akshare/stock_fundamental/stock_finance_us_em.py:110-155]()

### Module Organization

The fundamental data system is organized into specialized modules based on source and market:

| Module | Primary Source | Coverage | Key Functions |
|--------|---------------|----------|---------------|
| `stock_finance_sina.py` | Sina Finance | A-shares Fundamentals | `stock_financial_report_sina`, `stock_financial_abstract` |
| `stock_three_report_em.py` | Eastmoney | A-shares Statements | `stock_balance_sheet_by_report_em`, `stock_profit_sheet_by_report_em` |
| `stock_finance_hk_em.py` | Eastmoney | HK stocks Fundamentals | `stock_financial_hk_report_em`, `stock_financial_hk_analysis_indicator_em` |
| `stock_finance_us_em.py` | Eastmoney | US stocks Fundamentals | `stock_financial_us_report_em`, `stock_financial_us_analysis_indicator_em` |

Sources: [akshare/stock_fundamental/stock_finance_sina.py:1-12](), [akshare/stock_feature/stock_three_report_em.py:1-6](), [akshare/stock_fundamental/stock_finance_hk_em.py:1-7](), [akshare/stock_fundamental/stock_finance_us_em.py:1-7]()

## Financial Statements (三大报表)

### A-Share Financial Statements

A-share statements are available from both Sina Finance and Eastmoney. The Sina implementation `stock_financial_report_sina()` is optimized for quick retrieval of historical periods in a transposed format.

**Function: stock_financial_report_sina**

```python
def stock_financial_report_sina(
    stock: str = "sh600600", 
    symbol: str = "资产负债表"
) -> pd.DataFrame
```

**Implementation Details:**
- Maps statement names to internal codes: `{"资产负债表": "fzb", "利润表": "lrb", "现金流量表": "llb"}` [akshare/stock_fundamental/stock_finance_sina.py:37]().
- Fetches data from `CompanyFinanceService.getFinanceReport2022` API [akshare/stock_fundamental/stock_finance_sina.py:38]().
- Appends audit status, currency, and update time as metadata rows [akshare/stock_fundamental/stock_finance_sina.py:59-79]().

**Eastmoney Alternative:**
The `stock_three_report_em.py` module provides functions like `stock_balance_sheet_by_report_em()` which dynamically determine company types (e.g., General, Bank, Insurance) via `_stock_balance_sheet_by_report_ctype_em()` before fetching data [akshare/stock_feature/stock_three_report_em.py:18-44]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:24-91](), [akshare/stock_feature/stock_three_report_em.py:35-81]()

### HK Stock Financial Statements

HK stock statements are retrieved via `stock_financial_hk_report_em()`.

**Function: stock_financial_hk_report_em**

```python
def stock_financial_hk_report_em(
    stock: str = "00700", 
    symbol: str = "资产负债表", 
    indicator: str = "年度"
) -> pd.DataFrame
```

**Implementation:**
- Filters report types based on `indicator`: `"年度"` (Annual) or `"报告期"` (Report Period) [akshare/stock_fundamental/stock_finance_hk_em.py:42-45]().
- Uses `RPT_HKF10_FN_BALANCE_PC`, `RPT_HKF10_FN_INCOME_PC`, and `RPT_HKF10_FN_CASHFLOW_PC` endpoints [akshare/stock_fundamental/stock_finance_hk_em.py:49-103]().

Sources: [akshare/stock_fundamental/stock_finance_hk_em.py:13-106]()

### US Stock Financial Statements

US stock statements are retrieved via `stock_financial_us_report_em()`.

**Function: stock_financial_us_report_em**

```python
def stock_financial_us_report_em(
    stock: str = "TSLA", 
    symbol: str = "资产负债表", 
    indicator: str = "年报"
) -> pd.DataFrame
```

**Implementation:**
- First calls `__stock_financial_us_report_query_market_em()` to resolve the internal `SECUCODE` [akshare/stock_fundamental/stock_finance_us_em.py:129]().
- Filters report periods by string matching (e.g., "FY" for annual, "Q1-Q4" for single quarter) [akshare/stock_fundamental/stock_finance_us_em.py:88-101]().

Sources: [akshare/stock_fundamental/stock_finance_us_em.py:110-155]()

## Financial Indicators and Analysis

### Key Financial Indicators (关键指标)

The `stock_financial_abstract()` function provides a summary of performance metrics categorized into seven logical groups.

**Function: stock_financial_abstract**

| Category | Indicator Group (选项) | Implementation Logic |
|----------|----------------------|----------------------|
| Common | 常用指标 | `big_df.loc["常用指标":"每股指标"]` |
| Per Share | 每股指标 | `big_df.loc["每股指标":"盈利能力"]` |
| Profitability | 盈利能力 | `big_df.loc["盈利能力":"成长能力"]` |
| Growth | 成长能力 | `big_df.loc["成长能力":"收益质量"]` |
| Quality | 收益质量 | `big_df.loc["收益质量":"财务风险"]` |
| Risk | 财务风险 | `big_df.loc["财务风险":"营运能力"]` |
| Operating | 营运能力 | `big_df.loc["营运能力":]` |

Sources: [akshare/stock_fundamental/stock_finance_sina.py:94-178]()

### Detailed Analysis Indicators

Detailed time-series indicators are available via:
- `stock_financial_analysis_indicator_em()`: A-shares [akshare/stock_fundamental/stock_finance_sina.py:181-225]().
- `stock_financial_hk_analysis_indicator_em()`: HK stocks [akshare/stock_fundamental/stock_finance_hk_em.py:108-141]().
- `stock_financial_us_analysis_indicator_em()`: US stocks [akshare/stock_fundamental/stock_finance_us_em.py:158-206]().

**Diagram: Analysis Indicator Data Flow and Code Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        USER_INPUT[""User Query Symbol & Indicator""]
    end
    
    subgraph "CodeEntitySpace"
        FUNC[""stock_financial_hk_analysis_indicator_em()""]
        PARAM[""params['filter'] = SECUCODE + DATE_TYPE_CODE""]
    end
    
    subgraph "ExternalAPI"
        URL[""datacenter.eastmoney.com/securities/api/data/v1/get""]
        RN[""reportName: RPT_HKF10_FN_MAININDICATOR""]
    end
    
    USER_INPUT --> FUNC
    FUNC --> PARAM
    PARAM --> URL
    URL --> RN
```

Sources: [akshare/stock_fundamental/stock_finance_hk_em.py:121-137]()

## Shareholder and Ownership Information

### Circulating Shareholders

**Function: stock_circulate_stock_holder**

Retrieves top 10 circulating shareholders from Sina Finance. It parses complex HTML tables where reporting periods are delimited by "截止日期" (Cut-off Date) rows.

**Implementation Details:**
- Uses `iloc[:, 0].str.find("截止日期") == 0` to identify period boundaries [akshare/stock_fundamental/stock_finance_sina.py:560]().
- Performs a loop to slice the table into period-specific DataFrames [akshare/stock_fundamental/stock_finance_sina.py:562-588]().
- Forward-fills the date column to associate each shareholder with a specific report date [akshare/stock_fundamental/stock_finance_sina.py:589]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:543-593]()

## Data Processing Standards

### Numeric and Date Standardization

All fundamental modules follow a strict cleaning pipeline:

1.  **Type Coercion**: Values are converted using `pd.to_numeric(..., errors="coerce")` to ensure mathematical consistency [akshare/stock_fundamental/stock_finance_sina.py:58](), [akshare/stock_feature/stock_three_report_em.py:76]().
2.  **Date Normalization**: Timestamps and strings are converted to ISO format or `datetime.date` [akshare/stock_fundamental/stock_finance_sina.py:74-76](), [akshare/stock_feature/stock_three_report_em.py:54]().
3.  **Deduplication**: Duplicate columns arising from API structure are removed via `~df.columns.duplicated()` [akshare/stock_fundamental/stock_finance_sina.py:90]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:58-90](), [akshare/stock_feature/stock_three_report_em.py:54-76]()

---

# Page: Market Summaries and Rankings

# Market Summaries and Rankings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/stock/board/stock_board_concept_em.py](akshare/stock/board/stock_board_concept_em.py)
- [akshare/stock/board/stock_board_industry_em.py](akshare/stock/board/stock_board_industry_em.py)
- [docs/data/macro/macro_china.md](docs/data/macro/macro_china.md)
- [docs/data/macro/macro_global.md](docs/data/macro/macro_global.md)
- [docs/data/macro/macro_other.md](docs/data/macro/macro_other.md)
- [docs/data/macro/macro_usa.md](docs/data/macro/macro_usa.md)
- [docs/data/stock/stock_board.md](docs/data/stock/stock_board.md)
- [docs/data/stock/stock_finance.md](docs/data/stock/stock_finance.md)
- [docs/data/stock/stock_flow.md](docs/data/stock/stock_flow.md)
- [docs/data/stock/stock_holder.md](docs/data/stock/stock_holder.md)

</details>



## Purpose and Scope

This document covers the retrieval and standardization of market-level statistical data, stock popularity metrics, and transactional event summaries like Dragon-Tiger lists in AKShare. Market summaries provide aggregated views of entire exchanges (SSE/SZSE), including trading volumes, market capitalization, and sector performance. Rankings track individual stock popularity and significant institutional movements.

This page focuses on **aggregate market statistics, popularity rankings, and Dragon-Tiger lists**. For individual stock data retrieval, see [Real-time Market Quotes](). For fundamental analysis metrics, see [Financial Statements and Fundamentals]().

## System Architecture

Market summaries and rankings are organized into three primary data streams: **official exchange statistics** (SSE/SZSE), **investor sentiment metrics** (Eastmoney/Baidu), and **significant transaction reports** (Dragon-Tiger lists from Eastmoney).

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        SSE["SSE Official API<br/>query.sse.com.cn"]
        SZSE["SZSE Official API<br/>www.szse.cn/api"]
        EM_RANK["Eastmoney Ranking API<br/>emappdata.eastmoney.com"]
        EM_LHB["Eastmoney LHB API<br/>datacenter-web.eastmoney.com"]
        BAIDU["Baidu Gushitong<br/>finance.pae.baidu.com"]
    end
    
    subgraph "AKShare Module: stock_summary.py"
        SSE_SUMMARY["stock_sse_summary()"]
        SZSE_SUMMARY["stock_szse_summary()"]
        SZSE_AREA["stock_szse_area_summary()"]
        SZSE_SECTOR["stock_szse_sector_summary()"]
    end
    
    subgraph "AKShare Module: stock_hot_rank_em.py"
        RANK_LIST["stock_hot_rank_em()"]
        RANK_DETAIL["stock_hot_rank_detail_em()"]
        RANK_REALTIME["stock_hot_rank_detail_realtime_em()"]
    end

    subgraph "AKShare Module: stock_lhb_em.py"
        LHB_DETAIL["stock_lhb_detail_em()"]
        LHB_STAT["stock_lhb_stock_statistic_em()"]
    end
    
    subgraph "Output Format"
        DF["pandas.DataFrame<br/>Chinese column names"]
    end
    
    SSE --> SSE_SUMMARY
    SZSE --> SZSE_SUMMARY
    SZSE --> SZSE_AREA
    SZSE --> SZSE_SECTOR
    EM_RANK --> RANK_LIST
    EM_RANK --> RANK_DETAIL
    EM_RANK --> RANK_REALTIME
    EM_LHB --> LHB_DETAIL
    EM_LHB --> LHB_STAT
    BAIDU --> BAIDU_HOT["stock_hot_search_baidu()"]
    
    SSE_SUMMARY --> DF
    SZSE_SUMMARY --> DF
    RANK_LIST --> DF
    LHB_DETAIL --> DF
    BAIDU_HOT --> DF
```

Sources: [akshare/stock/stock_summary.py:1-9](), [akshare/stock/stock_hot_rank_em.py:1-7](), [akshare/stock_feature/stock_lhb_em.py:1-7](), [akshare/stock/stock_hot_search_baidu.py:1-7]()

## Market Summary Functions

### Shanghai Stock Exchange (SSE)

#### Overview Statistics

The `stock_sse_summary()` function retrieves the latest market overview from the Shanghai Stock Exchange, covering both main board and STAR Market (科创板).

**Function Signature:**
```python
def stock_sse_summary() -> pd.DataFrame
```

**Data Source:** `http://query.sse.com.cn/commonQuery.do` with `sqlId=COMMON_SSE_SJ_GPSJ_GPSJZM_TJSJ_L` [akshare/stock/stock_summary.py:205-207]().

**Key Metrics Returned:**
- 流通股本 (Circulating shares in 100M)
- 总市值 (Total market cap in 100M CNY)
- 平均市盈率 (Average P/E ratio)
- 上市公司 (Number of listed companies)
- 上市股票 (Number of listed stocks)
- 流通市值 (Circulating market cap in 100M CNY)
- 总股本 (Total shares in 100M)

Sources: [akshare/stock/stock_summary.py:198-237](), [docs/data/stock/stock.md:9-19]()

### Shenzhen Stock Exchange (SZSE)

#### Security Category Statistics

The `stock_szse_summary()` function retrieves categorized market statistics from SZSE via Excel report exports.

**Function Signature:**
```python
def stock_szse_summary(date: str = "20240830") -> pd.DataFrame
```

**Data Source:** `http://www.szse.cn/api/report/ShowReport` with `CATALOGID=1803_sczm` and `TABKEY=tab1` [akshare/stock/stock_summary.py:28-32]().

Sources: [akshare/stock/stock_summary.py:19-47](), [docs/data/stock/stock.md:19]()

#### Regional Trading Rankings

The `stock_szse_area_summary()` function provides provincial/regional trading volume rankings. Starting in 2025, the schema includes preferred stocks and options [akshare/stock/stock_summary.py:92-103]().

**Function Signature:**
```python
def stock_szse_area_summary(date: str = "202203") -> pd.DataFrame
```

Sources: [akshare/stock/stock_summary.py:50-104](), [docs/data/stock/stock.md:19]()

#### Sector Trading Statistics

The `stock_szse_sector_summary()` function retrieves industry sector performance data by scraping monthly periodical indexes [akshare/stock/stock_summary.py:120-144]().

**Function Signature:**
```python
def stock_szse_sector_summary(symbol: str = "当月", date: str = "202501") -> pd.DataFrame
```

Sources: [akshare/stock/stock_summary.py:107-195](), [docs/data/stock/stock.md:19]()

## Stock Popularity Rankings

### Eastmoney Popularity List

The `stock_hot_rank_em()` function retrieves the top 100 most popular stocks based on forum activity.

**Function Signature:**
```python
def stock_hot_rank_em() -> pd.DataFrame
```

**Implementation Detail:** It first calls `getAllCurrentList` to get rankings [akshare/stock/stock_hot_rank_em.py:20-30](), then maps SZ/SH prefixes to `secids` (e.g., `0.` for SZ, `1.` for SH) to fetch price data from the `ulist.np/get` API [akshare/stock/stock_hot_rank_em.py:32-45]().

Sources: [akshare/stock/stock_hot_rank_em.py:13-65]()

### Baidu Hot Search Stocks

The `stock_hot_search_baidu()` function retrieves trending stocks from Baidu Gushitong.

**Function Signature:**
```python
def stock_hot_search_baidu(symbol: str = "A股", date: str = "20250616", time: str = "今日") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Choice of `{"全部", "A股", "港股", "美股"}` [akshare/stock/stock_hot_search_baidu.py:21]().
- `time`: Choice of `{"今日", "1小时"}` [akshare/stock/stock_hot_search_baidu.py:25]().

Sources: [akshare/stock/stock_hot_search_baidu.py:15-70]()

## Dragon-Tiger List (LHB)

Dragon-Tiger lists (龙虎榜) detail significant trading activity by institutional and high-net-worth "sales departments" (营业部).

### Detail Retrieval

The `stock_lhb_detail_em()` function fetches the comprehensive list of stocks appearing on the Dragon-Tiger list for a date range.

**Function Signature:**
```python
def stock_lhb_detail_em(start_date: str = "20230403", end_date: str = "20230417") -> pd.DataFrame
```

**Implementation:** It paginates through the `RPT_DAILYBILLBOARD_DETAILSNEW` report [akshare/stock_feature/stock_lhb_em.py:35-49]().

**Key Output Columns:**
- `龙虎榜净买额`: Net buy amount on the list.
- `机构买入净额`: Net institutional buy amount.
- `上榜原因`: The specific rule triggered for inclusion (e.g., 20% price deviation).

Sources: [akshare/stock_feature/stock_lhb_em.py:14-134]()

### Stock Statistics

The `stock_lhb_stock_statistic_em()` function aggregates how many times a stock has appeared on the list over a specific period.

**Function Signature:**
```python
def stock_lhb_stock_statistic_em(symbol: str = "近一月") -> pd.DataFrame
```

**Parameters:** `symbol` can be `{"近一月", "近三月", "近六月", "近一年"}` [akshare/stock_feature/stock_lhb_em.py:141-142]().

Sources: [akshare/stock_feature/stock_lhb_em.py:137-223]()

## Data Standardization

### Mapping Natural Language to Code Entities

```mermaid
graph LR
    subgraph "Market Concepts"
        S1["SSE Summary"]
        S2["SZSE Regional"]
        S3["Popularity Rank"]
        S4["LHB Details"]
    end

    subgraph "Code Entities (Functions)"
        F1["stock_sse_summary()"]
        F2["stock_szse_area_summary()"]
        F3["stock_hot_rank_em()"]
        F4["stock_lhb_detail_em()"]
    end

    subgraph "Data Structures"
        D1["pd.DataFrame<br/>(Columns: 项目, 股票, 主板)"]
        D2["pd.DataFrame<br/>(Columns: 地区, 总交易额)"]
        D3["pd.DataFrame<br/>(Columns: 当前排名, 股票名称)"]
        D4["pd.DataFrame<br/>(Columns: 龙虎榜净买额, 上榜原因)"]
    end

    S1 --> F1 --> D1
    S2 --> F2 --> D2
    S3 --> F3 --> D3
    S4 --> F4 --> D4
```

Sources: [akshare/stock/stock_summary.py:198](), [akshare/stock/stock_summary.py:50](), [akshare/stock/stock_hot_rank_em.py:13](), [akshare/stock_feature/stock_lhb_em.py:14]()

### Numeric and Date Processing Pipeline

Functions typically perform the following transformations:
1. **Request**: Use `requests.get` or `requests.post` with specific `params` or `json` payloads [akshare/stock/stock_hot_rank_em.py:28]().
2. **Parsing**: Use `pd.read_excel` for SZSE data [akshare/stock/stock_summary.py:39]() or `r.json()` for EM data [akshare/stock_feature/stock_lhb_em.py:45]().
3. **Cleaning**: Remove commas from numeric strings [akshare/stock/stock_summary.py:41]().
4. **Coercion**: Use `pd.to_numeric(..., errors="coerce")` to handle non-numeric data [akshare/stock/stock_summary.py:43-46]().
5. **Date Conversion**: Use `pd.to_datetime(...).dt.date` for report dates [akshare/stock_feature/stock_lhb_em.py:114]().

Sources: [akshare/stock/stock_summary.py:36-47](), [akshare/stock_feature/stock_lhb_em.py:114-133]()

## Usage Examples

### Fetching Market Totals
```python
import akshare as ak
# Shanghai Market Overview
sse_df = ak.stock_sse_summary()
# Shenzhen Regional Ranking for 2024
szse_area_df = ak.stock_szse_area_summary(date="202412")
```
Sources: [docs/data/stock/stock.md:19](), [docs/data/stock/stock.md:19]()

### Popularity and Dragon-Tiger Analysis
```python
# Top 100 Popular stocks
hot_df = ak.stock_hot_rank_em()
# Baidu Hot Search for A-shares
baidu_df = ak.stock_hot_search_baidu(symbol="A股")
# Dragon-Tiger list for specific period
lhb_df = ak.stock_lhb_detail_em(start_date="20230403", end_date="20230417")
```
Sources: [akshare/stock/stock_hot_rank_em.py:201-202](), [akshare/stock/stock_hot_search_baidu.py:74-77](), [akshare/stock_feature/stock_lhb_em.py:14-16]()

---

# Page: Company Information and Special Events

# Company Information and Special Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bank/bank_cbirc_2020.py](akshare/bank/bank_cbirc_2020.py)
- [akshare/fund/fund_fhsp_em.py](akshare/fund/fund_fhsp_em.py)
- [akshare/fund/fund_xq.py](akshare/fund/fund_xq.py)
- [akshare/registry.py](akshare/registry.py)
- [akshare/stock/quote/stock_basic_info_xq.py](akshare/stock/quote/stock_basic_info_xq.py)
- [akshare/stock/quote/stock_info_em.py](akshare/stock/quote/stock_info_em.py)
- [akshare/stock/quote/stock_xq.py](akshare/stock/quote/stock_xq.py)
- [docs/data/stock/stock_issue.md](docs/data/stock/stock_issue.md)
- [docs/data/stock/stock_other.md](docs/data/stock/stock_other.md)
- [docs/data/stock/stock_research.md](docs/data/stock/stock_research.md)

</details>



## Purpose and Scope

This document covers the retrieval of company-level information and special corporate events for publicly traded stocks. This includes:

- **Company Profiles**: Basic information, industry classification, management details across multiple markets (A-shares, US, HK).
- **Shareholder Data**: Top shareholder lists, ownership structure changes.
- **Margin Trading**: Financing and securities lending data, margin ratios, and exchange-specific summaries (SSE, SZSE).
- **Restricted Share Releases**: Lock-up expirations, unlock schedules, and shareholder participation.
- **Corporate Actions**: IPO details, additional issuances, rights issues, and announcements.
- **Dividend Distributions**: Cash dividends, stock dividends, distribution history for CN, HK, and US markets.
- **Market Evaluations**: Stock comments, comprehensive scores, and institutional participation.
- **Industry Comparisons**: Peer analysis, growth metrics, valuation comparisons.

For real-time stock quotes and historical price data, see [Real-time Market Quotes](#4.1.1) and [Historical Price Data](#4.1.2). For financial statement data, see [Financial Statements and Fundamentals](#4.1.3).

## System Architecture

The company information and special events subsystem integrates data from multiple primary sources: Eastmoney (东方财富), Sina Finance (新浪财经), Xueqiu (雪球), CNINFO (巨潮资讯), and the Shanghai/Shenzhen Stock Exchanges (上交所/深交所).

### Data Source Integration

```mermaid
graph TB
    subgraph "User Access Layer"
        USER["User Application"]
    end
    
    subgraph "Company Information Functions"
        EM_INFO["stock_individual_info_em()"]
        XQ_INFO_CN["stock_individual_basic_info_xq()"]
        XQ_INFO_US["stock_individual_basic_info_us_xq()"]
        XQ_INFO_HK["stock_individual_basic_info_hk_xq()"]
    end
    
    subgraph "Corporate Events & Dividends"
        CNINFO_DIV["stock_dividend_cninfo()"]
        EM_NOTICE["stock_notice_report()"]
    end
    
    subgraph "Margin & Restricted Functions"
        MARGIN_SZ["stock_margin_szse()"]
        GPZY_EM["stock_gpzy_profile_em()"]
    end
    
    subgraph "External Data Sources"
        EM["Eastmoney API<br/>datacenter-web.eastmoney.com"]
        XQ["Xueqiu API<br/>stock.xueqiu.com"]
        SZSE["Shenzhen Stock Exchange<br/>szse.cn"]
        CNINFO["CNINFO API<br/>webapi.cninfo.com.cn"]
    end
    
    USER --> XQ_INFO_CN
    USER --> CNINFO_DIV
    USER --> MARGIN_SZ
    USER --> EM_NOTICE
    
    XQ_INFO_CN --> XQ
    CNINFO_DIV --> CNINFO
    MARGIN_SZ --> SZSE
    EM_NOTICE --> EM
    EM_INFO --> EM
    GPZY_EM --> EM
```

**Sources:** [akshare/stock/quote/stock_basic_info_xq.py:19-140](), [akshare/stock/quote/stock_info_em.py:14-64]()

### Function-to-Data Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        F1["stock_individual_basic_info_xq"]
        F2["stock_individual_info_em"]
        F3["stock_notice_report"]
        F4["stock_gpzy_profile_em"]
    end
    
    subgraph "Natural Language Space"
        D1["Company Profile<br/>(Management, Business Scope)"]
        D2["Stock Basic Info<br/>(Industry, Total Shares, Market Cap)"]
        D3["Corporate Notices<br/>(Financial Reports, Risk)"]
        D4["Equity Pledge Profile<br/>(Pledge Ratio, Market Cap)"]
    end
    
    F1 --- D1
    F2 --- D2
    F3 --- D3
    F4 --- D4
```

**Sources:** [akshare/stock/quote/stock_basic_info_xq.py:82-140](), [akshare/stock/quote/stock_info_em.py:14-64]()

## Company Basic Information

### Xueqiu Source (Global)

Xueqiu provides comprehensive profiles including organizational details, business scope, and management information across multiple exchanges.

**Functions:**
- `stock_individual_basic_info_xq(symbol, token=None)`: A-Shares [akshare/stock/quote/stock_basic_info_xq.py:82-99]()
- `stock_individual_basic_info_us_xq(symbol, token=None)`: US Stocks [akshare/stock/quote/stock_basic_info_xq.py:102-120]()
- `stock_individual_basic_info_hk_xq(symbol, token=None)`: HK Stocks [akshare/stock/quote/stock_basic_info_xq.py:122-140]()

**Authentication:** Uses the `xq_a_token` constant from `akshare.stock.cons`. The token is injected into the request cookie [akshare/stock/quote/stock_basic_info_xq.py:36-41]().

**Returns:** A DataFrame with `item` and `value` columns [akshare/stock/quote/stock_basic_info_xq.py:65-79]().

### Eastmoney Source

**Function:**
- `stock_individual_info_em(symbol)`: Retrieves individual stock basic metrics including industry, total shares, float shares, and listing date from Eastmoney `push2.eastmoney.com/api/qt/stock/get` [akshare/stock/quote/stock_info_em.py:14-37]().

**Sources:** [akshare/stock/quote/stock_info_em.py:1-64](), [akshare/stock/quote/stock_basic_info_xq.py:1-156]()

## Corporate Actions and Notices

### Corporate Notices

The notice report functions retrieve announcements categorized by type (e.g., Financial Reports, Risk Warnings) from data centers.

**Report Types Supported:**
- Major events, financial reports, financing announcements, risk warnings, asset restructuring, information changes, shareholding changes.

### Dividend Distributions

Comprehensive dividend records and bonus distributions are fetched via specialized interfaces such as `fund_fh_em` for funds [akshare/fund/fund_fh_em.py:18-109]() and dedicated CNINFO/Eastmoney equity endpoints.

**Sources:** [akshare/fund/fund_fh_em.py:1-110]()

## Margin Trading and Equity Pledges

### Regulatory Enforcement and Disclosures

Detailed regulatory actions and administrative penalties (such as those from the NFRA / CBIRC) track special governance events and disciplinary actions against corporate and financial entities [akshare/bank/bank_cbirc_2020.py:114-187]().

**Functions:**
- `bank_fjcf_table_detail(page, item, begin)`: Retrieves regulatory enforcement details and public disclosure tables [akshare/bank/bank_cbirc_2020.py:114-187]().

**Sources:** [akshare/bank/bank_cbirc_2020.py:23-189]()

## Data Processing Standards

Functions in this module follow a standardized transformation pipeline:

1.  **Request Construction**: Dynamic parameter mapping and URL formatting for endpoint queries.
2.  **Pagination**: Automated page looping using `total_page` calculations or `tqdm` progress bars [akshare/fund/fund_fh_em.py:65-74](), [akshare/bank/bank_cbirc_2020.py:101-108]().
3.  **Type Conversion**:
    - Dates: Converted via `pd.to_datetime(...).dt.date` [akshare/fund/fund_fh_em.py:105-107]().
    - Numeric: Safely coercing string metrics with `pd.to_numeric` [akshare/fund/fund_fh_em.py:108]().

**Sources:** [akshare/fund/fund_fh_em.py:45-109](), [akshare/bank/bank_cbirc_2020.py:91-187]()

---

# Page: Futures and Commodities

# Futures and Commodities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_daily_bar.py](akshare/futures/futures_daily_bar.py)
- [akshare/futures/requests_fun.py](akshare/futures/requests_fun.py)
- [akshare/futures/symbol_var.py](akshare/futures/symbol_var.py)
- [akshare/research/research_fred_md.py](akshare/research/research_fred_md.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)
- [tests/test_http_retry.py](tests/test_http_retry.py)

</details>



AKShare provides comprehensive futures data from six Chinese futures exchanges, covering financial futures, commodity futures, and energy futures. This module enables retrieval of daily price data, warehouse receipts, position rankings, contract specifications, and inventory data.

The six exchanges are:
- **CFFEX** (中国金融期货交易所) - Financial futures (stock indices, treasury bonds) [docs/data/futures/futures.md:11]()
- **SHFE** (上海期货交易所) - Metals and energy (copper, aluminum, gold, silver, etc.) [docs/data/futures/futures.md:12]()
- **INE** (上海国际能源交易中心) - International energy products (crude oil, 20# rubber) [docs/data/futures/futures.md:13]()
- **CZCE** (郑州商品交易所) - Agricultural commodities (cotton, sugar, PTA) [docs/data/futures/futures.md:14]()
- **DCE** (大连商品交易所) - Agricultural and industrial commodities (soybeans, iron ore, plastics) [docs/data/futures/futures.md:15]()
- **GFEX** (广州期货交易所) - Green economy products (industrial silicon, lithium carbonate) [docs/data/futures/futures.md:16]()

## Futures Data Architecture

The futures system retrieves data from official exchanges, processes it through exchange-specific handlers, and returns standardized pandas DataFrames. Each exchange has unique data formats and API structures requiring custom handling.

```mermaid
graph TB
    subgraph "Six Chinese Futures Exchanges"
        CFFEX["CFFEX 中国金融期货"]
        SHFE["SHFE 上海期货"]
        DCE["DCE 大连商品"]
        CZCE["CZCE 郑州商品"]
        INE["INE 上海能源"]
        GFEX["GFEX 广州期货"]
    end
    
    subgraph "Futures Data Retrieval Layer"
        DAILY["Daily Bar Data<br/>futures_daily_bar.py<br/>get_cffex_daily<br/>get_gfex_daily"]
        
        RECEIPT["Warehouse Receipts<br/>receipt.py<br/>get_dce_receipt<br/>get_shfe_receipt_1<br/>get_shfe_receipt_2"]
        
        SETTLE["Settlement Params<br/>futures_settle.py<br/>futures_settle_cffex<br/>futures_settle_czce"]
        
        FEES["Fees & Commission<br/>futures_comm_js.py<br/>futures_comm_js"]
    end
    
    subgraph "Configuration & Utilities"
        CONS["cons.py<br/>market_exchange_symbols<br/>hq_sina_spot_headers"]
        
        SYMBOL["symbol_var.py<br/>chinese_to_english<br/>symbol_varieties<br/>symbol_market"]
    end
    
    subgraph "Orchestration Layer"
        SETTLE_NORM["_normalize_settle_columns<br/>Standardizes settlement fields"]
        
        RECEIPT_ORCH["get_shfe_receipt<br/>Handles historical formats"]
    end
    
    CFFEX --> DAILY
    SHFE --> RECEIPT
    DCE --> RECEIPT
    CZCE --> SETTLE
    GFEX --> SETTLE
    
    SETTLE --> SETTLE_NORM
    RECEIPT --> RECEIPT_ORCH
    
    CONS -.provides config.-> DAILY
    CONS -.provides config.-> RECEIPT
    CONS -.provides config.-> SETTLE
    
    SYMBOL -.provides mapping.-> RECEIPT
    
    SETTLE_NORM --> OUTPUT["Standardized DataFrame"]
    RECEIPT_ORCH --> OUTPUT
    DAILY --> OUTPUT
    FEES --> OUTPUT
```

Sources: [akshare/futures/futures_daily_bar.py:1-20](), [akshare/futures/receipt.py:1-22](), [akshare/futures/futures_settle.py:1-56](), [akshare/futures/cons.py:177-240]()

## Exchange Information and Product Categories

The six Chinese futures exchanges each use unique contract suffix codes and product groupings. The `market_exchange_symbols` dictionary in `cons.py` maps exchange codes to their traded varieties [akshare/futures/cons.py:177-240]().

```mermaid
graph LR
    subgraph CFFEX["CFFEX"]
        CFFEX_P["IF, IC, IM, IH, T, TF, TS, TL"]
    end
    
    subgraph SHFE["SHFE"]
        SHFE_P["CU, AL, ZN, PB, NI, SN, AU, AG, RB, WR, HC, FU, BU, RU, etc."]
    end
    
    subgraph DCE["DCE"]
        DCE_P["A, B, M, Y, P, C, CS, JD, L, V, PP, J, JM, I, EG, EB, PG, LH, LG"]
    end
    
    subgraph CZCE["CZCE"]
        CZCE_P["CF, SR, TA, MA, FG, RM, OI, ZC, CY, AP, UR, CJ, SA, PF, PX, SH"]
    end
    
    subgraph GFEX["GFEX"]
        GFEX_P["SI, LC"]
    end
```

Sources: [akshare/futures/cons.py:177-240]()

## Daily Bar Data {#3.2.1}

Explain retrieval of OHLCV data, settlement prices, and trading volumes from SHFE, DCE, CZCE, CFFEX, INE, and GFEX. Each exchange module handles distinct payload formats such as ZIP archives containing CSV/TXT data or structured JSON POST requests [akshare/futures/futures_daily_bar.py:1-20](). 

For details, see [Daily Bar Data](#3.2.1).

Sources: [akshare/futures/futures_daily_bar.py:1-20]()

## Warehouse Receipts {#3.2.2}

Document retrieval of inventory and warehouse receipt data from exchange warehouses, which is essential for understanding physical delivery constraints and supply dynamics across commodity markets [akshare/futures/receipt.py:1-22](). 

For details, see [Warehouse Receipts](#3.2.2).

Sources: [akshare/futures/receipt.py:1-22]()

## Position Rankings and Member Data {#3.2.3}

Explain how to retrieve position rankings, member holdings, and Commitment of Traders (COT) data for market sentiment analysis and concentration tracking across major futures brokers.

For details, see [Position Rankings and Member Data](#3.2.3).

Sources: [akshare/futures/futures_settle.py:1-56]()

## Contract Specifications and Trading Rules {#3.2.4}

Document access to contract details, trading hours, margin requirements, commission rates, and continuous contract or roll yield definitions [akshare/futures/futures_settle.py:1-56](). 

For details, see [Contract Specifications and Trading Rules](#3.2.4).

Sources: [akshare/futures/futures_settle.py:1-56]()

## Inventory and Spot Prices {#3.2.5}

Explain retrieval of spot-futures basis data, inventory levels from multiple warehouse sources, commodity indices, and foreign futures quotes utilizing centralized symbol mappings [akshare/futures/cons.py:15-96](). 

For details, see [Inventory and Spot Prices](#3.2.5).

Sources: [akshare/futures/cons.py:15-96]()

---

# Page: Daily Bar Data

# Daily Bar Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_rank_em.py](akshare/fund/fund_rank_em.py)
- [akshare/futures/futures_daily_bar.py](akshare/futures/futures_daily_bar.py)
- [akshare/futures/futures_index_sina.py](akshare/futures/futures_index_sina.py)
- [akshare/futures/futures_settle.py](akshare/futures/futures_settle.py)
- [akshare/futures/futures_zh_sina.py](akshare/futures/futures_zh_sina.py)
- [akshare/futures/requests_fun.py](akshare/futures/requests_fun.py)
- [akshare/futures/symbol_var.py](akshare/futures/symbol_var.py)
- [akshare/research/research_fred_md.py](akshare/research/research_fred_md.py)
- [akshare/stock/board/stock_board_concept_ths.py](akshare/stock/board/stock_board_concept_ths.py)
- [akshare/stock/board/stock_board_industry_ths.py](akshare/stock/board/stock_board_industry_ths.py)
- [akshare/stock/quote/stock_zh_ah_tx.py](akshare/stock/quote/stock_zh_ah_tx.py)
- [tests/test_http_retry.py](tests/test_http_retry.py)

</details>



## Purpose and Scope

This document describes the daily bar data retrieval system for Chinese futures contracts. Daily bar data includes open, high, low, close (OHLC) prices, volume, open interest, turnover, and settlement prices for futures contracts across six Chinese exchanges: SHFE, DCE, CZCE, CFFEX, INE, and GFEX. This data forms the foundation for quantitative analysis, backtesting, and trading strategy development in the futures market.

For warehouse receipt data, see [Warehouse Receipts](#4.2.2). For member position rankings, see [Position Rankings and Member Data](#4.2.3). For contract specifications, see [Contract Specifications and Trading Rules](#4.2.4).

Sources: [akshare/futures/futures_daily_bar.py:1-6]()

## System Overview

The daily bar data system provides a unified interface to retrieve OHLC data from six Chinese futures exchanges, each with distinct data formats, URL structures, and historical data availability. The system abstracts these differences behind exchange-specific retrieval functions and a central orchestrator.

### Natural Language to Code Entity Space Mapping

The following diagram maps exchange concepts to specific implementation functions and data structures.

```mermaid
graph TB
    subgraph "Exchanges (Natural Language Space)"
        EX_CFFEX["China Financial Futures Exchange<br/>(CFFEX)"]
        EX_SHFE["Shanghai Futures Exchange<br/>(SHFE)"]
        EX_DCE["Dalian Commodity Exchange<br/>(DCE)"]
        EX_CZCE["Zhengzhou Commodity Exchange<br/>(CZCE)"]
        EX_INE["Shanghai International Energy Exchange<br/>(INE)"]
        EX_GFEX["Guangzhou Futures Exchange<br/>(GFEX)"]
    end
    
    subgraph "Retrieval Entities (Code Entity Space)"
        FN_CFFEX["get_cffex_daily()"]
        FN_SHFE["get_shfe_daily()"]
        FN_DCE["get_dce_daily()"]
        FN_CZCE["get_czce_daily()"]
        FN_INE["get_ine_daily()"]
        FN_GFEX["get_gfex_daily()"]
    end

    subgraph "Configuration Entities"
        CFG_CONS["akshare/futures/cons.py"]
        CFG_MAP["market_exchange_symbols"]
        CFG_SETTLE["SETTLE_OUTPUT_COLUMNS"]
    end

    EX_CFFEX --> FN_CFFEX
    EX_SHFE --> FN_SHFE
    EX_DCE --> FN_DCE
    EX_CZCE --> FN_CZCE
    EX_INE --> FN_INE
    EX_GFEX --> FN_GFEX

    FN_CFFEX -.uses.-> CFG_CONS
    FN_SHFE -.uses.-> CFG_CONS
    FN_DCE -.uses.-> CFG_CONS
    FN_CZCE -.uses.-> CFG_CONS
    FN_INE -.uses.-> CFG_CONS
    FN_GFEX -.uses.-> CFG_CONS
    
    CFG_MAP -.defines.-> EX_CFFEX
    CFG_MAP -.defines.-> EX_DCE
    CFG_MAP -.defines.-> EX_CZCE
```

Sources: [akshare/futures/futures_daily_bar.py:1-779](), [akshare/futures/symbol_var.py:10-36]()

## Exchange-Specific Retrieval Functions

### CFFEX - China Financial Futures Exchange
**Function:** `get_cffex_daily(date: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:110]()

CFFEX provides data via monthly ZIP archives containing daily CSV files.
*   **Source URL:** `http://www.cffex.com.cn/sj/historysj/{date[:-2]}/zip/{date[:-2]}.zip` [akshare/futures/futures_daily_bar.py:123]().
*   **Variety Extraction:** Uses regex `[a-zA-Z_]+` to extract variety from contract codes [akshare/futures/futures_daily_bar.py:144]().
*   **Filters:** Removes subtotal rows and option contracts (IO, MO, HO) [akshare/futures/futures_daily_bar.py:136-140]().

Sources: [akshare/futures/futures_daily_bar.py:110-198]()

### CZCE - Zhengzhou Commodity Exchange
**Function:** `_futures_daily_czce(date: str, dataset: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:26]()

CZCE handles data in multiple historical formats (pipe-separated or comma-separated TXT).
*   **Source URL:** `http://www.czce.com.cn/cn/exchange/{dataset}.zip` [akshare/futures/futures_daily_bar.py:39]().
*   **Encoding:** Decodes data using `gb2312` [akshare/futures/futures_daily_bar.py:43]().

Sources: [akshare/futures/futures_daily_bar.py:26-107]()

### GFEX - Guangzhou Futures Exchange
**Function:** `get_gfex_daily(date: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:201]()

GFEX provides green economy futures (Industrial Silicon, Lithium Carbonate).
*   **Source URL:** `http://www.gfex.com.cn/u/interfacesWebTiDayQuotes/loadList` [akshare/futures/futures_daily_bar.py:215]().

Sources: [akshare/futures/futures_daily_bar.py:201-220]()

## Data Transformation Pipeline

The following diagram illustrates the data flow from raw exchange responses to standardized DataFrames.

```mermaid
graph LR
    subgraph "Source Data"
        RAW_JSON["JSON Response<br/>(SHFE, DCE, GFEX, INE)"]
        RAW_ZIP["ZIP Archive<br/>(CFFEX, CZCE Legacy)"]
        RAW_TXT["TXT/CSV File<br/>(CZCE, CFFEX)"]
    end

    subgraph "Processing Logic"
        EXTRACT["akshare/futures/futures_daily_bar.py<br/>Parsing Logic"]
        VAR_MAP["akshare/futures/symbol_var.py<br/>Variety Mapping"]
        STD_COL["akshare/futures/futures_settle.py<br/>SETTLE_OUTPUT_COLUMNS"]
    end

    subgraph "Standard Output"
        DF_FINAL["Standardized DataFrame<br/>symbol, date, open, high,<br/>low, close, volume, settle..."]
    end

    RAW_JSON --> EXTRACT
    RAW_ZIP --> EXTRACT
    RAW_TXT --> EXTRACT
    
    EXTRACT --> VAR_MAP
    VAR_MAP --> STD_COL
    STD_COL --> DF_FINAL
```

Sources: [akshare/futures/futures_daily_bar.py:1-779](), [akshare/futures/symbol_var.py:13-22](), [akshare/futures/futures_settle.py:36-57]()

## Data Standardization

All daily bar data is transformed into a consistent schema regardless of the source exchange.

| Column | Description | Type |
| :--- | :--- | :--- |
| `symbol` | Full contract code (e.g., "rb2405") | object |
| `date` | Trading date (YYYYMMDD) | object |
| `open` | Opening price | float64 |
| `high` | Highest price | float64 |
| `low` | Lowest price | float64 |
| `close` | Closing price | float64 |
| `volume` | Trading volume (lots) | float64 |
| `open_interest` | Open interest | float64 |
| `turnover` | Trading amount (RMB) | float64 |
| `settle` | Settlement price | float64 |
| `pre_settle` | Previous day settlement price | float64 |
| `variety` | Commodity variety code (e.g., "RB") | object |

Sources: [akshare/futures/futures_daily_bar.py:67-103](), [akshare/futures/futures_settle.py:36-57]()

## Settlement and Commission Parameters

In addition to OHLCV data, AKShare provides settlement parameters including margin ratios and transaction fees.

### futures_settle_cffex()
Retrieves CFFEX settlement parameters (margin ratios and fees) [akshare/futures/futures_settle.py:176]().
*   **Source URL:** `http://www.cffex.com.cn/sj/jscs/{date[:4]}{date[4:6]}/{date[6:8]}/{date}_1.csv` [akshare/futures/futures_settle.py:187]().

Sources: [akshare/futures/futures_settle.py:176-218]()

## Utility and Mapping Logic

### Variety Extraction
The function `symbol_varieties` in `akshare/futures/symbol_var.py` uses regex to strip numeric delivery months from contract codes to identify the underlying commodity [akshare/futures/symbol_var.py:13-22]().

### Market Mapping
The function `symbol_market` maps a commodity variety (e.g., "SC") to its respective exchange (e.g., "ine") using the `market_exchange_symbols` configuration in `cons.py` [akshare/futures/symbol_var.py:25-36]().

Sources: [akshare/futures/symbol_var.py:13-36]()

---

# Page: Warehouse Receipts

# Warehouse Receipts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_comm_qihuo.py](akshare/futures/futures_comm_qihuo.py)
- [akshare/futures/futures_receipt.py](akshare/futures/futures_receipt.py)
- [akshare/futures/futures_to_spot.py](akshare/futures/futures_to_spot.py)
- [akshare/futures/futures_warehouse_receipt.py](akshare/futures/futures_warehouse_receipt.py)
- [akshare/index/index_yw.py](akshare/index/index_yw.py)
- [akshare/stock/issue/stock_finance_sina.py](akshare/stock/issue/stock_finance_sina.py)
- [akshare/stock/quote/stock_us_sina.py](akshare/stock/quote/stock_us_sina.py)
- [akshare/stock/quote/stock_zh_kcb_sina.py](akshare/stock/quote/stock_zh_kcb_sina.py)

</details>



## Purpose and Scope

This page documents the retrieval and processing of inventory and warehouse receipt data (`仓单日报`) from Chinese futures exchange warehouses. Warehouse receipts represent registered physical commodities stored in approved delivery warehouses, serving as a critical indicator for physical delivery supply, contract expiration pressure, and regional supply-demand balances.

Related sections: [Daily Bar Data](#3.2.1), [Position Rankings and Member Data](#3.2.3), [Contract Specifications and Trading Rules](#3.2.4).

**Sources:** [akshare/futures/futures_warehouse_receipt.py:1-14]()

---

## Warehouse Receipt Fundamentals

Warehouse receipts (`注册仓单`) are legal certificates issued by exchange-approved warehouses representing registered physical commodities. Exchanges publish daily reports containing:

- **Inventory Levels**: Total registered warehouse receipts and daily quantities by commodity variety and warehouse location.
- **Daily Changes (`增减`)**: Net daily inflows or outflows of registered inventory.
- **Regional Distribution**: Breakdown across designated delivery warehouses and locations (仓库/分库).

This data is essential for analyzing physical supply availability, tracking delivery pressures around contract expiration months, and monitoring seasonal accumulation or depletion cycles in industrial and agricultural commodities.

**Sources:** [akshare/futures/futures_receipt.py:1-10]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Exchanges"
        DCE["DCE<br/>get_dce_receipt()<br/>futures_warehouse_receipt_dce()"]
        SHFE["SHFE<br/>__futures_shfe_warehouse_receipt_html()<br/>get_shfe_receipt_1/2()"]
        CZCE["CZCE<br/>futures_warehouse_receipt_czce()"]
        GFEX["GFEX<br/>get_gfex_receipt()"]
    end

    subgraph "HTTP Layer"
        HTTP["akshare.utils.http<br/>http.get() / http.post()"]
    end

    subgraph "Data Parsing Pipeline"
        BS4["BeautifulSoup HTML Parser"]
        PD["pandas.read_excel() / pd.DataFrame"]
        JSON["r.json() Processing"]
    end

    subgraph "Output"
        DF["Standardized pandas.DataFrame"]
    end

    DCE --> HTTP
    SHFE --> HTTP
    CZCE --> HTTP
    GFEX --> HTTP

    HTTP --> BS4
    HTTP --> PD
    HTTP --> JSON

    BS4 --> DF
    PD --> DF
    JSON --> DF
```

**Diagram: Warehouse Receipt Retrieval Flow**

The system coordinates requests across multiple futures exchanges using centralized HTTP utilities and dedicated parsing pipelines based on the underlying response format (HTML, JSON, or Excel).

**Sources:** [akshare/futures/futures_warehouse_receipt.py:16-192](), [akshare/futures/futures_receipt.py:15-215]()

---

## Exchange-Specific Implementations

### Zhengzhou Commodity Exchange (CZCE)

CZCE warehouse receipt data is retrieved via Excel or binary spreadsheet files depending on the transaction date.

- **Function**: `futures_warehouse_receipt_czce(date)`
- **Location**: [akshare/futures/futures_warehouse_receipt.py:26-59]()
- **URL Pattern**: Uses `.xlsx` for dates after `20251101`, and `.xls` for earlier dates:
  `http://www.czce.com.cn/cn/DFSStaticFiles/Future/{date[:4]}/{date}/FutureDataWhsheet.xlsx` [akshare/futures/futures_warehouse_receipt.py:36-39]()
- **Implementation**: Downloads the spreadsheet via `http.get()`, parses it with `pd.read_excel(BytesIO(r.content))`, extracts commodity sections using regex pattern matching on column headers, and returns a dictionary mapping commodity codes to DataFrames [akshare/futures/futures_warehouse_receipt.py:44-59]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:26-59]()

### Dalian Commodity Exchange (DCE)

DCE provides warehouse receipt data via a JSON POST endpoint.

- **Function**: `futures_warehouse_receipt_dce(date)` [akshare/futures/futures_warehouse_receipt.py:62-109]()
- **URL**: `http://www.dce.com.cn/dcereport/publicweb/dailystat/wbillWeeklyQuotes` [akshare/futures/futures_warehouse_receipt.py:72]()
- **Payload**: `{"tradeDate": date, "varietyId": "all"}` [akshare/futures/futures_warehouse_receipt.py:73-76]()
- **Anti-Scraping & Error Handling**: Checks for status code `412` (Rsu /瑞数 anti-crawler protection challenge page) and raises an `APIError` if triggered [akshare/futures/futures_warehouse_receipt.py:78-83]().
- **Data Standardization**: Renames raw entity keys into standardized columns: `品种代码`, `品种名称`, `仓库/分库`, `可选提货地点/分库-数量`, `昨日仓单量（手）`, `今日仓单量（手）`, `增减（手）` [akshare/futures/futures_warehouse_receipt.py:86-108]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:62-109]()

### Shanghai Futures Exchange (SHFE)

SHFE warehouse receipt extraction handles HTML-based layout structures and dynamic table schemas.

- **Function**: `__futures_shfe_warehouse_receipt_html(date, headers)` [akshare/futures/futures_warehouse_receipt.py:112-192]()
- **URL Pattern**: `https://www.shfe.com.cn/data/tradedata/future/stockdata/dailystock_{date}/ZH/all.html` [akshare/futures/futures_warehouse_receipt.py:127]()
- **Parsing Logic**: Utilizes `BeautifulSoup` to locate data tables, maps table headers using `column_map`, handles HTML `rowspan` and `colspan` attributes to reconstruct merged cells, and categorizes row status (`ROWSTATUS` as `"0"` for warehouses, `"1"` for subtotals, `"2"` for totals) [akshare/futures/futures_warehouse_receipt.py:131-192]().

**Sources:** [akshare/futures/futures_warehouse_receipt.py:112-192]()

---

## Historical Data Integration

```mermaid
graph TD
    subgraph "Dispatcher"
        GET_RECEIPT["get_receipt() / get_dce_receipt() / get_shfe_receipt_2()"]
    end

    subgraph "Legacy Handlers"
        SHFE_1["get_shfe_receipt_1()<br/>HTML format (2008-2014)"]
        SHFE_2["get_shfe_receipt_2()<br/>JSON format (2014-present)"]
    end

    subgraph "Mappings"
        CHINESE_TO_ENGLISH["chinese_to_english()<br/>symbol_var.py"]
    end

    GET_RECEIPT --> SHFE_1
    GET_RECEIPT --> SHFE_2
    SHFE_1 --> CHINESE_TO_ENGLISH
    SHFE_2 --> CHINESE_TO_ENGLISH
```

**Diagram: Historical Data Dispatch and Mapping Architecture**

Historical warehouse receipt functions (`get_shfe_receipt_1`, `get_shfe_receipt_2`) manage format transitions across exchange updates, integrating `chinese_to_english()` to normalize variety keys into standard ticker symbols.

**Sources:** [akshare/futures/futures_receipt.py:37-215](), [akshare/futures/symbol_var.py:48-345]()

---

# Page: Position Rankings and Member Data

# Position Rankings and Member Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_news_cctv.py](akshare/alternative/alternative_news_cctv.py)
- [akshare/futures/futures_cot.py](akshare/futures/futures_cot.py)
- [akshare/stock/research/stock_news_stock.py](akshare/stock/research/stock_news_stock.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)
- [tests/test_news_cctv.py](tests/test_news_cctv.py)

</details>



## Purpose and Scope

This page documents the position rankings and member data retrieval system in AKShare's futures module, implemented primarily in `akshare/futures/cot.py`. Position rankings (持仓排名) are daily reports published by Chinese futures exchanges showing the trading volume and open interest holdings of the top 20 member firms for each contract or commodity variety. This data is critical for understanding market structure, institutional positioning, and market sentiment.

For futures price data, see [Daily Bar Data](#3.2.1). For warehouse receipt data, see [Warehouse Receipts](#3.2.2).

Sources: `[akshare/futures/cot.py:1-25]()`, `[docs/data/futures/futures.md:1-17]()`

## Overview

Member position rankings provide transparency into futures market activity by disclosing trading volume rankings, long position rankings, and short position rankings. Each of the six Chinese futures exchanges publishes this data daily around 16:30 after market close. AKShare aggregates these rankings to show cumulative positions for the top 5, 10, 15, and 20 members.

**Standard Column Schema**: The module defines `rank_columns` at `[akshare/futures/cot.py:34-44]()` with nine standard fields used across all exchanges:

| Column | Description |
|--------|-------------|
| `vol_party_name` | Member name in volume ranking |
| `vol` | Trading volume |
| `vol_chg` | Volume change from previous day |
| `long_party_name` | Member name in long position ranking |
| `long_open_interest` | Long open interest (contracts held) |
| `long_open_interest_chg` | Long position change |
| `short_party_name` | Member name in short position ranking |
| `short_open_interest` | Short open interest |
| `short_open_interest_chg` | Short position change |

The `intColumns` list at `[akshare/futures/cot.py:45-52]()` specifies which columns should be converted to integer type during processing.

Title: "Position Ranking System Architecture"
```mermaid
graph TB
    subgraph "SixFuturesExchanges"
        CFFEX["CFFEX<br/>Financial Futures"]
        SHFE["SHFE<br/>Metals and Energy"]
        DCE["DCE<br/>Agricultural"]
        CZCE["CZCE<br/>Agricultural"]
        INE["INE<br/>Energy"]
        GFEX["GFEX<br/>Green Economy"]
    end
    
    subgraph "ExchangeSpecificRetrievers"
        SHFE_FUNC["get_shfe_rank_table()<br/>SHFE Member Rankings"]
        CZCE_FUNC["get_rank_table_czce()<br/>CZCE Member Rankings"]
        DCE_FUNC["futures_dce_position_rank()<br/>DCE Member Rankings"]
        CFFEX_FUNC["get_cffex_rank_table()<br/>CFFEX Member Rankings"]
        GFEX_FUNC["futures_gfex_position_rank()<br/>GFEX Member Rankings"]
    end
    
    subgraph "AggregationLayer"
        GET_RANK["get_rank_sum()<br/>Single Date Aggregator"]
        GET_RANK_DAILY["get_rank_sum_daily()<br/>Date Range Aggregator"]
    end
    
    subgraph "OutputSchema"
        OUTPUT["StandardizedDataFrame<br/>symbol, variety, date<br/>vol_top5/10/15/20<br/>long_open_interest_top5/10/15/20<br/>short_open_interest_top5/10/15/20"]
    end
    
    SHFE --> SHFE_FUNC
    DCE --> DCE_FUNC
    CZCE --> CZCE_FUNC
    CFFEX --> CFFEX_FUNC
    GFEX --> GFEX_FUNC
    INE --> SHFE_FUNC
    
    SHFE_FUNC --> GET_RANK
    DCE_FUNC --> GET_RANK
    CZCE_FUNC --> GET_RANK
    CFFEX_FUNC --> GET_RANK
    GFEX_FUNC --> GET_RANK
    
    GET_RANK --> GET_RANK_DAILY
    GET_RANK --> OUTPUT
    GET_RANK_DAILY --> OUTPUT
```

Sources: `[akshare/futures/cot.py:34-53]()`, `[docs/data/futures/futures.md:7-17]()`

## Main Interface Functions

### get_rank_sum_daily

The primary function defined at `[akshare/futures/cot.py:55-105]()` for retrieving position rankings over a date range.

**Function Signature**: `get_rank_sum_daily(start_day, end_day, vars_list)`

**Parameters**:
- `start_day`: Start date (format: `YYYYMMDD` or `YYYY-MM-DD`)
- `end_day`: End date (format: `YYYYMMDD` or `YYYY-MM-DD`)
- `vars_list`: List of commodity symbols (e.g., `['RB', 'AL']`), defaults to all commodities

**Returns**: `pandas.DataFrame` with aggregated top 5/10/15/20 member positions.

Title: "get_rank_sum_daily Control Flow"
```mermaid
graph LR
    subgraph "get_rank_sum_dailyFlow"
        START["start_day, end_day, vars_list"]
        CONVERT["cons.convert_date()"]
        LOOP["WhileLoop<br/>start_day <= end_day"]
        CHECK["CheckTradingCalendar<br/>calendar list"]
        FETCH["get_rank_sum()"]
        CONCAT["pd.concat()"]
        INCREMENT["start_day += 1 day"]
        RETURN["Return DataFrame"]
        
        START --> CONVERT
        CONVERT --> LOOP
        LOOP --> CHECK
        CHECK -->|TradingDay| FETCH
        CHECK -->|NonTradingDay| INCREMENT
        FETCH --> CONCAT
        CONCAT --> INCREMENT
        INCREMENT --> LOOP
        LOOP -->|Done| RETURN
    end
```

Sources: `[akshare/futures/cot.py:55-105]()`

### get_rank_sum

Retrieves position rankings for a single trading date, aggregating across exchanges as implemented at `[akshare/futures/cot.py:108-273]()`.

**Internal Process**:
1. Splits `vars_list` by exchange using `cons.market_exchange_symbols` `[akshare/futures/cot.py:134-138]()`.
2. Calls exchange-specific functions based on commodity assignments `[akshare/futures/cot.py:140-164]()`.
3. Aggregates individual contract rankings into variety-level summaries `[akshare/futures/cot.py:167-184]()`.
4. Computes top 5/10/15/20 cumulative positions.

Sources: `[akshare/futures/cot.py:108-273]()`

## Exchange-Specific Implementations

### Shanghai Futures Exchange (SHFE)

**Function**: `get_shfe_rank_table(date, vars_list)` defined at `[akshare/futures/cot.py:275-362]()`.

**Data Source**: `https://www.shfe.com.cn/`  
**Update Time**: Daily at 16:30

**Implementation Details**:
- Fetches JSON data from SHFE API endpoints.
- Returns a dictionary keyed by contract symbol.
- Uses `symbol_varieties()` to extract commodity types `[akshare/futures/cot.py:341]()`.

Title: "SHFE Data Extraction Pipeline"
```mermaid
graph TB
    subgraph "get_shfe_rank_tableImplementation"
        INPUT["date, vars_list"]
        VALIDATE["ValidateDate<br/>>= 20020107"]
        URL["BuildURL<br/>SHFE API Endpoint"]
        REQUEST["requests_link()"]
        PARSE["json.loads()"]
        DF["pd.DataFrame()"]
        RENAME["RenameColumns<br/>CJ1 -> vol"]
        FILTER["FilterVarieties"]
        DICT["BuildDict<br/>Key: symbol"]
        
        INPUT --> VALIDATE
        VALIDATE --> URL
        URL --> REQUEST
        REQUEST --> PARSE
        PARSE --> DF
        DF --> RENAME
        RENAME --> FILTER
        FILTER --> DICT
    end
```

Sources: `[akshare/futures/cot.py:275-362]()`

### Zhengzhou Commodity Exchange (CZCE)

**Function**: `get_rank_table_czce(date)` defined at `[akshare/futures/cot.py:408-512]()`.

**Implementation Challenges**:
- Format parsing for text or Excel files depending on historical dates `[akshare/futures/cot.py:441-450]()`.
- Variety sections separated by subtotal rows requiring regex symbol extraction `[akshare/futures/cot.py:483-487]()`.
- Numeric values contain comma separators which are cleaned via custom transformations `[akshare/futures/cot.py:175-184]()`.

Sources: `[akshare/futures/cot.py:175-184]()`, `[akshare/futures/cot.py:408-512]()`

### Dalian Commodity Exchange (DCE)

**Function**: `futures_dce_position_rank(date, vars_list)` defined at `[akshare/futures/cot.py:515-713]()`.

**Implementation Approach**:
- For each variety, fetches contract lists using `_get_dce_contract_list()` `[akshare/futures/cot.py:515-579]()`.
- Retrieves position rankings per contract via HTML table scraping or Excel parsing `[akshare/futures/cot.py:614-633]()`.

Sources: `[akshare/futures/cot.py:515-713]()`

### China Financial Futures Exchange (CFFEX)

**Function**: `get_cffex_rank_table(date, vars_list)` defined at `[akshare/futures/cot.py:716-881]()`.

**Parsing Strategy**:
- Downloads CSV files `[akshare/futures/cot.py:756-758]()`.
- Detects format markers and parses tables with GBK encoding `[akshare/futures/cot.py:766-778]()`.

Sources: `[akshare/futures/cot.py:716-881]()`

### Guangzhou Futures Exchange (GFEX)

**Function**: `futures_gfex_position_rank(date, vars_list)` defined at `[akshare/futures/cot.py:1034-1138]()`.

**Implementation**:
- Integrates with modern JSON REST API endpoints via POST requests `[akshare/futures/cot.py:1086-1095]()`.

Sources: `[akshare/futures/cot.py:1034-1138]()`

## Data Schema and Aggregation

### Aggregation Process

The `get_rank_sum()` function performs cumulative summation for Top 5, 10, 15, and 20 members across trading volume and open interest metrics.

Title: "Position Aggregation Logic"
```mermaid
graph TB
    subgraph "PositionAggregationAlgorithm"
        RAW["RawExchangeDict"]
        LOOP["ForEverySymbol"]
        FILTER_TOP5["FilterRank <= 5"]
        SUM_TOP5["SumMetricsTop5"]
        FILTER_TOP10["FilterRank <= 10"]
        SUM_TOP10["SumMetricsTop10"]
        FILTER_TOP15["FilterRank <= 15"]
        SUM_TOP15["SumMetricsTop15"]
        FILTER_TOP20["FilterRank <= 20"]
        SUM_TOP20["SumMetricsTop20"]
        COMBINE["CreateAggregatedRecord"]
        CONCAT["pd.concat()"]
        
        RAW --> LOOP
        LOOP --> FILTER_TOP5
        FILTER_TOP5 --> SUM_TOP5
        SUM_TOP5 --> FILTER_TOP10
        FILTER_TOP10 --> SUM_TOP10
        SUM_TOP10 --> FILTER_TOP15
        FILTER_TOP15 --> SUM_TOP15
        SUM_TOP15 --> FILTER_TOP20
        FILTER_TOP20 --> SUM_TOP20
        SUM_TOP20 --> COMBINE
        COMBINE --> CONCAT
    end
```

Sources: `[akshare/futures/cot.py:186-271]()`

## Data Availability Summary

| Exchange | Function | Data Start Date | Update Time | Notes |
|----------|----------|-----------------|-------------|-------|
| SHFE | `get_shfe_rank_table()` | 2002-01-07 | 16:30 | Contract-level `[akshare/futures/cot.py:305]()` |
| CZCE | `get_rank_table_czce()` | 2015-10-08 | 16:30 | Both contract and variety `[akshare/futures/cot.py:437]()` |
| DCE | `futures_dce_position_rank()` | 2006-01-04 | 16:30 | Contract-level `[akshare/futures/cot.py:596]()` |
| CFFEX | `get_cffex_rank_table()` | 2010-04-16 | 16:30 | Both contract and variety `[akshare/futures/cot.py:734]()` |
| GFEX | `futures_gfex_position_rank()` | 2022-12-22 | 16:30 | Contract-level `[akshare/futures/cot.py:1052]()` |

Sources: `[akshare/futures/cot.py:275-1138]()`

---

# Page: Contract Specifications and Trading Rules

# Contract Specifications and Trading Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_forbes_500.py](akshare/alternative/alternative_fortune_forbes_500.py)
- [akshare/alternative/alternative_sunrise_tad.py](akshare/alternative/alternative_sunrise_tad.py)
- [akshare/energy/energy_carbon.py](akshare/energy/energy_carbon.py)
- [akshare/fund/fund_amac.py](akshare/fund/fund_amac.py)
- [akshare/futures/futures_comm_ctp.py](akshare/futures/futures_comm_ctp.py)
- [akshare/futures/futures_comm_js.py](akshare/futures/futures_comm_js.py)
- [akshare/futures/futures_contract_detail.py](akshare/futures/futures_contract_detail.py)
- [akshare/futures/futures_roll_yield.py](akshare/futures/futures_roll_yield.py)
- [akshare/futures/futures_rule.py](akshare/futures/futures_rule.py)
- [akshare/option/option_contract_info_ctp.py](akshare/option/option_contract_info_ctp.py)
- [akshare/stock/board/stock_pankou_em.py](akshare/stock/board/stock_pankou_em.py)
- [akshare/stock/finance/stock_finance_us_em.py](akshare/stock/finance/stock_finance_us_em.py)
- [akshare/stock/quote/stock_us_famous.py](akshare/stock/quote/stock_us_famous.py)
- [akshare/stock/valuation/stock_a_pe_and_pb.py](akshare/stock/valuation/stock_a_pe_and_pb.py)
- [tests/test_iteration_order.py](tests/test_iteration_order.py)

</details>



## Purpose and Scope

This page documents the retrieval and interpretation of futures and options contract specifications, trading rules, and commission structures across China's major exchanges (SHFE, DCE, CZCE, CFFEX, INE, GFEX). These specifications define standardized parameters such as trading units, tick sizes, delivery dates, margin requirements, and commission rates.

For historical price data retrieval, see [Daily Bar Data](4.2.1). For warehouse receipt tracking, see [Warehouse Receipts](4.2.2). For member position analysis, see [Position Rankings and Member Data](4.2.3).

Sources: [akshare/futures/futures_contract_detail.py:1-7](), [akshare/futures/futures_rule.py:1-7]()

## Contract Information Retrieval Architecture

AKShare integrates multiple data sources to provide comprehensive contract details. The architecture bridges web-based exchange portals and specialized financial data providers into a standardized DataFrame format.

### Data Flow for Contract Specifications

```mermaid
graph TD
    subgraph "External Sources"
        SINA["Sina Finance<br/>finance.sina.com.cn"]
        EM["Eastmoney<br/>quote.eastmoney.com"]
        OCTP["OpenCTP<br/>dict.openctp.cn"]
        GTJA["Guotai Junan Futures<br/>www.gtjaqh.com"]
    end

    subgraph "AKShare Logic Space"
        F_DET["futures_contract_detail()"]
        F_DET_EM["futures_contract_detail_em()"]
        O_CTP["option_contract_info_ctp()"]
        F_RULE["futures_rule()"]
    end

    SINA --> F_DET
    EM --> F_DET_EM
    OCTP --> O_CTP
    GTJA --> F_RULE

    F_DET --> DF_SPEC["Standardized<br/>Contract Specs DataFrame"]
    F_DET_EM --> DF_SPEC
    O_CTP --> DF_SPEC
    F_RULE --> DF_SPEC
```

Sources: [akshare/futures/futures_contract_detail.py:16-41](), [akshare/option/option_contract_info_ctp.py:13-23](), [akshare/futures/futures_rule.py:16-39]()

## Detailed Contract Specifications

### Single Contract Lookup (Sina & Eastmoney)

For specific contracts (e.g., "AP2101", "v2602F"), AKShare provides detailed snapshots including trading units and delivery months.

*   **Sina Source:** `futures_contract_detail` parses HTML tables from Sina Finance. [akshare/futures/futures_contract_detail.py:16-38]()
*   **Eastmoney Source:** `futures_contract_detail_em` fetches data from the Eastmoney Redis-backed API, providing fields like "Minimum Price Change" and "Delivery Method". [akshare/futures/futures_contract_detail.py:41-82]()

| Item | Eastmoney Mapping | Description |
| :--- | :--- | :--- |
| 交易单位 | `jydw` | Units per contract (e.g., 10 tons) |
| 最小变动价格 | `zxbddw` | Minimum price tick |
| 最后交易日 | `zhjyr` | Final day for trading the contract |
| 最初交易保证金 | `zcjybzj` | Initial margin requirements |

Sources: [akshare/futures/futures_contract_detail.py:63-79]()

### Exchange-Wide Parameters and Rules

AKShare provides specialized functions like `futures_rule()` to retrieve calendar and parameter rules (margin ratios, price limits, multiplier, tick size, and order caps) published by institutional portals such as Guotai Junan Futures.

```mermaid
classDiagram
    class FuturesRuleTable {
        +date: str
        +futures_rule() DataFrame
    }
    class ColumnsMapped {
        +交易保证金比例: float
        +涨跌停板幅度: float
        +合约乘数: float
        +最小变动价位: float
        +限价单每笔最大下单手数: float
    }
    FuturesRuleTable --> ColumnsMapped : "parses and cleans"
```

Sources: [akshare/futures/futures_rule.py:16-39]()

## Trading Rules and Commission Rates

### CTP-Based Contract Information
The `option_contract_info_ctp()` function provides a bridge to the OpenCTP platform, offering detailed fee structures and margin ratios.

```mermaid
classDiagram
    class CTP_Contract_Info {
        +ExchangeID: str
        +InstrumentID: str
        +VolumeMultiple: int
        +PriceTick: float
        +LongMarginRatioByMoney: float
        +OpenRatioByMoney: float
        +CloseRatioByMoney: float
        +StrikePrice: float
    }
    note for CTP_Contract_Info "Fields mapped to Chinese:<br/>VolumeMultiple -> 合约乘数<br/>LongMarginRatioByMoney -> 做多保证金率<br/>OpenRatioByMoney -> 开仓手续费率"
```

Sources: [akshare/option/option_contract_info_ctp.py:26-56]()

### Fee and Margin Calculation
The data returned by `option_contract_info_ctp` includes both money-based ratios (percentage) and volume-based fees (fixed amount per hand).

| Code Field | Chinese Name | Unit |
| :--- | :--- | :--- |
| `OpenRatioByMoney` | 开仓手续费率 | % of Notional Value |
| `OpenRatioByVolume` | 开仓手续费/手 | Fixed RMB per Lot |
| `LongMarginRatioByMoney` | 做多保证金率 | % of Notional Value |
| `UnderlyingInstrID` | 标的合约ID | Symbol of underlying asset |

Sources: [akshare/option/option_contract_info_ctp.py:34-51]()

## Continuous Contract and Roll Yield Definitions

AKShare calculates roll yields for futures contracts across different delivery months via `get_roll_yield` and `get_roll_yield_bar`. The roll yield measures the annualized return obtained from rolling over from a near-by contract (`symbol1`) to a deferred contract (`symbol2`).

```mermaid
graph TD
    SUB["get_roll_yield_bar()"] -->|type_method='var'| MRK["Iterate Exchanges<br/>(dce, cffex, shfe, czce, gfex)"]
    MRK --> VLIST["Extract Variety List"]
    VLIST --> GRY["get_roll_yield(date, var, df)"]
    GRY --> CALC["Compute log(close2 / close1) / c * 12"]
    CALC --> DF_RY["Return Cross-Section / Time Series DataFrame"]
```

Sources: [akshare/futures/futures_roll_yield.py:23-160]()

## Summary of Key Functions

| Function Name | Source | Best For |
| :--- | :--- | :--- |
| `futures_contract_detail` | Sina | Quick lookup of single contract specs |
| `futures_contract_detail_em` | Eastmoney | Detailed internal dictionary info for contracts |
| `futures_rule` | Guotai Junan | Trading margin ratios and price limits |
| `option_contract_info_ctp` | OpenCTP | Detailed commission and margin rates for options |
| `get_roll_yield_bar` | AKShare Internal | Cross-sectional and time-series roll yields |

Sources: [akshare/futures/futures_contract_detail.py:16](), [akshare/futures/futures_contract_detail.py:42](), [akshare/futures/futures_rule.py:16](), [akshare/option/option_contract_info_ctp.py:14](), [akshare/futures/futures_roll_yield.py:74]()

---

# Page: Inventory and Spot Prices

# Inventory and Spot Prices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/futures/futures_foreign.py](akshare/futures/futures_foreign.py)
- [akshare/futures/futures_index_ccidx.py](akshare/futures/futures_index_ccidx.py)
- [akshare/futures/futures_inventory_99.py](akshare/futures/futures_inventory_99.py)
- [akshare/option/option_comm_qihuo.py](akshare/option/option_comm_qihuo.py)
- [akshare/research/research_risk_rv.py](akshare/research/research_risk_rv.py)
- [akshare/spot/spot_sge.py](akshare/spot/spot_sge.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [docs/data/spot/spot.md](docs/data/spot/spot.md)

</details>



## Purpose and Scope

This document covers AKShare's interfaces for retrieving commodity futures **inventory levels**, **spot-futures basis data**, **commodity price indices**, **precious metal spot quotations**, and **foreign futures market data**. These modules provide foundational metrics for analyzing physical supply-demand tightness, cross-market arbitrage opportunities, and macro commodity trends.

- **Inventory Levels**: Historical storage quantities from sources like 99 Futures Network (`akshare/futures/futures_inventory_99.py`) [akshare/futures/futures_inventory_99.py:5-7]().
- **Spot Prices and Basis**: Price differentials between physical spot markets (such as Business Agency / 生意社 and Shanghai Gold Exchange) and futures contracts (`akshare/futures/futures_basis.py`, `akshare/spot/spot_sge.py`) [akshare/futures/futures_basis.py:5-6](), [akshare/spot/spot_sge.py:5-9]().
- **Commodity Indices**: Broad benchmark indices like the China Commodity Index (`akshare/futures/futures_index_ccidx.py`) [akshare/futures/futures_index_ccidx.py:5-6]().
- **Foreign Futures Quotes**: Global commodities daily historical bars and contract specifications (`akshare/futures/futures_foreign.py`) [akshare/futures/futures_foreign.py:5-6]().

## System Architecture

### Data Retrieval and Processing Flow

```mermaid
graph TD
    subgraph ExternalDataSources["External Data Sources"]
        S1["99qh.com & fx168api.com"]
        S2["100ppi.com Business Agency"]
        S3["ccidx.com CCIDX"]
        S4["sge.com.cn SGE"]
        S5["finance.sina.com.cn Sina Futures"]
    end
    
    subgraph CodeEntitySpace["AKShare Implementation Space"]
        direction TB
        L1["futures_inventory_99()<br/>akshare/futures/futures_inventory_99.py"]
        L2["futures_spot_price()<br/>akshare/futures/futures_basis.py"]
        L3["futures_index_ccidx()<br/>akshare/futures/futures_index_ccidx.py"]
        L4["spot_hist_sge()<br/>akshare/spot/spot_sge.py"]
        L5["futures_foreign_hist()<br/>akshare/futures/futures_foreign.py"]
    end

    S1 --> L1
    S2 --> L2
    S3 --> L3
    S4 --> L4
    S5 --> L5
    
    subgraph StandardizedOutputs["Standardized Pandas DataFrames"]
        O1["Inventory DataFrame<br/>日期, 收盘价, 库存"]
        O2["Basis DataFrame<br/>sp, near_basis, dom_basis"]
        O3["Index DataFrame<br/>日期, 收盘点位, 涨跌幅"]
        O4["Spot/Foreign DataFrame<br/>OHLCV & Fixing Prices"]
    end
    
    L1 --> O1
    L2 --> O2
    L3 --> O3
    L4 --> O4
    L5 --> O4
```

Sources: [akshare/futures/futures_inventory_99.py:25-123](), [akshare/futures/futures_basis.py:31-142](), [akshare/futures/futures_index_ccidx.py:14-50](), [akshare/spot/spot_sge.py:50-160](), [akshare/futures/futures_foreign.py:20-58]()

### Entity Mapping: Interface to Source

```mermaid
graph LR
    subgraph AKShareInterface["AKShare Public API"]
        IF1["ak.futures_inventory_99"]
        IF2["ak.futures_spot_price"]
        IF3["ak.futures_index_ccidx"]
        IF4["ak.spot_hist_sge"]
        IF5["ak.futures_foreign_hist"]
    end

    subgraph ImplementationFile["Code Module"]
        FL1["futures_inventory_99.py"]
        FL2["futures_basis.py"]
        FL3["futures_index_ccidx.py"]
        FL4["spot_sge.py"]
        FL5["futures_foreign_foreign.py"]
    end

    subgraph DataTarget["Upstream Target"]
        DT1["99qh Commodity Inventory"]
        DT2["100ppi Basis & Spot"]
        DT3["CCIDX Commodity Index"]
        DT4["Shanghai Gold Exchange"]
        DT5["Sina Global Futures"]
    end

    IF1 --- FL1 --> DT1
    IF2 --- FL2 --> DT2
    IF3 --- FL3 --> DT3
    IF4 --- FL4 --> DT4
    IF5 --- FL5 --> DT5
```

Sources: [akshare/futures/futures_inventory_99.py:76](), [akshare/futures/futures_basis.py:79](), [akshare/futures/futures_index_ccidx.py:14](), [akshare/spot/spot_sge.py:109](), [akshare/futures/futures_foreign.py:20]()

## Inventory Data

### 99 Futures Network Inventory

The `futures_inventory_99` function retrieves historical commodity inventory quantities along with matching futures closing prices from the 99 Futures Network backend [akshare/futures/futures_inventory_99.py:76-84]().

- **Token Handshake (`_get_99_pcc`)**: Prior to data fetching, the module requests `https://centerapi.fx168api.com/app/common/v.js` to extract the dynamic `_pcc` token from response headers. Omitting this token results in a `412` HTTP status [akshare/futures/futures_inventory_99.py:25-47]().
- **Symbol Mapping (`__get_99_symbol_map`)**: Caches product metadata retrieved from `https://www.99qh.com/data/stockIn` via `__NEXT_DATA__` JSON parsing [akshare/futures/futures_inventory_99.py:50-73]().
- **API Request**: Calls `https://centerapi.fx168api.com/app/qh/api/stock/trend` passing the resolved `productId` and headers [akshare/futures/futures_inventory_99.py:95-113]().
- **Output Schema**: Returns a `pandas.DataFrame` containing columns `日期` (Date), `收盘价` (Close Price), and `库存` (Inventory) [akshare/futures/futures_inventory_99.py:117-122]().

Sources: [akshare/futures/futures_inventory_99.py:25-123]()

## Spot Prices and Basis

### Business Agency (生意社) Basis Data

AKShare collects physical spot prices and computes the basis (现期差), defined as `Spot Price - Futures Settlement Price`, via `akshare/futures/futures_basis.py` [akshare/futures/futures_basis.py:5-6]().

- **Single Day Spot & Basis (`futures_spot_price`)**: Scrapes daily tables from `https://www.100ppi.com/sf/` [akshare/futures/futures_basis.py:79-110](). It verifies trade date validity against the trading calendar [akshare/futures/futures_basis.py:106]().
- **Historical Period Basis (`futures_spot_price_daily`)**: Iterates through a date range, sequentially calling `futures_spot_price` and concatenating daily records [akshare/futures/futures_basis.py:31-76]().

**Output Parameters (`futures_spot_price`)**:
| Column | Type | Description |
| :--- | :--- | :--- |
| `var` | `string` | Commodity code/name |
| `sp` | `float` | Physical spot price |
| `near_symbol` | `string` | Near-month contract code |
| `near_price` | `float` | Near-month settlement price |
| `dom_symbol` | `string` | Dominant contract code |
| `dom_price` | `float` | Dominant contract settlement price |
| `near_basis` | `float` | Spot price minus near-month price |
| `dom_basis` | `float` | Spot price minus dominant price |
| `near_basis_rate` | `float` | Near-month basis percentage rate |
| `dom_basis_rate` | `float` | Dominant basis percentage rate |
| `date` | `string` | Date (`YYYYMMDD`) |

Sources: [akshare/futures/futures_basis.py:31-170]()

### Shanghai Gold Exchange (SGE) Spot Prices

Precious metals physical spot data is retrieved from SGE endpoints in `akshare/spot/spot_sge.py` [akshare/spot/spot_sge.py:5-9]().

- **Historical OHLC (`spot_hist_sge`)**: Posts to `https://www.sge.com.cn/graph/Dailyhq` with `instid` payload to fetch spot historical bars [akshare/spot/spot_sge.py:109-160]().
- **Real-time Quotations (`spot_quotations_sge`)**: Queries `https://www.sge.com.cn/graph/quotations` [akshare/spot/spot_sge.py:50-86]().
- **Gold & Silver Benchmarks (`spot_golden_benchmark_sge`, `spot_silver_benchmark_sge`)**: Retrieves morning (`zp`) and evening (`wp`) fixing benchmarks [akshare/spot/spot_sge.py:163-200]().

Sources: [akshare/spot/spot_sge.py:50-200]()

## Commodity Price Indices

### China Commodity Index (CCIDX)

The China Commodity Index module (`akshare/futures/futures_index_ccidx.py`) tracks macro commodity performance [akshare/futures/futures_index_ccidx.py:5-6]().

- **Function**: `futures_index_ccidx(symbol: str = "中证商品期货指数")` [akshare/futures/futures_index_ccidx.py:14]()
- **Supported Symbols**: `"中证商品期货指数"` (`100001.CCI`) and `"中证商品期货价格指数"` (`000001.CCI`) [akshare/futures/futures_index_ccidx.py:23-26]().
- **Data Source**: Fetches JSON data from `http://www.ccidx.com/CCI-ZZZS/index/getDateLine` [akshare/futures/futures_index_ccidx.py:27-30]().
- **Output Columns**: `日期`, `指数代码`, `收盘点位`, `结算点位`, `涨跌`, `涨跌幅` [akshare/futures/futures_index_ccidx.py:32-41]().

Sources: [akshare/futures/futures_index_ccidx.py:14-50]()

## Foreign Futures Quotes

Global commodity futures data is accessed via `akshare/futures/futures_foreign.py` [akshare/futures/futures_foreign.py:5-6]().

- **Daily Historical Bars (`futures_foreign_hist`)**: Queries Sina's global futures JSONP endpoint `https://stock2.finance.sina.com.cn/futures/api/jsonp.php` [akshare/futures/futures_foreign.py:20-42]().
- **Contract Specifications (`futures_foreign_detail`)**: Parses contract detail HTML tables from `https://finance.sina.com.cn/futures/quotes/{symbol}.shtml` using `pd.read_html` with GBK encoding [akshare/futures/futures_foreign.py:45-58]().

Sources: [akshare/futures/futures_foreign.py:20-58]()

---

# Page: Options Data

# Options Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/option/cons.py](akshare/option/cons.py)
- [akshare/option/option_commodity.py](akshare/option/option_commodity.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)

</details>



This document describes AKShare's options data retrieval system, which provides daily market data for commodity options and financial options traded on Chinese exchanges. Options data includes historical price data (OHLCV), Greeks (Delta, Gamma, Theta, Vega, Rho), implied volatility, and position metrics.

For details on specific asset classes, see:
- [Commodity Options](#3.3.1) — Detailed retrieval from DCE, CZCE, SHFE, and GFEX.
- [Financial Options and Greeks](#3.3.2) — Detailed retrieval from SSE, SZSE, and CFFEX.

## Overview

The options data module retrieves data from eight Chinese exchanges across two categories:

**Commodity Options** (6 exchanges):
- SHFE (Shanghai Futures Exchange)
- DCE (Dalian Commodity Exchange)  
- CZCE (Zhengzhou Commodity Exchange)
- INE (Shanghai International Energy Exchange)
- GFEX (Guangzhou Futures Exchange)
- CFFEX (China Financial Futures Exchange)

**Financial Options** (2 exchanges):
- SSE (Shanghai Stock Exchange) - ETF options
- SZSE (Shenzhen Stock Exchange) - ETF options

Each exchange provides options data through distinct APIs with varying data formats, requiring exchange-specific parsing logic.

Sources: [docs/data/option/option.md:11-20](), [akshare/option/option_commodity.py:1-15]()

## System Architecture

The following diagram bridges the natural language requests to the specific code entities responsible for data retrieval and transformation.

**Natural Language to Code Entity Space**
```mermaid
graph TB
    subgraph "Exchange APIs (External)"
        DCE_API["DCE API<br/>HTTP POST<br/>JSON Response"]
        CZCE_API["CZCE API<br/>HTTP GET<br/>Pipe-delimited Text"]
        SHFE_API["SHFE API<br/>HTTP GET<br/>JSON Response"]
        GFEX_API["GFEX API<br/>HTTP POST<br/>JSON Response"]
        SSE_API["SSE API<br/>HTTP GET<br/>JSON Response"]
    end
    
    subgraph "Retrieval Functions (akshare/option/)"
        DCE_FUNC["option_hist_dce()<br/>option_commodity.py:32-143"]
        CZCE_FUNC["option_hist_czce()<br/>option_commodity.py:183-358"]
        SHFE_FUNC["option_hist_shfe()<br/>option_commodity.py:361-437"]
        SHFE_VOL["option_vol_shfe()<br/>option_commodity.py:440-493"]
        GFEX_FUNC["option_hist_gfex()<br/>option_commodity.py:496-580"]
        GFEX_VOL["option_vol_gfex()<br/>option_commodity.py:583-642"]
        SSE_RISK["option_risk_indicator_sse()<br/>option_risk_indicator_sse.py:12-68"]
        SZSE_CUR["option_current_day_szse()<br/>option_current_day_szse.py:14-95"]
    end
    
    subgraph "Configuration Layer (cons.py)"
        CALENDAR["get_calendar()<br/>cons.py:96-103"]
        CONVERT["convert_date()<br/>cons.py:65-81"]
        URLS["Exchange URLs<br/>CZCE_DAILY_OPTION_URL_3<br/>SHFE_HEADERS"]
    end
    
    subgraph "Standardized Output"
        DF["pandas.DataFrame<br/>Chinese Column Names<br/>开盘价, 最高价, 最低价, 收盘价<br/>Delta, 隐含波动率, 成交量"]
    end
    
    DCE_API --> DCE_FUNC
    CZCE_API --> CZCE_FUNC
    SHFE_API --> SHFE_FUNC
    SHFE_API --> SHFE_VOL
    GFEX_API --> GFEX_FUNC
    GFEX_API --> GFEX_VOL
    SSE_API --> SSE_RISK
    
    CALENDAR -.validates trading day.-> DCE_FUNC
    CALENDAR -.validates trading day.-> CZCE_FUNC
    CALENDAR -.validates trading day.-> SHFE_FUNC
    CALENDAR -.validates trading day.-> GFEX_FUNC
    
    CONVERT -.converts date format.-> DCE_FUNC
    CONVERT -.converts date format.-> CZCE_FUNC
    CONVERT -.converts date format.-> SHFE_FUNC
    CONVERT -.converts date format.-> GFEX_FUNC
    
    URLS -.provides endpoints.-> CZCE_FUNC
    URLS -.provides endpoints.-> SHFE_FUNC
    
    DCE_FUNC --> DF
    CZCE_FUNC --> DF
    SHFE_FUNC --> DF
    SHFE_VOL --> DF
    GFEX_FUNC --> DF
    GFEX_VOL --> DF
    SSE_RISK --> DF
    SZSE_CUR --> DF
```

Sources: [akshare/option/option_commodity.py:32-642](), [akshare/option/cons.py:45-60]()

## Data Sources and Exchange Coverage

### Commodity Options

AKShare supports a wide range of commodity options from major futures exchanges. Each exchange requires a dedicated retrieval function due to API differences. For example, DCE uses a `option_code_map` dictionary [akshare/option/option_commodity.py:47-65](), while CZCE performs pattern matching on contract codes.

| Exchange | Function | Supported Varieties |
|----------|----------|---------------------|
| DCE | `option_hist_dce` | 玉米期权, 豆粕期权, 铁矿石期权, etc. |
| CZCE | `option_hist_czce` | 白糖期权, 棉花期权, 甲醇期权, etc. |
| SHFE | `option_hist_shfe` | 原油期权, 铜期权, 铝期权, etc. |
| GFEX | `option_hist_gfex` | 工业硅, 碳酸锂, 多晶硅 |

For detailed information on commodity options, including OHLC and trading volumes, see [Commodity Options](#3.3.1).

Sources: [akshare/option/option_commodity.py:32-65](), [docs/data/option/option.md:136-209]()

### Financial Options

Financial options data primarily covers stock index options and ETF options traded on SSE, SZSE, and CFFEX. These datasets are critical for risk management as they include Greek indicators (Delta, Gamma, Theta, Vega, Rho).

**Risk Indicator Mapping**
```mermaid
graph LR
    subgraph "Data Source (SSE/SZSE)"
        SSE_EP["SSE commonQuery.do"]
        SZSE_EP["SZSE ShowReport API"]
    end

    subgraph "Logic (Code Entities)"
        SSE_LOGIC["option_risk_indicator_sse()<br/>option_risk_indicator_sse.py"]
        SZSE_LOGIC["option_current_day_szse()<br/>option_current_day_szse.py"]
    end

    subgraph "Output (Greeks)"
        DELTA["DELTA_VALUE"]
        GAMMA["GAMMA_VALUE"]
        THETA["THETA_VALUE"]
        VEGA["VEGA_VALUE"]
        RHO["RHO_VALUE"]
    end

    SSE_EP --> SSE_LOGIC
    SZSE_EP --> SZSE_LOGIC
    SSE_LOGIC --> DELTA
    SSE_LOGIC --> GAMMA
    SSE_LOGIC --> THETA
    SSE_LOGIC --> VEGA
    SSE_LOGIC --> RHO
```

For details on financial options and their risk indicators, see [Financial Options and Greeks](#3.3.2).

Sources: [akshare/option/cons.py:1-45]()

## Data Standardization

All retrieval functions return `pandas.DataFrame` with standardized Chinese column names despite varying source formats. 

**Numeric Conversion**:
- DCE uses comma separators in numeric fields requiring explicit removal [akshare/option/option_commodity.py:126-145]().
- CZCE requires a custom conversion function `__option_czce_daily_convert_numeric_columns` [akshare/option/option_commodity.py:149-183]() that handles both comma removal and exception catching.
- SSE and SZSE data use `pd.to_numeric` with `errors="coerce"` to handle data cleaning.

Sources: [akshare/option/option_commodity.py:126-183]()

## Configuration and Utilities

The module relies on `akshare/option/cons.py` for central configuration:

- **Trading Calendar**: Validated via `get_calendar()` [akshare/option/cons.py:96-103]().
- **Date Handling**: `convert_date()` transforms string inputs into `datetime.date` objects [akshare/option/cons.py:66-82]().
- **Endpoint URLs**: Centralized constants like `CZCE_DAILY_OPTION_URL_3` and `SHFE_HEADERS` [akshare/option/cons.py:56-61]().

Sources: [akshare/option/cons.py:56-103]()

---

# Page: Commodity Options

# Commodity Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_contract_detail.py](akshare/futures/futures_contract_detail.py)
- [akshare/option/cons.py](akshare/option/cons.py)
- [akshare/option/option_commodity.py](akshare/option/option_commodity.py)
- [akshare/option/option_contract_info_ctp.py](akshare/option/option_contract_info_ctp.py)
- [akshare/option/option_czce.py](akshare/option/option_czce.py)

</details>



## Purpose and Scope

This document describes AKShare's commodity options data retrieval system, which provides daily trading data and risk indicators for commodity futures options from four Chinese commodity exchanges: Dalian Commodity Exchange (DCE), Zhengzhou Commodity Exchange (CZCE), Shanghai Futures Exchange (SHFE), and Guangzhou Futures Exchange (GFEX). 

For financial options data (stock index options and ETF options), see [Financial Options and Greeks](#4.3.2). For underlying futures data, see [Quantitative Analysis Integration](#4.2).

Sources: [akshare/option/option_commodity.py:1-15](), [akshare/option/option_czce.py:1-28]()

## Overview

The commodity options module provides unified access to options trading data across four exchanges, covering over 60 commodity option varieties. Each exchange has distinct data formats and access methods, which are abstracted into consistent pandas DataFrames with standardized Chinese column names.

### Supported Exchanges and Varieties

| Exchange | Code | Option Varieties | Function Prefix |
|----------|------|------------------|-----------------|
| Dalian Commodity Exchange | DCE | 17 varieties (玉米期权, 豆粕期权, 铁矿石期权, etc.) | `option_hist_dce` [akshare/option/option_commodity.py:32-46]() |
| Zhengzhou Commodity Exchange | CZCE | 20 varieties (白糖期权, 棉花期权, 甲醇期权, etc.) | `option_hist_czce`, `option_hist_yearly_czce` [akshare/option/option_commodity.py:186-200](), [akshare/option/option_czce.py:38-50]() |
| Shanghai Futures Exchange | SHFE | 13 varieties (原油期权, 铜期权, 铝期权, etc.) | `option_hist_shfe`, `option_vol_shfe` [akshare/option/option_commodity.py:365-384](), [akshare/option/option_commodity.py:445-468]() |
| Guangzhou Futures Exchange | GFEX | 3 varieties (工业硅, 碳酸锂, 多晶硅) | `option_hist_gfex`, `option_vol_gfex` [akshare/option/option_commodity.py:504-521]() |

Sources: [akshare/option/option_commodity.py:32-65](), [akshare/option/option_czce.py:38-45](), [akshare/option/cons.py:14-61]()

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        User["User<br/>Python Code"]
    end
    
    subgraph "AKShare API Functions"
        DCE_Hist["option_hist_dce()<br/>symbol, trade_date"]
        CZCE_Hist["option_hist_czce()<br/>symbol, trade_date"]
        CZCE_Yearly["option_hist_yearly_czce()<br/>symbol, year"]
        SHFE_Hist["option_hist_shfe()<br/>symbol, trade_date"]
        SHFE_Vol["option_vol_shfe()<br/>symbol, trade_date"]
        GFEX_Hist["option_hist_gfex()<br/>symbol, trade_date"]
        GFEX_Vol["option_vol_shfe()<br/>symbol, trade_date"]
    end
    
    subgraph "Data Processing Layer"
        Calendar["get_calendar()<br/>Trading Date Validation"]
        DateConvert["convert_date()<br/>Date Format Conversion"]
        Numeric["__option_czce_daily_convert_numeric_columns()<br/>Type Conversion & Cleaning"]
    end
    
    subgraph "Exchange APIs & Files"
        DCE_API["DCE JSON API<br/>POST /dayQuotes<br/>Returns JSON"]
        CZCE_FILE["CZCE Text File<br/>OptionDataDaily.txt<br/>Pipe-delimited"]
        CZCE_YEARLY_FILE["CZCE History File<br/>{symbol}OPTIONS{year}.txt"]
        SHFE_API["SHFE JSON API<br/>GET /kxYYYYMMDD.dat<br/>Returns JSON"]
        GFEX_API["GFEX JSON API<br/>POST /loadList<br/>Returns JSON"]
    end
    
    subgraph "Output"
        DF["pandas.DataFrame<br/>Standardized Columns<br/>Chinese Labels"]
    end
    
    User --> DCE_Hist
    User --> CZCE_Hist
    User --> CZCE_Yearly
    User --> SHFE_Hist
    User --> SHFE_Vol
    User --> GFEX_Hist
    User --> GFEX_Vol
    
    DCE_Hist --> Calendar
    CZCE_Hist --> Calendar
    SHFE_Hist --> Calendar
    SHFE_Vol --> Calendar
    GFEX_Hist --> Calendar
    GFEX_Vol --> Calendar
    
    Calendar --> DateConvert
    
    DCE_Hist --> DCE_API
    CZCE_Hist --> CZCE_FILE
    CZCE_Yearly --> CZCE_YEARLY_FILE
    SHFE_Hist --> SHFE_API
    SHFE_Vol --> SHFE_API
    GFEX_Hist --> GFEX_API
    GFEX_Vol --> GFEX_API
    
    CZCE_Hist --> Numeric
    
    DCE_API --> DF
    CZCE_FILE --> Numeric
    CZCE_YEARLY_FILE --> DF
    Numeric --> DF
    SHFE_API --> DF
    GFEX_API --> DF
    
    DF --> User
```

Sources: [akshare/option/option_commodity.py:1-667](), [akshare/option/cons.py:1-153](), [akshare/option/option_czce.py:37-78]()

## Data Retrieval Process

### Trading Date Validation

All commodity option functions validate the input date against a trading calendar before making requests. Non-trading dates return an empty DataFrame with a warning.

```mermaid
graph LR
    Input["User Input<br/>trade_date string"]
    Convert["convert_date()<br/>Parse to datetime.date"]
    Calendar["get_calendar()<br/>Load calendar.json"]
    Check{"Date in<br/>Calendar?"}
    Warn["Warning:<br/>非交易日"]
    Empty["Return<br/>pd.DataFrame()"]
    Fetch["Fetch Data<br/>from Exchange"]
    
    Input --> Convert
    Convert --> Calendar
    Calendar --> Check
    Check -->|No| Warn
    Warn --> Empty
    Check -->|Yes| Fetch
```

Sources: [akshare/option/option_commodity.py:66-70](), [akshare/option/cons.py:65-83](), [akshare/option/cons.py:96-104]()

### Exchange-Specific Data Retrieval Methods

Each exchange has unique data access patterns:

| Exchange | Method | URL Pattern | Response Format | Special Handling |
|----------|--------|-------------|-----------------|------------------|
| DCE | POST with JSON payload | `http://www.dce.com.cn/dcereport/publicweb/dailystat/dayQuotes` [akshare/option/option_commodity.py:71]() | JSON | Direct API, clean response |
| CZCE (Daily) | GET text file | `http://www.czce.com.cn/cn/DFSStaticFiles/Option/{year}/{date}/OptionDataDaily.txt` [akshare/option/cons.py:56-57]() | Pipe-delimited text | Requires string filtering, comma removal |
| CZCE (Yearly) | GET text file | `http://www.czce.com.cn/cn/DFSStaticFiles/Option/{year}/OptionDataAllHistory/{symbol}OPTIONS{year}.txt` [akshare/option/option_czce.py:75]() | Pipe-delimited text | Historical bulk download |
| SHFE | GET JSON file | `https://tsite.shfe.com.cn/data/dailydata/option/kx/kx{}.dat` [akshare/option/cons.py:53]() | JSON | Separate endpoints for OHLC and volatility |
| GFEX | POST with form data | Internal GFEX interface endpoint | JSON | Requires custom headers and payload |

Sources: [akshare/option/option_commodity.py:71-81](), [akshare/option/option_commodity.py:207-212](), [akshare/option/option_czce.py:75-77](), [akshare/option/cons.py:52-58]()

## Function Reference

### option_hist_dce

Retrieves daily OHLC and volume data for DCE commodity options.

**Function Signature:**
```python
option_hist_dce(symbol: str = "聚丙烯期权", trade_date: str = "20251016") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Chinese option variety name. Supported values include: "玉米期权", "豆粕期权", "铁矿石期权", "液化石油气期权", "聚乙烯期权", "聚氯乙烯期权", "聚丙烯期权", "棕榈油期权", "黄大豆1号期权", "黄大豆2号期权", "豆油期权", "乙二醇期权", "苯乙烯期权", "鸡蛋期权", "玉米淀粉期权", "生猪期权", "原木期权" [akshare/option/option_commodity.py:40-43]()
- `trade_date`: Trading date in format "YYYYMMDD" [akshare/option/option_commodity.py:38-39]()

**Output Columns:**
| Column | Type | Description |
|--------|------|-------------|
| 品种名称 | object | Variety name [akshare/option/option_commodity.py:86]() |
| 合约 | object | Contract code [akshare/option/option_commodity.py:87]() |
| 开盘价 | float64 | Open price [akshare/option/option_commodity.py:88]() |
| 最高价 | float64 | High price [akshare/option/option_commodity.py:89]() |
| 最低价 | float64 | Low price [akshare/option/option_commodity.py:90]() |
| 收盘价 | float64 | Close price [akshare/option/option_commodity.py:91]() |
| 前结算价 | float64 | Previous settlement [akshare/option/option_commodity.py:92]() |
| 结算价 | float64 | Settlement price [akshare/option/option_commodity.py:93]() |
| 涨跌 | float64 | Change from previous settlement [akshare/option/option_commodity.py:94]() |
| 涨跌1 | float64 | Change from current settlement [akshare/option/option_commodity.py:95]() |
| Delta | float64 | Delta risk indicator [akshare/option/option_commodity.py:96]() |
| 隐含波动率(%) | float64 | Implied volatility [akshare/option/option_commodity.py:102]() |
| 成交量 | int64 | Volume (bilateral) [akshare/option/option_commodity.py:97]() |
| 持仓量 | int64 | Open interest (bilateral) [akshare/option/option_commodity.py:98]() |
| 持仓量变化 | int64 | Change in open interest [akshare/option/option_commodity.py:99]() |
| 成交额 | float64 | Turnover (10,000 yuan) [akshare/option/option_commodity.py:100]() |
| 行权量 | int64 | Exercise volume [akshare/option/option_commodity.py:101]() |

**Implementation Details:**
- Maps Chinese variety names to exchange codes using `option_code_map` dictionary [akshare/option/option_commodity.py:47-65]()
- Validates date against trading calendar [akshare/option/option_commodity.py:66-70]()
- Posts JSON payload with `varietyId`, `tradeDate`, and `tradeType=2` (options) [akshare/option/option_commodity.py:72-80]()
- Handles comma-separated numeric values, converting them to proper floats [akshare/option/option_commodity.py:126-146]()

Sources: [akshare/option/option_commodity.py:32-146]()

### option_hist_czce

Retrieves daily OHLC and volume data for CZCE commodity options.

**Function Signature:**
```python
option_hist_czce(symbol: str = "白糖期权", trade_date: str = "20191017") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Chinese option variety name. Supported values include: "白糖期权", "棉花期权", "甲醇期权", "PTA期权", "动力煤期权", "菜籽粕期权", "菜籽油期权", "花生期权", "对二甲苯期权", "烧碱期权", "纯碱期权", "短纤期权", "锰硅期权", "硅铁期权", "尿素期权", "苹果期权", "红枣期权", "玻璃期权", "瓶片期权" [akshare/option/option_commodity.py:194-196]()
- `trade_date`: Trading date in format "YYYYMMDD" [akshare/option/option_commodity.py:192-193]()

**Implementation Details:**
- Retrieves pipe-delimited text file from CZCE website [akshare/option/option_commodity.py:207-211]()
- Uses `pd.read_table` with `sep="|"` to parse the file [akshare/option/option_commodity.py:211]()
- Filters contracts by symbol using string matching (e.g., "SR" for sugar) [akshare/option/option_commodity.py:230-238]()
- Applies `__option_czce_daily_convert_numeric_columns` helper to clean numeric fields [akshare/option/option_commodity.py:149-183]()

Sources: [akshare/option/option_commodity.py:149-238]()

### option_hist_yearly_czce

Retrieves bulk historical daily option data for a specific year and variety from CZCE.

**Function Signature:**
```python
option_hist_yearly_czce(symbol: str = "SR", year: str = "2021") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Exchange code for the variety (e.g., "SR" for Sugar, "CF" for Cotton) [akshare/option/option_czce.py:41-44]()
- `year`: Target year (e.g., "2025") [akshare/option/option_czce.py:46-47]()

**Implementation Details:**
- Validates that the requested year is after the variety's listing date using `symbol_year_dict` [akshare/option/option_czce.py:51-73]()
- Downloads historical text files directly from the CZCE DFS storage [akshare/option/option_czce.py:74-77]()

Sources: [akshare/option/option_czce.py:38-78]()

### option_contract_info_ctp

Retrieves option contract specifications via OpenCTP interface.

**Function Signature:**
```python
option_contract_info_ctp() -> pd.DataFrame
```

**Implementation Details:**
- Fetches contract metadata from `http://dict.openctp.cn/instruments?types=option` [akshare/option/option_contract_info_ctp.py:21-23]()
- Maps English CTP field names (e.g., `ExchangeID`, `InstrumentID`, `StrikePrice`) to structured Chinese column headers [akshare/option/option_contract_info_ctp.py:27-58]()

Sources: [akshare/option/option_contract_info_ctp.py:14-58]()

## Data Standardization Pipeline

```mermaid
graph TB
    subgraph "Raw Data Sources"
        DCE_Raw["DCE JSON<br/>Clean numeric values"]
        CZCE_Raw["CZCE Text<br/>Comma-separated numbers"]
        SHFE_Raw["SHFE JSON<br/>English column names"]
        GFEX_Raw["GFEX JSON<br/>Mixed format"]
    end
    
    subgraph "Processing Steps"
        Parse["Parse Response<br/>JSON/CSV/Text"]
        Filter["Filter Rows<br/>Remove summaries, blanks"]
        Rename["Rename Columns<br/>English to Chinese"]
        Clean["Clean Numeric<br/>Remove commas, convert type"]
        Select["Select Columns<br/>Standardized order"]
    end
    
    subgraph "Output Format"
        DF["pandas.DataFrame<br/>Chinese column names<br/>Proper dtypes<br/>Reset index"]
    end
    
    DCE_Raw --> Parse
    CZCE_Raw --> Parse
    SHFE_Raw --> Parse
    GFEX_Raw --> Parse
    
    Parse --> Filter
    Filter --> Rename
    Rename --> Clean
    Clean --> Select
    Select --> DF
```

**Column Renaming Examples:**

- **DCE**: `"contractId" → "合约"`, `"impliedVolatility" → "隐含波动率(%)"` [akshare/option/option_commodity.py:84-103]()
- **SHFE**: `"INSTRUMENTID" → "合约代码"`, `"DELTA" → "德尔塔"` [akshare/option/option_commodity.py:398-416]()
- **GFEX**: `"variety" → "商品名称"`, `"impliedVolatility" → "隐含波动率"` [akshare/option/option_commodity.py:544-566]()

Sources: [akshare/option/option_commodity.py:84-103](), [akshare/option/option_commodity.py:150-184]()

## Key Technical Concepts

### Delta and Greeks

The functions return Delta values, which measure the rate of change of the option price with respect to changes in the underlying asset's price. This is part of the "Greeks" - sensitivity measures used in options pricing:

- **Delta**: Returned in columns "Delta", "DELTA", or "德尔塔" depending on exchange [akshare/option/option_commodity.py:96]().
- **Implied Volatility**: Calculated by exchanges based on market prices using option pricing models [akshare/option/option_commodity.py:14]().

### Contract Series

A "合约系列" (contract series) groups all option contracts (different strikes, call/put) that share the same underlying futures contract month. For example, all options on a specific commodity futures contract form one series [akshare/option/option_commodity.py:13]().

Sources: [akshare/option/option_commodity.py:13-14](), [akshare/option/option_commodity.py:96]()

### Trading Hours and Bilateral Counting

Commodity options follow the same trading hours as their underlying futures contracts. Volume and open interest are reported on a bilateral basis (双边计算), meaning both the buyer's and seller's sides are counted [akshare/option/option_commodity.py:9-10]().

Sources: [akshare/option/option_commodity.py:9-10]()

## Configuration and Dependencies

### Trading Calendar

The module depends on `calendar.json` file which contains valid trading dates:

- Location: `akshare/file_fold/calendar.json` via `get_json_path` [akshare/option/cons.py:92]()
- Access: `get_calendar()` function [akshare/option/cons.py:96-104]()
- Used by: All option functions for date validation [akshare/option/option_commodity.py:66-70]()

### Constants

Key configuration constants in [akshare/option/cons.py]():

- `CZCE_DAILY_OPTION_URL_3`: Template for CZCE text file URLs [akshare/option/cons.py:56-58]()
- `SHFE_HEADERS`: User-Agent header required by SHFE [akshare/option/cons.py:60-61]()
- `DATE_PATTERN`: Regex for date string parsing [akshare/option/cons.py:63]()

Sources: [akshare/option/cons.py:1-153](), [akshare/option/option_commodity.py:17-29]()

---

# Page: Financial Options and Greeks

# Financial Options and Greeks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fx/fx_quote.py](akshare/fx/fx_quote.py)
- [akshare/fx/fx_safe.py](akshare/fx/fx_safe.py)
- [akshare/high_freq/high_freq_sp500.py](akshare/high_freq/high_freq_sp500.py)
- [akshare/index/index_option_qvix.py](akshare/index/index_option_qvix.py)
- [akshare/index/index_stock_zh_csindex.py](akshare/index/index_stock_zh_csindex.py)
- [akshare/interest_rate/interest_rate_repo.py](akshare/interest_rate/interest_rate_repo.py)
- [akshare/option/option_current_sse.py](akshare/option/option_current_sse.py)
- [akshare/option/option_current_szse.py](akshare/option/option_current_szse.py)
- [akshare/option/option_finance.py](akshare/option/option_finance.py)
- [akshare/option/option_finance_sina.py](akshare/option/option_finance_sina.py)
- [akshare/option/option_margin.py](akshare/option/option_margin.py)
- [akshare/option/option_risk_indicator_sse.py](akshare/option/option_risk_indicator_sse.py)

</details>



## Purpose and Scope

This document details AKShare's financial options data retrieval and Greeks calculation system (Section 3.3.2). It covers interfaces for accessing options market data from Chinese stock exchanges (SSE, SZSE) and financial futures exchanges (CFFEX). This includes contract specifications, real-time and daily trading quotes, comprehensive risk indicators (Greeks: Delta, Gamma, Theta, Vega, Rho), implied volatility, margin requirements, and volatility indices (QVIX) for major ETF and index options.

For underlying futures data, refer to [Quantitative Analysis Integration](#4.2). For general stock market data, see [Stock Market Data](#3.1). For underlying ETF fund data, see [ETF and LOF Funds](#3.4.1).

## System Architecture

The financial options subsystem interfaces with stock and financial futures exchange query endpoints and third-party data providers. It relies on centralized HTTP utilities (`akshare.utils.http`) and modular parsing scripts for SSE, SZSE, and CFFEX datasets.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_USER["QuantitativeAnalyst"]
        N_SSE["ShanghaiStockExchange"]
        N_SZSE["ShenzhenStockExchange"]
        N_CFFEX["ChinaFinancialFuturesExchange"]
    end
    
    subgraph "CodeEntitySpace"
        C_FIN["option_finance.py"]
        C_SSE_CURR["option_current_sse.py"]
        C_SZSE_CURR["option_current_szse.py"]
        C_GREEKS["option_risk_indicator_sse.py"]
        C_QVIX["index_option_qvix.py"]
        C_MARGIN["option_margin.py"]
        C_HTTP["akshare.utils.http"]
    end
    
    N_USER --> C_FIN
    N_USER --> C_GREEKS
    N_USER --> C_QVIX
    N_USER --> C_MARGIN
    
    C_FIN --> C_HTTP
    C_GREEKS --> C_HTTP
    C_SSE_CURR --> C_HTTP
    C_SZSE_CURR --> C_HTTP
    
    C_SSE_CURR --> N_SSE
    C_SZSE_CURR --> N_SZSE
    C_FIN --> N_CFFEX
```

**Sources:** [akshare/option/option_finance.py:1-32](), [akshare/option/option_risk_indicator_sse.py:1-12](), [akshare/option/option_current_sse.py:1-12](), [akshare/option/option_current_szse.py:1-15]()

## Financial Options and Greeks Data

### ETF and Index Options Board
The `option_finance_board` function serves as the primary entry point for fetching current trading day quotes for financial options across exchanges [akshare/option/option_finance.py:72-90]().

| Symbol Category | Exchange | Underlying Assets supported | Code Entity |
| :--- | :--- | :--- | :--- |
| **ETF Options** | SSE | 50ETF, 300ETF, 500ETF, STAR50 ETF | `option_finance_board()` [akshare/option/option_finance.py:72]() |
| **ETF Options** | SZSE | 300ETF, 500ETF, ChiNext ETF, SZSE 100 ETF | `option_finance_board()` [akshare/option/option_finance.py:207]() |
| **Index Options** | CFFEX | HS300 Index, CSI 1000 Index, SSE 50 Index | `option_finance_board()` [akshare/option/option_finance.py:81]() |

**Sources:** [akshare/option/option_finance.py:72-90](), [akshare/option/option_finance.py:207-215]()

### Greeks and Risk Indicators
The Shanghai Stock Exchange provides historical Greeks and implied volatility data via `option_risk_indicator_sse` [akshare/option/option_risk_indicator_sse.py:13-21]().

| Code Entity Field | Greek Name | Symbol | Description |
| :--- | :--- | :--- | :--- |
| `DELTA_VALUE` | Delta | $\Delta$ | Sensitivity of option price to underlying price changes [akshare/option/option_risk_indicator_sse.py:50]() |
| `GAMMA_VALUE` | Gamma | $\Gamma$ | Rate of change in Delta relative to underlying price changes [akshare/option/option_risk_indicator_sse.py:52]() |
| `THETA_VALUE` | Theta | $\Theta$ | Time decay of the option's value per day [akshare/option/option_risk_indicator_sse.py:51]() |
| `VEGA_VALUE` | Vega | $\nu$ | Sensitivity to a 1% change in implied volatility [akshare/option/option_risk_indicator_sse.py:53]() |
| `RHO_VALUE` | Rho | $\rho$ | Sensitivity to changes in risk-free interest rates [akshare/option/option_risk_indicator_sse.py:54]() |
| `IMPLC_VOLATLTY` | Implied Volatility | $\sigma$ | Market-implied volatility calculated via pricing models [akshare/option/option_risk_indicator_sse.py:55]() |

**Sources:** [akshare/option/option_risk_indicator_sse.py:13-69]()

### Volatility Indices (QVIX)
AKShare extracts volatility index series (QVIX) via `index_option_qvix.py`, covering daily OHLC and intraday minute-level tracking for major exchange options [akshare/index/index_option_qvix.py:30-108]().

| Function Name | Underlying Option Index | Frequency |
| :--- | :--- | :--- |
| `index_option_50etf_qvix` / `index_option_50etf_min_qvix` | SSE 50 ETF | Daily / Minute [akshare/index/index_option_qvix.py:30-67]() |
| `index_option_300etf_qvix` / `index_option_300etf_min_qvix` | HS 300 ETF | Daily / Minute [akshare/index/index_option_qvix.py:70-107]() |
| `index_option_500etf_qvix` / `index_option_500etf_min_qvix` | CSI 500 ETF | Daily / Minute [akshare/index/index_option_qvix.py:110-147]() |
| `index_option_cyb_qvix` / `index_option_cyb_min_qvix` | ChiNext ETF | Daily / Minute [akshare/index/index_option_qvix.py:150-187]() |
| `index_option_kcb_qvix` / `index_option_kcb_min_qvix` | STAR 50 ETF | Daily / Minute [akshare/index/index_option_qvix.py:190-220]() |

**Sources:** [akshare/index/index_option_qvix.py:30-220]()

## Data Flow and Implementation

### Request and Parsing Pipeline
The retrieval of risk metrics and current option listings follows a structured pipeline using `akshare.utils.http` to execute backend SQL queries or fetch structured report payloads.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_QUERY["UserRequestsRiskIndicators"]
        NL_PARSE["DataFrameTypeCasting"]
    end
    
    subgraph "CodeEntitySpace"
        CE_FUNC["option_risk_indicator_sse()"]
        CE_HTTP["http.get()"]
        CE_JSON["r.json()"]
        CE_DF["pd.DataFrame()"]
    end
    
    NL_QUERY --> CE_FUNC
    CE_FUNC --> CE_HTTP
    CE_HTTP --> CE_JSON
    CE_JSON --> CE_DF
    CE_DF --> NL_PARSE
```

**Sources:** [akshare/option/option_risk_indicator_sse.py:13-69]()

### Contract Listing and Standardization
SSE and SZSE current contract functions (`option_current_day_sse` and `option_current_day_szse`) handle raw JSON or Excel binary streams, mapping raw exchange keys into standardized Chinese DataFrame headers [akshare/option/option_current_sse.py:43-56](), [akshare/option/option_current_szse.py:34-96]().

**Sources:** [akshare/option/option_current_sse.py:43-56](), [akshare/option/option_current_szse.py:34-96]()

## Margin and Trading Costs
The `option_margin.py` module exposes trading margin levels and commission structures for commodity and financial options [akshare/option/option_margin.py:39-67]().

- **Symbol Discovery:** `option_margin_symbol()` scrapes contract categories and URL paths [akshare/option/option_margin.py:19-36]().
- **Margin Retrieval:** `option_margin(symbol)` parses table structures via `pandas.read_html`, extracting settlement prices, buyer premiums, seller margins, and tiered commission charges [akshare/option/option_margin.py:39-67]().

**Sources:** [akshare/option/option_margin.py:19-67]()

## Key Constants and URLs
Constants and base endpoints for option endpoints are maintained centrally in `akshare/option/cons.py` and imported by `option_finance.py` [akshare/option/option_finance.py:16-31]().

| Constant Name | Description / Target Endpoint |
| :--- | :--- |
| `SH_OPTION_PAYLOAD` | Default query parameters for SSE underlying quotes [akshare/option/option_finance.py:17]() |
| `SH_OPTION_URL_50` | SSE 50ETF underlying quote endpoint [akshare/option/option_finance.py:19]() |
| `SH_OPTION_URL_KING_300` | SSE 300ETF option chain template endpoint [akshare/option/option_finance.py:21]() |
| `CFFEX_OPTION_URL_300` | CFFEX HS300 index option endpoint [akshare/option/option_finance.py:29]() |

**Sources:** [akshare/option/option_finance.py:16-31]()

## Usage Examples

### Fetching SSE Option Greeks
```python
import akshare as ak

# Retrieve Delta, Gamma, Theta, Vega, Rho, and Implied Volatility for SSE options
greeks_df = ak.option_risk_indicator_sse(date="20240626")
print(greeks_df.head())
```
**Sources:** [akshare/option/option_risk_indicator_sse.py:13-74]()

### Fetching Volatility Index (QVIX)
```python
import akshare as ak

# Retrieve 50ETF Volatility Index daily history
qvix_50 = ak.index_option_50etf_qvix()
print(qvix_50.tail())
```
**Sources:** [akshare/index/index_option_qvix.py:30-50]()

---

# Page: Fund Data

# Fund Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)
- [docs/data/fund/fund_public.md](docs/data/fund/fund_public.md)

</details>



## Purpose and Scope

This document describes the fund data retrieval system in AKShare, covering public mutual funds traded in Chinese markets. The system provides access to Exchange-Traded Funds (ETFs), Listed Open-ended Funds (LOFs), open-ended mutual funds, money market funds, and fund ratings from multiple agencies.

For private fund and asset management product data from the China Securities Investment Fund Association, see the AMAC interfaces. For fund holdings of individual stocks, see [Stock Market Data](#3.1).

Sources: [docs/data/fund/fund_public.md:1-12](), [akshare/fund/fund_em.py:3-16]()

## System Architecture

The fund data system is organized around four primary data categories, each sourced primarily from Eastmoney (东方财富) with supplementary data from Sina Finance, Tonghuashun (同花顺), and specialized platforms like Xueqiu (雪球).

### Fund Data Domain Model

```mermaid
graph TB
    subgraph "FundDataCategories"
        ETF["ETF/LOF Funds<br/>Exchange-Traded"]
        OPEN["Open-ended Funds<br/>Daily NAV"]
        MONEY["Money Market Funds<br/>7-day Yield"]
        RATING["Fund Ratings<br/>Multi-agency"]
    end
    
    subgraph "PrimaryDataSources"
        EM["Eastmoney 东方财富<br/>fund.eastmoney.com"]
        THS["Tonghuashun 同花顺<br/>10jqka.com.cn"]
        XQ["Xueqiu 雪球<br/>danjuanfunds.com"]
        SSE_SZSE["Exchanges<br/>SSE/SZSE"]
    end
    
    subgraph "CoreFunctionsByCategory"
        ETF_FUNC["fund_etf_spot_em<br/>fund_etf_scale_sse<br/>fund_etf_scale_szse"]
        OPEN_FUNC["fund_open_fund_daily_em<br/>fund_money_fund_daily_em"]
        INFO_FUNC["fund_name_em<br/>fund_info_ths<br/>fund_individual_basic_info_xq"]
    end
    
    EM --> ETF
    EM --> OPEN
    EM --> MONEY
    EM --> RATING
    SSE_SZSE --> ETF
    THS --> ETF
    XQ --> OPEN
    
    ETF --> ETF_FUNC
    OPEN --> OPEN_FUNC
    ETF --> INFO_FUNC
    OPEN --> INFO_FUNC
    
    ETF_FUNC --> OUTPUT["pandas.DataFrame<br/>Chinese Column Names"]
    OPEN_FUNC --> OUTPUT
    INFO_FUNC --> OUTPUT
```

Sources: [docs/data/fund/fund_public.md:5-9](), [akshare/fund/fund_etf_em.py:44-50](), [akshare/fund/fund_etf_sse.py:13-16]()

### Data Source Integration Pattern

Functions follow a consistent pattern: scrape HTML/API endpoints (often using `http.get`), parse data structures (using `jsonish.loads`, `json.loads`, or BeautifulSoup), and return standardized pandas DataFrames with Chinese column names.

```mermaid
graph LR
    subgraph "EastmoneyIntegration"
        URL_EM["URL Construction<br/>fund.eastmoney.com/"]
        REQ_EM["HTTP GET Request<br/>http.get()"]
        PARSE_EM["Parsing<br/>jsonish.loads() / r.json()"]
    end
    
    subgraph "DataStandardization"
        EXTRACT["Data Extraction<br/>pd.DataFrame(data_json)"]
        CONVERT["Type Conversion<br/>pd.to_numeric()<br/>pd.to_datetime()"]
        SCHEMA["Column Mapping<br/>Chinese labels"]
    end
    
    subgraph "Output"
        DF["pandas.DataFrame<br/>代码/名称/净值/涨跌幅"]
    end
    
    URL_EM --> REQ_EM
    REQ_EM --> PARSE_EM
    PARSE_EM --> EXTRACT
    EXTRACT --> CONVERT
    CONVERT --> SCHEMA
    SCHEMA --> DF
```

Sources: [akshare/fund/fund_em.py:151-215](), [akshare/fund/fund_etf_em.py:44-113]()

## Fund Categories

### Fund Type Classification

The system distinguishes funds by trading mechanism and investment strategy:

| Category | Chinese Name | Trading Venue | NAV Frequency | Primary Functions |
|----------|-------------|---------------|---------------|-------------------|
| ETF | 交易型开放式指数基金 | Exchange | Real-time | `fund_etf_spot_em`, `fund_etf_scale_sse`, `fund_etf_scale_szse` [akshare/fund/fund_etf_em.py:44-50](), [akshare/fund/fund_etf_sse.py:14-22](), [akshare/fund/fund_etf_szse.py:16-22]() |
| LOF | 上市型开放式基金 | Exchange | Real-time | `fund_lof_spot_em` |
| Open-ended | 开放式基金 | Fund Company | Daily | `fund_purchase_em` [akshare/fund/fund_em.py:151-157]() |
| Money Market | 货币型基金 | Fund Company | Daily (7-day yield) | `fund_money_fund_daily_em` |
| Index Fund | 指数型基金 | Multiple | Daily | `fund_info_index_em` [docs/data/fund/fund_public.md:166-174]() |

Sources: [docs/data/fund/fund_public.md:21-27](), [akshare/fund/fund_em.py:151-157](), [akshare/fund/fund_etf_em.py:44-50]()

### Index Fund Categorization

Index funds use a dual classification system via `fund_info_index_em` [docs/data/fund/fund_public.md:166-183]():

- **symbol Parameter**: Filters by index category (e.g., "全部", "沪深指数", "行业主题", "大盘指数", "中盘指数", "小盘指数", "股票指数", "债券指数") [docs/data/fund/fund_public.md:179-181]().
- **indicator Parameter**: Filters by management style ("全部", "被动指数型", "增强指数型") [docs/data/fund/fund_public.md:179-183]().

For details, see [Open-ended and Money Market Funds](#3.4.2).

## Core Function Reference

### Basic Fund Information

- **`fund_name_em`**: Returns a comprehensive list of all funds from Eastmoney with basic metadata including fund codes, short names, and types [docs/data/fund/fund_public.md:6-10]().
- **`fund_info_ths`**: Retrieves detailed introduction for a specific fund from Tonghuashun, including management fees, custodian, and investment targets [docs/data/fund/fund_public.md:57-65]().
- **`fund_individual_basic_info_xq`**: Returns fund details from Xueqiu/Danjuan Funds, including rating agency and investment strategy [docs/data/fund/fund_public.md:116-122]().

Sources: [docs/data/fund/fund_public.md:1-164]()

### ETF and LOF Funds

Focuses on real-time quotes, historical price bars, and share scale data.
- **Real-time**: `fund_etf_spot_em` returns columns including IOPV valuation and discount rates [akshare/fund/fund_etf_em.py:44-113]().
- **Scale**: `fund_etf_scale_sse` and `fund_etf_scale_szse` retrieve official share count data from the Shanghai and Shenzhen exchanges [akshare/fund/fund_etf_sse.py:14-22](), [akshare/fund/fund_etf_szse.py:16-22]().

For details, see [ETF and LOF Funds](#3.4.1).

### Open-ended and Money Market Funds

Explains retrieval of Net Asset Value (NAV) for mutual funds and yield data for money market funds.
- **Purchases & Status**: `fund_purchase_em` retrieves open-ended fund subscription statuses, starting amounts, and fees [akshare/fund/fund_em.py:151-157]().

For details, see [Open-ended and Money Market Funds](#3.4.2).

### Fund Holdings and Portfolio Analysis

Documents access to fund portfolio holdings, asset allocation, and manager information.
- **Managers**: Provides data on manager tenure and performance.
- **Portfolio**: Tracks top stock holdings and industry concentration.

For details, see [Fund Holdings and Portfolio Analysis](#3.4.3).

### Fund Ratings and Performance Analysis

Retrieves fund ratings from major agencies (Shanghai Securities, China Merchants, J.A. Jin Xin, Morningstar).
- **Aggregated**: Combines multiple agency stars into a single view.

For details, see [Fund Ratings and Performance Analysis](#3.4.4).

### Fund Dividends and Fees

Covers transaction costs and distribution history.
- **Fees**: Track subscription fees, management fees, and redemption rules.

For details, see [Fund Dividends and Fees](#3.4.5).

## Data Processing Patterns

### Type Conversion

AKShare ensures data usability by converting strings to numeric types and dates using `pd.to_numeric(..., errors="coerce")` [akshare/fund/fund_em.py:206-214]() and `pd.to_datetime(..., errors="coerce").dt.date` [akshare/fund/fund_em.py:203-205]().

### Request Handling

Functions typically use shared request wrappers (`http.get`) and occasionally use `lru_cache` for static mapping data, such as ETF market identifiers (`_fund_etf_code_id_map_em`) [akshare/fund/fund_etf_em.py:17-41]().

Sources: [akshare/fund/fund_em.py:158-215](), [akshare/fund/fund_etf_em.py:17-41](), [akshare/fund/fund_etf_sse.py:40-41]()

---

# Page: ETF and LOF Funds

# ETF and LOF Funds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_500.py](akshare/alternative/alternative_fortune_500.py)
- [akshare/alternative/alternative_movie_yien.py](akshare/alternative/alternative_movie_yien.py)
- [akshare/alternative/alternative_taptap.py](akshare/alternative/alternative_taptap.py)
- [akshare/bond/bond_zh_cov.py](akshare/bond/bond_zh_cov.py)
- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_pcf.py](akshare/fund/fund_etf_pcf.py)
- [akshare/fund/fund_etf_sina.py](akshare/fund/fund_etf_sina.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/fund/fund_etf_ths.py](akshare/fund/fund_etf_ths.py)
- [akshare/fund/fund_info_ths.py](akshare/fund/fund_info_ths.py)
- [akshare/fund/fund_init_ths.py](akshare/fund/fund_init_ths.py)
- [akshare/fund/fund_scale_szse.py](akshare/fund/fund_scale_szse.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)
- [tests/test_fund_etf_pcf.py](tests/test_fund_etf_pcf.py)

</details>



## Purpose and Scope

This page documents the functions for retrieving Exchange-Traded Fund (ETF) and Listed Open-Ended Fund (LOF) market data. ETFs and LOFs are investment funds that trade on stock exchanges like regular stocks, distinguishing them from traditional open-ended funds that only trade at end-of-day net asset values (NAVs).

The functions covered here provide:
- Real-time market quotes (price, volume, turnover, premium/discount rates, and share scale).
- Historical daily price data with adjustment options.
- Intraday minute-level price data.
- Fund share scale, daily volume statistics, and Primary Market Creation/Redemption (PCF) lists from exchanges (SSE/SZSE).

For traditional open-ended fund NAV data, see [Open-ended and Money Market Funds](#4.4.2).

## System Overview

The ETF/LOF data retrieval system integrates multiple primary data sources (Eastmoney, Sina, SSE, SZSE, Tonghuashun) and provides unified pandas DataFrame outputs. Functions follow the naming convention `fund_{type}_{category}_{source}`.

### Code Entity Mapping

The following diagram maps the logical data categories to the specific implementation functions within the `akshare.fund` module.

```mermaid
graph TD
    subgraph "Real-time & Price Data"
        F_ETF_SPOT["fund_etf_spot_em()"]
        F_ETF_HIST["fund_etf_hist_sina()"]
        F_SINA_CAT["fund_etf_category_sina()"]
        F_THS_SPOT["fund_etf_spot_ths()"]
    end

    subgraph "PCF & Holdings Data"
        F_ETF_PCF["fund_etf_pcf()"]
        F_ETF_HOLD["fund_etf_holdings_tx()"]
    end

    subgraph "Exchange Scale Data"
        F_SSE_SCALE["fund_etf_scale_sse()"]
        F_SZSE_SCALE["fund_etf_scale_szse()"]
        F_SZSE_DAILY["fund_scale_daily_szse()"]
    end

    subgraph "Data Source APIs"
        EM_API["Eastmoney Push2 API"]
        SSE_API["SSE CommonQuery & ETFDown API"]
        SZSE_API["SZSE ShowReport & Static API"]
        SINA_API["Sina HQNode & hisdata_klc2 API"]
        TX_API["Tencent Quote API"]
    end

    F_ETF_SPOT --> EM_API
    F_SINA_CAT --> SINA_API
    F_ETF_HIST --> SINA_API
    F_THS_SPOT --> THS_API["THS Net Info API"]

    F_ETF_PCF --> SSE_API
    F_ETF_PCF --> SZSE_API
    F_ETF_HOLD --> F_ETF_PCF
    F_ETF_HOLD --> TX_API

    F_SSE_SCALE --> SSE_API
    F_SZSE_SCALE --> SZSE_API
    F_SZSE_DAILY --> SZSE_API
```

Sources: [akshare/fund/fund_etf_em.py:44-71](), [akshare/fund/fund_etf_sina.py:19-45](), [akshare/fund/fund_etf_pcf.py:100-141](), [akshare/fund/fund_scale_szse.py:28-83]()

## Real-time Market Data

### ETF Real-time Quotes (Eastmoney)
The function `fund_etf_spot_em` retrieves comprehensive real-time market data for all ETFs trading on Chinese exchanges using the Eastmoney `push2delay` API [akshare/fund/fund_etf_em.py:51-71]().

**Key Features:**
- **IOPV Tracking**: Includes `IOPV实时估值` (f441) and `基金折价率` (f402) [akshare/fund/fund_etf_em.py:108-109]().
- **Fund Flow**: Provides detailed order flow metrics like `主力净流入-净额` [akshare/fund/fund_etf_em.py:95-104]().
- **Pagination**: Uses `fetch_paginated_data` to handle large lists of fund results [akshare/fund/fund_etf_em.py:72]().

### Category-based Quotes (Sina & Tonghuashun)
- `fund_etf_category_sina`: Allows filtering by fund type: "封闭式基金" (Closed-end), "ETF基金", or "LOF基金" via Sina JSONP endpoints [akshare/fund/fund_etf_sina.py:17-45]().
- `fund_etf_spot_ths`: Retrieves daily net values and real-time ETF performance metrics from Tonghuashun financial data center [akshare/fund/fund_etf_ths.py:110-120]().

Sources: [akshare/fund/fund_etf_em.py:44-154](), [akshare/fund/fund_etf_sina.py:17-115](), [akshare/fund/fund_etf_ths.py:110-120]()

## Historical Price Data

Historical data functions support price adjustment for corporate actions. The adjustment logic typically handles splits and dividends to provide a continuous series.

### Adjustment Types
- **qfq (Forward)**: Adjusts historical prices relative to the current price.
- **hfq (Backward)**: Adjusts the current price relative to historical prices.

### ETF Historical Data (Sina)
The function `fund_etf_hist_sina` retrieves daily OHLCV data. It employs a specialized JavaScript decoder `hk_js_decode` to decrypt the response from Sina's servers (`klc_kl.js`) [akshare/fund/fund_etf_sina.py:118-136](). Additionally, `fund_etf_dividend_sina` extracts cumulative distributions from Sina hfq factor files [akshare/fund/fund_etf_sina.py:154-190]().

Sources: [akshare/fund/fund_etf_sina.py:118-190]()

## PCF Lists and Constituent Valuation

Primary Market Creation/Redemption (PCF) lists published daily by the Shanghai and Shenzhen stock exchanges detail the basket of securities required or permitted for subscription and redemption of ETFs.

### PCF Retrieval and Parsing (`fund_etf_pcf`)
The function `fund_etf_pcf(symbol)` automatically determines the exchange based on the ETF code prefix (`15` for SZSE, `5` for SSE), queries the respective exchange static documentation or reporting endpoint, and parses the XML structure via `_parse_pcf` [akshare/fund/fund_etf_pcf.py:109-141](). 
- Handles encoding fallbacks (`utf-8-sig` to `gb18030`).
- Normalizes XML namespaces and extracts metadata such as `NAVperCU` (申赎单位净值), `CashComponent` (现金差额), and component securities [akshare/fund/fund_etf_pcf.py:20-96]().

### Basket Valuation (`fund_etf_holdings_tx`)
The function `fund_etf_holdings_tx(symbol)` combines the PCF basket with batch Tencent real-time quotes (`_quote_prices`) and currency exchange rates to calculate the market value and percentage breakdown (`市值占比`) of each constituent security [akshare/fund/fund_etf_pcf.py:144-188]().

Sources: [akshare/fund/fund_etf_pcf.py:20-188](), [tests/test_fund_etf_pcf.py:1-210]()

## Fund Scale and Share Data

Tracking the "Scale" (number of shares) is critical for ETFs and LOFs to understand liquidity and capital flows.

### Exchange-Specific Scale Retrieval
1.  **SSE (Shanghai)**: `fund_etf_scale_sse(date)` queries the `COMMON_SSE_ZQPZ_ETFZL_XXPL_ETFGM_SEARCH_L` SQL ID via the SSE common query interface [akshare/fund/fund_etf_sse.py:13-33]().
2.  **SZSE (Shenzhen)**: `fund_etf_scale_szse()` retrieves the current ETF list and share counts in Excel format [akshare/fund/fund_etf_szse.py:16-38]().
3.  **SZSE Daily History**: `fund_scale_daily_szse(start_date, end_date, symbol)` provides historical share scale for ETF, LOF, or REITs by targeting the `scsj_fund_jjgm` catalog [akshare/fund/fund_scale_szse.py:28-83]().

### Data Flow: SZSE Scale Retrieval
The following diagram shows how AKShare interacts with the SZSE API to fetch and process fund scale Excel files.

```mermaid
sequenceDiagram
    participant U as User
    participant AK as fund_scale_daily_szse
    participant SZSE as fund.szse.cn (API)
    
    U->>AK: Call with start_date, end_date, symbol
    AK->>AK: Validate dates & map symbol ("ETF" -> "jjlb": "ETF")
    AK->>SZSE: GET /api/report/ShowReport?SHOWTYPE=xlsx&CATALOGID=scsj_fund_jjgm
    SZSE-->>AK: Binary Excel Content
    AK->>AK: pd.read_excel(io.BytesIO(r.content))
    AK->>AK: Clean column names ("基金规模(份)" -> "基金份额")
    AK->>AK: Format "基金代码" (zfill 6)
    AK-->>U: Return cleaned pd.DataFrame
```

Sources: [akshare/fund/fund_scale_szse.py:28-121](), [akshare/fund/fund_etf_szse.py:16-64]()

## Summary of Key Functions

| Function | Source | Type | Description |
| :--- | :--- | :--- | :--- |
| `fund_etf_spot_em` | Eastmoney | Real-time | 37 columns including IOPV and fund flow [akshare/fund/fund_etf_em.py:44]() |
| `fund_etf_hist_sina` | Sina | Historical | Daily OHLCV with JS decryption [akshare/fund/fund_etf_sina.py:118]() |
| `fund_etf_pcf` | SSE/SZSE | PCF | Daily creation/redemption component lists [akshare/fund/fund_etf_pcf.py:99]() |
| `fund_etf_holdings_tx` | Tencent | Valuation | Basket security valuation and weights [akshare/fund/fund_etf_pcf.py:163]() |
| `fund_etf_scale_sse` | SSE | Scale | Daily share counts for Shanghai ETFs [akshare/fund/fund_etf_sse.py:13]() |
| `fund_scale_daily_szse` | SZSE | Scale | Historical share scale for SZSE ETF/LOF/REITs [akshare/fund/fund_scale_szse.py:28]() |
| `fund_etf_spot_ths` | Tonghuashun | Real-time | ETF daily rates and quotes [akshare/fund/fund_etf_ths.py:110]() |

Sources: [akshare/fund/fund_etf_em.py:44](), [akshare/fund/fund_etf_sina.py:118](), [akshare/fund/fund_etf_pcf.py:99-163](), [akshare/fund/fund_etf_sse.py:13](), [akshare/fund/fund_scale_szse.py:28](), [akshare/fund/fund_etf_ths.py:110]()

## Implementation Details

### Data Cleaning and Validation Patterns
Most functions implement a standardized pipeline:
1.  **Renaming**: Mapping raw API keys to readable Chinese headers (`代码`, `名称`) [akshare/fund/fund_etf_em.py:73-113]().
2.  **Numeric Conversion**: Using `pd.to_numeric(..., errors='coerce')` to ensure mathematical compatibility [akshare/fund/fund_etf_em.py:155-177]().
3.  **Date Parsing**: Converting strings to `datetime.date` objects [akshare/fund/fund_scale_szse.py:105-107]().
4.  **XML/JSON Parsing Robustness**: `fund_etf_pcf` handles arbitrary namespace stripping via `node.tag = node.tag.rsplit('}', 1)[-1]` to ensure uniform parsing across exchange format shifts [akshare/fund/fund_etf_pcf.py:30-31]().

Sources: [akshare/fund/fund_etf_em.py:73-177](), [akshare/fund/fund_etf_pcf.py:20-96](), [akshare/fund/fund_scale_szse.py:88-121]()

---

# Page: Open-ended and Money Market Funds

# Open-ended and Money Market Funds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/crypto/crypto_bitcoin_cme.py](akshare/crypto/crypto_bitcoin_cme.py)
- [akshare/fund/fund_announcement_em.py](akshare/fund/fund_announcement_em.py)
- [akshare/fund/fund_aum_em.py](akshare/fund/fund_aum_em.py)
- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/fund/fund_overview_em.py](akshare/fund/fund_overview_em.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)

</details>



## Purpose and Scope

This page documents the retrieval of net asset value (NAV) data for open-ended funds, money market funds, asset under management (AUM), announcements, and financial management funds from Eastmoney (东方财富网) and other providers. These functions provide both real-time snapshots and complete historical data for fund performance analysis, subscriptions, and corporate actions.

For exchange-traded fund data (ETFs and LOFs), see [ETF and LOF Funds](#4.4.1). For fund holdings and portfolio data, see [Fund Holdings and Portfolio Analysis](#4.4.3).

## System Overview

AKShare provides primary interfaces for accessing open-ended and money market fund data, primarily sourced from Eastmoney's Tiantian Fund platform. The system distinguishes between fund categories, each with real-time and historical data endpoints.

### Natural Language to Code Entity Mapping: Fund Types

The following diagram maps the natural language concepts of fund categories to the specific code entities and data sources used in the library.

```mermaid
graph TB
    subgraph "Data Source Space"
        EM_WEB["fund.eastmoney.com<br/>Web Interface"]
        EM_API["api.fund.eastmoney.com<br/>API Backend"]
        EM_F10["fundf10.eastmoney.com<br/>Fund Archive"]
    end
    
    subgraph "Code Entity Space (akshare/fund/)"
        NAME_EM["fund_name_em()<br/>Basic fund list"]
        PURCHASE_EM["fund_purchase_em()<br/>Purchase/Redemption status"]
        OVERVIEW_EM["fund_overview_em()<br/>Fund profile / basic info"]
        AUM_EM["fund_aum_em()<br/>Fund AUM ranking"]
        ANNOUNCE_EM["fund_announcement_dividend_em()<br/>Fund dividends & reports"]
    end
    
    subgraph "Natural Language Space"
        CONCEPT1["'All Funds List'"]
        CONCEPT2["'Fund Purchase Status'"]
        CONCEPT3["'Fund Overview Profile'"]
        CONCEPT4["'Fund Company AUM'"]
        CONCEPT5["'Fund Announcements'"]
    end

    EM_WEB --> NAME_EM
    EM_WEB --> PURCHASE_EM
    EM_F10 --> OVERVIEW_EM
    EM_WEB --> AUM_EM
    EM_API --> ANNOUNCE_EM
    
    CONCEPT1 --- NAME_EM
    CONCEPT2 --- PURCHASE_EM
    CONCEPT3 --- OVERVIEW_EM
    CONCEPT4 --- AUM_EM
    CONCEPT5 --- ANNOUNCE_EM
```

Sources: [akshare/fund/fund_em.py:151-215](), [akshare/fund/fund_overview_em.py:16-39](), [akshare/fund/fund_aum_em.py:15-43](), [akshare/fund/fund_announcement_em.py:16-54]()

## Fund Basic Information and Purchase Status

Retrieving fund metadata and purchase/redemption operational constraints is essential for processing fund series.

### Purchase and Redemption Status
The `fund_purchase_em` function retrieves subscription, redemption status, and daily limits for open-ended and money market funds from Eastmoney `Data/Fund_JJJZ_Data.aspx` [akshare/fund/fund_em.py:158-165]().

- **Function**: `fund_purchase_em()` [akshare/fund/fund_em.py:151-157]()
- **Implementation**: It issues an HTTP GET request with parameters `t=8`, `page=1,50000`, `js=reData` [akshare/fund/fund_em.py:158-164](), parses the JSON-like text response [akshare/fund/fund_em.py:167](), and maps properties to a structured DataFrame containing columns like `基金代码`, `申购状态`, `赎回状态`, `购买起点`, and `日累计限定金额` [akshare/fund/fund_em.py:171-214]().

### Individual Fund Profile
The `fund_overview_em` function fetches the "Fund Archive" (基金档案) basic profile details for a specific fund code [akshare/fund/fund_overview_em.py:16-38]().

```mermaid
graph LR
    subgraph "Execution Flow"
        START["fund_overview_em(symbol)"] --> REQ["http.get(url)"]
        REQ --> PARSE["pd.read_html(StringIO(r.text))"]
        PARSE --> EXTRACT["Extract row[0]:row[1]<br/>from last HTML table"]
        EXTRACT --> OUT["DataFrame (Single Row Key-Value)"]
    end
```

Sources: [akshare/fund/fund_overview_em.py:16-39]()

## Open-ended Funds Data Retrieval

### Real-time Net Asset Values and Estimations
Open-ended fund values are tracked via daily index estimations and net asset value endpoints.

- **Data Updates**: Valuation data and announcements typically update between **16:00-23:00 Beijing time**.
- **Key Columns**: `基金代码`, `基金名称`, `单位净值`, `累计净值`, `日增长率`, `申购状态`, `赎回状态`.

Sources: [akshare/fund/fund_em.py:34-148]()

## Money Market Funds and Asset Under Management (AUM)

### Money Market Funds (MMF) Metrics
Money market funds report **万份收益** (income per 10,000 shares) and **7日年化收益率** (7-day annualized return), which are captured within the broader fund data grid interfaces like `fund_purchase_em()` [akshare/fund/fund_em.py:176]().

### Fund Company AUM and Market Scale
The library provides comprehensive scale and Asset Under Management (AUM) data via `akshare/fund/fund_aum_em.py` [akshare/fund/fund_aum_em.py:1-107]():
- `fund_aum_em()`: Fetches fund company AUM rankings, total management scale, total fund counts, and manager counts [akshare/fund/fund_aum_em.py:15-43]().
- `fund_aum_trend_em()`: Retrieves historical fund market total scale trend time-series charts [akshare/fund/fund_aum_trend_em.py:46-62]().
- `fund_aum_hist_em(year)`: Extracts historical AUM rankings broken down by fund types (股票型, 混合型, 债券型, 指数型, QDII, 货币型) [akshare/fund/fund_aum_em.py:65-96]().

Sources: [akshare/fund/fund_aum_em.py:15-96]()

## Fund Announcements and Corporate Actions

The library tracks fund announcements, dividends, regular reports, and personnel adjustments via `akshare/fund/fund_announcement_em.py` [akshare/fund/fund_announcement_em.py:1-146]().

### Data Flow: Fund Announcement Retrieval

```mermaid
sequenceDiagram
    participant U as User
    participant AK as fund_announcement_dividend_em / report_em
    participant EM as api.fund.eastmoney.com/f10/JJGG
    
    U->>AK: call(symbol="000001")
    AK->>EM: HTTP GET with fundcode, pageIndex=1, type=2/3/4
    EM-->>AK: JSON response containing Data array
    Note over AK: Parse DataFrame, sort by Announcement Date
    AK-->>U: Standardized announcement list DataFrame
```

Available announcement functions include:
- `fund_announcement_dividend_em(symbol)`: Retrieves dividend distribution and bonus share announcements (`type="2"`) [akshare/fund/fund_announcement_em.py:16-54]().
- `fund_announcement_report_em(symbol)`: Fetches regular periodic reports (`type="3"`) [akshare/fund/fund_announcement_em.py:57-95]().
- `fund_announcement_personnel_em(symbol)`: Accesses fund manager personnel adjustment announcements (`type="4"`) [akshare/fund/fund_announcement_em.py:98-136]().

Sources: [akshare/fund/fund_announcement_em.py:16-136]()

## Implementation Details: Data Standardization

AKShare applies standard transformations to raw fund data to ensure consistency across sources:

1.  **Type Conversion**: Columns such as `购买起点`, `日累计限定金额`, and `手续费` are normalized using `pd.to_numeric(..., errors="coerce")` [akshare/fund/fund_em.py:209-214]().
2.  **Date Parsing**: Fields like `下一开放日`, `成立时间`, and `公告日期` are converted to standard `datetime.date` objects via `.dt.date` [akshare/fund/fund_em.py:203-205](), [akshare/fund/fund_aum_em.py:42](), [akshare/fund/fund_announcement_em.py:53]().
3.  **JSON / JSONish Text Decoding**: For custom JavaScript payload responses, helper modules like `akshare/utils/jsonish.py` parse dictionaries stripped from wrapper variables [akshare/fund/fund_em.py:167]().

Sources: [akshare/fund/fund_em.py:167-214](), [akshare/fund/fund_aum_em.py:36-42](), [akshare/fund/fund_announcement_em.py:53]()

---

# Page: Fund Holdings and Portfolio Analysis

# Fund Holdings and Portfolio Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_forbes_500.py](akshare/alternative/alternative_fortune_forbes_500.py)
- [akshare/alternative/alternative_sunrise_tad.py](akshare/alternative/alternative_sunrise_tad.py)
- [akshare/bond/bond_convert.py](akshare/bond/bond_convert.py)
- [akshare/bond/bond_zh_sina.py](akshare/bond/bond_zh_sina.py)
- [akshare/energy/energy_carbon.py](akshare/energy/energy_carbon.py)
- [akshare/fund/fund_amac.py](akshare/fund/fund_amac.py)
- [akshare/fund/fund_init_em.py](akshare/fund/fund_init_em.py)
- [akshare/fund/fund_manager.py](akshare/fund/fund_manager.py)
- [akshare/fund/fund_portfolio_em.py](akshare/fund/fund_portfolio_em.py)
- [akshare/futures/futures_rule.py](akshare/futures/futures_rule.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of AKShare's fund holdings and portfolio analysis module. These functions retrieve granular portfolio allocations, asset distributions, industry concentrations, fund manager track records, and Asset Management Association of China (AMAC) private fund / institutional data.

For basic fund NAV and pricing data, see [3.4.2](). For fund performance metrics and ratings, see [3.4.4](). For dividend and fee information, see [3.4.5]().

Sources: [akshare/fund/fund_portfolio_em.py:1-7](), [akshare/fund/fund_amac.py:1-7]()

## Overview of Fund Portfolio and Holdings Architecture

The fund portfolio and holdings module aggregates data across multiple financial portals, primarily East Money (`fundf10.eastmoney.com`) and the Asset Management Association of China (`gs.amac.org.cn`). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_HOLD["Fund Stock/Bond Holdings"]
        NL_ALLOC["Industry Allocation"]
        NL_MAN["Fund Managers & AUM"]
        NL_AMAC["AMAC Private Funds & Members"]
    end
    
    subgraph "CodeEntitySpace"
        FN_HOLD[pi/akshare/fund/fund_portfolio_em.py::fund_portfolio_hold_em]
        FN_BOND[pi/akshare/fund/fund_portfolio_em.py::fund_portfolio_bond_hold_em]
        FN_ARCH[pi/akshare/fund/fund_portfolio_em.py::_get_fund_archives_data]
        FN_MAN[pi/akshare/fund/fund_manager.py::fund_manager_em]
        FN_AMAC[pi/akshare/fund/fund_amac.py::amac_member_info]
        FN_PERS[pi/akshare/fund/fund_amac.py::amac_person_fund_org_list]
    end
    
    NL_HOLD --> FN_ARCH
    FN_ARCH --> FN_HOLD
    FN_ARCH --> FN_BOND
    NL_ALLOC --> FN_HOLD
    NL_MAN --> FN_MAN
    NL_AMAC --> FN_AMAC
    NL_AMAC --> FN_PERS
```

Sources: [akshare/fund/fund_portfolio_em.py:23-180](), [akshare/fund/fund_manager.py:16-96](), [akshare/fund/fund_amac.py:47-196]()

## Portfolio Holdings and Asset Allocation

### Archive Data Retrieval Pattern

East Money exposes fund archive details via `FundArchivesDatas.aspx`. Because responses typically return JavaScript wrapper snippets (`var apidata = {...};`), AKShare implements a centralized request and text-slicing handler `_get_fund_archives_data` in [akshare/fund/fund_portfolio_em.py:23-81]().

```mermaid
graph LR
    subgraph "RequestExecution"
        REQ[pi/akshare/utils/http.py::http.get]
        PARAMS["Params: type, code, rt, topline, year"]
    end
    
    subgraph "ParsingPipeline"
        SLIC["Text Slicing & JavaScript Object Extraction"]
        JSON[pi/akshare/utils/jsonish.py::jsonish.loads]
        BS[bs4.BeautifulSoup]
    end
    
    subgraph "DataFrameOutput"
        DF[pandas.DataFrame]
    end
    
    REQ --> SLIC
    SLIC --> JSON
    JSON --> BS
    BS --> DF
```

Sources: [akshare/fund/fund_portfolio_em.py:23-81]()

### Stock and Bond Holding Interfaces

1.  **Fund Stock Holdings**: `fund_portfolio_hold_em(symbol, date)` queries historical quarterly stock positions [akshare/fund/fund_portfolio_em.py:84-159]().
2.  **Fund Bond Holdings**: `fund_portfolio_bond_hold_em(symbol, date)` parses fixed-income asset allocations [akshare/fund/fund_portfolio_em.py:162-210]().

| Field | Type | Description |
|-------|------|-------------|
| 序号 | int | Position index ranking |
| 股票代码 / 债券代码 | object | Security ticker code |
| 股票名称 / 债券名称 | object | Security display name |
| 占净值比例 | float64 | Percentage of fund NAV (%) |
| 持股数 | float64 | Number of shares / bonds held (in 10k units) |
| 持仓市值 | float64 | Total market value (in 10k CNY) |
| 季度 | object | Reporting period descriptor |

Sources: [akshare/fund/fund_portfolio_em.py:107-115](), [akshare/fund/fund_portfolio_em.py:196-205]()

## Fund Manager and Institutional Information

### Manager Analytics

The `fund_manager_em` function pulls fund manager profiles from East Money's portfolio interface, unpacking multi-fund mappings via Pandas `explode` [akshare/fund/fund_manager.py:16-96]().

```mermaid
graph TB
    subgraph "DataExtraction"
        REQ_MGR[pi/akshare/utils/http.py::http.get]
        PARSE_JSON[pi/akshare/utils/jsonish.py::jsonish.loads]
    end
    
    subgraph "TransformationPipeline"
        EXPLODE[pandas.DataFrame.explode]
        CONV[pandas.to_numeric]
    end
    
    subgraph "OutputSchema"
        MGR_DF[pandas.DataFrame: 姓名, 所属公司, 现任基金代码, 累计从业时间, 现任基金资产总规模, 现任基金最佳回报]
    end
    
    REQ_MGR --> PARSE_JSON
    PARSE_JSON --> EXPLODE
    EXPLODE --> CONV
    CONV --> MGR_DF
```

Sources: [akshare/fund/fund_manager.py:16-96]()

### AMAC Private Fund and Member Data

The module integrates with the Asset Management Association of China (AMAC) via `akshare/fund/fund_amac.py`. It features custom SSL adapter configurations (`_LegacySSLAdapter`) to negotiate handshakes with legacy endpoints lacking RFC 5746 support [akshare/fund/fund_amac.py:199-215]().

- `amac_member_info()`: Retrieves member institution information, membership codes, and primary investment types [akshare/fund/fund_amac.py:47-94]().
- `amac_person_fund_org_list(symbol)`: Queries qualification registrations across organization types (e.g., private fund managers `私募基金管理人`, securities companies `证券公司`) [akshare/fund/fund_amac.py:99-196]().

Sources: [akshare/fund/fund_amac.py:47-196](), [akshare/fund/fund_amac.py:199-215]()

## Data Standardization and Processing Pipeline

All functions in this module share a consistent data pipeline:

1.  **HTTP Request Layer**: Utilizes `akshare.utils.http.get` and `http.post` with robust headers [akshare/fund/fund_portfolio_em.py:66](), [akshare/fund/fund_amac.py:29]()
2.  **Decoding and Parsing**: Employs `jsonish.loads` for non-standard JSON and JS objects [akshare/fund/fund_portfolio_em.py:78](), `BeautifulSoup` for HTML parsing [akshare/fund/fund_portfolio_em.py:101]()
3.  **Data Cleaning**: Strips percentage symbols, removes commas from numeric strings, and enforces `pd.to_numeric` with `errors="coerce"` [akshare/fund/fund_portfolio_em.py:124-154]()
4.  **Standardized Output**: Returns a strictly typed `pandas.DataFrame` [akshare/fund/fund_portfolio_em.py:159]()

Sources: [akshare/fund/fund_portfolio_em.py:23-159](), [akshare/fund/fund_amac.py:24-94]()

---

# Page: Fund Ratings and Performance Analysis

# Fund Ratings and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_rank_em.py](akshare/fund/fund_rank_em.py)
- [akshare/fund/fund_rating.py](akshare/fund/fund_rating.py)
- [akshare/futures/futures_index_sina.py](akshare/futures/futures_index_sina.py)
- [akshare/futures/futures_zh_sina.py](akshare/futures/futures_zh_sina.py)
- [akshare/stock/board/stock_board_concept_ths.py](akshare/stock/board/stock_board_concept_ths.py)
- [akshare/stock/board/stock_board_industry_ths.py](akshare/stock/board/stock_board_industry_ths.py)
- [akshare/stock/quote/stock_zh_ah_tx.py](akshare/stock/quote/stock_zh_ah_tx.py)

</details>



## Purpose and Scope

This page documents the fund rating and performance analysis data retrieval modules in AKShare. It covers functions that fetch multi-agency performance ratings, risk-adjusted returns, rankings, and historical evaluation metrics for mutual funds and open-ended funds from portals like Eastmoney.

For general fund net asset values and money market fund yields, see [Open-ended and Money Market Funds](#4.4.2). For asset allocation and portfolio holdings, see [Fund Holdings and Portfolio Analysis](#4.4.3).

## Rating Agency System Architecture

The fund rating and ranking system integrates evaluation models from multiple financial rating agencies and data providers, fetching raw data via HTTP requests handled by `akshare.utils.http` [akshare/fund/fund_rating.py:12]().

```mermaid
graph TB
    subgraph "External Data Providers"
        PortalAll["fund.eastmoney.com/data/fundrating.html"]
        PortalSH["fund.eastmoney.com/data/fundrating_3.html"]
        PortalZS["fund.eastmoney.com/data/fundrating_2.html"]
        RankEndpoint["fund.eastmoney.com/data/rankhandler.aspx"]
    end

    subgraph "Code Entity Space - akshare.fund"
        HttpCall["akshare.utils.http.get()"]
        FuncAll["akshare.fund.fund_rating.fund_rating_all()"]
        FuncSH["akshare.fund.fund_rating.fund_rating_sh()"]
        FuncZS["akshare.fund.fund_rating.fund_rating_zs()"]
        FuncRank["akshare.fund.fund_rank_em.fund_open_fund_rank_em()"]
    end

    subgraph "Standardized Output DataFrames"
        OutAll["Consolidated Ratings DataFrame"]
        OutSH["Shanghai Securities 3Y/5Y DataFrame"]
        OutZS["China Merchants 3Y DataFrame"]
        OutRank["Open Fund Ranking DataFrame"]
    end

    PortalAll --> HttpCall
    PortalSH --> HttpCall
    PortalZS --> HttpCall
    RankEndpoint --> HttpCall

    HttpCall --> FuncAll
    HttpCall --> FuncSH
    HttpCall --> FuncZS
    HttpCall --> FuncRank

    FuncAll --> OutAll
    FuncSH --> OutSH
    FuncZS --> OutZS
    FuncRank --> OutRank

    style HttpCall fill:#f9f9f9
    style FuncAll fill:#f9f9f9
    style FuncSH fill:#f9f9f9
    style FuncZS fill:#f9f9f9
    style FuncRank fill:#f9f9f9
```

**Sources:** [akshare/fund/fund_rating.py:1-376](), [akshare/fund/fund_rank_em.py:33-149]()

## Data Retrieval Functions

### fund_rating_all

The `fund_rating_all()` function retrieves a consolidated summary of fund ratings across all reporting agencies [akshare/fund/fund_rating.py:15-21]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:15]()
* **Target URL:** `https://fund.eastmoney.com/data/fundrating.html` [akshare/fund/fund_rating.py:22]()
* **Implementation Details:** Utilizes `BeautifulSoup` to locate the script tag embedded inside the `div` with `id="fundinfo"`. It parses the JavaScript variable string containing pipe-delimited records (`|_`), constructs a raw `pandas.DataFrame`, assigns explicit column headers, and converts rating and fee metrics to numeric types [akshare/fund/fund_rating.py:23-88]().

**Sources:** [akshare/fund/fund_rating.py:15-89]()

### fund_rating_sh

The `fund_rating_sh()` function retrieves Shanghai Securities 3-year and 5-year fund ratings for a specific date [akshare/fund/fund_rating.py:91-100]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:91]()
* **Parameters:** `date` (`str`, default `"20230630"`): Evaluation date in `YYYYMMDD` format [akshare/fund/fund_rating.py:92]().
* **Implementation Details:** Validates the requested date against available option values in the HTML `<select id="rqoptions">` dropdown element [akshare/fund/fund_rating.py:103-108](). Constructs the date-specific URL endpoint `https://fund.eastmoney.com/data/fundrating_3_{date}.html`, scrapes the script payload, and parses pipe-separated rating metrics [akshare/fund/fund_rating.py:110-123]().

**Sources:** [akshare/fund/fund_rating.py:91-187]()

### fund_rating_zs

The `fund_rating_zs()` function fetches China Merchants Securities fund evaluation ratings [akshare/fund/fund_rating.py:190-198]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:190]()
* **Parameters:** `date` (`str`, default `"20230331"`): Target evaluation date [akshare/fund/fund_rating.py:194]().
* **Implementation Details:** Follows a validation and parsing pattern parallel to `fund_rating_sh()`, connecting to `https://fund.eastmoney.com/data/fundrating_2.html` to check valid dates before querying `https://fund.eastmoney.com/data/fundrating_2_{date}.html` [akshare/fund/fund_rating.py:199-210]().

**Sources:** [akshare/fund/fund_rating.py:190-376]()

### fund_open_fund_rank_em

The `fund_open_fund_rank_em()` function retrieves comprehensive open-ended fund rankings, multi-period returns, and net asset values from Eastmoney Data Center [akshare/fund/fund_rank_em.py:33-41]().

* **File Location:** `akshare/fund/fund_rank_em.py` [akshare/fund/fund_rank_em.py:33]()
* **Parameters:** `symbol` (`str`, default `"全部"`): Fund category choice among `{"全部", "股票型", "混合型", "债券型", "指数型", "QDII", "FOF"}` [akshare/fund/fund_rank_em.py:37]().
* **Implementation Details:** Sends GET requests to `https://fund.eastmoney.com/data/rankhandler.aspx` with parameters mapping fund types and sorting filters [akshare/fund/fund_rank_em.py:44-71](). Parses JSON response text containing comma-separated row arrays via `jsonish.loads()`, returning a structured performance ranking DataFrame [akshare/fund/fund_rank_em.py:78-148]().

**Sources:** [akshare/fund/fund_rank_em.py:33-149]()

## Data Processing Pipeline and JavaScript Decoding

Fund rating data is embedded inside JavaScript initialization blocks rather than clean HTML tables. AKShare employs a structured extraction pipeline to parse, clean, and cast these payloads into analysis-ready `pandas.DataFrame` objects.

```mermaid
graph LR
    subgraph "Data Extraction Pipeline"
        HTTP["http.get(url)<br/>[akshare/fund/fund_rating.py:23]()"]
        BS["BeautifulSoup(r.text)<br/>[akshare/fund/fund_rating.py:24]()"]
        Script["soup.find(div, id=fundinfo).find(script).string<br/>[akshare/fund/fund_rating.py:25]()"]
    end

    subgraph "String Parsing & Cleaning"
        SplitScript[".split('var')[N].split('=')[1]<br/>[akshare/fund/fund_rating.py:27-29]()"]
        Strip[".strip(';').strip('\"').strip('|')<br/>[akshare/fund/fund_rating.py:30-33]()"]
        SplitRows["[item.split('|') for item in ... split('|_')]<br/>[akshare/fund/fund_rating.py:26-34]()"]
    end

    subgraph "DataFrame Casting"
        DF["pd.DataFrame(data_content)<br/>[akshare/fund/fund_rating.py:36]()"]
        Numeric["pd.to_numeric(..., errors='coerce')<br/>[akshare/fund/fund_rating.py:81-88]()"]
    end

    HTTP --> BS
    BS --> Script
    Script --> SplitScript
    SplitScript --> Strip
    Strip --> SplitRows
    SplitRows --> DF
    DF --> Numeric

    style HTTP fill:#f9f9f9
    style BS fill:#f9f9f9
    style Script fill:#f9f9f9
    style SplitScript fill:#f9f9f9
    style Strip fill:#f9f9f9
    style SplitRows fill:#f9f9f9
    style DF fill:#f9f9f9
    style Numeric fill:#f9f9f9
```

**Sources:** [akshare/fund/fund_rating.py:23-88]()

## Summary of Performance and Rating Interfaces

| Function Name | Source Portal | Primary Target | Key Parameters | Output Metrics |
| :--- | :--- | :--- | :--- | :--- |
| `fund_rating_all()` [akshare/fund/fund_rating.py:15]() | Eastmoney | Consolidated Ratings | None | Multi-agency stars, 5-star count, fees [akshare/fund/fund_rating.py:37-65]() |
| `fund_rating_sh()` [akshare/fund/fund_rating.py:91]() | Eastmoney | Shanghai Securities | `date` [akshare/fund/fund_rating.py:92]() | 3Y/5Y ratings, period change, returns [akshare/fund/fund_rating.py:133-142]() |
| `fund_rating_zs()` [akshare/fund/fund_rating.py:190]() | Eastmoney | China Merchants | `date` [akshare/fund/fund_rating.py:194]() | 3Y ratings, unit NAV, period returns [akshare/fund/fund_rating.py:231-238]() |
| `fund_open_fund_rank_em()` [akshare/fund/fund_rank_em.py:33]() | Eastmoney | Open Fund Ranks | `symbol` [akshare/fund/fund_rank_em.py:37]() | NAV, daily growth, 1w/1m/3m/1y returns [akshare/fund/fund_rank_em.py:90-101]() |
| `fund_exchange_rank_em()` [akshare/fund/fund_rank_em.py:151]() | Eastmoney | Exchange-traded Funds | None | ETF/LOF NAV, accumulation, returns [akshare/fund/fund_rank_em.py:189-200]() |

**Sources:** [akshare/fund/fund_rating.py:15-376](), [akshare/fund/fund_rank_em.py:33-232]()

---

# Page: Fund Dividends and Fees

# Fund Dividends and Fees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bank/bank_cbirc_2020.py](akshare/bank/bank_cbirc_2020.py)
- [akshare/fund/fund_fee_em.py](akshare/fund/fund_fee_em.py)
- [akshare/fund/fund_fhsp_em.py](akshare/fund/fund_fhsp_em.py)
- [akshare/fund/fund_xq.py](akshare/fund/fund_xq.py)
- [akshare/registry.py](akshare/registry.py)
- [akshare/stock/quote/stock_basic_info_xq.py](akshare/stock/quote/stock_basic_info_xq.py)
- [akshare/stock/quote/stock_info_em.py](akshare/stock/quote/stock_info_em.py)
- [akshare/stock/quote/stock_xq.py](akshare/stock/quote/stock_xq.py)

</details>



## Purpose and Scope

This page documents the fund dividend distribution and fee structure data retrieval capabilities in AKShare. This module provides programmatic access to:

- **Dividend Distribution History**: Cash dividends paid by mutual funds and ETFs, including rights registration dates, ex-dividend dates, and payment dates [akshare/fund/fund_fhsp_em.py:18-109]().
- **Fund Splits and Conversions**: Share splits, downward/upward conversions that alter fund unit structures [akshare/fund/fund_fhsp_em.py:112-199]().
- **Dividend Rankings**: Cumulative dividend payout performance rankings across funds [akshare/fund/fund_fhsp_em.py:202-220]().
- **Transaction Fee Structures**: Front-end/back-end subscription fees, redemption fees, and operating expenses (management and custodian fees) with tiered rate discounts [akshare/fund/fund_fee_em.py:19-121]().

Sources: [akshare/fund/fund_fhsp_em.py:1-220](), [akshare/fund/fund_fee_em.py:1-121]()

## System Architecture

The fund dividends and fees module extracts and parses data primarily from Eastmoney (`fund.eastmoney.com` and `fundf10.eastmoney.com`). The architecture relies on robust string evaluations (`ast.literal_eval`) of embedded JavaScript data payloads and BeautifulSoup HTML table scraping.

### Logic Flow and Entity Mapping

The following diagram bridges natural language financial concepts to their corresponding code entities within `akshare/fund/`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DIV_HIST["Dividend Distribution History"]
        SPLIT_HIST["Fund Split / Conversion"]
        DIV_RANK["Cumulative Dividend Ranking"]
        FEE_STRUCT["Subscription, Redemption & Operating Fees"]
    end

    subgraph "Code Entity Space (akshare/fund/)"
        F1["fund_fh_em()"]
        F2["fund_cf_em()"]
        F3["fund_fh_rank_em()"]
        F4["fund_fee_em()"]
    end

    subgraph "Upstream Data Sources"
        EM_API["Eastmoney Data Interface<br/>(fund.eastmoney.com/Data/funddataIndex_Interface.aspx)"]
        EM_F10["Eastmoney F10 Archive<br/>(fundf10.eastmoney.com/jjfl_symbol.html)"]
    end

    DIV_HIST -.-> F1
    SPLIT_HIST -.-> F2
    DIV_RANK -.-> F3
    FEE_STRUCT -.-> F4

    F1 & F2 & F3 --> EM_API
    F4 --> EM_F10
```

Sources: [akshare/fund/fund_fhsp_em.py:18-220](), [akshare/fund/fund_fee_em.py:19-121]()

## Fund Dividend Distribution

### Function: `fund_fh_em()`

The function `ak.fund_fh_em()` retrieves annual fund dividend distribution records from Eastmoney [akshare/fund/fund_fhsp_em.py:18-24]().

**Input Parameters**:
- `year` (`str`): Query year, e.g., `"2025"` [akshare/fund/fund_fhsp_em.py:19]()
- `typ` (`str`): Fund type filter (empty string for all, or choices like `"指数型-股票"`, `"混合型-偏股"`, `"债券型-长债"`, etc.) [akshare/fund/fund_fhsp_em.py:30-33]()
- `rank` (`str`): Sorting field, choice of `{"BZDM", "ABBNAME", "DJR", "FSRQ", "FHFCZ", "FFR"}` [akshare/fund/fund_fhsp_em.py:35-36]()
- `sort` (`str`): Sorting direction `{"asc", "desc"}` [akshare/fund/fund_fhsp_em.py:38]()
- `page` (`int`): Page number to query; `-1` requests all pages with automatic pagination and `tqdm` progress bars [akshare/fund/fund_fhsp_em.py:40]().

**Implementation Details**:
1. Issues an HTTP GET request to `https://fund.eastmoney.com/Data/funddataIndex_Interface.aspx` with `dt="8"` [akshare/fund/fund_fhsp_em.py:53-63]().
2. Parses the response text using `ast.literal_eval` to extract nested lists between `[[` and `;var jjfh_jjgs` [akshare/fund/fund_fhsp_em.py:47-51]().
3. Formats date columns (`权益登记日`, `除息日期`, `分红发放日`) into `datetime.date` objects and ensures numeric casting for dividend values (`分红`) [akshare/fund/fund_fhsp_em.py:105-108]().

### Dividend Timeline Workflow

```mermaid
graph LR
    REG["Rights Registration Date<br/>(权益登记日)"] --> EX["Ex-Dividend Date<br/>(除息日期)"]
    EX --> PAY["Payment Date<br/>(分红发放日)"]
    
    subgraph "Timeline Execution in fund_fh_em()"
        REG -->|"Parse str to datetime.date"| OUT1["Cleaned DataFrame"]
        EX -->|"Parse str to datetime.date"| OUT1
        PAY -->|"Parse str to datetime.date"| OUT1
    end
```

Sources: [akshare/fund/fund_fhsp_em.py:47-108]()

## Fund Splits and Conversions

### Function: `fund_cf_em()`

The function `ak.fund_cf_em()` retrieves fund split and conversion records (such as downward/upward conversions or unit splits) [akshare/fund/fund_fhsp_em.py:112-137]().

**Input Parameters**:
- `year` (`str`): Query year [akshare/fund/fund_fhsp_em.py:113]()
- `typ` (`str`): Fund type filter [akshare/fund/fund_fhsp_em.py:124-126]()
- `rank` (`str`): Sorting field `{"BZDM", "ABBNAME", "FSRQ", "FHFCZ"}` [akshare/fund/fund_fhsp_em.py:128-129]()
- `sort` (`str`): `{"asc", "desc"}` [akshare/fund/fund_fhsp_em.py:131]()
- `page` (`int`): Page index, `-1` for all pages [akshare/fund/fund_fhsp_em.py:133-134]()

**Implementation Details**:
- Requests data with `dt="9"` from the Eastmoney index interface [akshare/fund/fund_fhsp_em.py:147-156]().
- Extracts split conversion date, type, and conversion ratio per share [akshare/fund/fund_fhsp_em.py:189-191]().

Sources: [akshare/fund/fund_fhsp_em.py:112-199]()

## Fund Fee Structures

### Function: `fund_fee_em()`

The function `ak.fund_fee_em()` extracts detailed purchase, redemption, and operating cost schedules from Eastmoney Fund F10 profile pages (`https://fundf10.eastmoney.com/jjfl_{symbol}.html`) [akshare/fund/fund_fee_em.py:19-30]().

**Input Parameters**:
- `symbol` (`str`): 6-digit fund code, e.g., `"015641"` [akshare/fund/fund_fee_em.py:19]()
- `indicator` (`str`): Target fee or rule table, choice of `{"交易状态", "申购与赎回金额", "交易确认日", "运作费用", "认购费率（前端）", "认购费率（后端）", "申购费率（前端）", "赎回费率"}` [akshare/fund/fund_fee_em.py:25]()

### Fee Parsing Architecture

```mermaid
graph TD
    subgraph "HTTP & HTML Parsing"
        REQ["http.get(jjfl_symbol.html)"] --> BS["BeautifulSoup(html.parser)"]
        BS --> FIND["Find all 'h4' with class 't'"]
    end

    subgraph "Table Extraction & Normalization"
        FIND --> MATCH{Match Indicator}
        MATCH -->|申购与赎回金额| CONCAT["Concatenate table[0] and table[1]"]
        MATCH -->|认购/申购费率| SPLIT["Split '原费率|天天基金优惠费率'"]
        MATCH -->|运作费用/交易状态| RAW["Extract HTML table via StringIO"]
    end
```

Sources: [akshare/fund/fund_fee_em.py:30-121]()

## Data Update Frequency and Limitations

| Data Type | Source Endpoint | Update Frequency | Key Parsing Mechanism |
|-----------|----------------|------------------|------------------------|
| Fund Dividends (`fund_fh_em`) | Eastmoney Index Interface (`dt=8`) | Daily / Annual | `ast.literal_eval` on JS payload |
| Fund Splits (`fund_cf_em`) | Eastmoney Index Interface (`dt=9`) | As announced | `ast.literal_eval` on JS payload |
| Fund Fees (`fund_fee_em`) | Eastmoney F10 Archive | Static / Periodic | `BeautifulSoup` + `pd.read_html` |

**Limitations**:
- **DOM Dependencies**: `fund_fee_em` relies strictly on HTML tag structure (`h4.t` elements and adjacent tables) on Eastmoney F10 pages. Upstream web layout modifications can affect parsing stability [akshare/fund/fund_fee_em.py:34-40]().
- **Pagination Overhead**: Requesting `page=-1` for historical dividend or split datasets triggers sequential page iteration via `tqdm`, which may incur network latency for large multi-page queries [akshare/fund/fund_fhsp_em.py:65-74]().

Sources: [akshare/fund/fund_fhsp_em.py:1-220](), [akshare/fund/fund_fee_em.py:1-121]()

---

# Page: Foreign Exchange

# Foreign Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fx/fx_c_swap_cm.py](akshare/fx/fx_c_swap_cm.py)
- [akshare/fx/fx_quote_baidu.py](akshare/fx/fx_quote_baidu.py)
- [akshare/fx/fx_safe.py](akshare/fx/fx_safe.py)
- [akshare/high_freq/high_freq_sp500.py](akshare/high_freq/high_freq_sp500.py)
- [akshare/index/index_option_qvix.py](akshare/index/index_option_qvix.py)
- [akshare/index/index_stock_zh_csindex.py](akshare/index/index_stock_zh_csindex.py)
- [akshare/interest_rate/interest_rate_central_bank.py](akshare/interest_rate/interest_rate_central_bank.py)
- [akshare/interest_rate/interest_rate_repo.py](akshare/interest_rate/interest_rate_repo.py)
- [akshare/stock/finance/stock_three_report_em.py](akshare/stock/finance/stock_three_report_em.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/bond/bond.md](docs/data/bond/bond.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/fund/fund_private.md](docs/data/fund/fund_private.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/fx/fx.md](docs/data/fx/fx.md)
- [docs/data/option/option.md](docs/data/option/option.md)

</details>



## Purpose and Scope

This document covers the Foreign Exchange (Forex) data functionality in AKShare, providing comprehensive access to forex market data from multiple authoritative sources in China. The module retrieves:

- **Spot Rates**: Real-time exchange rates for currency pairs from platforms like Eastmoney, CFETS, and Baidu.
- **Swap Curves**: RMB foreign exchange swap and forward pricing curves provided by the China Foreign Exchange Trade System (CFETS).
- **Historical Data**: Exchange rate time series spanning retail platforms, Bank of China quotations, and the State Administration of Foreign Exchange (SAFE).
- **Sentiment Data & Reference Rates**: Speculative positioning and official intermediate pricing.

Sources: [docs/data/fx/fx.md:1-12](), [akshare/fx/fx_c_swap_cm.py:1-7]()

## Architecture Overview

The Foreign Exchange module integrates with multiple upstream data providers. The following diagram bridges natural language data categories to the concrete Python code entities implemented across the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        N1["Real-time Spot Quotes"]
        N2["Historical Exchange Rates"]
        N3["CFETS Swap Curves"]
        N4["BOC / Sina Card Rates"]
        N5["Baidu Forex Rankings"]
    end

    subgraph "Code Entity Space"
        E1["akshare/fx/fx_c_swap_cm.py -> fx_c_swap_cm()"]
        E2["akshare/fx/fx_quote_baidu.py -> fx_quote_baidu()"]
        E3["docs/data/fx/fx.md -> forex_spot_em()"]
        E4["docs/data/fx/fx.md -> forex_hist_em()"]
        E5["docs/data/fx/fx.md -> currency_boc_sina()"]
    end

    N1 --> E3
    N2 --> E4
    N3 --> E1
    N4 --> E5
    N5 --> E2
```

**Foreign Exchange Function Summary**

| Function | Source | Data Type | Update Frequency |
|----------|--------|-----------|------------------|
| `forex_spot_em` | Eastmoney | All pairs real-time | Real-time |
| `forex_hist_em` | Eastmoney | Single pair history | Daily |
| `fx_c_swap_cm` | CFETS | C-Swap curve | Daily |
| `currency_boc_sina` | BOC via Sina | Historical rates | Daily |
| `currency_boc_safe` | SAFE | Middle price | Daily |
| `fx_quote_baidu` | Baidu | Quote rankings | Real-time |

Sources: [docs/data/fx/fx.md:5-172](), [akshare/fx/fx_c_swap_cm.py:14-50]()

## Eastmoney Forex Data

Eastmoney provides retail forex market data, including real-time quotes for approximately 190 currency pairs and daily historical OHLC series.

### forex_spot_em - Real-time Market Quotes

**Function Signature:** `forex_spot_em() -> pd.DataFrame` [docs/data/fx/fx.md:6]()

Retrieves real-time exchange rates for all available currency pairs from Eastmoney's market center.

**Data Flow**

```mermaid
flowchart LR
    subgraph "Execution Flow"
        A["User Call: ak.forex_spot_em()"] --> B["HTTP GET push2.eastmoney.com"]
        B --> C["Parse JSON Response"]
        C --> D["Convert Data Types via pd.to_numeric()"]
        D --> E["Return DataFrame"]
    end
```

**Output Columns:**
- `代码` (str): Currency pair symbol (e.g., `"USDZAR"`) [docs/data/fx/fx.md:25]()
- `名称` (object): Descriptive name (e.g., `"美元兑南非兰特"`) [docs/data/fx/fx.md:26]()
- `最新价` (float64): Latest exchange rate [docs/data/fx/fx.md:27]()
- `涨跌额`, `涨跌幅`, `今开`, `最高`, `最低`, `昨收` [docs/data/fx/fx.md:28-33]()

Sources: [docs/data/fx/fx.md:5-60]()

### forex_hist_em - Historical Exchange Rates

**Function Signature:** `forex_hist_em(symbol: str = "USDCNH") -> pd.DataFrame` [docs/data/fx/fx.md:65]()

Retrieves historical daily OHLC data for a given currency pair symbol.

**Parameters:**
- `symbol` (str): Currency pair identifier, such as `"USDCNH"` [docs/data/fx/fx.md:77]()

Sources: [docs/data/fx/fx.md:62-120]()

## CFETS Interbank Market Data

The China Foreign Exchange Trade System (CFETS) provides interbank pricing curves and fixings.

### fx_c_swap_cm - C-Swap Fixing Curve

**Function Signature:** `fx_c_swap_cm() -> pd.DataFrame` [akshare/fx/fx_c_swap_cm.py:14]()

Retrieves the official USD/CNY C-Swap fixing curve from the China Money portal via `http.post`.

**Data Flow**

```mermaid
flowchart TB
    subgraph "CFETS Integration Flow"
        F1["fx_c_swap_cm()"] --> F2["http.post(url, data=payload)"]
        F2 --> F3["Extract records from JSON response"]
        F3 --> F4["Rename columns to Chinese schema"]
        F4 --> F5["Convert numeric columns via pd.to_numeric"]
        F5 --> F6["Return pandas.DataFrame"]
    end
```

**Output Columns:**
- `日期时间` (object): Curve timestamp [akshare/fx/fx_c_swap_cm.py:32]()
- `期限品种` (object): Tenor category [akshare/fx/fx_c_swap_cm.py:33]()
- `掉期点(Pips)` (float64): Swap points [akshare/fx/fx_c_swap_cm.py:34]()
- `全价汇率` (float64): All-inclusive forward rate [akshare/fx/fx_c_swap_cm.py:36]()

Sources: [akshare/fx/fx_c_swap_cm.py:14-50]()

## Bank of China and Official Rates

### currency_boc_sina - BOC Historical Rates

**Function Signature:** `currency_boc_sina(symbol: str, start_date: str, end_date: str) -> pd.DataFrame` [docs/data/fx/fx.md:124]()

Retrieves Bank of China historical RMB exchange rate card data via Sina Finance.

**Parameters:**
- `symbol` (str): Currency choice (e.g., `"美元"`, `"欧元"`, `"英镑"`) [docs/data/fx/fx.md:136]()
- `start_date` (str): Start date string in `"YYYYMMDD"` format [docs/data/fx/fx.md:137]()
- `end_date` (str): End date string in `"YYYYMMDD"` format [docs/data/fx/fx.md:138]()

Sources: [docs/data/fx/fx.md:121-175]()

### currency_boc_safe - SAFE Middle Price Data

**Function Signature:** `currency_boc_safe() -> pd.DataFrame` [docs/data/fx/fx.md:180]()

Retrieves official daily central parity rates (middle prices) published by the State Administration of Foreign Exchange (SAFE).

**Quotation Conventions:**
- **Direct Quotation** (per 100 foreign units): USD, EUR, JPY, HKD, GBP, AUD, CAD, NZD, SGD, CHF [docs/data/fx/fx.md:224]()
- **Indirect Quotation** (per 100 RMB): MYR, RUB, ZAR, KRW, AED, SAR, HUF, PLN, DKK, SEK, NOK, TRY, MXN, THB [docs/data/fx/fx.md:224]()

Sources: [docs/data/fx/fx.md:177-245]()

## Alternative Data Sources

### fx_quote_baidu - Baidu FX Quote Rankings

**Function Signature:** `fx_quote_baidu(symbol: str = "人民币", token: str = "") -> pd.DataFrame` [akshare/fx/fx_quote_baidu.py:16]()

Retrieves forex ranking tables from Baidu Finance using pagination and custom headers.

**Data Flow**

```mermaid
flowchart LR
    subgraph "Baidu Ranking Pipeline"
        B1["fx_quote_baidu()"] --> B2["http.get(url, params, headers)"]
        B2 --> B3["Check ResultCode == 0"]
        B3 --> B4["Concatenate lists into DataFrame"]
        B4 --> B5["Format numerical columns and parse percentages"]
        B5 --> B6["Pagination increment by 25"]
    end
```

**Parameters:**
- `symbol` (str): Target quote basis, choice of `{"人民币", "美元"}` [akshare/fx/fx_quote_baidu.py:20]()
- `token` (str): Optional `acs-token` authentication header string [akshare/fx/fx_quote_baidu.py:22]()

Sources: [akshare/fx/fx_quote_baidu.py:16-84]()

---

# Page: Bonds and Fixed Income

# Bonds and Fixed Income

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_car_cpca.py](akshare/alternative/alternative_car_cpca.py)
- [akshare/alternative/alternative_fortune_500.py](akshare/alternative/alternative_fortune_500.py)
- [akshare/alternative/alternative_movie_yien.py](akshare/alternative/alternative_movie_yien.py)
- [akshare/alternative/alternative_taptap.py](akshare/alternative/alternative_taptap.py)
- [akshare/bond/bond_cbond.py](akshare/bond/bond_cbond.py)
- [akshare/bond/bond_china_money.py](akshare/bond/bond_china_money.py)
- [akshare/bond/bond_info_cm.py](akshare/bond/bond_info_cm.py)
- [akshare/bond/bond_zh_cov.py](akshare/bond/bond_zh_cov.py)
- [akshare/bond/cons.py](akshare/bond/cons.py)
- [akshare/fund/fund_etf_ths.py](akshare/fund/fund_etf_ths.py)
- [akshare/fund/fund_info_ths.py](akshare/fund/fund_info_ths.py)
- [akshare/fund/fund_init_ths.py](akshare/fund/fund_init_ths.py)
- [akshare/fund/fund_scale_szse.py](akshare/fund/fund_scale_szse.py)
- [docs/data/interest_rate/interest_rate.md](docs/data/interest_rate/interest_rate.md)
- [docs/data/macro/macro.md](docs/data/macro/macro.md)
- [docs/data/stock/stock.md](docs/data/stock/stock.md)

</details>



## Purpose and Scope

This document covers the bond and fixed income data retrieval capabilities in AKShare. The module provides comprehensive access to various types of bond data from Chinese markets, including basic bond information, market statistics, yield curves, convertible bonds, and repurchase agreements. Functions in this section enable users to retrieve both real-time and historical bond market data, supporting investment analysis, market monitoring, and research applications.

Sources: [akshare/bond/bond_zh_cov.py:1-7](), [akshare/bond/bond_china_money.py:1-7]()

## Bond Data Architecture

AKShare's bond data system is organized around several data sources and bond types. The library offers a consistent interface to access different types of bond data through specialized functions.

### Entity Mapping: Natural Language to Code

The following diagram bridges the conceptual bond data types to the specific Python functions and sources implemented in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Interbank Bonds"]
        B["Convertible Bonds (CB)"]
        C["Yield Curves"]
        D["Market Statistics"]
    end

    subgraph "Code Entity Space"
        direction TB
        F1["bond_info_cm()"]
        F2["bond_zh_hs_cov_spot()"]
        F3["bond_zh_hs_cov_daily()"]
        F4["bond_china_close_return()"]
        F5["bond_index_general_cbond()"]
    end

    subgraph "Data Source Space"
        S1["China Money / CFETS"]
        S2["Sina Finance"]
        S3["China Bond CCDC"]
    end

    A --- F1
    F1 --- S1
    B --- F2
    B --- F3
    F2 --- S2
    F3 --- S2
    C --- F4
    C --- F5
    F4 --- S1
    F5 --- S3
```

Sources: [akshare/bond/bond_zh_cov.py:46-86](), [akshare/bond/bond_info_cm.py:65-179](), [akshare/bond/bond_cbond.py:28-70](), [akshare/bond/bond_china_money.py:126-189]()

## Bond Types and Data Categories

AKShare provides access to multiple types of bonds and related data:

```mermaid
mindmap
  root("Bond Data Categories")
    Bond Basic Information
      "bond_info_cm (Interbank)"
      "bond_info_detail_cm (Details)"
      "bond_info_cm_query (Query Metadata)"
    Yield Curves and Indices
      "bond_china_close_return (CFETS)"
      "bond_index_general_cbond (CCDC Indices)"
      "bond_treasury_index_cbond (Treasury)"
      "bond_new_composite_index_cbond (Composite)"
    Convertible Bonds
      "bond_zh_hs_cov_spot (Sina Spot)"
      "bond_zh_hs_cov_daily (Sina Hist)"
      "bond_zh_hs_cov_min (Minute Data)"
    Repurchase Agreements
      "Repo Rates & Buy Back"
```

Sources: [akshare/bond/bond_zh_cov.py:46-210](), [akshare/bond/bond_china_money.py:126-189](), [akshare/bond/bond_cbond.py:28-189](), [akshare/bond/bond_info_cm.py:65-202]()

## Core Functions and Implementation Details

### Bond Basic Information

The library retrieves bond metadata from the China Foreign Exchange Trade System (CFETS/China Money).

#### Bond Information Query
The `bond_info_cm()` function [akshare/bond/bond_info_cm.py:65]() uses a POST request to the `BondMarketInfoList2` endpoint [akshare/bond/bond_info_cm.py:122](). It supports pagination and filters for bond type, coupon type, and underwriters.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `bond_name` | str | Name of the bond |
| `bond_type` | str | e.g., "短期融资券" |
| `underwriter` | str | e.g., Main underwriter entity name |

Sources: [akshare/bond/bond_info_cm.py:65-179]()

### Yield Curves and Indices

#### China Bond Indices (CCDC)
The module `akshare/bond/bond_cbond.py` provides access to the ChinaBond Index series. It utilizes mapping constants in `akshare/bond/cons.py` to resolve index names to internal IDs.

- **Function**: `bond_index_general_cbond()` [akshare/bond/bond_cbond.py:28]()
- **Source**: `yield.chinabond.com.cn`
- **Logic**: Uses `INDEX_MAPPING`, `PERIOD_MAPPING`, and `INDICATOR_MAPPING` from `cons.py` to construct POST parameters [akshare/bond/bond_cbond.py:43-52]().

#### Closing Yield Curves (CFETS)
The `bond_china_close_return()` function [akshare/bond/bond_china_money.py:126]() retrieves historical yield curves. It requires a registration session via `__bond_register_service()` [akshare/bond/bond_china_money.py:15]() to handle IP-based access restrictions and obtain cookies on the China Money website.

Sources: [akshare/bond/bond_cbond.py:28-111](), [akshare/bond/bond_china_money.py:15-88](), [akshare/bond/bond_china_money.py:126-189]()

### Convertible Bonds (CB)

Convertible bonds are handled through multiple providers, primarily Sina Finance.

#### Data Flow for Convertible Bonds

```mermaid
sequenceDiagram
    participant User
    participant Sina as Sina Finance API
    participant JS as PyMiniRacer / JS Engine
    participant AK as AKShare

    User->>AK: bond_zh_hs_cov_spot()
    AK->>Sina: GET zh_sina_bond_hs_cov_url
    Sina-->>AK: JSON payload
    AK->>User: DataFrame (Spot Quotes)

    User->>AK: bond_zh_hs_cov_daily(symbol)
    AK->>Sina: GET zh_sina_bond_hs_cov_hist_url
    Sina-->>AK: Encrypted JS String
    AK->>JS: Eval hk_js_decode & call d()
    JS-->>AK: Decrypted list of dicts
    AK->>User: DataFrame (Historical Bars)
```

Sources: [akshare/bond/bond_zh_cov.py:46-86]()

#### Key CB Functions
- `bond_zh_hs_cov_spot()`: Fetches real-time price and volume from Sina across paginated endpoints [akshare/bond/bond_zh_cov.py:46-62]().
- `bond_zh_hs_cov_daily()`: Historical daily OHLCV. Uses `py_mini_racer` running `hk_js_decode` to decrypt obfuscated responses [akshare/bond/bond_zh_cov.py:65-86]().
- `bond_zh_hs_cov_min()`: Fetches minute-level intraday data via Eastmoney endpoints [akshare/bond/bond_zh_cov.py:131-210]().

Sources: [akshare/bond/bond_zh_cov.py:46-210]()

## Technical Implementation Patterns

### Pagination Pattern
Many bond interfaces (e.g., ChinaMoney, Sina) implement pagination. AKShare handles this by first determining the total page count or total records and then iterating through the pages using `tqdm` progress bars.

Example from `bond_info_cm`:
1. Initial request to fetch `pageTotal` [akshare/bond/bond_info_cm.py:142]().
2. Loop through `range(1, total_page + 1)` [akshare/bond/bond_info_cm.py:145]().
3. Concatenate results into `big_df` [akshare/bond/bond_info_cm.py:150]().

Sources: [akshare/bond/bond_info_cm.py:140-150]()

---

# Page: Indices

# Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bond/bond_buy_back_em.py](akshare/bond/bond_buy_back_em.py)
- [akshare/bond/bond_em.py](akshare/bond/bond_em.py)
- [akshare/index/index_cni.py](akshare/index/index_cni.py)
- [akshare/index/index_csindex.py](akshare/index/index_csindex.py)
- [akshare/index/index_cx.py](akshare/index/index_cx.py)
- [akshare/index/index_global_em.py](akshare/index/index_global_em.py)
- [akshare/index/index_research_sw.py](akshare/index/index_research_sw.py)
- [akshare/index/index_sw.py](akshare/index/index_sw.py)
- [akshare/index/index_zh_em.py](akshare/index/index_zh_em.py)
- [docs/data/index/index.md](docs/data/index/index.md)
- [tests/test_tls_verify.py](tests/test_tls_verify.py)

</details>



## Purpose and Scope

The index subsystem provides programmatic access to financial indices across domestic and global markets. The module handles real-time quotes, historical OHLCV data, constituent weights, and structural adjustment history for major index families including CNI (国证), CSI (中证), SW (申万), SSE/SZSE mainland indices, and global benchmarks.

This page details the implementation, routing patterns, data processing workflows, and network configurations (such as specialized TLS sessions) used across the index retrieval modules.

## Index Data Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_A["A-ShareSpotIndices"]
        NL_CNI["CNIIndexConstituents"]
        NL_SW["ShenwanResearchIndices"]
        NL_GLOBAL["GlobalIndices"]
    end

    subgraph "CodeEntitySpace"
        E1["akshare/index/index_zh_em.py<br/>index_zh_a_hist"]
        E2["akshare/index/index_cni.py<br/>index_detail_cni"]
        E3["akshare/index/index_research_sw.py<br/>_sw_session"]
        E4["akshare/index/index_global_em.py<br/>index_global_spot_em"]
    end

    NL_A --> E1
    NL_CNI --> E2
    NL_SW --> E3
    NL_GLOBAL --> E4

    style NL_A fill:#f9f9f9,stroke:#333
    style E1 fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Natural language to code entity mapping for index modules.*

Sources: [akshare/index/index_zh_em.py:42-61](), [akshare/index/index_cni.py:135-143](), [akshare/index/index_research_sw.py:18-30](), [akshare/index/index_global_em.py:15-21]()

## Stock Market Indices

Stock market indices cover mainland Chinese exchanges (SSE, SZSE) and various multi-source aggregators.

### Real-Time Quotes
- `stock_zh_index_spot_em`: Fetches real-time index quotes from Eastmoney [docs/data/index/index.md:5-13](). It accepts a `symbol` parameter (e.g., `"上证系列指数"`, `"沪深重要指数"`) [docs/data/index/index.md:20]().
- `stock_zh_index_spot_sina`: Retrieves real-time quotes from Sina Finance without input parameters, returning columns for prices, volumes, and turnover [docs/data/index/index.md:71-99]().

### Historical Price Data
- `index_zh_a_hist`: Implemented in `akshare/index/index_zh_em.py` [akshare/index/index_zh_em.py:42](), this function queries Eastmoney's historical K-line API (`push2his.eastmoney.com/api/qt/stock/kline/get`) [akshare/index/index_zh_em.py:64](). It resolves market identifiers using `index_code_id_map_em()` [akshare/index/index_zh_em.py:62]() and handles fallback market prefixes (`1.`, `0.`, `2.`, `47.`) if the initial lookup fails [akshare/index/index_zh_em.py:76-126]().
- `stock_zh_index_daily`: Fetches historical data via Sina Finance [docs/data/index/index.md:131-138]().
- `stock_zh_index_daily_tx`: Fetches historical data via Tencent Finance with custom `start_date` and `end_date` support [docs/data/index/index.md:188-194]().

Sources: [docs/data/index/index.md:5-194](), [akshare/index/index_zh_em.py:16-175]()

## CNI (国证) and CSI (中证) Index Systems

### CNI Index Suite (`akshare/index/index_cni.py`)
The CNI module provides comprehensive access to the Guozheng index family:
- `index_all_cni()`: Queries `https://www.cnindex.com.cn/index/indexList` to retrieve all available indices and scales financial metrics (volume, turnover, market capitalization) from raw values to hundreds of millions/thousands [akshare/index/index_cni.py:17-64]().
- `index_hist_cni()`: Retrieves daily historical data by formatting dates into hyphenated strings (`YYYY-MM-DD`) and parsing JSON responses from `hq.cnindex.com.cn` [akshare/index/index_cni.py:68-132]().
- `index_detail_cni()` / `index_detail_hist_cni()`: Downloads constituent spreadsheets via `download-history` using `pd.read_excel` with `BytesIO` [akshare/index/index_cni.py:135-189]().
- `index_detail_hist_adjust_cni()`: Retrieves historical sample adjustments (`download-adjustment`), catching `BadZipFile` exceptions to return empty DataFrames when files are malformed [akshare/index/index_cni.py:192-214]().

### CSI Index Suite (`akshare/index/index_csindex.py`)
- `index_csindex_all()`: Sends a JSON POST request to `https://www.csindex.com.cn/csindex-home/exportExcel/indexAll/CH` with payload configurations (`indexSeries: ["1"]`) and parses the returned Excel workbook into a standardized DataFrame [akshare/index/index_csindex.py:17-59]().

Sources: [akshare/index/index_cni.py:17-214](), [akshare/index/index_csindex.py:17-59]()

## Shenwan (申万) and Global Index Systems

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_SW_HIST["ShenwanHistoricalTrend"]
        NL_SW_COMP["ShenwanConstituentStocks"]
        NL_GLOBAL_SPOT["GlobalSpotQuotes"]
    end

    subgraph "CodeEntitySpace"
        F_HIST["akshare/index/index_research_sw.py<br/>index_hist_sw"]
        F_COMP["akshare/index/index_research_sw.py<br/>index_component_sw"]
        F_SES["akshare/index/index_research_sw.py<br/>_sw_session"]
        F_GLB["akshare/index/index_global_em.py<br/>index_global_spot_em"]
    end

    NL_SW_HIST --> F_HIST
    NL_SW_COMP --> F_COMP
    F_HIST --> F_SES
    F_COMP --> F_SES
    NL_GLOBAL_SPOT --> F_GLB

    style NL_SW_HIST fill:#f9f9f9,stroke:#333
    style F_HIST fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Workflow mapping for Shenwan Research and Global indices.*

Sources: [akshare/index/index_research_sw.py:45-105](), [akshare/index/index_research_sw.py:153-193](), [akshare/index/index_research_sw.py:18-30](), [akshare/index/index_global_em.py:15-91]()

### Shenwan Research API Handling (`akshare/index/index_research_sw.py`)
The Shenwan Hongyuan Research portal (`swsresearch.com`) exhibits certificate chain limitations (omitting intermediate certificates). To prevent SSL validation errors without globally disabling verification across AKShare (which is blocked by Ruff rule `S501` as tested in `tests/test_tls_verify.py`), the module instantiates a dedicated cached session [akshare/index/index_research_sw.py:18-30](), [tests/test_tls_verify.py:7-35]():
- `_sw_session()`: Returns an `http.Session()` instance configured with `session.verify = False` [akshare/index/index_research_sw.py:28-30]().
- `index_hist_sw()`: Queries the trend API (`/institute-sw/api/index_publish/trend/`) for daily, weekly, or monthly frequencies [akshare/index/index_research_sw.py:45-65]().
- `index_component_sw()`: Retrieves constituent stocks and weights via paginated requests to `/institute-sw/api/index_publish/details/component_stocks/` [akshare/index/index_research_sw.py:153-193]().

### Global Indices (`akshare/index/index_global_em.py`)
- `index_global_spot_em()`: Requests real-time spot quotes for global indices from Eastmoney (`push2.eastmoney.com/api/qt/clist/get`), processing UTC epoch timestamps into `Asia/Shanghai` local times and scaling float values [akshare/index/index_global_em.py:15-91]().
- `index_global_hist_em()`: Retrieves historical K-lines for global symbols mapped through `index_global_em_symbol_map` [akshare/index/index_global_em.py:94-158]().

Sources: [akshare/index/index_research_sw.py:18-193](), [akshare/index/index_global_em.py:15-158](), [tests/test_tls_verify.py:7-35]()

## Economic and Alternative Indices

- **Yiwu Small Commodity Index (`akshare/index/index_yw.py`)**: Fetches weekly, monthly price and prosperity indices from Chinagoods APIs, handling SSL warnings gracefully [akshare/index/index_yw.py:1-85]().
- **Caixin PMI and Economic Indices (`akshare/index/index_cx.py`)**: Retrieves manufacturing, services, and composite PMI trends alongside digital economy indicators (`index_pmi_com_cx`, `index_dei_cx`) from `yun.ccxe.com.cn` [akshare/index/index_cx.py:14-255]().

Sources: [akshare/index/index_yw.py:1-85](), [akshare/index/index_cx.py:14-255]()

## Summary of Key Index Functions

| Function Name | Source File | Description |
|---------------|-------------|-------------|
| `stock_zh_index_spot_em` | `index_stock_zh.py` | Real-time index spot quotes (Eastmoney) |
| `index_zh_a_hist` | `index_zh_em.py` | Historical index data with market fallback (Eastmoney) |
| `index_all_cni` | `index_cni.py` | Full listing of CNI indices with scaled metrics |
| `index_detail_cni` | `index_cni.py` | Current CNI index constituents via Excel download |
| `index_csindex_all` | `index_csindex.py` | CSI index list via Excel export endpoint |
| `index_hist_sw` | `index_research_sw.py` | Shenwan index historical trend data |
| `index_global_spot_em` | `index_global_em.py` | Global index real-time quotes |

Sources: [akshare/index/index_stock_zh.py](), [akshare/index/index_zh_em.py:42-175](), [akshare/index/index_cni.py:17-190](), [akshare/index/index_csindex.py:17-59](), [akshare/index/index_research_sw.py:45-105](), [akshare/index/index_global_em.py:15-91]()

---

# Page: Macroeconomic Data

# Macroeconomic Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/macro/macro_china.py](akshare/macro/macro_china.py)
- [akshare/macro/macro_china_nbs.py](akshare/macro/macro_china_nbs.py)
- [akshare/stock/quote/stock_zh_a_sina.py](akshare/stock/quote/stock_zh_a_sina.py)
- [akshare/utils/baidu_finance.py](akshare/utils/baidu_finance.py)
- [docs/data/interest_rate/interest_rate.md](docs/data/interest_rate/interest_rate.md)
- [docs/data/macro/macro.md](docs/data/macro/macro.md)
- [docs/data/macro/macro_china.md](docs/data/macro/macro_china.md)
- [docs/data/macro/macro_global.md](docs/data/macro/macro_global.md)
- [docs/data/macro/macro_other.md](docs/data/macro/macro_other.md)
- [docs/data/macro/macro_usa.md](docs/data/macro/macro_usa.md)
- [docs/data/stock/stock.md](docs/data/stock/stock.md)
- [docs/data/stock/stock_board.md](docs/data/stock/stock_board.md)
- [docs/data/stock/stock_finance.md](docs/data/stock/stock_finance.md)
- [docs/data/stock/stock_flow.md](docs/data/stock/stock_flow.md)
- [docs/data/stock/stock_holder.md](docs/data/stock/stock_holder.md)
- [tests/test_stock_zh_a_daily.py](tests/test_stock_zh_a_daily.py)

</details>



## Purpose and Scope

This page documents AKShare's macroeconomic data retrieval capabilities, covering economic indicators from China, United States, Europe, and other major economies. These functions provide access to key economic metrics including GDP, inflation rates (CPI/PPI), employment statistics, central bank interest rates, trade data, monetary supply, and institutional reports.

For market-specific data such as stock indices or futures prices, see [Stock Market Data](#3.1) and [Futures and Commodities](#3.2). For foreign exchange rates, see [Foreign Exchange](#3.5).

---

## System Overview

AKShare's macroeconomic data module provides access to economic indicators from approximately 15+ countries/regions through standardized function interfaces. All functions return `pandas.DataFrame` instances with Chinese column names, following AKShare's consistent data standardization pattern.

The macroeconomic data subsystem is categorized into:
1. **China Macroeconomic Indicators**: Functions covering national economic statistics, enterprise commodity prices, FDI, and monetary aggregates (`akshare/macro/macro_china.py`).
2. **United States Economic Data**: Functions from Federal Reserve, BLS, and Census Bureau sources covering GDP, CPI, and personal spending.
3. **European & Other Developed Markets**: Indicators from Eurozone, UK, Japan, Switzerland, Australia, Canada, and Hong Kong.
4. **Central Bank Interest Rate Decisions**: Reports detailing rate resolutions from major global central banks (`docs/data/interest_rate/interest_rate.md`).

### Implementation Logic
Most macroeconomic functions follow a standard pattern of making HTTP requests to financial data portals (such as Jin10 or Eastmoney), parsing JSON or HTML responses, cleaning types, and standardizing the output into a `pandas.DataFrame`.

For example, China-specific indicators often use `http.get` to fetch data from Eastmoney's datacenter API [akshare/macro/macro_china.py:114-130](), followed by column renaming [akshare/macro/macro_china.py:133-150]() and numeric type conversions using `pd.to_numeric` [akshare/macro/macro_china.py:169-197]().

Sources: [akshare/macro/macro_china.py:107-217](), [docs/data/macro/macro.md:1-14]()

---

## Data Source Architecture

The following diagram illustrates the primary data sources for macroeconomic indicators and their integration into AKShare:

**Macroeconomic Data Flow**
```mermaid
graph TB
    subgraph "External_Data_Sources"
        JIN10["Jin10_Data_Center<br/>datacenter-api.jin10.com"]
        EM["Eastmoney_Datacenter<br/>datacenter-web.eastmoney.com"]
        NBS["NBS_China<br/>data.stats.gov.cn"]
    end
    
    subgraph "Code_Entity_Space"
        BASE_FUNC["__macro_china_base_func<br/>akshare/macro/macro_china.py"]
        CHINA_MODULE["macro_china_qyspjg / macro_china_fdi<br/>akshare/macro/macro_china.py"]
    end
    
    JIN10 -->|JSON| BASE_FUNC
    EM -->|JSON| CHINA_MODULE
    NBS -->|HTML/JSON| CHINA_MODULE
    
    BASE_FUNC -->|DataFrame| OUTPUT["pandas.DataFrame<br/>Standardized_Columns"]
    CHINA_MODULE -->|DataFrame| OUTPUT
```

**Key Implementation Details:**
* **Base Functions**: Internal utilities like `__macro_china_base_func` handle paginated requests to APIs by dynamically updating parameters (e.g., `max_date`) in a loop until complete termination conditions are met [akshare/macro/macro_china.py:44-80]().
* **Security Compatibility**: Certain macro data endpoints require specialized TLS configurations. The `TLSAdapter` class overrides `init_poolmanager` to lower security thresholds (`DEFAULT@SECLEVEL=1`) and enforce `TLSv1.2` for legacy server compatibility [akshare/macro/macro_china.py:26-42]().

Sources: [akshare/macro/macro_china.py:26-103](), [docs/data/macro/macro_china.md:1-61]()

---

## China Macroeconomic Data

### Economic Growth and Prices
AKShare provides robust wrappers for core Chinese macroeconomic metrics, including enterprise commodity prices, foreign direct investment, and monetary aggregates.

| Function | Source | Key Logic |
| :--- | :--- | :--- |
| `macro_china_qyspjg` | Eastmoney | Fetches enterprise commodity price index (`RPT_ECONOMY_GOODS_INDEX`) [akshare/macro/macro_china.py:107-125]() |
| `macro_china_fdi` | Eastmoney | Fetches foreign direct investment statistics (`RPT_ECONOMY_FDI`) [akshare/macro/macro_china.py:201-217]() |
| `macro_cnbs` | NIFD | Retrieves China Macroeconomic Leverage Ratio data [docs/data/macro/macro_china.md:5-12]() |
| `macro_china_lpr` | Eastmoney | Retrieves Loan Prime Rate historical series [docs/data/macro/macro_china.md:183-192]() |

Sources: [akshare/macro/macro_china.py:107-217](), [docs/data/macro/macro_china.md:1-235]()

---

## United States Macroeconomic Data

### Core Economic Indicators
US macroeconomic data is retrieved primarily from the Jin10 Data Center and Eastmoney foreign economic series.

**Code Association: US Macro Functions**
```mermaid
graph LR
    subgraph "Function_Calls"
        F1["macro_usa_gdp_monthly()"]
        F2["macro_usa_cpi_monthly()"]
        F3["macro_usa_core_cpi_monthly()"]
        F4["macro_usa_personal_spending()"]
    end
    
    subgraph "Internal_Logic"
        JIN10_API["Jin10_Reports_API<br/>datacenter-api.jin10.com/reports/list_v2"]
        PARSER["JSON_Parser & DataFrame_Builder"]
    end
    
    F1 -->|GET| JIN10_API
    F2 -->|GET| JIN10_API
    F3 -->|GET| JIN10_API
    F4 -->|GET| JIN10_API
    
    JIN10_API -->|Payload| PARSER
    PARSER -->|DataFrame| OUTPUT["pandas.DataFrame<br/>商品, 日期, 今值, 预测值, 前值"]
```

**Key US Functions:**
* **GDP**: `macro_usa_gdp_monthly()` fetches US domestic production reports starting from historical records [docs/data/macro/macro_usa.md:7-16]().
* **CPI**: `macro_usa_cpi_monthly()` and `macro_usa_cpi_yoy()` retrieve monthly and yearly inflation rates [docs/data/macro/macro_usa.md:65-129]().
* **Core CPI & Spending**: `macro_usa_core_cpi_monthly()` and `macro_usa_personal_spending()` parse detailed consumption metrics [docs/data/macro/macro_usa.md:172-237]().

Sources: [docs/data/macro/macro_usa.md:1-292]()

---

## Central Bank Interest Rate Decisions

AKShare provides specialized tracking of central bank monetary policy shifts and interest rate decisions across major global economies.

| Function | Target Entity | Data Range |
| :--- | :--- | :--- |
| `macro_bank_usa_interest_rate` | US Federal Reserve | 1982-present [docs/data/interest_rate/interest_rate.md:5-13]() |
| `macro_bank_euro_interest_rate` | European Central Bank | 1999-present [docs/data/interest_rate/interest_rate.md:61-69]() |
| `macro_bank_newzealand_interest_rate`| Reserve Bank of New Zealand | 1999-present [docs/data/interest_rate/interest_rate.md:115-123]() |
| `macro_bank_china_interest_rate` | People's Bank of China | 1991-present [docs/data/interest_rate/interest_rate.md:169-177]() |
| `macro_bank_switzerland_interest_rate` | Swiss National Bank | 2008-present [docs/data/interest_rate/interest_rate.md:223-231]() |

Sources: [docs/data/interest_rate/interest_rate.md:1-272]()

---

## Technical Integration Guide

### Data Standardization Pipeline
1. **Request Formulation**: Functions use `http.get` with dedicated headers (such as `x-app-id` required by Jin10 endpoints) [akshare/macro/macro_china.py:54-60]().
2. **Pagination & Loop Handling**: Iterative fetching utilizes date boundaries (`max_date`) to page backward through historical datasets [akshare/macro/macro_china.py:64-80]().
3. **Data Cleaning**: 
   * String-to-date coercion via `pd.to_datetime(..., errors="coerce").dt.date` [akshare/macro/macro_china.py:97]().
   * Numeric conversion using `pd.to_numeric` to ensure `float64` types for values, forecasts, and prior indicators [akshare/macro/macro_china.py:98-100]().
   * Sorting chronological order and resetting indices [akshare/macro/macro_china.py:101-102]().

### Example: Fetching US Fed Interest Rate Decision
```python
import akshare as ak

# Fetch Federal Reserve interest rate decision report
interest_rate_df = ak.macro_bank_usa_interest_rate()
print(interest_rate_df.tail())
```

Sources: [akshare/macro/macro_china.py:44-103](), [docs/data/interest_rate/interest_rate.md:34-60]()

---

# Page: News and Alternative Data

# News and Alternative Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_air_zhenqi.py](akshare/alternative/alternative_air_zhenqi.py)
- [akshare/alternative/alternative_car_cpca.py](akshare/alternative/alternative_car_cpca.py)
- [akshare/alternative/alternative_fortune_forbes_500.py](akshare/alternative/alternative_fortune_forbes_500.py)
- [akshare/alternative/alternative_news_cctv.py](akshare/alternative/alternative_news_cctv.py)
- [akshare/alternative/alternative_sunrise_tad.py](akshare/alternative/alternative_sunrise_tad.py)
- [akshare/bond/bond_china_money.py](akshare/bond/bond_china_money.py)
- [akshare/crypto/crypto_hold.py](akshare/crypto/crypto_hold.py)
- [akshare/data/outcrypto.js](akshare/data/outcrypto.js)
- [akshare/energy/energy_carbon.py](akshare/energy/energy_carbon.py)
- [akshare/fund/fund_amac.py](akshare/fund/fund_amac.py)
- [akshare/futures/futures_cot.py](akshare/futures/futures_cot.py)
- [akshare/futures/futures_rule.py](akshare/futures/futures_rule.py)
- [akshare/nlp/nlp_interface.py](akshare/nlp/nlp_interface.py)
- [akshare/stock/research/stock_news_stock.py](akshare/stock/research/stock_news_stock.py)
- [docs/data/alternative/alternative.md](docs/data/alternative/alternative.md)
- [docs/data/nlp/nlp.md](docs/data/nlp/nlp.md)
- [docs/migration.md](docs/migration.md)
- [tests/test_news_cctv.py](tests/test_news_cctv.py)

</details>



## Purpose and Scope

This document covers the news and alternative data modules in AKShare (`akshare/alternative/`, `akshare/energy/`, `akshare/nlp/`, and stock research news), which provide access to financial news, media transcripts, search trends, environmental and carbon trading metrics, automotive market statistics, astronomical data, rankings, and natural language processing interfaces. These modules enable users to retrieve non-traditional, macro-behavioral, and sentiment datasets used in advanced quantitative research and fundamental tracking.

For stock-specific fundamental data and corporate announcements, see [Company Information and Special Events](#4.1.5). For macroeconomic indicators and official statistics, see [Macroeconomic Data](#4.8).

Sources: `[docs/migration.md:1-24]()`, `[akshare/alternative/alternative_news_cctv.py:1-7]()`, `[akshare/energy/energy_carbon.py:1-20]()`

## Module Architecture

Following the package restructuring, alternative data and news modules are consolidated under `akshare/alternative/`, `akshare/energy/`, and `akshare/nlp/` [docs/migration.md:1-24](). The architecture handles heterogenous web data sources ranging from static HTML tables and encrypted JSON endpoints to complex JavaScript-rendered payloads.

### Natural Language Space to Code Entity Space: News and Alternative Data
The following diagram bridges the conceptual data domains with their specific code implementations in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space (User Concepts)"
        CONCEPT_NEWS["CCTV News Transcripts"]
        CONCEPT_STOCK_NEWS["Individual Stock News"]
        CONCEPT_AIR["Air Quality & ESG"]
        CONCEPT_CARBON["Carbon Trading Exchange"]
        CONCEPT_NLP["Natural Language / Q&A"]
    end

    subgraph "Code Entity Space (akshare/alternative/)"
        NEWS_CCTV["alternative_news_cctv.py<br/>news_cctv()"]
        AIR_ZHENQI["alternative_air_zhenqi.py<br/>air_quality_hist()"]
    end

    subgraph "Code Entity Space (akshare/stock/research/)"
        STOCK_NEWS["stock_news_stock.py<br/>stock_news_em()"]
    end

    subgraph "Code Entity Space (akshare/energy/)"
        ENERGY_CARBON["energy_carbon.py<br/>energy_carbon_bj()<br/>energy_carbon_hb()"]
    end

    subgraph "Code Entity Space (akshare/nlp/)"
        NLP_INTERFACE["nlp_interface.py<br/>nlp_answer()"]
    end

    CONCEPT_NEWS --> NEWS_CCTV
    CONCEPT_STOCK_NEWS --> STOCK_NEWS
    CONCEPT_AIR --> AIR_ZHENQI
    CONCEPT_CARBON --> ENERGY_CARBON
    CONCEPT_NLP --> NLP_INTERFACE
```
Sources: `[akshare/alternative/alternative_news_cctv.py:49-57]()`, `[akshare/stock/research/stock_news_stock.py:16-24]()`, `[akshare/alternative/alternative_air_zhenqi.py:164-184]()`, `[akshare/energy/energy_carbon.py:33-39]()`

## Financial News and Media Transcripts

### CCTV News Transcripts
The `news_cctv` function retrieves historical news transcripts from Xinwen Lianbo (新闻联播) [akshare/alternative/alternative_news_cctv.py:49-57]().

**Implementation Details:**
- **URL Routing**: Depending on the target date, the function targets historical archives via `https://cctv.cntv.cn/lm/xinwenlianbo/` or modern web structures via `https://tv.cctv.com/lm/xwlb/day/{date}.shtml` [akshare/alternative/alternative_news_cctv.py:58-141]().
- **Text Cleaning**: Helper functions `_clean_title` and `_clean_content` strip out standard video markers (such as `[视频]`) and news broadcast prefixes (such as `央视网消息(新闻联播)：`) while preserving inner content [akshare/alternative/alternative_news_cctv.py:27-46]().
- **Iteration**: Uses `tqdm` progress bars to iterate through article sub-links on a given day [akshare/alternative/alternative_news_cctv.py:81-91]().

Sources: `[akshare/alternative/alternative_news_cctv.py:1-181]()`

### Individual Stock News
The `stock_news_em` function extracts the latest 100 news articles concerning a specific equity symbol from Eastmoney search APIs [akshare/stock/research/stock_news_stock.py:16-24]().

**Data Flow:**
- **Endpoint**: `https://search-api-web.eastmoney.com/search/jsonp` [akshare/stock/research/stock_news_stock.py:25]()
- **Payload Structure**: Packages JSON requests under `cmsArticleWebOld` with configurable page indices, search scopes, and keyword highlighting tags (`<em>`) [akshare/stock/research/stock_news_stock.py:26-43]()
- **Parsing**: Strips JSONP padding (`jQuery...`) and cleans HTML emphasis tags from titles and content bodies before returning a standardized `pandas.DataFrame` [akshare/stock/research/stock_news_stock.py:68-117]()

Sources: `[akshare/stock/research/stock_news_stock.py:1-122]()`

## Alternative Data: Environmental, Carbon, and Automobile Markets

### Carbon Trading Data
The `energy_carbon` module collects public daily transaction summaries from regional and international carbon emission exchanges (`akshare/energy/energy_carbon.py`) [akshare/energy/energy_carbon.py:1-20]().

**Functions Provided:**
- `energy_carbon_bj()`: Scrapes daily transaction volume, average price, and turnover from the Beijing Carbon Emission Electronic Trading Platform (`https://www.bjets.com.cn/article/jyxx/`) [akshare/energy/energy_carbon.py:33-40]() using `BeautifulSoup` and `pandas.read_html()` [akshare/energy/energy_carbon.py:42-62]().
- `energy_carbon_hb()`: Parses embedded JSON script blocks (`cjj = '[...'`) from the Hubei Carbon Emissions Trading Center to extract daily quota spot trades [akshare/energy/energy_carbon.py:155-171]().
- `energy_carbon_sz()` & `energy_carbon_eu()`: Collects domestic and international carbon market quotes from the Shenzhen Carbon Emissions Exchange [akshare/energy/energy_carbon.py:91-152]().

Sources: `[akshare/energy/energy_carbon.py:1-193]()`

### Air Quality and Encryption Handling
The `air_zhenqi` module accesses historical and real-time air quality metrics across Chinese cities from Zhenqi Net (`https://www.zq12369.com/`) [akshare/alternative/alternative_air_zhenqi.py:1-10]().

**Technical Implementation:**
- **JavaScript Evaluation Context**: Because Zhenqi Net heavily obfuscates requests and encrypts responses, the module evaluates local helper scripts (`crypto.js`, `outcrypto.js`) via `py_mini_racer.MiniRacer` [akshare/alternative/alternative_air_zhenqi.py:117-120](), [akshare/alternative/alternative_air_zhenqi.py:190-193]().
- **Dynamic Key Extraction**: `_zhenqi_page_keys()` parses rotating inline script variables (`akb33`, `akb34`, `akb35`, `akb36`, `akb48`) directly from the homepage to prevent signature mismatches when the upstream service updates its security keys [akshare/alternative/alternative_air_zhenqi.py:142-161]().

Sources: `[akshare/alternative/alternative_air_zhenqi.py:1-212]()`

### Automobile Sales Rankings
Automotive alternative datasets such as `car_market_total_cpca()`, `car_market_man_rank_cpca()`, and `car_market_cate_cpca()` scrape statistical monthly production, wholesale, and retail metrics from the China Passenger Car Association (CPCA) [docs/data/alternative/alternative.md:3-125](). These datasets segment data by vehicle class (narrow/broad passenger vehicles, sedans, SUVs, MPVs), manufacturer rankings, country of origin (domestic, German, Japanese, American, etc.), and market segment tiers (`A00`, `A0`, `A`, `B`, `C`) [docs/data/alternative/alternative.md:1-262]().

Sources: `[docs/data/alternative/alternative.md:1-262]()`

## Rankings and Special Datasets

### Forbes Rankings
The `forbes_rank` function scrapes wealth, celebrity, and corporate lists from Forbes China (`https://www.forbeschina.com/lists`) [akshare/alternative/alternative_fortune_forbes_500.py:17-26](). It dynamically extracts list URLs from category DOM elements, navigates to the specific ranking page, and parses tabular data into a DataFrame via `pandas.read_html()` [akshare/alternative/alternative_fortune_forbes_500.py:27-44]().

Sources: `[akshare/alternative/alternative_fortune_forbes_500.py:1-49]()`

## Natural Language Processing and Smart Q&A

The NLP module provides conversational interfaces and natural language utilities. For instance, `nlp_answer(question=...)` interfaces with the Ownthink conversational robot API (`https://ownthink.com/robot.html`) to deliver natural language answers to factual queries (e.g., entity heights, definitions) [docs/data/nlp/nlp.md:1-39]().

Sources: `[docs/data/nlp/nlp.md:1-39]()`

---

# Page: Research, QDII and Migration Datasets

# Research, QDII and Migration Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_inventory_99.py](akshare/futures/futures_inventory_99.py)
- [akshare/option/option_comm_qihuo.py](akshare/option/option_comm_qihuo.py)
- [akshare/qdii/qdii_jsl.py](akshare/qdii/qdii_jsl.py)
- [akshare/research/research_risk_rv.py](akshare/research/research_risk_rv.py)
- [docs/acknowledgements.md](docs/acknowledgements.md)
- [docs/data/calendar/calendar.md](docs/data/calendar/calendar.md)
- [docs/data/crypto/crypto.md](docs/data/crypto/crypto.md)
- [docs/data/high_freq/high_freq.md](docs/data/high_freq/high_freq.md)
- [docs/data/index.rst](docs/data/index.rst)
- [docs/data/migration/migration.md](docs/data/migration/migration.md)
- [docs/data/qdii/qdii.md](docs/data/qdii/qdii.md)
- [docs/data/research/research.md](docs/data/research/research.md)
- [scripts/registry_baseline.json](scripts/registry_baseline.json)
- [tests/test_symbol_var.py](tests/test_symbol_var.py)

</details>



## Purpose and Scope

This page provides full technical documentation for specialized datasets in AKShare, encompassing academic research indicators (realized volatility, Fama-French multi-factor models, economic policy uncertainty), cross-border investment (QDII fund quotes and valuations from Jisilu), high-frequency financial series, trading calendars, and population migration metrics (Baidu migration data). 

---

## 3.10.1 Research and Academic Datasets

AKShare aggregates benchmark datasets used in empirical finance and economic research. These include high-frequency realized volatility estimates from Chicago Booth's Risk Lab [akshare/research/research_risk_rv.py:16-52](), Fama-French research returns from Tuck School of Business [docs/data/research/research.md:60-67](), and global Economic Policy Uncertainty (EPU) indices [docs/data/research/research.md:136-143]().

### Realized Volatility (`article_rlab_rv`)

The `article_rlab_rv` function fetches daily annualized realized volatilities for individual stocks, ETFs, and futures contracts estimated from high-frequency transactions and NBBO mid-quotes [akshare/research/research_risk_rv.py:16-52]().

```python
import akshare as ak

# Fetch realized volatility for index/asset 39693
df = ak.article_rlab_rv(symbol="39693")
print(df)
```

**Implementation Details:**
- **Endpoint**: `https://dachxiu.chicagobooth.edu/data.php` via `http.get()` [akshare/research/research_risk_rv.py:54-56]()
- **Parsing**: Employs `BeautifulSoup` (`lxml` parser) to extract text blocks, splits records by ticker symbols, and formats dates into a `pandas.DatetimeIndex` [akshare/research/research_risk_rv.py:57-78]().

### Academic Data Flow Architecture

```mermaid
graph TD
    A["User Call: ak.article_rlab_rv()"] --> B["akshare/research/research_risk_rv.py:article_rlab_rv"]
    B --> C["http.get(dachxiu.chicagobooth.edu/data.php)"]
    C --> D["BeautifulSoup HTML Text Extraction"]
    D --> E["Pandas DataFrame Construction & DatetimeIndex"]
    
    F["User Call: ak.qdii_e_index_jsl()"] --> G["akshare/qdii/qdii_jsl.py"]
    G --> H["jisilu.cn/data/qdii/ API"]
    H --> I["JSON Parsing & Valuation Mapping"]
    
    J["User Call: ak.migration_area_baidu()"] --> K["docs/data/migration/migration.md interfaces"]
    K --> L["qianxi.baidu.com API"]
    L --> M["Migration Scale & Area Flow Metrics"]
```
*Sources: [akshare/research/research_risk_rv.py:16-80](), [docs/data/research/research.md:1-150](), [docs/data/qdii/qdii.md:1-50](), [docs/data/migration/migration.md:1-60]()*

---

## 3.10.2 QDII Fund Data Interfaces

Qualified Domestic Institutional Investor (QDII) datasets provide real-time pricing, discounts/premiums, and foreign market tracking for cross-border ETFs and LOFs. The primary data provider is Jisilu (`jisilu.cn`) [docs/data/qdii/qdii.md:1-120]().

### Key Interfaces

| Function Name | Target Domain | Description |
| :--- | :--- | :--- |
| `qdii_e_index_jsl` | Europe/US Indices | T+0 QDII Europe & US index ETF/LOF quotes, NAV, and premium rates [docs/data/qdii/qdii.md:5-13]() |
| `qdii_e_comm_jsl` | Europe/US Commodities | T+0 QDII commodity (oil, gold, and energy) fund metrics [docs/data/qdii/qdii.md:112-120]() |

```python
import akshare as ak

# Fetch T+0 QDII Europe/US index fund data
qdii_df = ak.qdii_e_index_jsl()
print(qdii_df.head())
```

**Parameters & Authentication:**
- **`cookie`**: Optional user cookie required by Jisilu for deep pagination or rate-limit mitigation [docs/data/qdii/qdii.md:16-21]().
- **Fields Returned**: `代码` (Symbol), `名称` (Name), `现价` (Price), `涨幅` (Change %), `成交` (Volume in 10k CNY), `场内份额` (Shares), `T-2净值` (T-2 NAV), `T-1估值` (T-1 Valuation), `T-1溢价率` (Premium Rate), etc [docs/data/qdii/qdii.md:24-44]().

Sources: [docs/data/qdii/qdii.md:1-176](), [akshare/qdii/qdii_jsl.py:1-50]()

---

## 3.10.3 High-Frequency Series

High-frequency historical data interfaces supply granular intra-day records for international benchmarks.

### S&P 500 Index Minute Data (`hf_sp_500`)

- **Source**: `https://github.com/FutureSharks/financial-data` [docs/data/high_freq/high_freq.md:6-10]()
- **Coverage**: Historical minute-level OHLCV data for years 2012–2018 [docs/data/high_freq/high_freq.md:14-17]()

```python
import akshare as ak

# Retrieve 2017 S&P 500 minute bars
hf_df = ak.hf_sp_500(year="2017")
print(hf_df.head())
```

Sources: [docs/data/high_freq/high_freq.md:1-35]()

---

## 3.10.4 Trading Calendar and Date Utilities

AKShare implements internal date validation and exchange calendars to support query bounds across trading sessions. 
- **Registry Mapping**: Calendar functions resolve trading days, holidays, and week/month boundary maps.
- **Usage Pattern**: Used internally across stock, futures, and bond historical loops to prevent out-of-bounds requests on non-trading days.

Sources: [docs/data/index.rst:30](), [scripts/registry_baseline.json:1-71]()

---

## 3.10.5 Population Migration Interfaces

The Baidu Migration interfaces (`qianxi.baidu.com`) expose real-time and historical population movement metrics across Chinese provinces and cities [docs/data/migration/migration.md:1-13]().

### Core Migration Functions

- **`migration_area_baidu(area, indicator, date)`**: Retrieves top 100 move-in or move-out city ranks for a specified region and date [docs/data/migration/migration.md:5-23]().
- **`migration_scale_baidu(area, indicator)`**: Returns multi-year daily migration scale index time series reflecting relative population volume [docs/data/migration/migration.md:59-86]().

```python
import akshare as ak

# Get migration move-in details for Chongqing
migration_df = ak.migration_area_baidu(
    area="重庆市", indicator="move_in", date="20230922"
)
print(migration_df.head())

# Get migration scale index for Guangzhou
scale_df = ak.migration_scale_baidu(area="广州市", indicator="move_in")
print(scale_df.tail())
```

Sources: [docs/data/migration/migration.md:1-112]()

---

# Page: Tooling and Integrations

# Tooling and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_templates/ak-navbar.html](docs/_templates/ak-navbar.html)
- [docs/aktools.md](docs/aktools.md)
- [docs/backtest.md](docs/backtest.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/search.md](docs/search.md)
- [docs/trade.md](docs/trade.md)
- [docs/uv.md](docs/uv.md)
- [llms.txt](llms.txt)

</details>



This page provides a high-level overview of AKShare's companion tools and third-party integrations, bridging the core Python library with language-agnostic HTTP clients, AI assistants, quantitative backtesting frameworks, and live trading services. 

AKShare is primarily designed as a Python library (`import akshare as ak`) [llms.txt:67-71](). However, companion ecosystem tools such as **AKTools** and **AKQuant** extend its utility to web services, language models, and high-performance execution engines [llms.txt:14-17](), [docs/backtest.md:14-17]().

---

## 4.1. AKTools HTTP API and MCP Server

The companion project **AKTools** (`https://github.com/akfamily/aktools`) acts as an HTTP API wrapper and a Model Context Protocol (MCP) server [llms.txt:14-17](), [docs/aktools.md:1-5](), [docs/mcp.md:1-3](). It allows non-Python applications (such as Node.js, Java, or Go services) to query AKShare data via standard REST endpoints (`/api/public/<interface_name>`), and enables AI assistants (like Claude Code, Claude Desktop, and Cursor) to retrieve market data using natural language without writing custom wrapper scripts [llms.txt:14-17](), [docs/aktools.md:40](), [docs/mcp.md:1-3]().

The MCP server exposes three generic, read-only tools to AI clients:
- `search_interfaces(keyword)`: Ranked search across interface names and metadata [llms.txt:50-51](), [docs/mcp.md:126]().
- `describe_interface(name)`: Returns parameters, defaults, description, output columns, and examples [llms.txt:52-53](), [docs/mcp.md:127]().
- `get_data(name, params, max_rows, offset)`: Executes the target interface and returns structured rows [llms.txt:54-57](), [docs/mcp.md:128]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL[""AI Assistant / Natural Language Query""
            AI_PROMPT["\"Get daily stock quotes for 600000\""]
        ]
    end

    subgraph "MCPProtocolSpace"
        MCP[""Model Context Protocol Server""
            TOOL_SEARCH["\"search_interfaces(keyword)\""]
            TOOL_DESC["\"describe_interface(name)\""]
            TOOL_DATA["\"get_data(name, params)\""]
        ]
    end

    subgraph "CodeEntitySpace"
        CODE[""AKTools & AKShare Core""
            MOD_AKTOOLS["\"aktools.mcp\""]
            MOD_REGISTRY["\"akshare/registry.py\""]
            FUNC_EXEC["\"ak.stock_zh_a_daily()\""]
        ]
    end

    NL -->|Prompt| MCP
    AI_PROMPT --> TOOL_SEARCH
    TOOL_SEARCH --> TOOL_DESC
    TOOL_DESC --> TOOL_DATA
    
    TOOL_SEARCH --> MOD_AKTOOLS
    TOOL_DESC --> MOD_REGISTRY
    TOOL_DATA --> FUNC_EXEC
```
**Diagram: Natural Language to Code Mapping for MCP Server**

Sources: [llms.txt:14-17](), [docs/aktools.md:1-5](), [docs/mcp.md:1-3]()

For detailed deployment instructions, server configuration, environment variables (`AKTOOLS_PROXY`, `AKTOOLS_TIMEOUT`), and MCP client setups, see [AKTools HTTP API and MCP Server](#4.1).

---

## 4.2. Quantitative Analysis Integration

AKShare integrates seamlessly with popular quantitative research, strategy backtesting, and high-performance execution frameworks. Users can feed standardized `pandas.DataFrame` outputs directly into backtesting engines like **PyBroker**, **Backtrader**, and the Rust-powered **AKQuant** engine [docs/backtest.md:14-17](), [docs/backtest.md:148-151]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        STRAT_IDEA[""Quantitative Strategy Idea""
            IDEA["\"Moving Average Crossover / ML Strategy\""]
        ]
    end

    subgraph "BacktestingFrameworks"
        FW[""Backtesting & Execution""
            PYBROKER["\"pybroker.ext.data.AKShare\""]
            BACKTRADER["\"backtrader Feed API\""]
            AKQUANT["\"akquant.run_backtest()\""]
        ]
    end

    subgraph "CodeEntitySpace"
        API[""AKShare Data Functions""
            FUNC_DAILY["\"ak.stock_zh_a_daily()\""]
            FUNC_HIST["\"ak.stock_zh_a_hist()\""]
        ]
    end

    STRAT_IDEA --> IDEA
    IDEA --> PYBROKER
    IDEA --> BACKTRADER
    IDEA --> AKQUANT
    
    PYBROKER --> FUNC_DAILY
    BACKTRADER --> FUNC_HIST
    AKQUANT --> FUNC_DAILY
```
**Diagram: Quantitative Framework Integration**

Sources: [docs/backtest.md:14-17](), [docs/backtest.md:148-151]()

For complete code examples using PyBroker, Backtrader, and AKQuant configuration patterns, see [Quantitative Analysis Integration](#4.2).

---

## 4.3. Live Trading Services

To transition quantitative models from historical backtesting to live production, AKShare ecosystem partners provide professional securities and futures live trading services [docs/trade.md:1-4](). These services cover broker API connectivity for stocks, ETFs, options, margin trading (`两融`), and multi-asset hedging strategies [docs/trade.md:8-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        USER_GOAL[""Live Trading Deployment""
            GOAL_STOCK["\"Stock / ETF / Options API Trading\""]
            GOAL_FUT["\"Futures Quantitative Execution\""]
        ]
    end

    subgraph "ServicePartners"
        BROKER_STOCK["\"Listed Securities Quant Team\""]
        BROKER_FUT["\"AA-Class Futures Quant Team\""]
    end

    subgraph "CodeEntitySpace"
        INFRA["\"Execution & Infrastructure\"
            QMT["\"QMT / PTRADE Platforms\""]
            HOSTING["\"Low-Latency Colocation & Hosting\""]
            DB["\"AKShare Historical & Realtime Data\""]
        ]
    end

    USER_GOAL --> GOAL_STOCK
    USER_GOAL --> GOAL_FUT
    
    GOAL_STOCK --> BROKER_STOCK
    GOAL_FUT --> BROKER_FUT
    
    BROKER_STOCK --> QMT
    BROKER_STOCK --> HOSTING
    BROKER_FUT --> QMT
    BROKER_FUT --> HOSTING
    
    QMT --> DB
```
**Diagram: Live Trading and Broker Integration**

Sources: [docs/trade.md:1-15](), [docs/trade.md:67-71]()

For details on broker API channels, co-location setups, and specialized execution tooling, see [Live Trading Services](#4.3).

---

# Page: AKTools HTTP API and MCP Server

# AKTools HTTP API and MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_templates/ak-navbar.html](docs/_templates/ak-navbar.html)
- [docs/aktools.md](docs/aktools.md)
- [docs/installation.md](docs/installation.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/search.md](docs/search.md)
- [llms.txt](llms.txt)

</details>



## Purpose and Scope
AKTools serves as the official companion project to AKShare (`https://github.com/akfamily/aktools`), providing both a high-concurrency HTTP API wrapper and a Model Context Protocol (MCP) server (`io.github.akfamily/aktools`). It bridges language-agnostic clients and AI assistants (such as Claude Code, Claude Desktop, and Cursor) to AKShare's 1000+ financial data interfaces without requiring direct Python execution.

Sources: `README.md:34-79()`, `docs/aktools.md:1-46()`, `docs/mcp.md:1-6()`

---

## AKTools Architecture and Overview
AKTools leverages FastAPI, Uvicorn, and Gunicorn to expose AKShare functionality over standard protocols.

### System & Protocol Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_QUERY["Natural Language Question<br/>e.g. \"茅台历史行情\""]
        AI_CLIENT["MCP Client<br/>Claude / Cursor / Claude Code"]
    end

    subgraph "CodeEntitySpace"
        MCP_SERVER["io.github.akfamily/aktools<br/>aktools-mcp / python -m aktools"]
        TOOL_SEARCH["search_interfaces(keyword)"]
        TOOL_DESC["describe_interface(name)"]
        TOOL_DATA["get_data(name, params, max_rows, offset)"]
        HTTP_API["HTTP API Layer<br/>/api/public/<interface_name>"]
        FAST_API["FastAPI App<br/>main:app"]
        AKSHARE_LIB["AKShare Library<br/>ak.stock_zh_a_hist()"]
    end

    NL_QUERY -->|"Prompt"| AI_CLIENT
    AI_CLIENT -->|"stdio / HTTP Streamable"| MCP_SERVER
    MCP_SERVER --> TOOL_SEARCH
    MCP_SERVER --> TOOL_DESC
    MCP_SERVER --> TOOL_DATA
    
    TOOL_SEARCH -->|"ak.search()"| AKSHARE_LIB
    TOOL_DESC -->|"ak.interface_info()"| AKSHARE_LIB
    TOOL_DATA -->|"getattr(ak, name)"| AKSHARE_LIB

    AI_CLIENT -->|"HTTP GET/POST"| HTTP_API
    HTTP_API --> FAST_API
    FAST_API --> AKSHARE_LIB
```
**Diagram: Protocol Bridge from Natural Language to Code Entities**

Sources: `README.md:34-79()`, `docs/mcp.md:120-135()`, `llms.txt:14-64()`

---

## Model Context Protocol (MCP) Server Implementation
Rather than registering 1000+ individual tools which would exhaust an LLM's context window, the AKTools MCP server exposes three generic tools that AI assistants chain together.

### MCP Tool Specifications

| Tool Name | Core Purpose | Underlying AKShare Entity | Parameters |
|-----------|--------------|---------------------------|------------|
| `search_interfaces` | Find interface names by keyword | `ak.search()` | `query` (str), `limit` (int), `category` (str) |
| `describe_interface` | Show parameters, defaults, and output columns | `ak.interface_info()` | `name` (str) |
| `get_data` | Call interface and return rows | `getattr(ak, name)` | `name` (str), `params` (dict), `max_rows` (int), `offset` (int) |

Sources: `README.md:67-75()`, `docs/mcp.md:120-135()`, `llms.txt:48-57()`

### MCP Data Flow and Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User"
    participant LLM as "AI Assistant (MCP Client)"
    participant MCP as "aktools-mcp (stdio/HTTP)"
    participant AK as "AKShare Core (ak)"

    User->>LLM: "Get Guizhou Moutai daily prices"
    LLM->>MCP: search_interfaces(query="贵州茅台 日线")
    MCP->>AK: ak.search("贵州茅台 日线")
    AK-->>MCP: Matching DataFrame
    MCP-->>LLM: stock_zh_a_hist
    
    LLM->>MCP: describe_interface(name="stock_zh_a_hist")
    MCP->>AK: ak.interface_info("stock_zh_a_hist")
    AK-->>MCP: Metadata & Parameters
    MCP-->>LLM: Parameter specs (symbol, period, adjust)
    
    LLM->>MCP: get_data(name="stock_zh_a_hist", params={"symbol": "600519", "period": "daily"}, max_rows=100)
    MCP->>AK: ak.stock_zh_a_hist(symbol="600519", period="daily")
    AK-->>MCP: pandas.DataFrame
    MCP-->>LLM: Truncated rows + Total row count
    LLM-->>User: Formatted financial response
```
**Diagram: MCP Tool Execution Sequence**

Sources: `README.md:34-79()`, `docs/mcp.md:120-135()`, `llms.txt:14-64()`

---

## HTTP API Endpoints and Integration
In addition to the MCP server, AKTools provides a RESTful HTTP interface for non-Python applications (Java, Go, JavaScript, R, MATLAB).

### Endpoint Structure and Formats
- **Endpoint Pattern**: `/api/public/<interface_name>`
- **HTTP Methods**: Supports both `GET` (query parameters) and `POST` (JSON body payloads).
- **Export Formats**: Responses can be serialized into JSON, CSV, or Excel formats using format specifiers like `?_format=csv`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        API_USER["External Client App<br/>JavaScript/Java/Go"]
    end

    subgraph "CodeEntitySpace"
        HTTP_API["HTTP Endpoint<br/>/api/public/<interface_name>"]
        FASTAPI_APP["FastAPI App<br/>main:app"]
        AK_CALL["getattr(ak, interface_name)()"]
    end

    API_USER -->|"GET/POST"| HTTP_API
    HTTP_API --> FASTAPI_APP
    FASTAPI_APP --> AK_CALL
```
**Diagram: HTTP API Request Lifecycle and Code Association**

Sources: `docs/aktools.md:1-46()`, `docs/mcp.md:130-133()`

---

## Deployment, Configuration, and Security

### Access Modes and Startup
AKTools supports two primary deployment modes for its MCP and HTTP services:

1. **stdio Mode (Recommended for Local AI Assistants)**:
   - Launched automatically by MCP clients via `uvx` or `aktools-mcp`.
   - Command: `uvx --from aktools aktools-mcp` or configured in `claude_desktop_config.json` / `mcp.json`.

2. **HTTP Mode (Production / Multi-client / LAN)**:
   - Started via `python -m aktools --host 0.0.0.0 --port 8080`.
   - Exposes REST endpoints at `/api/public/...` and MCP Streamable HTTP endpoint at `/mcp`.

Sources: `README.md:46-79()`, `docs/aktools.md:20-30()`, `docs/mcp.md:22-110()`

### Security, Tokens, and Network Configuration
- **Access Tokens**: Configured via `--token` or environment variables, validated using `Authorization: Bearer <token>` headers.
- **Proxies and Timeouts**: Managed through `AKTOOLS_PROXY` and `AKTOOLS_TIMEOUT` environment variables in client configuration files.
- **LAN Protection**: By default, binding to `127.0.0.1` restricts requests to prevent DNS rebinding attacks; use `--host 0.0.0.0` with authentication enabled for multi-user network deployments.

Sources: `docs/aktools.md:36-43()`, `docs/mcp.md:111-149()`

---

# Page: Quantitative Analysis Integration

# Quantitative Analysis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backtest.md](docs/backtest.md)
- [docs/images/ad/futures.png](docs/images/ad/futures.png)
- [docs/images/ad/futures_process.png](docs/images/ad/futures_process.png)
- [docs/images/ad/gj_wechat.png](docs/images/ad/gj_wechat.png)
- [docs/images/mindmap/cost_of_trade.svg](docs/images/mindmap/cost_of_trade.svg)
- [docs/images/strategy/Figure_0.png](docs/images/strategy/Figure_0.png)
- [docs/indicator.md](docs/indicator.md)

</details>



This document explains how AKShare integrates with quantitative trading platforms and backtesting frameworks to support algorithmic strategy development and execution. It covers the architecture, data flow patterns, and general integration approaches used across different platforms.

For detailed implementation examples with specific platforms, see:
- **PyBroker integration**: [PyBroker Integration](#7.1)
- **Backtrader integration**: [Backtrader Integration](#7.2)
- **Other Chinese platforms**: [Other Platform Integrations](#7.3)
- **Live trading services**: [Development and Contribution](#5)

## Purpose and Role in Quantitative Workflows

AKShare serves as the data acquisition layer in quantitative trading systems. It provides standardized access to financial data from 20+ sources, delivering data in pandas `DataFrame` format that can be consumed by backtesting frameworks, strategy platforms, and live trading systems. The integration pattern abstracts away the complexity of multi-source data retrieval, allowing quants to focus on strategy logic rather than data plumbing.

The integration architecture supports three primary use cases:

1. **Historical backtesting**: Retrieving historical OHLCV data and fundamental indicators for strategy validation.
2. **Paper trading**: Real-time data feeds for simulated trading without capital risk.
3. **Live trading**: Production data feeds for automated execution through broker APIs.

Sources: [docs/backtest.md:1-10](), [docs/indicator.md:1-3]()

## Integration Architecture Overview

```mermaid
graph TB
    subgraph "Strategy Development Layer"
        USER["Quantitative Researcher"]
        STRATEGY["Trading Strategy Logic"]
    end
    
    subgraph "Platform Layer"
        AKQUANT["AKQuant<br/>akquant.Strategy"]
        PYBROKER["PyBroker<br/>pybroker.Strategy"]
        BACKTRADER["Backtrader<br/>bt.Cerebro"]
        QMT["QMT Platform"]
        PTRADE["PTRADE Platform"]
        OTHER["Other Platforms<br/>TongDaXin, JuKuan, bigquant"]
    end
    
    subgraph "AKShare Data Layer"
        AKSHARE["AKShare Core<br/>ak.stock_zh_a_daily<br/>ak.futures_zh_spot<br/>ak.fund_etf_hist_em"]
        AKSHARE_EXT["pybroker.ext.data.AKShare<br/>PyBroker-specific wrapper"]
    end
    
    subgraph "Data Transformation"
        DF["pandas DataFrame<br/>Standardized OHLCV format"]
        BT_FEED["bt.feeds.PandasData<br/>Backtrader feed format"]
    end
    
    subgraph "Data Sources"
        EXCHANGES["Exchanges<br/>SSE, SZSE, SHFE, DCE, etc."]
        PORTALS["Financial Portals<br/>Sina, Eastmoney"]
    end
    
    USER --> STRATEGY
    STRATEGY --> AKQUANT
    STRATEGY --> PYBROKER
    STRATEGY --> BACKTRADER
    STRATEGY --> QMT
    STRATEGY --> PTRADE
    STRATEGY --> OTHER
    
    AKQUANT --> AKSHARE
    PYBROKER --> AKSHARE_EXT
    AKSHARE_EXT --> AKSHARE
    
    BACKTRADER --> BT_FEED
    BT_FEED --> DF
    
    QMT --> DF
    PTRADE --> DF
    OTHER --> DF
    
    DF --> AKSHARE
    AKSHARE --> EXCHANGES
    AKSHARE --> PORTALS
```

**AKShare Integration Architecture**

The architecture shows how AKShare fits between data sources and quantitative platforms. **AKQuant** is the high-performance Rust-based framework recommended for AKShare users [docs/backtest.md:12-17](). PyBroker uses a dedicated wrapper class (`pybroker.ext.data.AKShare`) that directly integrates with the platform's data pipeline [docs/backtest.md:148-151](). Backtrader and other platforms consume standardized pandas `DataFrame`s through platform-specific feed adapters.

Sources: [docs/backtest.md:6-23](), [docs/backtest.md:29-67](), [docs/backtest.md:145-186]()

## Data Preparation Pattern

All quantitative platform integrations follow a common three-stage pattern for data preparation:

### Stage 1: Data Retrieval

AKShare functions return raw financial data as pandas `DataFrame`s with Chinese column names or standardized symbols.

| Data Type | Primary Function | Output Columns (Sample) |
|-----------|-----------------|----------------|
| Stock Historical | `ak.stock_zh_a_daily()` / `ak.stock_zh_a_hist()` | 日期, 开盘, 收盘, 最高, 最低, 成交量, 成交额, etc. |
| Volatility Indicators | `ak.volatility_yz_rv()` | date, rv |

Sources: [docs/backtest.md:34-36](), [docs/indicator.md:7-27]()

### Stage 2: Column Transformation

Quantitative platforms expect standardized English column names and specific column orderings. The transformation typically involves:

```python
# Example from AKQuant integration
df = ak.stock_zh_a_daily(symbol="sh600000", start_date="20230101", end_date="20231231")
# AKQuant's run_backtest consumes the dataframe directly
```

Common transformations for other platforms:
- **Column renaming**: Chinese → English (`日期` → `date`, `开盘` → `open`, `收盘` → `close`)
- **Index setting**: Convert date column to `DatetimeIndex`
- **Column reordering**: OHLCV standard order (`open`, `high`, `low`, `close`, `volume`)

Sources: [docs/backtest.md:32-37](), [docs/backtest.md:160-164]()

### Stage 3: Platform-Specific Formatting

#### AKQuant Format
AKQuant's `aq.run_backtest` accepts the `DataFrame` directly from AKShare functions like `ak.stock_zh_a_daily` [docs/backtest.md:58-62]().

#### PyBroker Format
PyBroker uses its own `AKShare` data provider [docs/backtest.md:151]().
```python
from pybroker.ext.data import AKShare
akshare = AKShare()
df = akshare.query(symbols=['600000'], start_date='20200131', end_date='20230228')
```

Sources: [docs/backtest.md:28-36](), [docs/backtest.md:158-164]()

## Platform Integration Patterns

```mermaid
graph LR
    subgraph "AKQuant Pattern"
        AQ1["Strategy Class<br/>akquant.Strategy"]
        AQ2["Data Retrieval<br/>ak.stock_zh_a_daily"]
        AQ3["Backtest Engine<br/>aq.run_backtest"]
    end

    subgraph "PyBroker Pattern"
        PB1["Strategy Definition<br/>ExecContext"]
        PB2["pybroker.ext.data.AKShare<br/>query method"]
        PB3["Strategy Execution<br/>backtest method"]
    end
    
    subgraph "Generic Platform Pattern"
        GP1["AKShare Data Retrieval"]
        GP2["DataFrame Transformation"]
        GP3["Platform Data Import"]
        GP4["Strategy Execution"]
    end
    
    AQ2 --> AQ3
    AQ1 --> AQ3
    
    PB2 --> PB1
    PB1 --> PB3
    
    GP1 --> GP2
    GP2 --> GP3
    GP3 --> GP4
```

**Platform Integration Patterns**

Different platforms use different integration approaches. **AKQuant** is highly optimized for AKShare data types [docs/backtest.md:12-16](). PyBroker provides native AKShare support through its extension module [docs/backtest.md:151]().

Sources: [docs/backtest.md:26-67](), [docs/backtest.md:144-186]()

## Supported Platforms and Requirements

| Platform | Integration Method | Data Source Access | Recommendation |
|----------|-------------------|-------------------|----------------|
| **AKQuant** | Direct `aq.run_backtest` | Direct DataFrame passing | **Highly Recommended** [docs/backtest.md:10-15]() |
| **PyBroker** | `pybroker.ext.data.AKShare` | Wrapper class query | Recommended for ML [docs/backtest.md:131-134]() |
| **Backtrader** | `bt.feeds.PandasData` | Manual transformation | Legacy Standard [docs/backtest.md:6-7]() |
| **QMT/PTRADE** | API Data Import | Manual DataFrame load | Broker-specific |

Sources: [docs/backtest.md:6-23](), [docs/backtest.md:131-143]()

## Code Entity Reference

The following table maps high-level concepts to specific code entities:

| Concept | Code Entity | Location | Description |
|---------|-------------|----------|-------------|
| AKQuant Strategy | `akquant.Strategy` | [docs/backtest.md:32]() | Base class for AKQuant strategies |
| AKQuant Engine | `aq.run_backtest` | [docs/backtest.md:58]() | Executes backtest on AKShare data |
| PyBroker Data | `pybroker.ext.data.AKShare` | [docs/backtest.md:151]() | PyBroker's internal AKShare client |
| PyBroker Params | `pb.param` | [docs/backtest.md:154]() | Global parameter management |
| Stock Daily | `ak.stock_zh_a_daily` | [docs/backtest.md:36]() | Standard OHLCV retrieval for A-shares |
| Realized Volatility | `ak.volatility_yz_rv` | [docs/indicator.md:7]() | Yang-Zhang realized volatility indicator calculation |

Sources: [docs/backtest.md:30-60](), [docs/backtest.md:148-161](), [docs/indicator.md:7-40]()

## Next Steps

- **AKQuant Integration**: See [AKQuant Documentation](https://akquant.akfamily.xyz) for the high-performance Rust engine [docs/backtest.md:25]().
- **PyBroker Integration**: See [PyBroker Integration](#7.1) for machine learning workflows [docs/backtest.md:143]().
- **Backtrader Integration**: See [Backtrader Integration](#7.2) for legacy backtesting examples [docs/backtest.md:7]().

Sources: [docs/backtest.md:7-25](), [docs/backtest.md:131-144]()

---

# Page: Live Trading Services

# Live Trading Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/datasets.py](akshare/datasets.py)
- [akshare/pro/client.py](akshare/pro/client.py)
- [docs/trade.md](docs/trade.md)
- [docs/uv.md](docs/uv.md)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This page documents the live trading services and broker partnerships facilitated through AKShare's ecosystem. While the core library focuses on financial data aggregation and research, AKShare bridges the gap between backtesting and production trading via professional brokerage partnerships. These services provide API interfaces, low-latency execution infrastructure, and quantitative support for stocks, ETFs, options, margin trading, and futures hedging strategies [docs/trade.md:1-50]().

---

## Overview and Broker Partnerships

Live trading services are professional value-added offerings provided by specialized quantitative teams within regulated financial institutions. They complement AKShare's data pipelines by offering production-grade execution environments:

1. **Securities Live Trading**: Supported by a professional quantitative team from a **Listed Securities Company**, focusing on A-shares, Hong Kong Stock Connect, convertible bonds, options, and margin trading (`两融`) [docs/trade.md:8-23](). Contact via WeChat: `cmdtzz168` [docs/trade.md:22]().
2. **Futures Live Trading**: Provided in collaboration with an **AA-Grade Futures Company**, focusing on commodity futures, hedging strategies, and co-location infrastructure [docs/trade.md:25-38]().

**Sources:** [docs/trade.md:1-50]()

---

## Code-Level Integration: The Pro Client (`DataApi`)

To access quantitative services and specialized remote datasets programmatically, AKShare implements a client wrapper in `akshare/pro/client.py`. The `DataApi` class manages token authentication, HTTP headers, and URL routing to remote service endpoints (`https://api.qhkch.com`) [akshare/pro/client.py:16-48]().

```python
class DataApi:
    __token = ""
    __http_url = "https://api.qhkch.com"

    def __init__(self, token, timeout=10):
        self.__token = token
        self.__timeout = timeout

    def query(self, api_name, fields="", **kwargs):
        headers = {"X-Token": self.__token}
        url = parse.urljoin(self.__http_url, "/".join([api_name, *kwargs.values()]))
        res = http.get(url, headers=headers, timeout=self.
```

The `query` method handles response deserialization, error checking on status codes, and structural transformations into pandas `DataFrame` objects [akshare/pro/client.py:31-68]().

**Sources:** [akshare/pro/client.py:16-48]()

---

## System Entity Map: Natural Language Space to Code Entity Space

The following diagram bridges user intents (natural language space) with the concrete system components and code entities (`DataApi`, service contacts, and execution gateways) used in live trading workflows.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["Execute Stock & ETF Trade"]
        NL2["Deploy Futures Hedging Strategy"]
        NL3["Query Pro Quantitative Data"]
    end

    subgraph "Code_Entity_Space"
        subgraph "Client_Layer"
            C1["DataApi.__init__() in akshare/pro/client.py"]
            C2["DataApi.query() in akshare/pro/client.py"]
        end

        subgraph "Partner_Services"
            S1["Securities Team: WeChat cmdtzz168"]
            S2["AA-Grade Futures Company Service"]
        end

        subgraph "Execution_Gateways"
            E1["QMT Terminal: xtquant"]
            E2["PTRADE Terminal: xtrade"]
        end
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> C1
    
    C1 --> C2
    C2 -.->|"HTTP GET /api_name"| S2
    
    S1 --> E1
    S1 --> E2
    S2 --> E1
```

**Sources:** [docs/trade.md:1-38](), [akshare/pro/client.py:16-48]()

---

## Securities Live Trading Services

The securities service enables quantitative models to transition from historical simulation to live execution. It covers a broad range of exchange-traded instruments and high-performance trading terminals [docs/trade.md:52-80]().

### Core Offerings and Technical Features
- **API Terminal Integration**: Native support for professional execution systems such as **QMT** (utilizing the `xtquant` Python library) and **PTRADE** (utilizing the `xtrade` module) [docs/trade.md:71]().
- **Customization Services**: 
  - *Indicator Conversion*: Translating TongDaXin (`通达信`), DaZhiHui (`大智慧`), or TongHuaShun (`同花顺`) technical formulas into executable Python quantitative logic with signal alerts [docs/trade.md:73-77]().
  - *Speed Optimization*: Low-latency execution pipelines tailored for high-frequency strategies such as limit-up chasing (`打板`) and closing-auction allocation (`尾盘强筹`) [docs/trade.md:75]().
- **Fee Structures**: Competitive commission rates designed to preserve strategy expectancy for high-turnover quantitative models [docs/trade.md:61]().

**Sources:** [docs/trade.md:52-80]()

---

## Futures Live Trading and Hedging Strategies

Futures trading services provide specialized infrastructure, risk management support, and advisory services through an AA-grade futures brokerage partnership [docs/trade.md:81-108]().

### Service Architecture
1. **Consulting and Advisory**: One-on-one professional guidance regarding transaction fee models, margin requirements, and strategy risk-reward ratios [docs/trade.md:86-91]().
2. **Strategy Implementation**: Assistance from experienced private fund traders to convert discretionary trading rules into robust automated execution scripts [docs/trade.md:96-98]().
3. **Co-Location and Infrastructure**: Provision of dedicated network lines, high-speed exchange seats, and managed server hosting (`托管定制服务`) to minimize network latency [docs/trade.md:100-106]().

**Sources:** [docs/trade.md:81-108]()

---

## Live Execution Pipeline

This sequence diagram outlines the technical workflow from data retrieval and strategy signal generation inside AKShare/backtesting frameworks to live order routing through brokerage execution gateways.

```mermaid
sequenceDiagram
    participant AK as "AKShare Data Layer"
    participant AN as "Analysis / PyBroker"
    participant CL as "DataApi (akshare/pro/client.py)"
    participant EX as "Trading Gateway (xtquant / xtrade)"
    participant BR as "Broker Exchange Backend"

    AK->>AN: "Fetch OHLCV / Real-time Quotes"
    AN->>CL: "Query Pro Indicators / Sentiment"
    CL-->>AN: "Return Structured DataFrame"
    AN->>AN: "Evaluate Strategy & Generate Signal"
    Note over AN,EX: "Transition to Live Execution"
    AN->>EX: "Transmit Order via xtquant / xtrade API"
    EX->>BR: "Route DMA Order to Exchange Seat"
    BR-->>EX: "Return Execution Fill Report"
    EX-->>AN: "Log Position & Fill Status"
```

**Sources:** [docs/trade.md:52-108](), [akshare/pro/client.py:16-68]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/akshare_enhancement.yml](.github/ISSUE_TEMPLATE/akshare_enhancement.yml)
- [.github/ISSUE_TEMPLATE/akshare_report.yml](.github/ISSUE_TEMPLATE/akshare_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



**Purpose and Scope**: This page serves as a high-level guide for contributors and developers working on the AKShare codebase. It outlines the repository structure, build system, dependency management, code style rules, testing practices, CI/CD pipelines, and documentation standards. For granular technical specifications, refer to the child pages linked below.

```mermaid
graph TB
    subgraph "Contribution Lifecycle"
        SETUP["5.1 Build System, Dependencies & Code Style<br/>pyproject.toml, uv/uv.lock, ruff, pre-commit"]
        TEST["5.2 Testing Infrastructure<br/>pytest, conftest, registry, HTTP & TLS tests"]
        DOCS["5.4 Documentation Site Build<br/>Sphinx, pydata theme, myst-parser, llms.txt"]
        CICD["5.3 CI/CD, Release & Versioning<br/>GitHub Actions, PyPI trusted publishing, _version.py"]
    end
    
    SETUP --> TEST
    TEST --> DOCS
    DOCS --> CICD
```
**Development and Contribution Architecture**
Sources: [pyproject.toml:1-86](), [.pre-commit-config.yaml:1-69]()

---

## 5.1. Build System, Dependencies and Code Style

AKShare uses `pyproject.toml` [pyproject.toml:1-213]() for project metadata, build requirements (`setuptools`), and configuration of development tools like `ruff`. Dependency management relies on `uv` and `uv.lock` [uv.lock:1-74](), utilizing PEP 735 dependency groups (`test`, `lint`, `dev`) rather than legacy extras to avoid polluting end-user installations [pyproject.toml:61-86]().

Code style and formatting are strictly enforced via `ruff` and local pre-commit hooks defined in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-69](). This includes lint rules for banned HTTP APIs (`TID251`) requiring requests to go through `akshare.utils.http` [pyproject.toml:170-188](), as well as automated checks for Chinese punctuation formatting via `scripts/check_punctuation.py` [.pre-commit-config.yaml:51-63]().

For detailed instructions on setting up the build environment, configuring `uv`, and adhering to lint rules, see [Build System, Dependencies and Code Style](#5.1).

Sources: [pyproject.toml:1-213](), [uv.lock:1-74](), [.pre-commit-config.yaml:1-69]()

---

## 5.2. Testing Infrastructure

The testing suite under `tests/` ensures the correctness and resilience of AKShare's numerous financial data interfaces. It makes use of `pytest` alongside custom fixtures in `conftest.py` to handle setup, offline interface registry verification, and mocks for network communication.

Key testing vectors include HTTP retry mechanisms, TLS certificate verification rules, JavaScript engine decoding via `mini-racer`, and `jsonish` response parsers. Contributors are expected to run the test suite locally prior to submitting pull requests to verify that upstream website structural changes have not broken existing parsers.

For a complete breakdown of test fixtures, registry tests, and test execution commands, see [Testing Infrastructure](#5.2).

Sources: [pyproject.toml:72](), [uv.lock:44-46]()

---

## 5.3. CI/CD, Release and Versioning

AKShare automates its quality control, packaging, and deployment workflows using GitHub Actions. Pull requests and pushes trigger validation workflows that execute `ruff` checks and `pytest` runs across a Python version matrix. Dependabot manages dependency updates.

Releases follow a semantic versioning scheme anchored by `akshare/_version.py` [pyproject.toml:96-97](). Deployment to PyPI utilizes trusted publishing workflows, accompanied by automated checks via `scripts/check_release.py` and changelog generation.

For details on the CI/CD pipeline, PyPI publishing configuration, and release automation scripts, see [CI/CD, Release and Versioning](#5.3).

Sources: [pyproject.toml:96-97](), [.readthedocs.yaml:1-17]()

---

## 5.4. Documentation Site Build

The AKShare documentation site is built using Sphinx, leveraging the `pydata-sphinx-theme`, `myst-parser` for Markdown support, custom CSS, redirects, and automated generation of `llms.txt`. Documentation files (`docs/`) also maintain strict interface dictionary conventions (`docs/data/`) that map input and output parameters for every data function.

Build instructions and configuration details are coordinated via `docs/conf.py` and `.readthedocs.yaml` [.readthedocs.yaml:1-17]().

For comprehensive documentation building guides and template standards, see [Documentation Site Build](#5.4).

Sources: [.readthedocs.yaml:1-17]()

---

# Page: Build System, Dependencies and Code Style

# Build System, Dependencies and Code Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.python-version](.python-version)
- [pyproject.toml](pyproject.toml)
- [scripts/check_punctuation.py](scripts/check_punctuation.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This page details the build configuration, dependency management, code quality enforcement, and editorial tooling used in the AKShare codebase. It covers the `pyproject.toml` configuration, deterministic dependency locking via `uv`, Ruff linting rules—specifically enforcing centralized HTTP requests through banned-API rules—pre-commit hook automation, and the custom Chinese punctuation normalization engine (`scripts/check_punctuation.py`).

Sources: `pyproject.toml:1-213`, `uv.lock:1-73`, `.pre-commit-config.yaml:1-70`, `scripts/check_punctuation.py:1-217`

---

## 1. Build System and pyproject.toml Configuration

The project uses `setuptools` as its build backend, requiring `setuptools>=61.0` as specified in `[build-system]` [pyproject.toml:1-3](). Package metadata, licensing, keywords, and classifiers are defined under `[project]` [pyproject.toml:5-40](), targeting Python `>=3.11` [pyproject.toml:10](). 

Core production dependencies required for parsing, data manipulation, and network communication are declared explicitly [pyproject.toml:41-53]():
* Parsing & XML/HTML handling: `beautifulsoup4>=4.11.2`, `lxml>=4.9.2`, `html5lib>=1.1`, `xlrd>=2.0.1`, `openpyxl>=3.1.0`
* Core data structure: `pandas>=2.2.2`
* HTTP clients: `requests>=2.22.0`, `curl_cffi>=0.13.0`, `urllib3>=1.25.8`
* Utilities: `tqdm>=4.43.0`
* JS execution engine: `mini-racer>=0.13.0`

Dynamic versioning delegates to `akshare._version.__version__` via setuptools dynamic configuration [pyproject.toml:6-7, 96-97](). To ensure cross-environment reproducibility regardless of user-level mirror settings, `[[tool.uv.index]]` forces the primary PyPI source to `https://pypi.org/simple` with `default = true` [pyproject.toml:87-94]().

```mermaid
graph TD
    A["pyproject.toml"] --> B["BuildSystem[setuptools.build_meta]"]
    A --> C["ProjectMetadata[Python>=3.11]"]
    A --> D["CoreDependencies[pandas, requests, curl_cffi, mini-racer, ...]"]
    A --> E["UvIndexConfig[pypi.org/simple]"]
    
    subgraph "NaturalLanguageSpace"
        F["Project Specification & Metadata"]
    end
    
    F -.-> A
```
*Title: Build System Configuration Architecture*

Sources: `pyproject.toml:1-104`

---

## 2. Dependency Management with `uv` and `uv.lock`

Development, testing, and linting toolchains are managed using PEP 735 dependency groups (`[dependency-groups]`) inside `pyproject.toml` [pyproject.toml:71-85]() rather than legacy extras. This separation ensures that downstream users installing `akshare` via `pip install akshare` do not pull down development tools like `pre-commit`, `ruff`, or `pytest`.

The dependency groups are structured as follows:
* `test`: Declares `pytest>=8.0.0` [pyproject.toml:72]()
* `lint`: Pins `ruff==0.17.2` [pyproject.toml:78](), serving as the single source of truth for the linter version across both CI workflows and local environments.
* `dev`: Combines `test` and `lint` via group inclusion, alongside `commitizen>=4.12.1`, `pre-commit>=3.6.2`, and `mplfinance>=0.12.10b0` [pyproject.toml:79-85]().

Documentation dependencies are intentionally kept separate in `docs/requirements.txt` to comply with Read the Docs limitations, which do not support `--group` flags and avoid forcing heavy numerical dependencies into the documentation build environment [pyproject.toml:66-70]().

All resolved dependency versions, hashes, and platform markers are serialized into `uv.lock` [uv.lock:1-73]().

```mermaid
graph TD
    G["pyproject.toml[dependency-groups]"] --> H["test group: pytest"]
    G --> I["lint group: ruff==0.17.2"]
    G --> J["dev group: commitizen, pre-commit, mplfinance"]
    H --> K["uv.lock"]
    I --> K
    J --> K
    
    subgraph "CodeEntitySpace"
        K
    end
```
*Title: Dependency Group Resolution Flow*

Sources: `pyproject.toml:61-86`, `uv.lock:1-73`

---

## 3. Ruff Linting, Formatting, and Banned HTTP APIs

Code linting and formatting are enforced via Ruff, configured under `[tool.ruff]` [pyproject.toml:105-213](). The linter targets Python 3.11 syntax (`target-version = "py311"`) with a line length limit of 88 characters [pyproject.toml:141-145](). Markdown files are excluded from formatting overrides to protect manually curated docstring examples (`extend-exclude = ["*.md"]`) [pyproject.toml:136-139]().

### Lint Rules and Security Enforcement
The lint selection rules (`select = ["E4", "E7", "E9", "F", "S307", "S501", "TID251"]`) enable standard Pyflakes/pycodestyle error sets alongside strict security and import-organization controls [pyproject.toml:147-160]():
* `S307`: Prohibits unsafe `eval()` usage (all evaluated expressions must use `ast.literal_eval`).
* `S501`: Restricts unverified TLS requests (`verify=False`). The sole production exception is `www.swsresearch.com`, handled explicitly via session configuration in `index_research_sw.py` and guarded by `tests/test_tls_verify.py` [pyproject.toml:152-155]().
* `TID251`: Enforces banned-API restrictions, requiring all network calls to flow through `akshare.utils.http` wrappers [pyproject.toml:157-160]().

### Banned HTTP APIs (`TID251`)
To ensure that global timeout settings (`ak.set_timeout`) and proxy configurations (`ak.set_proxies`) are applied universally, Ruff explicitly bans direct usage of standard networking libraries [pyproject.toml:170-188]():
* `requests.get`, `requests.post`, `requests.request`, `requests.Session`, `requests.session`, and related methods must use `akshare.utils.http` equivalents (`get`, `post`, `request`, `Session`) [pyproject.toml:171-180]().
* `curl_cffi.requests` methods must use `akshare.utils.http.curl_get`, `curl_fast`, or `CurlSession` [pyproject.toml:181-184]().
* Low-level clients like `urllib3.PoolManager`, `http.client.HTTPSConnection`, and `http.client.HTTPConnection` are banned [pyproject.toml:185-187]().

Per-file ignores exempt the HTTP wrapper implementation itself (`akshare/utils/http.py`), test suites (`tests/**`), and maintenance scripts (`scripts/**`) from `TID251` [pyproject.toml:189-194]().

```mermaid
graph TD
    L["UserModule[Data Fetcher]"] -->|"Calls Banned API"| M["requests.get / curl_cffi"]
    M -.->|"Blocked by TID251"| N["Ruff Lint Failure"]
    L -->|"Calls Allowed API"| O["akshare.utils.http.get"]
    O --> P["Global Timeout & Proxy Handler"]
    
    subgraph "NaturalLanguageSpace"
        Q["Centralized HTTP Request Policy"]
    end
    
    Q -.-> O
```
*Title: HTTP Request Enforcement Mechanism*

Sources: `pyproject.toml:105-213`

---

## 4. Pre-Commit Hooks and Repository Automation

Automated checks prior to commit are governed by `.pre-commit-config.yaml`, which initializes both `pre-commit` and `commit-msg` hook types (`default_install_hook_types`) [.pre-commit-config.yaml:1-4]().

### Standard and Local Hooks
1. **Standard Checks**: `pre-commit-hooks` provides file integrity checks including `check-yaml`, `check-toml`, `check-json`, `end-of-file-fixer`, `trailing-whitespace`, `check-added-large-files` (capped at 5000 KB), `check-case-conflict`, and `detect-private-key` [.pre-commit-config.yaml:6-17]().
2. **Interface Registry Builder**: Runs `python scripts/build_registry.py` whenever `docs/data/*.md` or `akshare/__init__.py` change, synchronizing the offline interface lookup index [.pre-commit-config.yaml:18-28]().
3. **Ruff Lint & Format**: Executes `uv run --locked --only-group lint ruff check --fix --force-exclude` and `ruff format` using locked versions from `pyproject.toml` [.pre-commit-config.yaml:39-50]().
4. **Chinese Punctuation Validator**: Executes `python scripts/check_punctuation.py --fix` across python and markdown source files [.pre-commit-config.yaml:51-63]().
5. **Conventional Commits**: Enforces conventional commit message formatting at the `commit-msg` stage via `conventional-pre-commit` [.pre-commit-config.yaml:64-69]().

Sources: `.pre-commit-config.yaml:1-70`

---

## 5. Punctuation Checking and Correction Infrastructure

The repository enforces strict typographic standards via `scripts/check_punctuation.py` [scripts/check_punctuation.py:1-217](). Chinese narrative text must use full-width punctuation (`，`, `。`, `；`, `：`, `？！`, `（）`, `“”、`), while pure English contexts retain half-width punctuation [scripts/check_punctuation.py:5-7]().

### Scope and Scope Limitation
To prevent breaking external user contracts or data structures, the checker selectively masks and targets specific code constructs:
* **Python Files (`.py`)**: Only docstrings and `#` comments are scanned. Literal strings assigned to columns, parameter values (e.g., `indicator="申购费率（前端）"`), and upstream text parsing delimiters are entirely skipped [scripts/check_punctuation.py:9-13]().
* **Markdown Files (`.md`)**: Fenced code blocks (` ``` `), inline code snippets, links, images, HTML tags, and raw URLs are bypassed [scripts/check_punctuation.py:14-15]().

### Masking and Regex Rules
The script utilizes pattern masking (`_mask` and `_unmask`) to isolate protected regions [scripts/check_punctuation.py:103-135](). It processes text iteratively until reaching a fixed point (`MAX_PASSES = 8`) [scripts/check_punctuation.py:91-92, 178-182]():
* `SIMPLE_RE`: Converts half-width commas, semicolons, colons, and question marks following CJK character contexts [scripts/check_punctuation.py:54]().
* `PERIOD_RE`: Converts trailing full-stop periods preceded by CJK characters into Chinese full-stops (`。`) [scripts/check_punctuation.py:59]().
* `PAREN_RE`: Normalizes parentheses enclosing CJK text [scripts/check_punctuation.py:61]().
* `WRONG_QUOTE_RE`: Fixes malformed quotation marks [scripts/check_punctuation.py:67]().

```mermaid
graph TD
    R["SourceFile (.py / .md)"] --> S["Editable Span Parser"]
    S -->|"Python: Extract Docstring & Comments"| T["_mask() & PROTECT_PY"]
    S -->|"Markdown: Exclude Fenced Code & Links"| U["_mask() & PROTECT_MD"]
    T --> V["_apply_rules() Iterative Fixed-Point Engine"]
    U --> V
    V --> W["_unmask() Restored Clean Text"]
    
    subgraph "CodeEntitySpace"
        S
        T
        U
        V
        W
    end
```
*Title: Text Masking and Punctuation Correction Data Flow*

Sources: `scripts/check_punctuation.py:1-217`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main_dev_check.yml](.github/workflows/main_dev_check.yml)
- [akshare/datasets.py](akshare/datasets.py)
- [akshare/pro/client.py](akshare/pro/client.py)
- [akshare/utils/params.py](akshare/utils/params.py)
- [docs/contributing.md](docs/contributing.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_js_engine.py](tests/test_js_engine.py)
- [tests/test_legu_csrf.py](tests/test_legu_csrf.py)

</details>



The purpose and scope of this section is to document AKShare's testing infrastructure located within the `tests/` suite and its integration with the continuous integration (CI) pipeline. This includes pytest configuration and fixtures, offline regression tests for JavaScript engines, HTTP retry and CSRF handling validations, registry metadata checks, and execution workflows using `uv` and GitHub Actions.

---

## 1. Test Suite Layout and Execution

AKShare uses `pytest` as its primary testing framework. Dependencies for testing are managed via PEP 735 dependency groups (`test` group) in `pyproject.toml` and installed using `uv` [/.github/workflows/main_dev_check.yml:71-72](). 

To run the test suite locally in development environments, developers synchronize the test group and execute pytest through `uv`:

```shell
uv sync --group test
uv run pytest
```

The CI pipeline runs automated checks across multiple operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) and Python versions (`3.11` to `3.15`) using GitHub Actions [.github/workflows/main_dev_check.yml:52-59](). The workflow configuration ensures strict dependency locking via `--locked` and excludes default groups to keep the test environment minimal [.github/workflows/main_dev_check.yml:71-72]().

```mermaid
graph TD
    A["Natural Language: CI Workflow"] --> B["GitHub Actions Job: test[.github/workflows/main_dev_check.yml:52-76]"]
    B --> C["Environment: uv sync --locked --group test[.github/workflows/main_dev_check.yml:72]"]
    C --> D["Test Runner: pytest[.github/workflows/main_dev_check.yml:74-75]"]
    D --> E["Test Suite: tests/conftest.py[.github/workflows/main_dev_check.yml:52-76]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: [.github/workflows/main_dev_check.yml:52-76]()

---

## 2. Pytest Conftest and Fixtures

The test suite configures global behaviors via `tests/conftest.py`. A key fixture, `_fail_on_akshare_deprecations`, is marked as `autouse=True` to catch any internal deprecation or future warnings triggered by AKShare code [tests/conftest.py:13-36]().

```mermaid
graph TD
    A["Natural Language: Warning Interceptor"] --> B["Pytest Fixture: _fail_on_akshare_deprecations[tests/conftest.py:13-36]"]
    B --> C["Warning Capture: warnings.catch_warnings[tests/conftest.py:22-24]"]
    C --> D["Path Filtering: AKSHARE_DIR check[tests/conftest.py:25-30]"]
    D --> E["Assertion: pytest.fail()[tests/conftest.py:31-36]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
Sources: [tests/conftest.py:13-36]()

This fixture intercepts warning events and checks whether the source file path (`w.filename`) resolves inside the `akshare` package directory (`AKSHARE_DIR`) [tests/conftest.py:25-29](). If `DeprecationWarning` or `FutureWarning` originate from AKShare itself, the test immediately fails, preventing technical debt from entering the codebase [tests/conftest.py:28-36](). External library warnings (such as those from Python runtime internals or third-party packages) are safely filtered out.

Sources: [tests/conftest.py:1-36]()

---

## 3. Specialized Offline Regression Tests

AKShare includes specialized test modules that execute offline without making live network requests, using mocking and embedded payloads.

### JavaScript Engine Testing (`test_js_engine.py`)
To validate JavaScript decoding logic used by data sources like Sina, Tonghuashun (THS), and Cninfo, `tests/test_js_engine.py` runs offline regression tests utilizing `py_mini_racer` [tests/test_js_engine.py:1-6](). 

- **Sina Trade Date Decoding**: Evaluates the `hk_js_decode` payload string against the `py_mini_racer.MiniRacer` evaluator to verify that historical trade date arrays match expected SHA-256 cryptographic digests [tests/test_js_engine.py:16-38]().
- **Bundled JS Tokens**: Loads bundled scripts such as `ths.js` (retrieved via `akshare.datasets.get_ths_js()`) and `cninfo.js` to ensure token-generation functions execute correctly and return valid strings [tests/test_js_engine.py:40-45]().

### CSRF and HTTP Error Validation (`test_legu_csrf.py`)
To prevent regressions related to upstream API changes (such as issue #7417 involving Legulegu CSRF cookies), `tests/test_legu_csrf.py` tests robust error handling [tests/test_legu_csrf.py:1-15](). Using pytest's `monkeypatch` fixture, `requests.Session.get` is intercepted to return simulated Nginx 403 error pages, connection timeouts, or malformed HTML [tests/test_legu_csrf.py:59-113]().

```mermaid
graph TD
    A["Natural Language: Offline Request Mocking"] --> B["Test Function: test_csrf_raises_api_error_on_403[tests/test_legu_csrf.py:76-83]"]
    B --> C["Fixture: patch_get[tests/test_legu_csrf.py:59-73]"]
    C --> D["Monkeypatch: requests.Session.get[tests/test_legu_csrf.py:69-71]"]
    D --> E["Target Function: get_cookie_csrf[tests/test_legu_csrf.py:82]"]
    E --> F["Exception Verification: APIError[tests/test_legu_csrf.py:81-83]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
Sources: [tests/test_legu_csrf.py:1-147]()

Sources: [tests/test_js_engine.py:1-45](), [tests/test_legu_csrf.py:1-147]()

---

## 4. Registry and Static Verification

In addition to pytest, the testing infrastructure enforces static checks to verify that metadata files remain synchronized with documentation and code imports.

- **Registry Check**: The `registry-check` CI job runs `python scripts/build_registry.py --check` using a lightweight Python environment [.github/workflows/main_dev_check.yml:113-125](). It asserts that `akshare/data/interfaces.json` accurately reflects all registered interfaces without requiring full package installations [docs/contributing.md:41]().
- **Punctuation Check**: Code style, docstrings, and markdown files are verified by `scripts/check_punctuation.py` to ensure proper full-width/half-width punctuation standards [docs/contributing.md:25-28]().

Sources: [.github/workflows/main_dev_check.yml:113-125](), [docs/contributing.md:25-42]()

---

# Page: CI/CD, Release and Versioning

# CI/CD, Release and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/main_dev_check.yml](.github/workflows/main_dev_check.yml)
- [.github/workflows/release_and_deploy.yml](.github/workflows/release_and_deploy.yml)
- [akshare/__init__.py](akshare/__init__.py)
- [akshare/_version.py](akshare/_version.py)
- [docs/changelog.md](docs/changelog.md)
- [docs/changelog_archive.md](docs/changelog_archive.md)
- [docs/contributing.md](docs/contributing.md)
- [scripts/check_release.py](scripts/check_release.py)
- [tests/test_check_release.py](tests/test_check_release.py)
- [tests/test_js_engine.py](tests/test_js_engine.py)

</details>



## Purpose and Scope

This document details the continuous integration, continuous deployment (CI/CD), release pipeline, versioning scheme, and changelog management practices for AKShare. It covers the automated GitHub Actions workflows, dependency locking via `uv`, pre-release metadata validation via `scripts/check_release.py`, PyPI Trusted Publishing, version storage in `akshare/_version.py`, and structured changelog maintenance.

---

## 1. Versioning Scheme and Single Source of Truth

AKShare adheres to a semantic versioning-inspired scheme of `MAJOR.MINOR.PATCH` (e.g., `1.20.25`) [.github/workflows/release_and_deploy.yml:8](), [akshare/_version.py:1]().

- **MAJOR:** Significant architectural changes or breaking interface overhauls [docs/changelog_archive.md:12]().
- **MINOR:** Introduction of new data categories, substantial modules, or prominent feature upgrades [docs/changelog_archive.md:12]().
- **PATCH:** Bug fixes, interface repairs against upstream website adjustments, and dependency/type adjustments [docs/changelog.md:20-25]().

### Version Storage and Propagation

The codebase relies on a single source of truth for its version string, which is read programmatically during documentation builds and release verifications without importing the full package runtime.

```mermaid
graph TB
    subgraph "Code Entity Space"
        VERSION_PY["akshare/_version.py<br/>__version__ = '1.20.25'"]
        INIT_PY["akshare/__init__.py<br/>__version__ as __version__"]
        CHECK_SCRIPT["scripts/check_release.py<br/>read_version()"]
        DEPLOY_YML[".github/workflows/release_and_deploy.yml<br/>GITHUB_REF_NAME"]
    end
    
    subgraph "Execution Space"
        RELEASE_PY["check_release.py<br/>collect_problems()"]
        TWINE_BUILD["python -m build<br/>twine check"]
        PYPI_PUBLISH["pypa/gh-action-pypi-publish"]
    end
    
    VERSION_PY --> INIT_PY
    VERSION_PY --> CHECK_SCRIPT
    DEPLOY_YML --> RELEASE_PY
    CHECK_SCRIPT --> RELEASE_PY
    RELEASE_PY --> TWINE_BUILD
    TWINE_BUILD --> PYPI_PUBLISH
    
    style VERSION_PY fill:#f9f,stroke:#333,stroke-width:2px
```

**Figure 1: Version Propagation and Validation Data Flow**

1. **Definition:** The version string is stored as a literal in `akshare/_version.py` [akshare/_version.py:1]().
2. **Exposure:** Explicitly re-exported in `akshare/__init__.py` so user code can access it via `ak.__version__` [akshare/__init__.py:11]().
3. **Verification:** Validated automatically against git tags prior to package compilation [.github/workflows/release_and_deploy.yml:37-38]().

Sources: [akshare/_version.py:1](), [akshare/__init__.py:11](), [.github/workflows/release_and_deploy.yml:37-38]()

---

## 2. GitHub Actions CI Workflows

Continuous integration is handled by GitHub Actions defined in `.github/workflows/main_dev_check.yml`. The configuration utilizes `astral-sh/setup-uv` to manage Python environments and dependency installation `.github/workflows/main_dev_check.yml:31-35()`.

### Independent Pipeline Jobs

The CI setup divides checks into four parallel jobs to optimize feedback loops:

| Job Name | Target | Description |
|---|---|---|
| `lint` | `.github/workflows/main_dev_check.yml:25-44` | Runs `ruff format --check` and `ruff check` on codebase using locked lint group. |
| `test` | `.github/workflows/main_dev_check.yml:52-76` | Matrix test execution across `ubuntu-latest`, `macos-latest`, `windows-latest` across Python 3.11 through 3.15 using `pytest`. |
| `lowest-deps` | `.github/workflows/main_dev_check.yml:84-110` | Resolves lowest direct dependencies via `uv pip compile --resolution lowest-direct` to verify version lower bounds. |
| `registry-check` | `.github/workflows/main_dev_check.yml:113-126` | Executes `scripts/build_registry.py --check` to verify interface registry synchronization. |

```mermaid
graph TD
    subgraph "GitHub Actions Pipeline"
        PR_PUSH["Push or Pull Request to main"] --> LINT["lint<br/>.github/workflows/main_dev_check.yml"]
        PR_PUSH --> TEST["test<br/>Matrix: 3 OS × 5 Python Versions"]
        PR_PUSH --> LOWEST["lowest-deps<br/>Resolution lowest-direct"]
        PR_PUSH --> REGISTRY["registry-check<br/>scripts/build_registry.py --check"]
    end

    style PR_PUSH fill:#f9f,stroke:#333,stroke-width:2px
```

**Figure 2: CI Workflow Execution Architecture**

Sources: [.github/workflows/main_dev_check.yml:1-125]()

---

## 3. Release Process, Metadata Validation, and PyPI Trusted Publishing

Releases are triggered automatically upon pushing a semantic version tag matching `v*.*.*` [.github/workflows/release_and_deploy.yml:5-8]().

### Release Validation Pipeline (`scripts/check_release.py`)

Before any package is built or uploaded, `scripts/check_release.py` executes to guarantee metadata consistency across three points:
1. Git tag format (`vX.Y.Z`) [scripts/check_release.py:25]()
2. `akshare/_version.py` declaration [scripts/check_release.py:86]()
3. Presence of a corresponding section header in `docs/changelog.md` [scripts/check_release.py:93-94]()

Key validation functions defined in `scripts/check_release.py`:
- `parse_tag(tag: str) -> str`: Validates and strips the `v` prefix from the git reference [scripts/check_release.py:29-40]().
- `read_version(path: pathlib.Path) -> str`: Parses `__version__` via regular expressions without importing the package [scripts/check_release.py:43-57]().
- `has_version_entry(text: str, version: str) -> bool`: Confirms the version exists under a markdown heading in the changelog [scripts/check_release.py:60-72]().
- `collect_problems(...) -> List[str]`: Aggregates all alignment failures to report them collectively [scripts/check_release.py:75-97]().

### PyPI Trusted Publishing

The deployment job `.github/workflows/release_and_deploy.yml` utilizes PyPI Trusted Publishing (OpenID Connect / OIDC) rather than stored API tokens:
- **Permissions:** Configured with `id-token: write` to securely trade short-lived tokens with PyPI [.github/workflows/release_and_deploy.yml:23]().
- **Environment:** Constrained strictly to the `pypi` GitHub environment [.github/workflows/release_and_deploy.yml:19-21]().
- **Artifact Verification:** Uses `twine check` and custom filename checks against `GITHUB_REF_NAME` to prevent uploading malformed distributions [.github/workflows/release_and_deploy.yml:48-61]().

Sources: [.github/workflows/release_and_deploy.yml:1-70](), [scripts/check_release.py:1-125](), [tests/test_check_release.py:1-99]()

---

## 4. Dependency Management and Dependabot

Dependency tracking is standardized around `pyproject.toml` and locked via `uv.lock`. Automated maintenance is configured via `.github/dependabot.yml` [.github/dependabot.yml:8-48]().

- **Ecosystems:** Configured for `uv` (Python dependencies) and `github-actions` [.github/dependabot.yml:12,37]().
- **Grouping:** All updates are bundled into unified groups (`python` and `actions`) using `patterns: "*"` to prevent conflicting simultaneous pull requests modifying `uv.lock` [.github/dependabot.yml:25-28,42-45]().
- **Frequency:** Scheduled weekly with an open pull request limit of 2 per ecosystem [.github/dependabot.yml:17,30,40,46]().

Sources: [.github/dependabot.yml:1-48]()

---

## 5. Changelog Maintenance

AKShare maintains its changelog history in `docs/changelog.md` for active series (e.g., `1.20.x`) and `docs/changelog_archive.md` for historical records [docs/changelog.md:7](), [docs/changelog_archive.md:7]().

### Structure of Changelog Entries
- Each release entry uses a structured heading matching the format `### X.Y.Z type: description` [docs/changelog.md:12]()
- Conventional prefixes indicate the nature of changes: `fix:` for repairs, `add:` for new interfaces, `refactor:` for structural updates, and `docs:` for documentation updates [docs/changelog.md:12,20,35]()
- Changes are detailed as numbered lists mapping specific bug fixes, upstream API alignment updates, or added parameters [docs/changelog.md:14-18]()

Sources: [docs/changelog.md:1-105](), [docs/changelog_archive.md:1-35]()

---

# Page: Documentation Site Build

# Documentation Site Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.rst](docs/README.rst)
- [docs/_static/akshare_icon.png](docs/_static/akshare_icon.png)
- [docs/_static/custom.css](docs/_static/custom.css)
- [docs/_static/favicon.ico](docs/_static/favicon.ico)
- [docs/_templates/ak-navbar.html](docs/_templates/ak-navbar.html)
- [docs/_templates/wechat.html](docs/_templates/wechat.html)
- [docs/aktools.md](docs/aktools.md)
- [docs/conf.py](docs/conf.py)
- [docs/data/calendar/calendar.md](docs/data/calendar/calendar.md)
- [docs/data/crypto/crypto.md](docs/data/crypto/crypto.md)
- [docs/data/high_freq/high_freq.md](docs/data/high_freq/high_freq.md)
- [docs/data/index.rst](docs/data/index.rst)
- [docs/data/migration/migration.md](docs/data/migration/migration.md)
- [docs/index.rst](docs/index.rst)
- [docs/mcp.md](docs/mcp.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/search.md](docs/search.md)
- [llms.txt](llms.txt)

</details>



This page details the implementation and configuration of AKShare's documentation pipeline, which is built using Sphinx, the `pydata_sphinx_theme`, MyST Parser for Markdown, custom URL redirection, templates, and LLM-targeted exposition files.

---

## 1. Build System and Sphinx Configuration (`conf.py`)

The documentation is configured via `docs/conf.py` and compiled using Sphinx [docs/conf.py:1-5](). A critical feature of the build pipeline is the dynamic extraction of the package version string. Instead of maintaining version numbers in multiple files, `conf.py` defines `get_version_string()` which reads `akshare/_version.py` using Python's `ast` module to evaluate the version expression safely [docs/conf.py:19-30]().

The Sphinx extension suite is defined in `extensions`:
- `myst_parser`: Enables Markdown (GFM) support alongside reStructuredText [docs/conf.py:66]().
- `sphinx_copybutton`: Adds interactive copy buttons to code blocks [docs/conf.py:63](), [docs/conf.py:66]().
- `sphinx_design`: Provides responsive grid components and cards for the landing page [docs/conf.py:64](), [docs/conf.py:66]().
- `sphinx_reredirects`: Manages HTTP-equivalent client-side page redirects for moved or deprecated documentation paths [docs/conf.py:65](), [docs/conf.py:66]().

Build dependencies are explicitly declared in `docs/requirements.txt` for Read the Docs integration [docs/requirements.txt:1-6]().

```mermaid
graph TD
    A["_version.py"] -->|"get_version_string()"| B["docs/conf.py"]
    B --> C["sphinx-build"]
    D["docs/requirements.txt"] --> C
    C --> E["MyST Parser (.md)"]
    C --> F["Sphinx Extensions"]
    E --> G["HTML Output"]
    F --> G
```
Sources: [docs/conf.py:1-30](), [docs/conf.py:66](), [docs/requirements.txt:1-6]()

---

## 2. Theme and Custom Templates (`pydata_sphinx_theme`)

To accommodate AKShare's extensive data dictionary—which lists hundreds of endpoints across dozens of categories—the documentation uses `pydata_sphinx_theme` [docs/conf.py:118](). This theme provides a robust right-hand side page TOC (`show_toc_level = 2`) that remains legible even with deep nesting [docs/conf.py:126]().

### Custom Navigation and Sidebars
- **Top Navigation (`_templates/ak-navbar.html`)**: Overrides the default layout to group documentation links into logical top-level dropdown menus: *入门* (Getting Started), *数据字典* (Data Dictionary), *进阶* (Advanced), and *项目* (Project), alongside highlighted promotional items for *实盘交易* and *AKQuant* [docs/_templates/ak-navbar.html:4-38]().
- **WeChat Integration (`_templates/wechat.html`)**: Injects the community WeChat QR code card into the secondary sidebar for select pages [docs/_templates/wechat.html:1-5](), [docs/conf.py:140-145]().
- **Custom CSS (`_static/custom.css`)**: Defines styling rules for promotional navbar items (`.ak-nav-promo`), home page grid cards, and data dictionary entry paragraph tags [docs/_static/custom.css:28-85]().

```mermaid
graph TD
    A["sphinx-build"] --> B["pydata_sphinx_theme"]
    B --> C["_templates/ak-navbar.html"]
    B --> D["_templates/wechat.html"]
    B --> E["_static/custom.css"]
    C --> F["Top Navbar Dropdowns"]
    D --> G["Secondary Sidebar Widget"]
    E --> H["Custom Typography and Layout"]
```
Sources: [docs/conf.py:118-152](), [docs/_templates/ak-navbar.html:1-38](), [docs/_templates/wechat.html:1-5](), [docs/_static/custom.css:1-85]()

---

## 3. Markdown Parsing and Content Conventions (`myst-parser`)

AKShare transitioned away from legacy parsers like `recommonmark` in favor of `myst-parser` [docs/conf.py:38](), [docs/requirements.txt:8-10](). MyST enables native rendering of GitHub Flavored Markdown (GFM) tables without requiring deprecated companion libraries like `sphinx-markdown-tables` [docs/conf.py:61-62](), [docs/requirements.txt:11-12]().

### Data Dictionary Entry Conventions
The data dictionary pages under `docs/data/` structure interface documentation using standard Markdown paragraphs that are styled at build time. Custom CSS rules in `docs/_static/custom.css` target specific semantic blocks:
- `.ak-iface`: Monospace primary-colored headers for function names [docs/_static/custom.css:65-71]().
- `.ak-meta`: Muted subtitle text for endpoint descriptions and limits [docs/_static/custom.css:73-77]().
- `.ak-label`: Left-bordered section markers for parameters and return values [docs/_static/custom.css:79-85]().

```mermaid
graph TD
    A["docs/data/**/*.md"] --> B["myst-parser"]
    B --> C["Parsed Document Node Tree"]
    C --> D["Custom CSS Rules (.ak-iface, .ak-meta, .ak-label)"]
    D --> E["Rendered Data Dictionary HTML"]
```
Sources: [docs/conf.py:38-42](), [docs/requirements.txt:8-12](), [docs/_static/custom.css:65-85]()

---

## 4. URL Redirection and LLM Discovery (`sphinx-reredirects` & `llms.txt`)

### Redirection Management
To prevent broken links resulting from page restructuring or renaming (e.g., migrating `registry.html` to `search.html` or `docker.html` to `aktools.html`), the `sphinx_reredirects` extension maintains a persistent mapping inside `docs/conf.py` [docs/conf.py:65](), [docs/conf.py:69-89](). This removes the need for server-side routing rules on Read the Docs.

### LLM Integration (`llms.txt`)
AKShare publishes an `llms.txt` file at the root of the documentation site via `html_extra_path` [docs/conf.py:158-160](). This file directly informs LLM crawlers and AI assistants about the library's design, entry points, offline interface registry (`ak.search`), and the companion MCP server (`io.github.akfamily/aktools`) [llms.txt:1-64]().

```mermaid
graph TD
    A["docs/conf.py"] -->|"sphinx_reredirects"| B["HTML Redirect Stubs"]
    A -->|"html_extra_path"| C["llms.txt at Site Root"]
    B --> D["Legacy URL Mapping (e.g. registry -> search)"]
    C --> E["AI Assistants & Crawlers Indexing"]
```
Sources: [docs/conf.py:65-89](), [docs/conf.py:158-160](), [llms.txt:1-64]()

---

## 5. Bridging Natural Language Space to Code Entity Space

The documentation build pipeline ties natural language descriptions and documentation tables to executable Python functions and internal registry structures (`akshare/data/interfaces.json`).

```mermaid
graph TD
    NL["Natural Language Query (e.g. ak.search('A股 历史行情'))"] --> Search["akshare/registry.py"]
    Search --> Registry["akshare/data/interfaces.json"]
    Registry --> Code["Code Entity Space (e.g. ak.stock_zh_a_hist)"]
    
    Doc["docs/data/stock/stock.md"] -->|"Sphinx Build Pipeline"| Registry
```
Sources: [docs/conf.py:38-160](), [docs/search.md:1-236](), [llms.txt:98-123]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_air_zhenqi.py](akshare/alternative/alternative_air_zhenqi.py)
- [akshare/data/outcrypto.js](akshare/data/outcrypto.js)
- [akshare/request.py](akshare/request.py)
- [akshare/utils/http.py](akshare/utils/http.py)
- [akshare/utils/request.py](akshare/utils/request.py)
- [docs/data/alternative/alternative.md](docs/data/alternative/alternative.md)
- [docs/faq.md](docs/faq.md)
- [docs/migration.md](docs/migration.md)
- [docs/tutorial.md](docs/tutorial.md)

</details>



This page provides systematic guidance for diagnosing and resolving common issues encountered when using AKShare. It covers installation problems, network connectivity failures, rate limits, proxies, authentication errors, and data format changes.

## Purpose and Scope

AKShare aggregates financial data from heterogeneous sources via web scraping and API interaction, making it vulnerable to network interruptions, website format changes, anti-crawler blocks (such as RuiSu or rate limiting), and symbol resolution errors. This document outlines error classifications, diagnostic mechanisms, HTTP request wrappers, and solutions based on the codebase implementation.

Sources: [docs/tutorial.md:1-22](), [docs/faq.md:1-4]()

## Critical Maintenance Principle

AKShare operates under a continuous maintenance model because data providers frequently modify their HTML structure, API endpoints, and anti-crawler protections. 

**The first action when encountering any error should always be upgrading to the latest version:**

```bash
pip install akshare --upgrade
```

This resolves most reported issues caused by outdated code parsing modified structures [docs/tutorial.md:20-21]().

Sources: [docs/tutorial.md:19-22](), [docs/faq.md:30-32]()

## Error Classification System

```mermaid
graph TB
    ERROR["AKShare Error Hierarchy"]
    
    subgraph "Environment and Setup"
        ENV_PY["Python Version < 3.11<br/>or Script Name Conflict"]
        ENV_JS["MiniRacer / JS Runtime<br/>Missing 64-bit ext"]
    end
    
    subgraph "Network and Transport"
        NET_TO["ReadTimeout / ConnectTimeout<br/>Managed by akshare.utils.http"]
        NET_PROXY["Proxy Context Failure<br/>ak.set_proxies / ProxyContext"]
    end
    
    subgraph "Rate Limiting and Servers"
        RL_PUSH2["Push2RateLimitError<br/>Eastmoney push2 disconnect"]
        RL_DCE["DCE HTTP 412 / RuiSu<br/>futures_warehouse_receipt_dce"]
    end
    
    subgraph "Parsing and Format"
        PAR_JSON["DataParsingError<br/>_zhenqi_page_keys missing"]
        PAR_DATA["Empty Response / Bad Format<br/>jsonish / pd.read_html"]
    end
    
    ERROR --> ENV_PY
    ERROR --> ENV_JS
    ERROR --> NET_TO
    ERROR --> NET_PROXY
    ERROR --> RL_PUSH2
    ERROR --> RL_DCE
    ERROR --> PAR_JSON
    ERROR --> PAR_DATA
```

**Diagram: AKShare Error Taxonomy Mapped to Code Entities**

Sources: [docs/faq.md:5-96](), [akshare/utils/http.py:46-51]()

## Category 1: Environment and Installation Issues

### Python Version and Script Naming
AKShare requires Python 3.11+ (Python 3.13 recommended) [docs/tutorial.md:7](). A frequent user error is naming a local test script `akshare.py`, which shadows the package and raises `AttributeError: module 'akshare' has no attribute 'xxx'` [docs/faq.md:26-33]().

### MiniRacer and 64-bit Requirements
Certain interfaces execute JavaScript snippets using `py_mini_racer.MiniRacer` (e.g., `air_quality_hist` in `akshare/alternative/alternative_air_zhenqi.py:190-193]()). Running on 32-bit Python environments triggers `AttributeError: 'MiniRacer' object has no attribute 'ext'` [docs/faq.md:20-22]().

Sources: [docs/tutorial.md:7](), [docs/faq.md:20-33](), [akshare/alternative/alternative_air_zhenqi.py:190-193]()

## Category 2: Network Failures and Timeouts

### Centralized HTTP Request Layer and Timeouts
All requests are routed through `akshare.utils.http`, which enforces global timeouts and proxy configurations stored in `akshare.utils.context.config` [akshare/utils/http.py:4-10](). By default, connections time out after 10 seconds and reads after 60 seconds [docs/faq.md:44]().

```mermaid
graph LR
    CALL["API Function Call"] --> HTTP["akshare.utils.http.request"]
    HTTP --> CONFIG["akshare.utils.context.config<br/>(timeout, proxies)"]
    CONFIG --> REQ["requests.request / curl_cffi"]
    REQ --> RETRY["request_with_retry()<br/>Exponential Backoff + Jitter"]
    RETRY -->|Success| RESP["requests.Response"]
    RETRY -->|Push2 Fail| PUSH2["Push2RateLimitError"]
```

**Diagram: HTTP Request Lifecycle and Configuration Flow**

Users can modify global settings at runtime using `ak.set_timeout()` and `ak.set_proxies()`, or scope them locally using `ak.ProxyContext()` [docs/faq.md:47-60]():

```python
import akshare as ak

ak.set_proxies({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"})
ak.set_timeout((10, 120))  # (connect_timeout, read_timeout)

with ak.ProxyContext({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}):
    df = ak.stock_zh_a_daily(symbol="sh600000")
```

Sources: [akshare/utils/http.py:77-84](), [docs/faq.md:44-65]()

## Category 3: Rate Limiting and Exchange Restrictions

### Eastmoney Push2 Rate Limiting (`Push2RateLimitError`)
Eastmoney's `push2` quotation servers reject connections when receiving excessive requests in a short duration, causing remote connection drops [akshare/utils/http.py:26-30](). 

The HTTP wrapper detects this via `_closed_without_response()` and immediately raises `Push2RateLimitError` rather than entering an infinite retry loop [akshare/utils/http.py:53-75]()]:

```python
# akshare/utils/http.py:46-50
class Push2RateLimitError(RateLimitError, requests.exceptions.ConnectionError):
    """
    东方财富 push2 限流。同时是 RateLimitError 与 requests.ConnectionError 的子类
    """
```

### Dalian Commodity Exchange (DCE) Anti-Spider Protection
DCE web portals utilize RuiSu anti-crawler protection, causing API requests to return HTTP `412 Precondition Failed` or malformed payload exceptions (`JSONDecodeError`, `BadZipFile`) [docs/faq.md:89-95](). Affected functions (such as `futures_warehouse_receipt_dce`) raise `APIError` or return empty frames; this is an upstream restriction rather than an AKShare bug [docs/faq.md:92-95]().

Sources: [akshare/utils/http.py:26-75](), [docs/faq.md:73-95]()

## Category 4: Data Parsing and Format Changes

### Dynamic JS Key Extraction (`_zhenqi_page_keys`)
Data sources that rely on encrypted payloads (e.g., Zhenqi Net in `akshare/alternative/alternative_air_zhenqi.py`) dynamically inject encryption keys into HTML inline scripts [akshare/alternative/alternative_air_zhenqi.py:142-161](). If the provider modifies variable names (`akb33`, `akb34`, etc.), `_zhenqi_page_keys()` catches the mismatch and raises `DataParsingError` [akshare/alternative/alternative_air_zhenqi.py:156-161]()]:

```python
# akshare/alternative/alternative_air_zhenqi.py:156-161
    missing = {"akb33", "akb34", "akb35", "akb36", "akb48"} - keys.keys()
    if missing:
        raise DataParsingError(
            f"真气网首页中未找到加密密钥 {sorted(missing)}，上游可能已改版"
        )
```

### Exception Mapping (`akshare/request.py`)
Low-level networking and parsing errors are caught and re-raised as standardized AKShare exceptions (`APIError`, `DataParsingError`, `NetworkError`, `RateLimitError`) within `akshare/request.py` [akshare/request.py:11-43]()].

Sources: [akshare/alternative/alternative_air_zhenqi.py:142-161](), [akshare/request.py:11-43]()

## Summary of Common Solutions

| Problem Category | Symptom / Error | Solution |
|------------------|-----------------|----------|
| **Package Version** | `AttributeError: module 'akshare' has no attribute` | `pip install akshare --upgrade` [docs/tutorial.md:20-21]() |
| **Script Naming** | Import failures or recursion | Rename local script away from `akshare.py` [docs/faq.md:33]() |
| **Network Timeout** | `ReadTimeout` / `ConnectTimeout` | Adjust timeout via `ak.set_timeout(30)` or use proxy [docs/faq.md:47-55]() |
| **Eastmoney Limit** | `Push2RateLimitError` | Pause requests for 5–15 minutes; do not retry immediately [docs/faq.md:78-81]() |
| **DCE Access** | HTTP 412 / `JSONDecodeError` | Upstream RuiSu protection active; wait or use alternate sources [docs/faq.md:92-95]() |

Sources: [docs/tutorial.md:19-22](), [docs/faq.md:26-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/__init__.py](akshare/__init__.py)
- [akshare/data/interfaces.json](akshare/data/interfaces.json)
- [akshare/futures/cons.py](akshare/futures/cons.py)
- [akshare/futures/futures_basis.py](akshare/futures/futures_basis.py)
- [akshare/stock/cons.py](akshare/stock/cons.py)
- [docs/changelog.md](docs/changelog.md)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)

</details>



This page provides a comprehensive reference for codebase-specific terminology, financial jargon, abbreviations, and domain concepts used within the AKShare library.

Purpose and Scope: Definitions of codebase-specific terms, jargon, abbreviations, and domain concepts with code pointers: exchange abbreviations (SHFE, DCE, CZCE, CFFEX, INE, GFEX), adjustment methods (QFQ, HFQ), instruments (LHB, HSGT, CB, REITs, QDII, FOF), basis/roll yield, Greeks, and key structures (`interfaces.json` registry, `cons.py` pattern, `akshare.utils.http`, `jsonish`, MCP, AKTools).

---

## 1. Exchange Abbreviations
AKShare interfaces with the major Chinese commodity and financial exchanges. These abbreviations are used extensively in function names and `cons.py` configuration files.

| Abbreviation | Full Name | Code Reference |
| :--- | :--- | :--- |
| **SHFE** | Shanghai Futures Exchange (上海期货交易所) | [akshare/futures/receipt.py:82-84]() |
| **DCE** | Dalian Commodity Exchange (大连商品交易所) | [akshare/futures/receipt.py:37-40]() |
| **CZCE** | Zhengzhou Commodity Exchange (郑州商品交易所) | [akshare/futures/futures_daily_bar.py:24-29]() |
| **CFFEX** | China Financial Futures Exchange (中国金融期货交易所) | [akshare/futures/futures_daily_bar.py:108-111]() |
| **INE** | Shanghai International Energy Exchange (上海国际能源交易中心) | [akshare/__init__.py:80-81]() |
| **GFEX** | Guangzhou Futures Exchange (广州期货交易所) | [akshare/futures/futures_daily_bar.py:199-203]() |

**Sources:** [akshare/futures/receipt.py:37-158](), [akshare/futures/futures_daily_bar.py:24-203](), [akshare/__init__.py:80-81]()

---

## 2. Data Adjustment Methods (复权)
When retrieving historical stock prices, data must often be adjusted to account for corporate actions like stock splits and dividends.

*   **QFQ (前复权 - Forward Adjustment):** Adjusts historical prices backward from the current price. It maintains the current price level while scaling down historical data. Used in [akshare/stock/cons.py:37]().
*   **HFQ (后复权 - Backward Adjustment):** Adjusts prices forward from the initial listing price. It maintains the historical price level and scales up subsequent data. Used in [akshare/stock/cons.py:36]().

**Sources:** [akshare/stock/cons.py:36-37](), [akshare/stock/cons.py:61-62](), [akshare/stock/cons.py:66-67]()

---

## 3. Financial Instruments & Market Concepts
Commonly used domain terms within the API naming conventions and data processing logic.

*   **LHB (龙虎榜 - Dragon-Tiger List):** Daily ranking of stocks with the highest price volatility or trading volume, showing institutional and retail brokerage activity.
*   **HSGT (沪深港通 - Stock Connect):** The mechanism allowing mutual market access between Mainland China and Hong Kong.
*   **CB (可转债 - Convertible Bonds):** Bonds that can be converted into a predetermined amount of the company's equity. Referred to as `bond_cb` in the code.
*   **REITs (不动产投资信托基金):** Real Estate Investment Trusts.
*   **QDII (合格境内机构投资者):** Qualified Domestic Institutional Investor funds.
*   **FOF (基金中的基金):** Fund of Funds.
*   **Margin Trading (融资融券):** Borrowing money to buy stocks (融资) or borrowing stocks to sell (融券). Implementation details often involve "SSE" (Shanghai) or "SZSE" (Shenzhen) specific logic.
*   **Basis and Roll Yield (基差与展期收益率):** Defined as spot price minus futures price (`spot_price - futures_price`), tracked across commodity and futures modules [akshare/futures/futures_basis.py:6]().
*   **Greeks (希腊字母):** Risk sensitivities for options contracts (Delta, Gamma, Theta, Vega, Rho) computed or fetched across exchange options interfaces [docs/data/option/option.md:1]().

**Sources:** [docs/changelog.md:56-60](), [docs/changelog.md:67-68](), [akshare/stock_feature/stock_margin_sse.py:13-16](), [akshare/futures/futures_basis.py:6-9]()

---

## 4. Key Data Structures & Patterns

### 4.1. The `cons.py` Pattern
AKShare uses a decentralized constant management pattern. Instead of one global file, each module (e.g., `stock`, `futures`) has its own `cons.py` containing:
*   **URLs:** Target data source endpoints.
*   **Headers:** HTTP headers (`User-Agent`, `Referer`) required to bypass anti-crawling.
*   **Payloads:** Default parameters for POST/GET requests.
*   **Mappings:** Dictionaries translating Chinese variety names to English symbols.
*   **JS Decode Blobs:** Embedded JavaScript snippets used for token generation or payload decryption [akshare/stock/cons.py:84-140]().

**Sources:** [akshare/stock/cons.py:11-140](), [akshare/futures/cons.py:15-96]()

### 4.2. `interfaces.json` Registry and Discovery
The offline interface registry (`akshare/registry.py`, `akshare/data/interfaces.json`) records metadata for every available function in AKShare, powering discovery tools like `ak.search`, `ak.interface_info`, and `ak.list_categories`.

**Sources:** [akshare/data/interfaces.json:1]()

### 4.3. Centralized HTTP Layer (`akshare/utils/http.py`)
`akshare/utils/http.py` and `request.py` implement centralized wrappers providing retry/backoff mechanisms, rate-limit handling, TLS verification control, and global timeout/proxy settings via `set_timeout`, `set_proxies`, and `ProxyContext`.

**Sources:** [docs/changelog.md:83-87](), [docs/changelog.md:97-101]()

### 4.4. Data Standardization, `jsonish` and JS Engines
Data processing pipelines parse messy JSON-like strings via `jsonish`, execute JavaScript decryption functions via engines like `mini_racer`, and clean columns to return standardized `pandas.DataFrame` structures.

**Sources:** [docs/changelog.md:11-18]()

### 4.5. MCP and AKTools Integrations
*   **AKTools:** An HTTP API wrapper service exposing AKShare functions over web endpoints.
*   **MCP (Model Context Protocol):** A server implementation allowing AI assistants (Claude, Cursor) to interactively call discovery tools (`search_interfaces`, `describe_interface`, `get_data`).

**Sources:** [docs/changelog.md:35-43]()

### 4.6. Data Flow Diagram: From Source to DataFrame
This diagram illustrates how raw data from an exchange (Natural Language/External Space) is transformed into standardized DataFrames (Code Entity Space).

Title: AKShare Data Transformation Pipeline
```mermaid
graph TD
    subgraph "External Data Space"
        A["Exchange API / Web Page"]
        B["ZIP/CSV Files"]
    end

    subgraph "akshare.futures.futures_daily_bar"
        C["requests.get() / requests.post()"]
        D["zipfile.ZipFile / BytesIO"]
        E["pd.read_table / pd.read_csv"]
        F["Standardization Logic"]
    end

    subgraph "Code Entity Space (Output)"
        G["pd.DataFrame"]
    end

    A --> C
    B --> D
    D --> E
    C --> E
    E --> F
    F --> G
    
    style G stroke-width:2px
```
**Sources:** [akshare/futures/futures_daily_bar.py:37-64](), [akshare/futures/futures_daily_bar.py:121-131]()

---

## 5. API Naming Conventions
AKShare follows a strict naming convention to ensure predictability for the end user.

### Mapping Natural Concepts to Code Entities
The following diagram maps financial market concepts to the specific Python function structures used in the library.

Title: Market Concept to Code Entity Mapping
```mermaid
graph LR
    subgraph "Market Concepts"
        M1["Stock Spot Quotes"]
        M2["Futures Daily Bar"]
        M3["Margin Trading"]
    end

    subgraph "AKShare Code Entities"
        E1["stock_individual_spot_xq"]
        E2["get_cffex_daily"]
        E3["stock_margin_sse"]
        E4["stock_margin_detail_sse"]
    end

    M1 --- E1
    M2 --- E2
    M3 --- E3
    M3 --- E4
```

*   **Prefixes:** `stock_`, `futures_`, `bond_`, `fund_`, `macro_`.
*   **Suffixes:** Usually denote the data source (e.g., `_em` for EastMoney, `_sina` for Sina Finance, `_xq` for Xueqiu).
*   **Standard Parameters:** 
    *   `symbol`: The ticker or contract code.
    *   `date` / `start_date` / `end_date`: Format `YYYYMMDD`.

**Sources:** [akshare/stock/stock_xq.py:29-33](), [akshare/futures/futures_daily_bar.py:108](), [akshare/stock_feature/stock_margin_sse.py:68-70](), [akshare/__init__.py:76]()

---

## 6. Internal Utilities
*   **`symbol_varieties`**: A utility to extract the variety (e.g., "RB") from a specific contract code (e.g., "rb1801"). [akshare/futures/symbol_var.py:13-22]()
*   **`chinese_to_english`**: Maps Chinese variety names to their exchange-standard English symbols. [akshare/futures/symbol_var.py:48-53]()
*   **`convert_date`**: Internal helper in `cons.py` modules to normalize various date string formats. [akshare/futures/futures_daily_bar.py:117]()

**Sources:** [akshare/futures/symbol_var.py:13-345](), [akshare/futures/futures_daily_bar.py:117-118]()