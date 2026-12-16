<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_AR.md](docs/README_AR.md)
- [docs/README_CN.md](docs/README_CN.md)
- [docs/README_DE.md](docs/README_DE.md)
- [docs/README_ES.md](docs/README_ES.md)
- [docs/README_FR.md](docs/README_FR.md)
- [docs/README_JP.md](docs/README_JP.md)
- [docs/README_KR.md](docs/README_KR.md)
- [docs/README_PT_BR.md](docs/README_PT_BR.md)
- [docs/README_RU.md](docs/README_RU.md)
- [docs/index.md](docs/index.md)
- [scrapling/core/_shell_signatures.py](scrapling/core/_shell_signatures.py)
- [scrapling/core/_types.py](scrapling/core/_types.py)
- [scrapling/core/custom_types.py](scrapling/core/custom_types.py)
- [scrapling/core/storage.py](scrapling/core/storage.py)
- [scrapling/core/translator.py](scrapling/core/translator.py)
- [scrapling/engines/_browsers/_base.py](scrapling/engines/_browsers/_base.py)
- [scrapling/engines/_browsers/_page.py](scrapling/engines/_browsers/_page.py)
- [scrapling/engines/_browsers/_stealth.py](scrapling/engines/_browsers/_stealth.py)
- [scrapling/engines/_browsers/_types.py](scrapling/engines/_browsers/_types.py)
- [scrapling/engines/_browsers/_validators.py](scrapling/engines/_browsers/_validators.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)
- [scrapling/fetchers/stealth_chrome.py](scrapling/fetchers/stealth_chrome.py)
- [scrapling/parser.py](scrapling/parser.py)
- [scrapling/spiders/cache.py](scrapling/spiders/cache.py)
- [scrapling/spiders/checkpoint.py](scrapling/spiders/checkpoint.py)
- [scrapling/spiders/engine.py](scrapling/spiders/engine.py)
- [scrapling/spiders/result.py](scrapling/spiders/result.py)
- [scrapling/spiders/spider.py](scrapling/spiders/spider.py)
- [scrapling/spiders/throttle.py](scrapling/spiders/throttle.py)
- [tests/spiders/test_cache.py](tests/spiders/test_cache.py)
- [tests/spiders/test_force_stop_checkpoint.py](tests/spiders/test_force_stop_checkpoint.py)
- [tests/spiders/test_throttle.py](tests/spiders/test_throttle.py)

</details>



This glossary defines technical terms, internal jargon, and domain-specific concepts used throughout the Scrapling codebase. It serves as a reference for onboarding engineers to understand the implementation details, system boundaries, and data flow of the framework.

## Core Concepts

### Adaptive Parsing
A feature that allows the `Selector` to relocate elements even if the target website's DOM structure has mutated or changed over time. It leverages a similarity algorithm and a persistent storage backend to "remember" elements from previous successful extractions.
*   **Implementation**: Controlled via the `adaptive` and `auto_save` parameters in `Selector` methods like `css` or `xpath` [scrapling/parser.py:915-948]().
*   **Storage**: Defaults to an internal SQLite database managed by `SQLiteStorageSystem` [scrapling/core/storage.py:10-12]().
*   **Logic**: Uses `SequenceMatcher` to compute string and structural similarity between stored element signatures and current candidates [scrapling/parser.py:4-16]().

### Fetcher
The high-level unified interface for making HTTP and browser-based requests. Scrapling provides static HTTP fetchers and browser-driven fetchers.
*   **Base Class**: `BaseFetcher` [scrapling/fetchers.py:64-67]().
*   **Lazy Loading**: Fetchers are lazily imported via module-level loading proxies to maintain a lightweight initial package footprint [scrapling/__init__.py:14-23]().
*   **Unified Interface**: All fetcher implementations yield a `Response` object that integrates seamlessly with `Selector` parsing facilities [scrapling/spiders/request.py:13-18]().

