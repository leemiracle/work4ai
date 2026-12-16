<!-- source: DeepWiki mcp.deepwiki.com · repo apify/crawlee-python · page 6 Browser Management · fetched 2026-11-17 -->

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crawlee/browsers/_browser_pool.py](src/crawlee/browsers/_browser_pool.py)
- [src/crawlee/browsers/_playwright_browser_controller.py](src/crawlee/browsers/_playwright_browser_controller.py)
- [src/crawlee/browsers/_playwright_browser_plugin.py](src/crawlee/browsers/_playwright_browser_plugin.py)
- [src/crawlee/fingerprint_suite/_consts.py](src/crawlee/fingerprint_suite/_consts.py)
- [src/crawlee/fingerprint_suite/_header_generator.py](src/crawlee/fingerprint_suite/_header_generator.py)
- [tests/unit/browsers/test_browser_pool.py](tests/unit/browsers/test_browser_pool.py)
- [tests/unit/browsers/test_playwright_browser_controller.py](tests/unit/browsers/test_playwright_browser_controller.py)
- [tests/unit/browsers/test_playwright_browser_plugin.py](tests/unit/browsers/test_playwright_browser_plugin.py)
- [tests/unit/fingerprint_suite/test_header_generator.py](tests/unit/fingerprint_suite/test_header_generator.py)

</details>



This document covers Crawlee's browser automation infrastructure, including browser pools, plugins, controllers, and lifecycle management. The browser management system provides a unified interface for automating browsers using Playwright, with features like page pooling, fingerprinting, and resource management.

