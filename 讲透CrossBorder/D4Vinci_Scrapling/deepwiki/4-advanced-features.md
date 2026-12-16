<!-- source: DeepWiki mcp.deepwiki.com · repo D4Vinci/Scrapling · page 4 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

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

</details>



This page introduces Scrapling's advanced capabilities that distinguish it from traditional web scraping libraries. These features address common production scraping challenges: website structure changes, anti-bot detection, performance optimization, and dynamic content loading.

The advanced features covered here are:
- **Adaptive Parsing** - Automatic element relocation when website structure changes.
- **Stealth and Anti-Detection** - Browser fingerprinting, humanization, and anti-bot bypass.
- **Proxy Management** - Rotation strategies and error detection.
- **Resource Management** - Browser tab pools and resource blocking.
- **Wait Strategies** - Fine-grained control over page loading and dynamic content.

For detailed implementation of the parsing engine that underlies these features, see [HTML Parsing and Selectors](#2.2). For configuration details, see [Browser Configuration](#4.6).

Sources: [docs/fetching/choosing.md:1-95](), [docs/fetching/stealthy.md:1-89]()

## Advanced Feature Architecture

The following diagram shows how Scrapling's advanced features integrate across the fetching and parsing layers, associating system concepts with their code entities.

**Diagram: Advanced Feature Code Mapping**
```mermaid
graph TB
    subgraph "ParsingAndRelocationSpace"
        SELECTOR["Selector (scrapling/parser.py)"]
        STORAGE["SQLiteStorageSystem (scrapling/core/storage.py)"]
        MIXIN["SelectorsGeneration (scrapling/core/mixins.py)"]
        SELECTOR -->|uses| STORAGE
        SELECTOR -->|inherits| MIXIN
    end
    
    subgraph "StealthAndEvasionSpace"
        STEALTH_CONFIG["StealthConfig (scrapling/engines/_browsers/_validators.py)"]
        STEALTH_SESS["StealthySession (scrapling/engines/_browsers/_stealth.py)"]
        STEALTH_SESS -->|validatedBy| STEALTH_CONFIG
        FINGERPRINT["generate_headers (scrapling/engines/toolbelt/fingerprints.py)"]
        STEALTH_SESS -.->|utilizes| FINGERPRINT
    end
    
    subgraph "ResourceAndTrafficSpace"
        POOL["PagePool (scrapling/engines/_browsers/_page.py)"]
        ROTATOR["ProxyRotator (scrapling/engines/toolbelt/proxy_rotation.py)"]
        INTERCEPT["create_intercept_handler (scrapling/engines/toolbelt/navigation.py)"]
        STEALTH_SESS -->|manages| POOL
        STEALTH_SESS -->|rotatesVia| ROTATOR
        STEALTH_SESS -->|filtersVia| INTERCEPT
    end
```
Sources: [scrapling/parser.py:77-107](), [scrapling/core/storage.py:74-77]()

## Adaptive Parsing and Element Relocation

The adaptive parsing system enables scrapers to survive website redesigns by automatically relocating elements based on stored structural properties. When a CSS or XPath selector fails, Scrapling can search the new page structure using similarity algorithms like `SequenceMatcher` [scrapling/parser.py:4]().

The feature is initialized in the `Selector` class [scrapling/parser.py:77-107]() and relies on `SQLiteStorageSystem` [scrapling/core/storage.py:74-77]() to persist element metadata via the `save` [scrapling/core/storage.py:109-126]() and `retrieve` [scrapling/core/storage.py:128-144]() methods. Element properties are converted to dictionary format for storage using `_StorageTools.element_to_dict` [scrapling/core/storage.py:117]().

For details, see [Adaptive Parsing and Element Relocation](#4.1).

Sources: [scrapling/parser.py:102-106](), [scrapling/core/storage.py:97-107]()

## Stealth and Anti-Detection

Scrapling implements multiple layers of stealth. While standard fetchers provide TLS impersonation, browser-based fetchers utilize `StealthConfig` to patch CDP leaks, randomize fingerprints, and handle canvas/WebGL noise.

| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| Fingerprinting | `generate_headers` | Generates OS-matched headers via `browserforge` [scrapling/engines/toolbelt/fingerprints.py:66-90]() |
| CDP Patching | `StealthySession` | Uses automation patching to mitigate detection [scrapling/engines/toolbelt/fingerprints.py:87-90]() |
| Noise Injection | `StealthConfig` | Controls `hide_canvas` and `block_webrtc` options |
| CF Solving | `_cloudflare_solver` | Automatic challenge resolution for protection mechanisms |

For details, see [Stealth and Anti-Detection](#4.2).

Sources: [scrapling/engines/toolbelt/fingerprints.py:66-90]()

## Proxy Management and Rotation

Proxy management is centralized in the `ProxyRotator` class [scrapling/engines/toolbelt/proxy_rotation.py:1](). It supports cyclic and custom rotation strategies and integrates directly with sessions. The engine uses `is_proxy_error` [scrapling/engines/toolbelt/__init__.py:1]() to detect failures and trigger rotations during fetch calls.

**Diagram: Proxy Rotation Flow**
```mermaid
sequenceDiagram
    participant S as "StealthySession"
    participant R as "ProxyRotator"
    participant P as "PlaywrightContext"
    
    S->>R: "get_proxy()"
    R-->>S: "server_config"
    S->>P: "launch_persistent_context"
    Note over S,P: "Request Execution via Proxy"
    P-->>S: "ProxyError"
    S->>R: "is_proxy_error(exception)"
```
Sources: [scrapling/engines/toolbelt/__init__.py:1-3](), [scrapling/engines/toolbelt/navigation.py:97-130]()

For details, see [Proxy Management and Rotation](#4.3).

## Resource Management and Performance

Performance is optimized through page pooling, managed by `PagePool`, which handles concurrent tabs up to specified limits. 

- **Resource Blocking**: `disable_resources` drops requests for unnecessary assets like fonts, images, media, and stylesheets via `create_intercept_handler` [scrapling/engines/toolbelt/navigation.py:43-67]().
- **Domain Blocking**: `blocked_domains` prevents connections to specific hosts using O(1) lookups in `_is_domain_blocked` [scrapling/engines/toolbelt/navigation.py:22-40]().

For details, see [Resource Management and Performance](#4.4).

Sources: [scrapling/engines/toolbelt/navigation.py:22-67]()

## Wait Strategies and Page Loading

Scrapling provides granular control over page lifecycle events. These are validated and executed within session navigation logic to ensure elements or network conditions are fully settled.

| Strategy | Parameter | Logic |
|----------|-----------|-------|
| DOM Ready | `load_dom` | Wait for JavaScript to fully load and execute |
| Network Idle | `network_idle` | Wait for no network connections for a sustained period |
| Selector Wait | `wait_selector` | Wait for a specific CSS selector state |
| Selector State | `wait_selector_state` | Default state configuration |
| Page Action | `page_action` | Custom automation function executed after navigation |

For details, see [Wait Strategies and Page Loading](#4.5).

Sources: [scrapling/parser.py:77-107]()

## Browser Configuration

Configuration classes such as `PlaywrightConfig` and `StealthConfig` serve as the source of truth for all browser settings, ensuring strict validation for features like headless execution, custom arguments, and remote CDP connections.

For details, see [Browser Configuration](#4.6).

Sources: [scrapling/engines/toolbelt/navigation.py:97-130]()

---