### Stealthy Headers
A mechanism to automatically generate realistic browser headers (such as `User-Agent`, `Sec-CH-UA`, and accept headers) to evade static analysis and fingerprinting tools.
*   **Logic**: Handled by `_headers_job` within the static engine [scrapling/engines/static.py:167-210]() and the `generate_headers` helper utility [scrapling/engines/toolbelt/fingerprints.py:30-33]().
*   **Impersonation**: Static fetchers integrate `curl_cffi` to accurately mimic browser TLS ciphers and protocol handshakes [scrapling/engines/static.py:106-128]().

Sources: [scrapling/parser.py:4-16](), [scrapling/core/storage.py:10-12](), [scrapling/fetchers.py:64-67](), [scrapling/__init__.py:14-23](), [scrapling/spiders/request.py:13-18](), [scrapling/engines/static.py:106-210](), [scrapling/engines/toolbelt/fingerprints.py:30-33]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used to connect to existing local or remote browser instances via a WebSocket URL. | [scrapling/engines/_browsers/_controllers.py:78-80]() |
| **FP** | Fingerprint. A hash representing request parameters used to deduplicate requests in spiders based on URL, method, and headers. | [scrapling/spiders/scheduler.py:40-44]() |
| **Page Pool** | A resource management mechanism that reuses browser tabs and pages to optimize throughput and limit memory overhead. | [scrapling/engines/_browsers/_page.py:21-40]() |
| **SID** | Session ID. A unique string identifier for a persistent session state (cookies, local storage, browser context) within the Spider framework. | [scrapling/spiders/request.py:13-18]() |
| **TLS Impersonation** | Mimicking the exact cryptographic handshake, ciphers, and TLS extensions of targeted browsers (e.g., Chrome, Safari) to bypass server-side bot detection. | [scrapling/engines/static.py:72-128]() |
| **XHR Capture** | Intercepting and buffering background XMLHttpRequests or Fetch API payloads executed during browser rendering. | [scrapling/engines/_browsers/_base.py:157-187]() |
| **MCP** | Model Context Protocol. A standardized protocol allowing AI agents to interact with tool suites. Scrapling exposes its scraping tools via an MCP server. | [scrapling/core/ai.py:182-185]() |
| **AutoThrottle** | An engine component that dynamically tunes crawl rates per domain based on real-time response latency and rate-limit/blocking signals. | [scrapling/spiders/throttle.py:10-25]() |

Sources: [scrapling/engines/_browsers/_controllers.py:78-80](), [scrapling/spiders/scheduler.py:40-44](), [scrapling/engines/_browsers/_page.py:21-40](), [scrapling/spiders/request.py:13-18](), [scrapling/engines/static.py:72-128](), [scrapling/engines/_browsers/_base.py:157-187](), [scrapling/core/ai.py:182-185](), [scrapling/spiders/throttle.py:10-25]()

---

## System Architecture Mapping

The following diagrams bridge natural language request flows and system concepts to concrete code entities in the codebase.

### Fetcher Subsystem Flow
This diagram maps high-level user request execution down to the underlying `FetcherSession`, network layer, and `ResponseFactory` conversion.

```mermaid
graph TD
    UserCode["UserCode"] -->| "Fetcher.fetch()" | FetcherClass["scrapling.fetchers.Fetcher"]
    FetcherClass -->| "instantiates" | SessionClass["scrapling.engines.static.FetcherSession"]
    SessionClass -->| "merges args" | ConfigLogic["scrapling.engines.static._ConfigurationLogic._merge_request_args"]
    ConfigLogic -->| "request" | CurlClient["curl_cffi.requests.Session"]
    CurlClient -->| "raw response" | ResponseFactory["scrapling.engines.toolbelt.convertor.ResponseFactory"]
    ResponseFactory -->| "wraps" | ResponseObj["scrapling.spiders.request.Response"]
    ResponseObj -->| "returns" | UserCode
```
Sources: [scrapling/fetchers.py:64-120](), [scrapling/engines/static.py:49-164](), [scrapling/engines/toolbelt/convertor.py:16-28](), [scrapling/spiders/request.py:13-18]()

