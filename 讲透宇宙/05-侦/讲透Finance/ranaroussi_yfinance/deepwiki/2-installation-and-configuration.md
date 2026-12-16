<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 2 Installation and Configuration · fetched 2026-11-12 -->

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/advanced/config.rst](doc/source/advanced/config.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_ticker_locale.py](tests/test_ticker_locale.py)
- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/config.py](yfinance/config.py)

</details>



This document covers the installation process, dependency management, and the `yf.config` system for the yfinance library. It provides technical detail on the package requirements, optional extras, and the global configuration object used to manage network, locale, and debug settings.

## Installation Methods

### Standard Installation

The yfinance library is distributed via PyPI and can be installed using standard Python package managers. The current version is tracked in `yfinance/version.py` [yfinance/version.py:1-1]().

```bash
pip install yfinance
```

### Installation with Optional Extras

yfinance defines two optional dependency sets in its `setup.py` to support advanced features without bloating the core installation [setup.py:68-71]().

*   **`nospam`**: Installs `requests_cache` and `requests_ratelimiter` to enable local caching of HTTP responses and prevent API rate-limiting [setup.py:69]().
*   **`repair`**: Installs `scipy`, which is required by the reconstruction engine for advanced price repair algorithms (e.g., fixing unit mixups or bad dividend adjustments) [setup.py:70]().

```bash
# Install with specific extras
pip install yfinance[nospam,repair]
```

For details on the specific version constraints and rationale for each dependency, see [Dependencies and Package Setup](#2.1).

### Dependency Graph

The following diagram maps the installation requirements to their functional roles within the codebase.

**Installation Dependency Mapping**

```mermaid
graph TD
    subgraph "PyPI Package: yfinance"
        YF["yfinance (Package)"]
    end

    subgraph "Core Dependencies (install_requires)"
        PD["pandas >= 1.3.0"]
        NP["numpy >= 1.16.5"]
        RQ["requests >= 2.31"]
        CC["curl_cffi >= 0.15"]
        PW["peewee >= 3.16.2"]
        PB["protobuf >= 3.19.0"]
        WS["websockets >= 13.0"]
        MT["multitasking >= 0.0.7"]
    end

    subgraph "Optional Extras (extras_require)"
        subgraph "nospam"
            RC["requests_cache >= 1.0"]
            RL["requests_ratelimiter >= 0.3.1"]
        end
        subgraph "repair"
            SC["scipy >= 1.6.3"]
        end
    end

    YF --> PD
    YF --> CC
    YF --> PW
    YF --> PB
    YF --> WS
    YF --> MT
    
    YF -.-> RC
    YF -.-> RL
    YF -.-> SC

    CC -- "Used by" --> YfData["YfData (Data Retrieval)"]
    PW -- "Used by" --> TZ["Timezone/ISIN Cache"]
    PB -- "Used by" --> PBP["pricing_pb2.py"]
    WS -- "Used by" --> LVD["Live Data Streaming"]
```

Sources: [setup.py:62-71](), [requirements.txt:1-16]()

## Configuration System

yfinance utilizes a centralized configuration management system via the `YfConfig` singleton, which is an instance of the `ConfigMgr` class [yfinance/config.py:61](). This object allows users to set global parameters for networking, locale, and debugging.

### The ConfigMgr Implementation

The `ConfigMgr` class manages configuration options using a nested dictionary structure wrapped in `NestedConfig` objects to allow attribute-style access (e.g., `yf.config.network.proxy`) [yfinance/config.py:4-20]().

**Configuration Data Flow**

```mermaid
graph LR
    subgraph "Code Entity Space"
        CM["ConfigMgr (YfConfig)"]
        NC["NestedConfig"]
        YFD["YfData (Singleton)"]
    end

    subgraph "Configuration Attributes"
        PRX["network.proxy"]
        RTR["network.retries"]
        HEX["debug.hide_exceptions"]
        LOC["locale.lang / locale.region"]
    end

    CM -- "creates" --> NC
    NC -- "stores" --> PRX
    NC -- "stores" --> RTR
    NC -- "stores" --> HEX
    NC -- "stores" --> LOC

    PRX -- "Informs" --> YFD
    RTR -- "Informs" --> YFD
    LOC -- "Appended to" --> URLS["API Query Params"]
```

Sources: [yfinance/config.py:21-61](), [doc/source/advanced/config.rst:5-20]()

### Global Configuration Options

The `yf.config` object supports several categories of settings. For a deep dive into the configuration hierarchy and the `set_config` shim, see [Configuration System](#2.2).

| Category | Key | Default | Description |
| :--- | :--- | :--- | :--- |
| **network** | `proxy` | `None` | Global proxy server for all data fetches [yfinance/config.py:31](). |
| **network** | `retries` | `0` | Number of automatic retries for transient errors [yfinance/config.py:32](). |
| **debug** | `hide_exceptions` | `True` | If `True`, yfinance catches and logs errors internally [yfinance/config.py:34](). |
| **debug** | `logging` | `False` | Enables verbose debug logging [yfinance/config.py:35](). |
| **locale** | `lang` | `"en-US"` | BCP-47 language tag for Yahoo v7/v10 endpoints [yfinance/config.py:37](). |
| **locale** | `region` | `"US"` | ISO 3166-1 alpha-2 country code [yfinance/config.py:38](). |

Example usage:
```python
import yfinance as yf

# Configure network and locale
yf.config.network.proxy = "http://127.0.0.1:8080"
yf.config.locale.lang = "ja-JP"
yf.config.locale.region = "JP"

# Backward compatibility shim
yf.set_config(proxy="http://127.0.0.1:8080", retries=3)
```

Sources: [yfinance/config.py:25-38](), [yfinance/__init__.py:54-61](), [doc/source/advanced/config.rst:28-81]()

## Utilities and Path Configuration

### Timezone Cache Location
yfinance caches exchange timezones and ISIN mappings in a local SQLite database using `peewee` [setup.py:65](). Users can modify the storage location of this cache using the `set_tz_cache_location` utility [yfinance/__init__.py:31]().

### Security and Versioning
*   **curl_cffi**: The library requires `curl_cffi >= 0.15` to ensure secure TLS impersonation and address known vulnerabilities [requirements.txt:13-14]().
*   **Protobuf**: Binary serialization files (`pricing.proto` and `pricing_pb2.py`) are included as package data to support the high-performance WebSocket interface [setup.py:72-76]().

Sources: [setup.py:66-67](), [requirements.txt:13-16](), [yfinance/__init__.py:30-31]()

## Licensing and Usage Notice
Upon installation, the package explicitly notes that it is not affiliated with or endorsed by Yahoo, Inc. Users are responsible for complying with Yahoo's Terms of Use regarding the data downloaded via the library [setup.py:85-89]().

---

