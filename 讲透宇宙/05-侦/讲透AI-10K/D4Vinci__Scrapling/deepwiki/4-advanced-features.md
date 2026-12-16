<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapling/engines/__init__.py](scrapling/engines/__init__.py)
- [scrapling/engines/_browsers/_config_tools.py](scrapling/engines/_browsers/_config_tools.py)
- [scrapling/engines/constants.py](scrapling/engines/constants.py)
- [scrapling/engines/toolbelt/__init__.py](scrapling/engines/toolbelt/__init__.py)
- [scrapling/engines/toolbelt/fingerprints.py](scrapling/engines/toolbelt/fingerprints.py)
- [scrapling/engines/toolbelt/navigation.py](scrapling/engines/toolbelt/navigation.py)
- [scrapling/engines/toolbelt/proxy_rotation.py](scrapling/engines/toolbelt/proxy_rotation.py)
- [tests/fetchers/test_proxy_rotation.py](tests/fetchers/test_proxy_rotation.py)

</details>



This page introduces Scrapling's advanced capabilities that distinguish it from traditional web scraping libraries. These features address common production scraping challenges: website structure changes, anti-bot detection, performance optimization, and dynamic content loading.

The advanced features covered here are:
- **Adaptive Parsing** — Automatic element relocation when website structure changes.
- **Stealth and Anti-Detection** — Browser fingerprinting, humanization, and anti-bot bypass.
- **Proxy Management** — Rotation strategies and error detection.
- **Resource Management** — Browser tab pools and resource blocking.
- **Wait Strategies** — Fine-grained control over page loading and dynamic content.

For detailed implementation of the parsing engine that underlies these features, see [HTML Parsing and Selectors](#2.2). For configuration details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/toolbelt/fingerprints.py:1-93](), [scrapling/engines/toolbelt/navigation.py:1-131]()

## Advanced Feature Architecture

The following diagram maps high-level feature spaces to their underlying code entities, bridging natural language concepts to concrete code symbols.

**Diagram: Advanced Feature Code Mapping**
```mermaid
graph TB
    subgraph "ProxyAndTrafficSpace"
        ROTATOR["ProxyRotator (scrapling/engines/toolbelt/proxy_rotation.py)"]
        INTERCEPT["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        PROXY_DICT["construct_proxy_dict (scrapling/engines/toolbelt/navigation.py)"]
        ROTATOR -->|uses| PROXY_DICT
    end
    
    subgraph "StealthAndFingerprintSpace"
        FINGERPRINT["generate_headers (scrapling/engines/toolbelt/fingerprints.py)"]
        OS_HELPER["get_os_name (scrapling/engines/toolbelt/fingerprints.py)"]
        VERSION_HELPER["driven_browser_version (scrapling/engines/toolbelt/fingerprints.py)"]
        FINGERPRINT -->|calls| OS_HELPER
        FINGERPRINT -->|calls| VERSION_HELPER
    end
    
    subgraph "NavigationAndInterceptionSpace"
        HANDLER["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        ASYNC_HANDLER["create_async_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        DOMAIN_CHECK["_is_domain_blocked (scrapling/engines/toolbelt/navigation.py)"]
        HANDLER -->|calls| DOMAIN_CHECK
        ASYNC_HANDLER -->|calls| DOMAIN_CHECK
    end
```
Sources: [scrapling/engines/toolbelt/fingerprints.py:24-90](), [scrapling/engines/toolbelt/navigation.py:22-94]()

## Adaptive Parsing and Element Relocation

The adaptive parsing system enables scrapers to survive website redesigns by automatically relocating elements based on stored structural properties. When a selector fails, Scrapling can search the page structure using similarity algorithms.

For details, see [Adaptive Parsing and Element Relocation](#4.1).

Sources: [scrapling/engines/toolbelt/__init__.py:1-3]()

## Stealth and Anti-Detection

Scrapling implements multiple layers of stealth. While standard fetchers provide TLS impersonation, browser-based fetchers utilize advanced configurations to patch CDP leaks, randomize fingerprints, and handle canvas/WebGL noise. Headers are generated using browserforge integration via `generate_headers` [scrapling/engines/toolbelt/fingerprints.py:66-90](), which adapts to the current operating system [scrapling/engines/toolbelt/fingerprints.py:24-43]() and driven browser version [scrapling/engines/toolbelt/fingerprints.py:46-64]().

For details, see [Stealth and Anti-Detection](#4.2).

Sources: [scrapling/engines/toolbelt/fingerprints.py:24-90]()

## Proxy Management and Rotation

Proxy management is centralized in the `ProxyRotator` class [scrapling/engines/toolbelt/proxy_rotation.py:39-104](). It supports thread-safe cyclic rotation [scrapling/engines/toolbelt/proxy_rotation.py:33-37]() and custom rotation strategies via callables, handling both string URLs and dictionary configurations [scrapling/engines/toolbelt/proxy_rotation.py:51-86](). The engine uses `is_proxy_error` [scrapling/engines/toolbelt/proxy_rotation.py:27-31]() to detect proxy-related failures across HTTP and browser errors.

**Diagram: Proxy Rotation Flow**
```mermaid
sequenceDiagram
    participant S as "ProxyRotator"
    participant F as "Strategy"
    participant C as "ClientSession"
    
    C->>S: "get_proxy()"
    S->>F: "cyclic_rotation(proxies, current_index)"
    F-->>S: "proxy, next_index"
    S-->>C: "ProxyType"
    Note over C,S: "Request Execution and Error Detection"
    C->>S: "is_proxy_error(exception)"
```
Sources: [scrapling/engines/toolbelt/proxy_rotation.py:27-93]()

For details, see [Proxy Management and Rotation](#4.3).

## Resource Management and Performance

Performance is optimized through page pooling and background resource filtering. Request interception is handled by `create_intercept_handler` and `create_async_intercept_handler` [scrapling/engines/toolbelt/navigation.py:43-94](), which drop unnecessary resource types defined in `EXTRA_RESOURCES` [scrapling/engines/constants.py:2-13]() and block blacklisted domains using efficient suffix-tree checks via `_is_domain_blocked` [scrapling/engines/toolbelt/navigation.py:22-40]().

For details, see [Resource Management and Performance](#4.4).

Sources: [scrapling/engines/constants.py:2-13](), [scrapling/engines/toolbelt/navigation.py:22-94]()

## Wait Strategies and Page Loading

Scrapling provides granular control over page lifecycle events, network idle states, element conditions, and custom page actions during navigation.

For details, see [Wait Strategies and Page Loading](#4.5).

Sources: [scrapling/engines/constants.py:15-98]()

## Browser Configuration

Configuration classes and validators oversee launch arguments, stealth arguments (`STEALTH_ARGS`, `DEFAULT_ARGS`, `HARMFUL_ARGS`) [scrapling/engines/constants.py:15-98](), context options, and remote CDP connections.

For details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/constants.py:15-98]()

---