### MCP Server Tool Integration
This diagram maps AI agent tool calls to internal session wrappers and dynamic fetcher implementations.

```mermaid
graph TD
    AIAgent["AI_Agent"] -->| "call_tool('fetch')" | MCPServerFetch["scrapling.core.ai.ScraplingMCPServer.fetch"]
    MCPServerFetch -->| "uses" | AsyncSession["scrapling.fetchers.AsyncDynamicSession"]
    AIAgent -->| "call_tool('open_session')" | MCPServerSession["scrapling.core.ai.ScraplingMCPServer.open_session"]
    MCPServerSession -->| "creates" | SessionEntry["scrapling.core.ai._SessionEntry"]
    SessionEntry -->| "wraps" | FetcherSession["scrapling.fetchers.FetcherSession"]
```
Sources: [scrapling/core/ai.py:182-250](), [scrapling/fetchers.py:130-150]()

---

## Domain Specific Logic

### Text Handlers
Scrapling wraps extracted text strings inside specialized container classes `TextHandler` and `TextHandlers` (a list wrapper) to streamline common extraction post-processing steps.
*   **Methods**: Includes `clean()` for whitespace normalization, `re()` for regular expression matching, and `json()` for deserializing embedded JSON payloads [scrapling/core/custom_types.py:29-183]().
*   **Implementation**: `TextHandler` inherits natively from Python's builtin `str` type while adding specialized operator overrides and convenience extraction methods [scrapling/core/custom_types.py:31-33]().

### Selector Configuration
The `selector_config` structure is a configuration dictionary passed through parsing layers to dictate how `Selector` and `Response` instances parse raw markup.
*   **Parameters**: Encapsulates `huge_tree` (libxml2 memory exhaustion guard), `adaptive` mode switches, and backend `storage` configurations [scrapling/parser.py:80-117]().
*   **Propagation**: Propagated seamlessly from `Fetcher` endpoints [scrapling/fetchers.py:75-80]() through `FetcherSession` [scrapling/engines/static.py:87-90]() into the `ResponseFactory` [scrapling/engines/toolbelt/convertor.py:27-30]().

### Browser Configuration Structs
Browser automation launch settings are strictly validated using `msgspec.Struct` definitions to ensure type safety prior to spawning Playwright processes.
*   **PlaywrightConfig**: Houses standard browser parameters such as `headless`, `timeout`, and `proxy` [scrapling/engines/_browsers/_validators.py:59-91]().
*   **StealthConfig**: Augments standard configurations with anti-detection switches such as `solve_cloudflare`, `block_webrtc`, and `hide_canvas` [scrapling/engines/_browsers/_validators.py:144-156]().
*   **Validation**: Implements `__post_init__` hooks for executable verification and domain blocklist merging [scrapling/engines/_browsers/_validators.py:96-142]().

### MCP Server and AI Integration
The MCP server layer exposes a structured bridge enabling LLMs to execute isolated scraping workflows safely.
*   **Session Management**: Supports `static`, `dynamic`, and `stealthy` session states encapsulated via `_SessionEntry` [scrapling/core/ai.py:131-135]().
*   **Tool Mapping**: Maps natural language instructions directly to underlying execution verbs like `make_request`, `fetch`, or `stealthy_fetch` [scrapling/core/ai.py:21-26]().
*   **Response Translation**: Leverages `_translate_response` to serialize internal `Response` structures into clean `ResponseModel` instances suitable for LLM consumption, complete with control-character sanitization [scrapling/core/ai.py:137-153]().

Sources: [scrapling/core/custom_types.py:29-183](), [scrapling/parser.py:80-117](), [scrapling/fetchers.py:75-80](), [scrapling/engines/static.py:87-90](), [scrapling/engines/toolbelt/convertor.py:27-30](), [scrapling/engines/_browsers/_validators.py:59-156](), [scrapling/core/ai.py:21-153]()