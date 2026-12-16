<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · extra page Static HTTP Fetchers · fetched 2026-11-19 -->

# Static HTTP Fetchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/static.py](scrapling/engines/static.py)
- [scrapling/fetchers/requests.py](scrapling/fetchers/requests.py)
- [tests/cli/__init__.py](tests/cli/__init__.py)
- [tests/fetchers/async/test_requests.py](tests/fetchers/async/test_requests.py)
- [tests/fetchers/async/test_requests_session.py](tests/fetchers/async/test_requests_session.py)
- [tests/fetchers/sync/test_requests.py](tests/fetchers/sync/test_requests.py)
- [tests/fetchers/sync/test_requests_session.py](tests/fetchers/sync/test_requests_session.py)
- [tests/fetchers/test_merge_request_args.py](tests/fetchers/test_merge_request_args.py)

</details>



This page documents Scrapling’s static HTTP fetching API: `Fetcher` for synchronous requests, `AsyncFetcher` for asynchronous requests, and the shared request configuration path that prepares arguments for `curl_cffi`. It covers supported HTTP methods, browser impersonation, HTTP/3, headers, retries, proxies, and response construction. [scrapling/fetchers/requests.py:1-65](), [scrapling/engines/static.py:7-32]()

Sources: [scrapling/fetchers/requests.py:1-65](), [scrapling/engines/static.py:7-32]()

## Architecture Overview

The public `Fetcher` and `AsyncFetcher` classes delegate to module-level client instances. Those clients use the static engine, whose configuration logic prepares request arguments for the synchronous or asynchronous `curl_cffi` session. The public methods return a `Response` synchronously or as an awaitable, respectively. [scrapling/fetchers/requests.py:13-14](), [scrapling/fetchers/requests.py:28-65](), [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:28-32]()

### Class Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "Public API: scrapling/fetchers/requests.py"
        Fetcher["Fetcher"]
        AsyncFetcher["AsyncFetcher"]
        FetcherSession["FetcherSession"]
        MergeConfig["_merge_selector_config"]
    end

    subgraph "Static engine: scrapling/engines/static.py"
        FetcherClient["FetcherClient"]
        AsyncFetcherClient["AsyncFetcherClient"]
        ConfigurationLogic["_ConfigurationLogic"]
        CurlSession["CurlSession"]
        AsyncCurlSession["AsyncCurlSession"]
        ResponseFactory["ResponseFactory"]
        Response["Response"]
    end

    Fetcher --> MergeConfig
    AsyncFetcher --> MergeConfig
    MergeConfig --> FetcherClient
    MergeConfig --> AsyncFetcherClient
    FetcherClient --> ConfigurationLogic
    AsyncFetcherClient --> ConfigurationLogic
    ConfigurationLogic --> CurlSession
    ConfigurationLogic --> AsyncCurlSession
    CurlSession --> ResponseFactory
    AsyncCurlSession --> ResponseFactory
    ResponseFactory --> Response
    FetcherSession --> ConfigurationLogic
```

Sources: [scrapling/fetchers/requests.py:3-14](), [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:7-32](), [scrapling/engines/static.py:51-90]()

### Request Configuration: Natural Language to Code Entities

A request combines per-call values with session defaults, selects an impersonation value, prepares headers, and forwards supported arguments to the HTTP backend. `http3` is translated to a `curl_cffi` HTTP-version option when enabled. [scrapling/engines/static.py:103-131](), [scrapling/engines/static.py:133-171]()

```mermaid
flowchart LR
    User["Caller: Fetcher.get or AsyncFetcher.post"]
    PublicMethod["Fetcher.get / AsyncFetcher.post"]
    SelectorConfig["_merge_selector_config"]
    Client["FetcherClient / AsyncFetcherClient"]
    MergeArgs["_ConfigurationLogic._merge_request_args"]
    BrowserSelect["_select_random_browser"]
    Headers["_headers_job"]
    Backend["curl_cffi Session.request"]
    HTTP3["CurlHttpVersion.V3ONLY"]

    User --> PublicMethod
    PublicMethod --> SelectorConfig
    SelectorConfig --> Client
    Client --> MergeArgs
    MergeArgs --> BrowserSelect
    MergeArgs --> Headers
    MergeArgs --> Backend
    MergeArgs --> HTTP3
