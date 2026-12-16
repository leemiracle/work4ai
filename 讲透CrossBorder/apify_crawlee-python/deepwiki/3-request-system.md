<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 3 Request System · fetched 2026-11-17 -->

# Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/code_examples/request_throttling/throttling_example.py](docs/guides/code_examples/request_throttling/throttling_example.py)
- [src/crawlee/_request.py](src/crawlee/_request.py)
- [src/crawlee/_utils/log.py](src/crawlee/_utils/log.py)
- [src/crawlee/_utils/requests.py](src/crawlee/_utils/requests.py)
- [src/crawlee/request_loaders/__init__.py](src/crawlee/request_loaders/__init__.py)
- [src/crawlee/request_loaders/_request_manager.py](src/crawlee/request_loaders/_request_manager.py)
- [src/crawlee/request_loaders/_request_manager_tandem.py](src/crawlee/request_loaders/_request_manager_tandem.py)
- [tests/unit/_utils/test_requests.py](tests/unit/_utils/test_requests.py)

</details>



The Request System is the core subsystem responsible for managing web requests, URL normalization, deduplication, queuing, HTTP communication, session pooling, and proxy rotation across Crawlee. It coordinates how requests are created, stored, fetched, processed, and retried throughout the crawling lifecycle.

For detailed information, refer to the child pages covering specific aspects of the request system:
- **Request Data Model and Lifecycle**: Detailed documentation of the `Request` object, fields (`unique_key`, `user_data`, `CrawleeRequestData`), state transitions, and lifecycle through the crawling pipeline. For details, see [Request Data Model and Lifecycle](#3.1).
- **HTTP Clients**: Documenting the `HttpClient` interface and its concrete implementations (`ImpitHttpClient`, `HttpxHttpClient`, `CurlImpersonateHttpClient`), configuration, and integration. For details, see [HTTP Clients](#3.2).
- **Session and Proxy Management**: Explaining session pooling, cookie management, proxy rotation, session error tracking, and the `SessionPool` and `ProxyConfiguration` components. For details, see [Session and Proxy Management](#3.3).
- **Request Loaders and Throttling**: Documenting `RequestLoader` and `RequestManager` abstractions, `RequestList`, `SitemapRequestLoader`, `RequestManagerTandem`, and `ThrottlingRequestManager`. For details, see [Request Loaders and Throttling](#3.4).

---

## 1. Request Data Model and Lifecycle Overview

The foundational data structure in Crawlee is the `Request` model (`src/crawlee/_request.py`), which encapsulates target URLs, HTTP methods, headers, payloads, unique deduplication keys, and metadata. Requests undergo strict state transitions tracked by the `RequestState` enumeration (`src/crawlee/_request.py:21-32`), moving from `UNPROCESSED` through pre-navigation (`BEFORE_NAV`), navigation (`AFTER_NAV`), user handling (`REQUEST_HANDLER`), and finally to completion (`DONE`) or error recovery (`ERROR`/`ERROR_HANDLER`).

URL normalization and deduplication are handled centrally using utility functions (`src/crawlee/_utils/requests.py:16-111`) that sanitize URLs, strip tracking parameters, sort query strings, and compute unique keys.

```mermaid
graph TD
    subgraph "Request Lifecycle Flow"
        Unprocessed["RequestState.UNPROCESSED"] --> BeforeNav["RequestState.BEFORE_NAV"]
        BeforeNav --> AfterNav["RequestState.AFTER_NAV"]
        AfterNav --> Handler["RequestState.REQUEST_HANDLER"]
        Handler -->|Success| Done["RequestState.DONE"]
        Handler -->|Error & Retries| ErrorHandler["RequestState.ERROR_HANDLER"]
        ErrorHandler -->|Reclaim| Unprocessed
        Handler -->|Exhausted Retries| Error["RequestState.ERROR"]
    end
```
*Diagram: High-level request lifecycle states.*

Sources: [src/crawlee/_request.py:21-32](), [src/crawlee/_utils/requests.py:16-111]()

---

## 2. HTTP Clients Integration

Crawlee decouples request execution from crawling logic via the `HttpClient` interface. Concrete implementations support diverse HTTP backends such as `HttpxHttpClient`, `ImpitHttpClient`, and `CurlImpersonateHttpClient`, enabling flexible request dispatching, custom header injection, timeout handling, and proxy binding.

For details, see [HTTP Clients](#3.2).

Sources: [src/crawlee/_request.py:143-165]()

---

## 3. Session and Proxy Management

To prevent blocking and rate-limiting during large-scale crawls, Crawlee integrates robust session pooling and proxy rotation. The `SessionPool` manages persistent sessions, cookies, and session error tracking (such as HTTP 403/429 status codes or anti-scraping triggers), while `ProxyConfiguration` handles multi-tier proxy rotation and authentication.

For details, see [Session and Proxy Management](#3.3).

Sources: [src/crawlee/_request.py:34-63]()

---

## 4. Request Loaders, Queues, and Throttling

Request management is abstracted through the `RequestLoader` and `RequestManager` hierarchy (`src/crawlee/request_loaders/_request_manager.py`). This allows crawlers to pull requests from persistent storage like `RequestQueue`, read static lists via `RequestList`, parse sitemaps with `SitemapRequestLoader`, or combine sources using `RequestManagerTandem` (`src/crawlee/request_loaders/_request_manager_tandem.py`). Additionally, `ThrottlingRequestManager` provides domain-specific rate limiting and request throttling (`docs/guides/code_examples/request_throttling/throttling_example.py`).

For details, see [Request Loaders and Throttling](#3.4).

Sources: [src/crawlee/request_loaders/_request_manager.py:1-81](), [src/crawlee/request_loaders/_request_manager_tandem.py:24-111](), [docs/guides/code_examples/request_throttling/throttling_example.py:1-42]()

---

