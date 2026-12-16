<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/firecrawl · page 5 Client SDKs · fetched 2026-11-13 -->

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/js-sdk/firecrawl/README.md](apps/js-sdk/firecrawl/README.md)
- [apps/js-sdk/firecrawl/package.json](apps/js-sdk/firecrawl/package.json)
- [apps/js-sdk/firecrawl/src/v2/client.ts](apps/js-sdk/firecrawl/src/v2/client.ts)
- [apps/js-sdk/firecrawl/src/v2/types.ts](apps/js-sdk/firecrawl/src/v2/types.ts)
- [apps/python-sdk/README.md](apps/python-sdk/README.md)
- [apps/python-sdk/firecrawl/__init__.py](apps/python-sdk/firecrawl/__init__.py)
- [apps/python-sdk/firecrawl/client.py](apps/python-sdk/firecrawl/client.py)
- [apps/python-sdk/firecrawl/types.py](apps/python-sdk/firecrawl/types.py)
- [apps/python-sdk/firecrawl/v2/client.py](apps/python-sdk/firecrawl/v2/client.py)
- [apps/python-sdk/firecrawl/v2/client_async.py](apps/python-sdk/firecrawl/v2/client_async.py)
- [apps/python-sdk/firecrawl/v2/types.py](apps/python-sdk/firecrawl/v2/types.py)

</details>



This document provides a high-level overview of Firecrawl's official client SDKs, their architectural roles in wrapping the REST API, version support strategies, and shared interaction patterns. 