```

Sources: [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:103-171]()

### Request and Response Data Flow

The public wrapper merges parser configuration into `selector_config` before delegating to its client. The engine’s configuration logic creates backend request arguments, including prepared headers and proxy, timeout, redirect, TLS verification, certificate, and impersonation settings. `ResponseFactory` and `Response` are imported by the engine for response handling; the available source excerpt does not show the request execution or response-conversion call site. [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:28-32](), [scrapling/engines/static.py:103-131]()

```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant API as "Fetcher.get / AsyncFetcher.get"
    participant Merge as "_merge_selector_config"
    participant Client as "FetcherClient / AsyncFetcherClient"
    participant Config as "_ConfigurationLogic._merge_request_args"
    participant Headers as "_headers_job"
    participant Backend as "curl_cffi Session"

    Caller->>API: "get(url, kwargs)"
    API->>Merge: "merge parser arguments"
    Merge->>Client: "url and merged kwargs"
    Client->>Config: "prepare request arguments"
    Config->>Headers: "prepare headers"
    Headers-->>Config: "headers"
    Config->>Backend: "prepared request arguments"
```

Sources: [scrapling/fetchers/requests.py:17-65](), [scrapling/engines/static.py:28-32](), [scrapling/engines/static.py:103-131]()

## Core Classes

### `_ConfigurationLogic`

`_ConfigurationLogic` is the shared configuration base. Its constructor sets defaults for impersonation, stealthy headers, proxies, timeout, headers, retries, retry delay, redirects, TLS verification, certificates, HTTP/3, selector configuration, and an optional proxy rotator. It rejects configurations that combine `proxy_rotator` with `proxy` or `proxies`. [scrapling/engines/static.py:51-96]()

`_merge_request_args()` applies per-request values in preference to stored defaults for the arguments it explicitly handles. It calls `_headers_job()` to prepare headers, and passes through remaining non-`None` arguments except for a defined set of internal or browser-oriented keys. [scrapling/engines/static.py:98-158]()

Sources: [scrapling/engines/static.py:51-158]()

### `Fetcher` and `AsyncFetcher`

`Fetcher` exposes class methods `get`, `post`, `put`, and `delete`; each delegates to the shared synchronous client and returns a `Response`. `AsyncFetcher` exposes the same methods, delegates to the asynchronous client, and returns an awaitable `Response`. Both pass arguments through `_merge_selector_config()`, which combines class-level parser arguments with the request’s `selector_config`; explicit request values override class-level values. [scrapling/fetchers/requests.py:17-65]()

Sources: [scrapling/fetchers/requests.py:17-65]()

### Sessions and Client Instances

The module creates one synchronous and one asynchronous client instance and reuses them for the public `Fetcher` and `AsyncFetcher` methods. `FetcherSession` is imported from the static engine and re-exported by the public requests module. Session lifecycle and request execution details are not included in the provided static-engine excerpt. [scrapling/fetchers/requests.py:3-14]()

Sources: [scrapling/fetchers/requests.py:3-14]()

## HTTP Methods and Request Options

Both public fetcher classes provide `get`, `post`, `put`, and `delete`. The test suite exercises these methods and verifies that status codes are available on returned responses. [scrapling/fetchers/requests.py:28-65](), [tests/fetchers/sync/test_requests.py:40-45](), [tests/fetchers/async/test_requests.py:40-44]()

Configuration defaults in `_ConfigurationLogic` include `timeout=30`, `retries=3`, `retry_delay=1`, `follow_redirects="safe"`, `max_redirects=30`, `verify=True`, `impersonate="chrome"`, `stealthy_headers=True`, and `http3=False`. Request-specific values can override the corresponding configured values during argument merging. [scrapling/engines/static.py:73-90](), [scrapling/engines/static.py:103-131]()

| Option | Default / behavior |
|---|---|
| `impersonate` | Defaults to `"chrome"`; accepts a list that is randomly sampled by `_select_random_browser()`. [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:73-75]() |
| `stealthy_headers` | Stored as the default stealth setting; request merging reads the request-level `stealth` key or that default. [scrapling/engines/static.py:73-76](), [scrapling/engines/static.py:108-121]() |
| `timeout` | Defaults to `30`; can be overridden per request. [scrapling/engines/static.py:79](), [scrapling/engines/static.py:122-131]() |
| `follow_redirects` | Defaults to `"safe"` and is forwarded as `allow_redirects`; `max_redirects` defaults to `30`. [scrapling/engines/static.py:83-84](), [scrapling/engines/static.py:126-127]() |
| `verify`, `cert` | TLS verification defaults to `True`; certificate configuration defaults to `None`. [scrapling/engines/static.py:85-86](), [scrapling/engines/static.py:128-129]() |
| `proxy`, `proxies`, `proxy_auth` | Defaults are stored and merged into request arguments; `proxy_rotator` cannot be combined with static proxy settings. [scrapling/engines/static.py:76-78](), [scrapling/engines/static.py:90-96](), [scrapling/engines/static.py:122-124]() |
| `selector_config` | Stored by the engine and merged with parser configuration by the public wrappers. [scrapling/engines/static.py:88](), [scrapling/fetchers/requests.py:17-25]() |

Sources: [scrapling/engines/static.py:37-48](), [scrapling/engines/static.py:73-131](), [scrapling/fetchers/requests.py:17-25]()

## Parameter Merging and Data Encoding

`_merge_request_args()` removes `url` from the keyword arguments, resolves request-level values against defaults, assembles the backend argument dictionary, and passes through remaining non-`None` values unless their keys are explicitly excluded. The excluded keys include retry and selector controls and browser-oriented options such as `extra_headers`, `google_search`, and `block_ads`. [scrapling/engines/static.py:103-158]()

When `data` is a dictionary and `json`, `content`, and `multipart` are not set, the engine URL-encodes it with `doseq=True`. This expands sequence values into repeated keys. It adds `Content-Type: application/x-www-form-urlencoded` only when no case-insensitive content-type header is already present. [scrapling/engines/static.py:160-168]()

Header merging is performed by `_headers_job()`. Tests verify that per-request header names replace matching session headers case-insensitively, while unrelated session headers are retained; they also verify that stealth processing does not overwrite caller-supplied headers. [scrapling/engines/static.py:113-121](), [tests/fetchers/test_merge_request_args.py:11-63]()

Sources: [scrapling/engines/static.py:103-168](), [tests/fetchers/test_merge_request_args.py:11-63]()

## TLS Impersonation and HTTP/3

The static engine imports `curl_cffi`’s session classes and browser impersonation type. `_select_random_browser()` returns a single impersonation value unchanged, randomly chooses one item from a non-empty list, and returns `None` for an empty list. The selected value is included in the prepared request arguments. [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:31-48](), [scrapling/engines/static.py:103-131]()

The engine’s request-argument merging supports `http3`; when enabled, it sets `http_version` to `CurlHttpVersion.V3ONLY`. If impersonation is also selected, the shown code logs a warning. [scrapling/engines/static.py:7-8](), [scrapling/engines/static.py:160-173]()

Sources: [scrapling/engines/static.py:7-13](), [scrapling/engines/static.py:31-48](), [scrapling/engines/static.py:103-131](), [scrapling/engines/static.py:160-173]()

## Retries and Proxy Rotation

The configured retry defaults are `retries=3` and `retry_delay=1`; both names are excluded from the backend argument dictionary because they are engine-level controls. Tests verify that retry values below one still result in one request for both synchronous and asynchronous session logic. [scrapling/engines/static.py:81-82](), [scrapling/engines/static.py:133-155](), [tests/fetchers/sync/test_requests.py:156-159](), [tests/fetchers/sync/test_requests_session.py:90-111](), [tests/fetchers/async/test_requests_session.py:64-87]()

A configured `ProxyRotator` cannot be combined with static `proxy` or `proxies` settings. Session tests verify that a fresh proxy is used on each retry attempt in both synchronous and asynchronous paths. The retry-loop implementation itself is not shown in the available source excerpt. [scrapling/engines/static.py:90-96](), [tests/fetchers/sync/test_requests_session.py:75-88](), [tests/fetchers/async/test_requests_session.py:48-62]()

Sources: [scrapling/engines/static.py:81-96](), [tests/fetchers/sync/test_requests.py:156-159](), [tests/fetchers/sync/test_requests_session.py:75-111](), [tests/fetchers/async/test_requests_session.py:48-87]()

---

