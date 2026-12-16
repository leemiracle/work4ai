<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 6 Engine Architecture · fetched 2026-11-13 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/__init__.py](scrapling/engines/_browsers/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)

</details>



This page provides an architectural overview of Scrapling's internal fetching and processing engines. Scrapling separates its core fetching logic into static HTTP handling (`curl_cffi`-backed) and stealthy browser automation (`patchright`-backed), supported by a shared toolbelt and a unified response generation system.

Because this is a parent overview page, detailed technical breakdowns of individual subsystems are delegated to the dedicated child pages below:
- For static HTTP session architecture, configuration merging, and `curl_cffi` integration, see [Static HTTP Engine](#6.1).
- For browser session bases (`SyncSession`/`AsyncSession`), stealthy sessions, and page pooling (`PagePool`), see [Browser Automation Engines](#6.2).
- For fingerprint generation, interception helpers, proxy construction, and core utilities, see [Engine Toolbelt](#6.3).
- For response conversion logic, history tracking, and `ResponseFactory`, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## Engine Subsystems Overview

Scrapling's engine architecture is organized into four primary pillars that collaborate to deliver high-performance static requests and heavily obfuscated browser interactions.

```mermaid
graph TB
    subgraph "Engine Architecture"
        StaticEngine["Static HTTP Engine<br/>(curl_cffi)"]
        BrowserEngine["Browser Automation Engines<br/>(Patchright / Playwright)"]
        Toolbelt["Engine Toolbelt<br/>(Fingerprints, Proxies, Utils)"]
        ResponseFactory["Response Factory & Converters"]
        
        StaticEngine --> ResponseFactory
        BrowserEngine --> ResponseFactory
        Toolbelt --> StaticEngine
        Toolbelt --> BrowserEngine
    end
```

**Engine Subsystems Interaction**

The diagram above illustrates how the engines consume capabilities from the engine toolbelt and channel raw inputs into the response factory to yield a unified selector-compatible response object.

Sources: [scrapling/engines/constants.py:1-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 1. Static HTTP Engine

The static engine handles high-speed HTTP/1.1, HTTP/2, and HTTP/3 requests using `curl_cffi`. It manages configuration precedence, automatic header enhancement (including stealth headers), proxy routing, and retry loops through synchronous and asynchronous session abstractions.

For deep-dive documentation on session logic, configuration merging, and request execution, see [Static HTTP Engine](#6.1).

Sources: [scrapling/engines/constants.py:1-98]()

## 2. Browser Automation Engines

Browser engines provide full DOM rendering, JavaScript execution, and anti-detection patching via Playwright and Patchright. They manage browser contexts, process initialization flags (such as `DEFAULT_ARGS` and `STEALTH_ARGS` at [scrapling/engines/constants.py:24-98]()), and concurrent tab handling via page pools. Default user agents are generated dynamically using toolbelt fingerprint utilities [scrapling/engines/_browsers/_config_tools.py:1-4]().

For detailed coverage of session bases, stealth patches, and page pooling, see [Browser Automation Engines](#6.2).

Sources: [scrapling/engines/constants.py:24-98](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 3. Engine Toolbelt

The engine toolbelt provides foundational utilities shared across all engines. This includes TLS and HTTP header fingerprint generation [scrapling/engines/_browsers/_config_tools.py:1-4](), resource blocking configurations (`EXTRA_RESOURCES` at [scrapling/engines/constants.py:1-13]()), proxy construction helpers, and network interception logic.

For complete details on toolbelt utilities, see [Engine Toolbelt](#6.3).

Sources: [scrapling/engines/constants.py:1-13](), [scrapling/engines/_browsers/_config_tools.py:1-4]()

## 4. Response Factory and Converters

The response layer normalizes raw outputs from `curl_cffi` or Patchright into Scrapling's unified `Response` class. It extracts encodings, tracks redirect history chains, and attaches parsing methods by inheriting from the `Selector` framework.

For information on response conversion and status handling, see [Response Factory and Converters](#6.4).

Sources: [scrapling/engines/constants.py:1-98]()

---

