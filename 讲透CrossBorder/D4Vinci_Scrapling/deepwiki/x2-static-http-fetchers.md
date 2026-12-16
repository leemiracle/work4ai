<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · extra page Static HTTP Fetchers · fetched 2026-11-17 -->

# Static HTTP Fetchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-skill/Scrapling-Skill/references/fetching/static.md](agent-skill/Scrapling-Skill/references/fetching/static.md)
- [agent-skill/Scrapling-Skill/references/fetching/stealthy.md](agent-skill/Scrapling-Skill/references/fetching/stealthy.md)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cli/extract-commands.md](docs/cli/extract-commands.md)
- [docs/cli/interactive-shell.md](docs/cli/interactive-shell.md)
- [docs/cli/overview.md](docs/cli/overview.md)
- [docs/fetching/choosing.md](docs/fetching/choosing.md)
- [docs/fetching/static.md](docs/fetching/static.md)
- [docs/fetching/stealthy.md](docs/fetching/stealthy.md)
- [docs/overview.md](docs/overview.md)
- [scrapling/engines/static.py](scrapling/engines/static.py)
- [scrapling/fetchers/requests.py](scrapling/fetchers/requests.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/cli/test_shell_functionality.py](tests/cli/test_shell_functionality.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



This document covers the static HTTP fetching engine in Scrapling, which provides rapid, lightweight HTTP requests using the high-performance `curl_cffi` library. This includes the `Fetcher` and `AsyncFetcher` classes for one-off requests, the `FetcherSession` class for persistent connections, and the internal engine architecture that powers them.

Sources: [scrapling/engines/static.py:1-31](), [docs/fetching/static.md:1-4]()

## Architecture Overview

The static HTTP engine is built on `curl_cffi` and organized into internal logic classes that handle configuration, synchronous requests, and asynchronous requests. The public API consists of client classes (`Fetcher`, `AsyncFetcher`) and a session factory (`FetcherSession`).

### Class Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Public API Layer [scrapling/fetchers/requests.py]"
        Fetcher["Fetcher (BaseFetcher)"]
        AsyncFetcher["AsyncFetcher (BaseFetcher)"]
        FetcherSessionPublic["FetcherSession (Public Alias)"]
    end
    
    subgraph "Internal Engine Layer [scrapling/engines/static.py]"
        ConfigLogic["_ConfigurationLogic (ABC base class)"]
        SyncLogic["_SyncSessionLogic (extends _ConfigurationLogic)"]
        AsyncLogic["_ASyncSessionLogic (extends _ConfigurationLogic)"]
        FetcherClient["FetcherClient (Internal Client)"]
        AsyncFetcherClient["AsyncFetcherClient (Internal Client)"]
        FetcherSessionInternal["FetcherSession (Logic Handler)"]
    end
    
    subgraph "curl_cffi Backend"
        CurlSession["CurlSession (curl_cffi.requests)"]
        AsyncCurlSession["AsyncSession (curl_cffi.requests)"]
    end
    
    subgraph "Response Processing"
        ResponseFactory["ResponseFactory from_http_request()"]
        ResponseObj["Response (extends Selector)"]
    end
    
    Fetcher --> FetcherClient
    AsyncFetcher --> AsyncFetcherClient
    FetcherClient --> SyncLogic
    AsyncFetcherClient --> AsyncLogic
    
    FetcherSessionPublic --> FetcherSessionInternal
    FetcherSessionInternal --> SyncLogic
    FetcherSessionInternal --> AsyncLogic
    
    SyncLogic --> CurlSession
    AsyncLogic --> AsyncCurlSession
    
    SyncLogic --> ResponseFactory
    AsyncLogic --> ResponseFactory
    ResponseFactory --> ResponseObj
```

Sources: [scrapling/engines/static.py:49-619]()

### Request Flow Through Engine Components

```mermaid
sequenceDiagram
    participant User as "User"
    participant Fetcher as "Fetcher.get()"
    participant Client as "FetcherClient.get()"
    participant Logic as "_SyncSessionLogic._make_request()"
    participant Config as "_ConfigurationLogic._merge_request_args()"
    participant Headers as "_headers_job()"
    participant Curl as "CurlSession.request()"
    participant Factory as "ResponseFactory.from_http_request()"
    
    User->>Fetcher: "get(url, **kwargs)"
    Fetcher->>Fetcher: "_merge_selector_config()"
    Fetcher->>Client: "get(url, **merged_kwargs)"
    Client->>Logic: "_make_request('GET', **kwargs)"
    
    loop "For each retry attempt (max_retries)"
        Logic->>Config: "_merge_request_args(**kwargs)"
        Config->>Headers: "_headers_job(url, headers, stealth, impersonate)"
        Headers-->>Config: "final_headers"
        Config-->>Logic: "final_args dict"
        
        Logic->>Curl: "request(method, **final_args)"
        
        alt "Request succeeds"
            Curl-->>Logic: "raw curl response"
            Logic->>Factory: "from_http_request(response, selector_config, meta)"
            Factory-->>Logic: "Response object"
            Logic-->>User: "Response"
        else "CurlError raised"
            Curl-->>Logic: "CurlError"
            Logic->>Logic: "sleep(retry_delay)"
        end
    end
```

Sources: [scrapling/engines/static.py:102-274]()

## Core Classes

### _ConfigurationLogic

The `_ConfigurationLogic` class (ABC base) stores default configuration and implements parameter merging logic. It defines slots for configuration attributes [scrapling/engines/static.py:51-71]().

**Key responsibilities:**
- Initialize default values for all request parameters [scrapling/engines/static.py:73-90]()
- Merge session defaults with per-request overrides [scrapling/engines/static.py:103-169]()
- Generate stealthy headers via `_headers_job()` [scrapling/engines/static.py:168-189]()
- Validate proxy configuration (cannot use `proxy_rotator` with `proxy`/`proxies`) [scrapling/engines/static.py:92-96]()

Sources: [scrapling/engines/static.py:51-189]()

### _SyncSessionLogic

Extends `_ConfigurationLogic` to handle synchronous requests. Implements context manager protocol for session lifecycle [scrapling/engines/static.py:192-220]().

**Key methods:**
- `__enter__()` / `__exit__()`: Create and close `CurlSession` [scrapling/engines/static.py:200-220]()
- `_make_request()`: Core request logic with retry mechanism [scrapling/engines/static.py:221-274]()
- `get()`, `post()`, `put()`, `delete()`: HTTP method wrappers [scrapling/engines/static.py:276-402]()

Sources: [scrapling/engines/static.py:192-402]()

### _ASyncSessionLogic

Parallel implementation for asynchronous requests. Nearly identical to `_SyncSessionLogic` but uses `AsyncSession` and async/await patterns [scrapling/engines/static.py:404-619]().

**Key differences:**
- Uses `AsyncSession` instead of `CurlSession` [scrapling/engines/static.py:416]()
- `async def _make_request()` [scrapling/engines/static.py:434]()
- `await asyncio_sleep(retry_delay)` instead of `time_sleep()` [scrapling/engines/static.py:482]()

Sources: [scrapling/engines/static.py:404-619]()

### Fetchers and Sessions

Public-facing classes defined in `scrapling.fetchers.requests`. They inherit from `BaseFetcher` and delegate actual network work to internal client instances. `FetcherSession` acts as a context manager factory that determines sync or async execution based on usage [scrapling/engines/static.py:621-741]().

Sources: [scrapling/engines/static.py:621-741](), [docs/fetching/static.md:1-20]()

## Parameter Merging and Data Encoding

The `_merge_request_args()` method combines session defaults with per-request overrides while stripping browser-only parameters [scrapling/engines/static.py:103-169]().

### Data and Parameters Handling
- **Form Data Expansion**: When `data` is provided as a dictionary and no JSON or raw content is set, `urlencode` encodes dictionaries into URL-encoded form data with support for repeated keys (lists, tuples, sets) [scrapling/engines/static.py:160-168]().
- **Case-Insensitive Headers**: Header merging ensures per-request headers replace session headers case-insensitively without duplication [tests/fetchers/test_merge_request_args.py:11-63]().
- **Browser-Only Params Stripping**: Browser-specific parameters like `block_ads`, `google_search`, and `extra_headers` are explicitly stripped so they do not leak into `curl_cffi` requests [tests/fetchers/test_merge_request_args.py:65-90]().

Sources: [scrapling/engines/static.py:103-169](), [tests/fetchers/test_merge_request_args.py:1-159]()

## TLS Fingerprinting and HTTP/3

The `impersonate` parameter leverages `curl_cffi` to mimic real browser TLS handshakes and headers [docs/fetching/static.md:33]().

### Browser Selection Logic
- Accepts a single browser string (e.g., `"chrome"`, `"firefox"`, `"safari"`) or a list of browser strings [scrapling/engines/static.py:37-48]().
- If a list is provided, `_select_random_browser()` randomly picks one browser per request [scrapling/engines/static.py:44-48]().
- **HTTP/3 Support**: Setting `http3=True` configures `CurlHttpVersion.V3ONLY` [scrapling/engines/static.py:170-171]().

Sources: [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:170-173](), [docs/fetching/static.md:33-34]()

## Retry Mechanism and Proxy Rotation

Both session logic classes implement robust retry loops that handle transient failures and proxy rotation [scrapling/engines/static.py:221-274](), [scrapling/engines/static.py:434-490]().

- **Retries**: Configured via `retries` (default: 3) [scrapling/engines/static.py:81](). Values below 1 still execute the request once [tests/fetchers/sync/test_requests.py:156-159]().
- **Proxy Rotation**: If a `ProxyRotator` is bound to the session, a fresh proxy is pulled on every retry attempt [tests/fetchers/sync/test_requests_session.py:75-89]().
- **Error Detection**: `CurlError` exceptions trigger a sleep delay (`retry_delay`) before the next attempt [scrapling/engines/static.py:256-269]().

Sources: [scrapling/engines/static.py:221-274](), [tests/fetchers/sync/test_requests_session.py:75-89]()

---

