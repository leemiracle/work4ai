<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 2 Core Architecture · fetched 2026-11-12 -->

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