For information about browser-based crawlers that use this infrastructure, see [PlaywrightCrawler](#5.3). For details about fingerprinting and stealth techniques, see [Fingerprinting System](#6.2).

## Architecture Overview

The browser management system is built around a layered architecture that abstracts browser automation libraries through plugins and controllers.

**Browser Management Architecture**

```mermaid
graph TB
    subgraph "Browser Pool Layer"
        BP["BrowserPool"]
    end
    
    subgraph "Plugin Layer" 
        PBP["PlaywrightBrowserPlugin"]
        BP_ABS["BrowserPlugin (Abstract)"]
    end
    
    subgraph "Controller Layer"
        PBC["PlaywrightBrowserController"] 
        BC_ABS["BrowserController (Abstract)"]
    end
    
    subgraph "Browser Layer"
        PWB["Playwright Browser"]
        PBC_BROWSER["PlaywrightPersistentBrowser"]
        BC_CTX["BrowserContext"]
        PW_PAGE["Page"]
    end
    
    subgraph "Support Layer"
        CP["CrawleePage"]
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"]
    end
    
    BP --> PBP
    PBP --> BP_ABS
    PBP --> PBC
    PBC --> BC_ABS
    PBC --> PWB
    PBC --> PBC_BROWSER
    PWB --> BC_CTX
    BC_CTX --> PW_PAGE
    PW_PAGE --> CP
    PBC --> FG
    PBC --> HG
    
    style BP fill:#e1f5fe
    style PBP fill:#f3e5f5
    style PBC fill:#fff3e0
```

Sources: [src/crawlee/browsers/_browser_pool.py:34-357](), [src/crawlee/browsers/_playwright_browser_plugin.py:32-184](), [src/crawlee/browsers/_playwright_browser_controller.py:31-249](), [src/crawlee/browsers/_browser_plugin.py:19-91](), [src/crawlee/browsers/_browser_controller.py:21-98]()

## BrowserPool

The `BrowserPool` class is the main orchestrator for browser management, handling browser lifecycle, page allocation, and resource cleanup. For details, see [BrowserPool and Controllers](#6.1).

**BrowserPool Lifecycle and States**

```mermaid
stateDiagram-v2
    [*] --> Inactive
    
    Inactive --> Active : __aenter__()
    Active --> Inactive : __aexit__()
    
    state Active {
        [*] --> ActiveBrowser
        ActiveBrowser --> InactiveBrowser : retire_browser()
        InactiveBrowser --> Closed : _close_inactive_browsers()
        ActiveBrowser --> Closed : close(force=True)
        
        state ActiveBrowser {
            [*] --> HasCapacity
            HasCapacity --> AtLimit : pages >= max_open_pages_per_browser
            AtLimit --> HasCapacity : page.close()
        }
    }
```

### Key Features

The `BrowserPool` provides several core capabilities:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Plugin Management** | Supports multiple browser plugins with round-robin allocation | `plugins` parameter |
| **Browser Retirement** | Automatically retires browsers after page count threshold | `retire_browser_after_page_count` |
| **Inactive Browser Cleanup** | Closes idle browsers after inactivity period | `browser_inactive_threshold`, `close_inactive_browsers_interval` |
| **Operation Timeouts** | Prevents hanging on browser operations | `operation_timeout` |

### Configuration Options

The `BrowserPool` constructor accepts several timing and capacity parameters:

```python
BrowserPool(
    plugins=[PlaywrightBrowserPlugin()],
    operation_timeout=timedelta(seconds=15),
    browser_inactive_threshold=timedelta(seconds=10), 
    retire_browser_after_page_count=100
)
```

The pool maintains browsers in three states tracked by internal lists: `_active_browsers`, `_inactive_browsers`, and uses `WeakValueDictionary` for `_pages`.

Sources: [src/crawlee/browsers/_browser_pool.py:48-104](), [src/crawlee/browsers/_browser_pool.py:332-356]()

## Browser Plugins and Controllers

The browser management system uses a plugin architecture to support different browser automation libraries. For details, see [BrowserPool and Controllers](#6.1).

### Plugin Architecture

**Plugin and Controller Relationship**

```mermaid
graph LR
    subgraph "Abstract Layer"
        BP_ABS["BrowserPlugin"]
        BC_ABS["BrowserController"] 
    end
    
    subgraph "Playwright Implementation"
        PBP["PlaywrightBrowserPlugin"]
        PBC["PlaywrightBrowserController"]
    end
    
    subgraph "Browser Instances"
        PWB["Browser"]
        PPB["PlaywrightPersistentBrowser"]
    end
    
    BP_ABS -.-> BC_ABS
    PBP --> BP_ABS
    PBC --> BC_ABS
    PBP --> PBC
    PBC --> PWB
    PBC --> PPB
    
    PBP : "AUTOMATION_LIBRARY = 'playwright'"
    PBC : "AUTOMATION_LIBRARY = 'playwright'"
```

### PlaywrightBrowserPlugin

The `PlaywrightBrowserPlugin` serves as a factory for creating `PlaywrightBrowserController` instances. It manages Playwright-specific configuration and initialization.

**Key Configuration Options:**

| Option | Purpose | Default |
|--------|---------|---------|
| `browser_type` | Browser engine ('chromium', 'firefox', 'webkit') | 'chromium' |
| `browser_launch_options` | Playwright browser.launch() options | headless, sandbox settings |
| `browser_new_context_options` | Playwright browser.new_context() options | {} |
| `max_open_pages_per_browser` | Page limit per browser instance | 20 |
| `use_incognito_pages` | Whether each page gets own context | False |
| `fingerprint_generator` | Fingerprint generator for stealth | None |

The plugin automatically configures default launch options based on the global `Configuration`:

```python
default_launch_browser_options = {
    'headless': config.headless,
    'executable_path': config.default_browser_path,
    'chromium_sandbox': not config.disable_browser_sandbox,
}
```

Sources: [src/crawlee/browsers/_playwright_browser_plugin.py:44-96](), [src/crawlee/browsers/_playwright_browser_plugin.py:158-183]()

### PlaywrightBrowserController

The `PlaywrightBrowserController` manages individual browser instances and their pages, enforcing capacity limits and handling page lifecycle.

**Browser Controller Page Management**

```mermaid
graph TD
    PBC["PlaywrightBrowserController"]
    
    subgraph "Page Creation Flow"
        NP["new_page()"]
        CBC["_create_browser_context()"]
        CTX["BrowserContext"]
        PAGE["Page"]
    end
    
    subgraph "Context Modes"
        SBC["Shared Browser Context"]
        IBC["Incognito Browser Context"]
    end
    
    subgraph "Fingerprinting"
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"] 
        ANW["AsyncNewContext"]
    end
    
    PBC --> NP
    NP --> CBC
    CBC --> CTX
    CTX --> PAGE
    
    CBC --> SBC
    CBC --> IBC
    
    CBC --> FG
    CBC --> HG
    FG --> ANW
    
    PAGE --> PBC
```

The controller tracks several metrics and enforces limits:

- `pages_count`: Current number of open pages
- `total_opened_pages`: Total pages opened since browser launch  
- `has_free_capacity`: Whether more pages can be opened
- `idle_time`: Time since last page was opened
- `last_page_opened_at`: Timestamp of most recent page creation

Sources: [src/crawlee/browsers/_playwright_browser_controller.py:41-79](), [src/crawlee/browsers/_playwright_browser_controller.py:120-173]()

## Browser and Page Lifecycle

The browser management system handles complex lifecycle management for browsers and pages. For details, see [BrowserPool and Controllers](#6.1).

**Page Creation and Management Flow**

```mermaid
sequenceDiagram
    participant BP as BrowserPool
    participant PBP as PlaywrightBrowserPlugin  
    participant PBC as PlaywrightBrowserController
    participant PWB as PlaywrightBrowser
    participant CTX as BrowserContext
    participant PAGE as Page
    
    Note over BP: new_page() called
    BP->>BP: _pick_browser_with_free_capacity()
    
    alt No browser with capacity
        BP->>PBP: _launch_new_browser()
        PBP->>PWB: browser_type.launch()
        PWB-->>PBP: Browser instance
        PBP->>PBC: PlaywrightBrowserController()
        PBC-->>BP: Controller
    end
    
    BP->>PBC: new_page()
    
    alt use_incognito_pages
        PBC->>PWB: new_context()
        PWB-->>PBC: New BrowserContext
        PBC->>CTX: new_page()
    else shared context
        alt No existing context
            PBC->>PWB: new_context()
            PWB-->>PBC: Shared BrowserContext
        end
        PBC->>CTX: new_page()
    end
    
    CTX-->>PBC: Page
    PBC->>PAGE: page.on('close', handler)
    PBC-->>BP: Page
    
    Note over BP: Check retirement
    alt total_pages >= retire_threshold
        BP->>BP: _retire_browser()
    end
```

### Browser States and Transitions

Browsers move through different states based on usage and capacity:

1. **Active**: Browsers with available capacity for new pages
2. **Inactive**: Browsers without capacity or idle beyond threshold  
3. **Retired**: Browsers that exceeded the page count limit
4. **Closed**: Browsers that have been shut down

The `BrowserPool` runs background tasks to manage these transitions:

- `_identify_inactive_browsers_task`: Moves idle browsers to inactive state
- `_close_inactive_browsers_task`: Closes browsers with no open pages

Sources: [src/crawlee/browsers/_browser_pool.py:284-319](), [src/crawlee/browsers/_browser_pool.py:344-356](), [src/crawlee/browsers/_playwright_browser_controller.py:140-173]()

## Integration with Fingerprinting

The browser management system integrates with fingerprinting capabilities to provide stealth browsing features. For details, see [Fingerprinting System](#6.2).

### Context Creation with Fingerprints

The `PlaywrightBrowserController` supports two modes of fingerprinting:

1. **Full Fingerprinting**: Using `FingerprintGenerator` via `browserforge.AsyncNewContext`
2. **Header-Only**: Using `HeaderGenerator` for realistic headers

**Fingerprinting Integration Flow**

```mermaid
graph TD
    subgraph "Context Creation"
        CBC["_create_browser_context()"]
        PI["ProxyInfo (optional)"]
    end
    
    subgraph "Fingerprinting Options"
        FG["FingerprintGenerator"]
        HG["HeaderGenerator"]
        NONE["No Fingerprinting"]
    end
    
    subgraph "Output"
        ANW["AsyncNewContext with Fingerprint"]
        CTX_H["Context with Headers"]
        CTX_P["Plain Context"]
    end
    
    CBC --> PI
    CBC --> FG
    CBC --> HG  
    CBC --> NONE
    
    FG --> ANW
    HG --> CTX_H
    NONE --> CTX_P
    
    PI --> ANW
    PI --> CTX_H
    PI --> CTX_P
```

### Header Generation

When using `HeaderGenerator` (without full fingerprinting), the system generates specific headers:

- `Accept`: Browser-appropriate accept headers
- `Accept-Language`: Localization headers  
- `User-Agent`: Browser-specific user agents
- `sec-ch-ua*`: Chromium client hint headers (Chrome only)

The headers are generated based on the browser type using `fingerprint_browser_type_from_playwright_browser_type()` to map Playwright browser types to fingerprint browser types.

Sources: [src/crawlee/browsers/_playwright_browser_controller.py:196-248](), [src/crawlee/fingerprint_suite/_header_generator.py:13-23](), [src/crawlee/browsers/_playwright_browser_controller.py:227-240]()

## Error Handling and Timeouts

The browser management system includes comprehensive error handling and timeout mechanisms:

### Operation Timeouts

All browser operations are wrapped with configurable timeouts using `asyncio.wait_for()`:

- Browser plugin initialization: `operation_timeout` 
- Browser launching: `operation_timeout`
- Page creation: `operation_timeout`

### Resource Management

The system ensures proper cleanup through context managers and error handling:

- Browsers are automatically closed on pool shutdown
- Pages are tracked and cleaned up when browsers close
- Plugin initialization failures are logged but don't crash the pool

### Capacity Management  

Controllers enforce strict page limits and provide clear error messages:

```python
if not self.has_free_capacity:
    raise ValueError('Cannot open more pages in this browser.')
```

Sources: [src/crawlee/browsers/_browser_pool.py:295-311](), [src/crawlee/browsers/_playwright_browser_controller.py:146-147](), [src/crawlee/browsers/_browser_pool.py:205-210]()

---

