<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 6 Troubleshooting · fetched 2026-11-12 -->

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

