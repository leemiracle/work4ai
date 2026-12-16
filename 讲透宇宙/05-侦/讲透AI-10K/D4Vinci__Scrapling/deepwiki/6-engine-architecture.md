<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 6 Engine Architecture · fetched 2026-11-19 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/convertor.py](scrapling/engines/toolbelt/convertor.py)
- [scrapling/engines/toolbelt/custom.py](scrapling/engines/toolbelt/custom.py)

</details>



This page provides an architectural overview of Scrapling's internal fetching and processing engines. Scrapling separates its core fetching logic into static HTTP handling (`curl_cffi`-backed) and stealthy browser automation (`patchright`-backed), supported by a shared toolbelt and a unified response generation system defined in `scrapling.engines.toolbelt` [scrapling/engines/toolbelt/convertor.py:52-60]().

Because this is a parent overview page, detailed technical breakdowns of individual subsystems are delegated to the dedicated child pages below:
- For static HTTP session architecture, configuration merging, and `curl_cffi` integration, see [Static HTTP Engine](#6.1).
- For browser session bases (`SyncSession`/`AsyncSession`), stealthy sessions, and page pooling (`PagePool`), see [Browser Automation Engines](#6.2).
- For fingerprint generation, interception helpers, proxy construction, and core utilities, see [Engine Toolbelt](#6.3).
- For response conversion logic, history tracking, and `ResponseFactory`, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:52-60]()

## Engine Subsystems Overview

Scrapling's engine architecture is organized into four primary pillars that collaborate to deliver high-performance static requests and heavily obfuscated browser interactions. The following diagram maps natural language system components to their corresponding code entities.

```mermaid
graph TB
    subgraph "EngineArchitecture"
        StaticEngine["StaticHTTPEngine<br/>scrapling.engines.static"]
        BrowserEngine["BrowserAutomationEngine<br/>scrapling.engines._browsers"]
        Toolbelt["EngineToolbelt<br/>scrapling.engines.toolbelt"]
        ResponseFactory["ResponseFactory<br/>scrapling.engines.toolbelt.convertor.ResponseFactory"]
        
        StaticEngine -->|"_build_response"| ResponseFactory
        BrowserEngine -->|"_build_browser_response<br/>scrapling.engines.toolbelt.convertor.ResponseFactory._build_browser_response"| ResponseFactory
        Toolbelt -->|"generate_headers<br/>scrapling.engines._browsers._config_tools"| BrowserEngine
        Toolbelt -->|"EXTRA_RESOURCES<br/>scrapling.engines.constants"| BrowserEngine
    end
```

**Engine Subsystems Interaction**

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:52-114]()

## 1. Static HTTP Engine

The static engine handles high-speed HTTP/1.1, HTTP/2, and HTTP/3 requests using `curl_cffi`. It manages configuration precedence, automatic header enhancement (including stealth headers), proxy routing, and retry loops through synchronous and asynchronous session abstractions.

For deep-dive documentation on session logic, configuration merging, and request execution, see [Static HTTP Engine](#6.1).

Sources: [scrapling/engines/constants.py:1-98]()

## 2. Browser Automation Engines

Browser engines provide full DOM rendering, JavaScript execution, and anti-detection patching via Playwright and Patchright. They manage browser contexts, process initialization flags (`DEFAULT_ARGS`, `STEALTH_ARGS`, and `HARMFUL_ARGS` at [scrapling/engines/constants.py:15-98]()), and concurrent tab handling via page pools. Default user agents are generated dynamically using fingerprint utilities (`__default_useragent__` at [scrapling/engines/_browsers/_config_tools.py:1-4]()).

For detailed coverage of session bases, stealth patches, and page pooling, see [Browser Automation Engines](#6.2).

Sources: [scrapling/engines/constants.py:15-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 3. Engine Toolbelt

The engine toolbelt provides foundational utilities shared across all engines. This includes TLS and HTTP header fingerprint generation [scrapling/engines/_browsers/_config_tools.py:1-4](), resource blocking configurations (`EXTRA_RESOURCES` at [scrapling/engines/constants.py:1-13]()), proxy construction helpers, and shadow DOM piercing routines (`SHADOW_SNAPSHOT_JS` at [scrapling/engines/toolbelt/convertor.py:15-49]()).

For complete details on toolbelt utilities, see [Engine Toolbelt](#6.3).

Sources: [scrapling/engines/constants.py:1-13](), [scrapling/engines/_browsers/_config_tools.py:1-4](), [scrapling/engines/toolbelt/convertor.py:15-49]()

## 4. Response Factory and Converters

The response layer normalizes raw outputs from `curl_cffi` or Patchright into Scrapling's unified `Response` class [scrapling/engines/toolbelt/custom.py:31-42](). The `ResponseFactory` class [scrapling/engines/toolbelt/convertor.py:52-60]() handles encoding extraction (`_extract_encoding` at [scrapling/engines/toolbelt/convertor.py:62-68]()), redirect history tracking (`_process_response_history` at [scrapling/engines/toolbelt/convertor.py:115-154]()), and body size constraints (`_check_body_size` at [scrapling/engines/toolbelt/convertor.py:88-96]()).

```mermaid
graph LR
    subgraph "ResponseNormalizationSpace"
        RawInput["RawInputs<br/>(curl_cffi / Patchright)"] --> Factory["ResponseFactory<br/>scrapling.engines.toolbelt.convertor.ResponseFactory"]
        Factory -->|"_extract_encoding"| Enc["EncodingExtraction"]
        Factory -->|"_process_response_history"| Hist["HistoryTracking"]
        Factory -->|"Response"| UnifiedResponse["Response<br/>scrapling.engines.toolbelt.custom.Response"]
        UnifiedResponse -->|"inherits"| Selector["Selector<br/>scrapling.parser.Selector"]
    end
```

**Response Pipeline Architecture**

For information on response conversion, status handling, and selector integration, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/toolbelt/custom.py:31-86](), [scrapling/engines/toolbelt/convertor.py:52-154]()

---