For comprehensive implementation details, advanced usage, and language-specific architecture, refer to the child pages:
- [JavaScript/TypeScript SDK](#5.1)
- [Python SDK](#5.2)
- [SDK Common Patterns](#5.3)
- [Additional Language SDKs](#5.4)

Sources:
- [apps/js-sdk/firecrawl/package.json:1-35]()
- [apps/python-sdk/firecrawl/__init__.py:1-45]()

---

## Overview

Firecrawl provides official SDKs for JavaScript/TypeScript (`@mendable/firecrawl-js`) [apps/js-sdk/firecrawl/package.json:2-3]() and Python (`firecrawl-py`) [apps/python-sdk/README.md:1-11](), alongside a CLI and various community-supported libraries. These SDKs abstract HTTP transport, authentication, payload serialization, and job polling into idiomatic programming interfaces.

| SDK | Package Name | Primary Module / Class | Source Citation |
|---|---|---|---|
| JavaScript/TypeScript | `@mendable/firecrawl-js` | `Firecrawl` / `FirecrawlClient` | [apps/js-sdk/firecrawl/package.json:2-3]() |
| Python | `firecrawl-py` | `Firecrawl` / `AsyncFirecrawlClient` | [apps/python-sdk/firecrawl/__init__.py:9-11]() |

Sources:
- [apps/js-sdk/firecrawl/package.json:2-3]()
- [apps/python-sdk/firecrawl/__init__.py:9-11]()

---

## SDK Architecture & System Boundaries

The SDKs serve as the client-side bridge between user applications and the Firecrawl API gateway. They manage request signing, retry logic, and structured data validation.

```mermaid
graph TB
    subgraph "Natural Language Space: Client Layer"
    UserApp["User Application"]
    end

    subgraph "Code Entity Space: JS SDK"
    JSClient["FirecrawlClient<br/>apps/js-sdk/firecrawl/src/v2/client.ts"]
    JSHttp["HttpClient<br/>apps/js-sdk/firecrawl/src/v2/utils/httpClient.ts"]
    end

    subgraph "Code Entity Space: Python SDK"
    PyClient["FirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client.py"]
    PyAsyncClient["AsyncFirecrawlClient<br/>apps/python-sdk/firecrawl/v2/client_async.py"]
    PyHttp["HttpClient<br/>apps/python-sdk/firecrawl/v2/utils/http_client.py"]
    end

    subgraph "Natural Language Space: API Gateway"
    APIGateway["API Gateway<br/>/v2/scrape, /v2/crawl"]
    end

    UserApp --> JSClient
    UserApp --> PyClient
    UserApp --> PyAsyncClient
    
    JSClient --> JSHttp
    PyClient --> PyHttp
    PyAsyncClient --> PyHttp
    
    JSHttp --> APIGateway
    PyHttp --> APIGateway
```
*Figure 1: Client SDK Architecture bridging user applications to the API gateway.*

Sources:
- [apps/js-sdk/firecrawl/src/v2/client.ts:142-172]()
- [apps/python-sdk/firecrawl/v2/client.py:106-161]()
- [apps/python-sdk/firecrawl/v2/client_async.py:100-134]()

---

## JavaScript/TypeScript SDK

The JavaScript SDK is packaged as `@mendable/firecrawl-js` and targets Node.js environments (>=22.0.0) [apps/js-sdk/firecrawl/package.json:2-74](). It provides type safety using `zod` schemas and exposes both a modern v2 client interface and a v1 compatibility layer [apps/js-sdk/firecrawl/package.json:28-34]().

For detailed coverage of the JS SDK architecture, client methods, the `Watcher` class, and build setup, see [JavaScript/TypeScript SDK](#5.1).

Sources:
- [apps/js-sdk/firecrawl/package.json:2-74]()

---

## Python SDK

The Python SDK (`firecrawl-py`) supports both synchronous workflows via `Firecrawl` [apps/python-sdk/firecrawl/__init__.py:9]() and asynchronous workflows via `AsyncFirecrawlClient` [apps/python-sdk/firecrawl/v2/client_async.py:100](). It utilizes `pydantic` for request option validation and document metadata parsing [apps/python-sdk/firecrawl/v2/types.py:16-23]().

For detailed class definitions, method modules, asyncio patterns, and file parsing workflows, see [Python SDK](#5.2).

Sources:
- [apps/python-sdk/firecrawl/__init__.py:9-11]()
- [apps/python-sdk/firecrawl/v2/types.py:16-23]()
- [apps/python-sdk/firecrawl/v2/client_async.py:100-134]()

---

## SDK Common Patterns

Both official SDKs share consistent idioms for interacting with long-running jobs, error handling, and payload configurations.

```mermaid
graph TB
    subgraph "Natural Language Space: Interaction Pattern"
    StartOp["Initialize Operation<br/>scrape() / start_crawl()"]
    PollLoop["Job Polling / Watcher<br/>crawl() waiter"]
    ErrorHandling["Exception Handling<br/>FirecrawlError / Timeout"]
    end

    subgraph "Code Entity Space: Implementation"
    MethodScrape["scrape() / crawl()<br/>apps/python-sdk/firecrawl/v2/client.py"]
    AsyncWatcher["AsyncWatcher<br/>apps/python-sdk/firecrawl/v2/watcher_async.py"]
    ErrorHandlerModule["error_handler.py<br/>apps/python-sdk/firecrawl/v2/utils/error_handler.py"]
    end

    StartOp --> MethodScrape
    PollLoop --> AsyncWatcher
    ErrorHandling --> ErrorHandlerModule
```
*Figure 2: Common SDK execution and error handling flow mapping.*

For details on job polling, retry logic, error classification, and format selections, see [SDK Common Patterns](#5.3).

Sources:
- [apps/python-sdk/firecrawl/v2/client.py:106-195]()
- [apps/python-sdk/firecrawl/__init__.py:22-35]()

---

## Additional Language SDKs

Beyond JavaScript and Python, Firecrawl supports or interacts with various community and secondary language integrations across the ecosystem.

For details on Rust, Go, Ruby, Java, PHP, Elixir, and .NET client integrations and usage patterns, see [Additional Language SDKs](#5.4).

Sources:
- [apps/js-sdk/firecrawl/package.json:1-35]()
- [apps/python-sdk/README.md:1-20]()

---

