<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 11 Extensions · fetched 2026-11-19 -->

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scrapy/middleware.py](scrapy/middleware.py)
- [scrapy/utils/misc.py](scrapy/utils/misc.py)
- [tests/test_middleware.py](tests/test_middleware.py)
- [tests/test_utils_misc/__init__.py](tests/test_utils_misc/__init__.py)

</details>



Scrapy’s extension system provides a mechanism for adding custom, high-level functionality to the framework [docs/topics/extensions.rst:7-13](). Unlike Downloader Middlewares or Item Pipelines, which have well-defined roles within the request-response cycle or item processing pipeline, **extensions** act as wildcard components [docs/topics/extensions.rst:10-13](). They typically hook into Scrapy's lifecycle signals to perform tasks such as resource monitoring, statistics collection, state management, or custom console servers.

- For details on `ExtensionManager`, the `from_crawler` pattern, signal binding, and extension lifecycles, see [Extension System](#11.1).
- For a comprehensive reference of built-in extensions (including `CoreStats`, `LogStats`, `SpiderState`, `MemoryUsage`, `AutoThrottle`, `CloseSpider`, and debug tools), see [Built-in Extensions](#11.2).

---

## Extension System Overview

Extensions are loaded at startup by the `Crawler` through the `ExtensionManager` [docs/topics/extensions.rst:15-19](), [scrapy/extension.py:18-25](). Each enabled extension is instantiated once per spider run, receiving a reference to the `Crawler` object [docs/topics/extensions.rst:18-19]().

**Key Concepts:**
- **Activation**: Enabled via the `EXTENSIONS` setting, which is a dictionary mapping extension import paths to numeric priorities [docs/topics/extensions.rst:21-29](), [scrapy/settings/default_settings.py:84-86]().
- **Base Defaults**: Scrapy provides a set of core extensions defined in `EXTENSIONS_BASE`, which are merged with project-level settings [docs/topics/extensions.rst:31-37](), [scrapy/settings/default_settings.py:85-86]().
- **Conditional Initialization**: Extensions can inspect settings inside their `from_crawler` constructor and raise `scrapy.exceptions.NotConfigured` to be disabled gracefully [docs/topics/extensions.rst:78-83](). The `from_crawler` method is a common pattern for components that need access to the `Crawler` instance for initialization [scrapy/utils/misc.py:148-198]().

Sources: [docs/topics/extensions.rst:7-37](), [scrapy/extension.py:18-25](), [scrapy/settings/default_settings.py:84-86](), [scrapy/utils/misc.py:148-198]()

---

## Extension Architecture

The following diagram illustrates how the `Crawler` orchestrates the `ExtensionManager` to load settings, instantiate extensions, and connect them to the `SignalManager`.

**Diagram: Extension system architecture and code entities**

```mermaid
graph TB
    subgraph "Crawler_Core"
        Crawler["Crawler"]
        ExtMgr["ExtensionManager<br/>scrapy.extension.ExtensionManager"]
        SignalMgr["SignalManager"]
    end
    
    subgraph "Configuration_Entities"
        Settings["Settings"]
        ExtBase["EXTENSIONS_BASE<br/>scrapy/settings/default_settings.py"]
        ExtUser["EXTENSIONS<br/>project/settings.py"]
    end
    
    subgraph "Extension_Registry"
        LogStats["LogStats<br/>scrapy.extensions.logstats.LogStats"]
        CoreStats["CoreStats<br/>scrapy.extensions.corestats.CoreStats"]
        MemUsage["MemoryUsage<br/>scrapy.extensions.memusage.MemoryUsage"]
        SpiderState["SpiderState<br/>scrapy.extensions.spiderstate.SpiderState"]
        Telnet["TelnetConsole<br/>scrapy.extensions.telnet.TelnetConsole"]
    end
    
    Crawler --> Settings
    Crawler --> ExtMgr
    Crawler --> SignalMgr
    
    ExtMgr -- "reads" --> Settings
    Settings --> ExtBase
    Settings --> ExtUser
    
    ExtMgr -- "instantiates via build_from_crawler()" --> LogStats
    ExtMgr -- "instantiates via build_from_crawler()" --> CoreStats
    ExtMgr -- "instantiates via build_from_crawler()" --> MemUsage
    ExtMgr -- "instantiates via build_from_crawler()" --> SpiderState
    ExtMgr -- "instantiates via build_from_crawler()" --> Telnet
    
    LogStats -- "connects to" --> SignalMgr
    CoreStats -- "connects to" --> SignalMgr
    MemUsage -- "connects to" --> SignalMgr
    SpiderState -- "connects to" --> SignalMgr
    Telnet -- "connects to" --> SignalMgr
```

Sources: [docs/topics/extensions.rst:15-37](), [scrapy/extension.py:18-25](), [scrapy/settings/default_settings.py:84-86](), [scrapy/utils/misc.py:148-198]()

---

## Extension Lifecycle and Signal Hooks

Extensions do not intercept request or item flows directly; instead, they observe engine events by connecting to signals via the `Crawler`'s `SignalManager` [docs/topics/extensions.rst:44-47]().

**Diagram: Extension initialization sequence**

```mermaid
sequenceDiagram
    participant C as Crawler
    participant M as ExtensionManager
    participant E as Extension Class
    participant S as SignalManager
    
    C->>M: load extensions
    M->>E: from_crawler(crawler)
    Note over E: Check configuration & raise NotConfigured if needed [docs/topics/extensions.rst:79-83]()
    E->>S: connect(ext.spider_opened, signal=signals.spider_opened) [docs/topics/extensions.rst:92]()
    E->>S: connect(ext.spider_closed, signal=signals.spider_closed) [docs/topics/extensions.rst:93]()
    E->>S: connect(ext.item_scraped, signal=signals.item_scraped) [docs/topics/extensions.rst:94]()
    E-->>M: return instance (ext) [docs/topics/extensions.rst:97]()
    M-->>C: extensions initialized
```

### Common Lifecycle Interactions
- **Spider Opening**: Triggered by `signals.spider_opened`, allowing extensions to initialize tracking state or logs [docs/topics/extensions.rst:92](), [docs/topics/extensions.rst:99-101]().
- **Item Scraped**: Triggered by `signals.item_scraped`, enabling progress counters or batch monitoring [docs/topics/extensions.rst:94](), [docs/topics/extensions.rst:105-108]().
- **Spider Closing**: Triggered by `signals.spider_closed`, used for resource teardown, persisting state, or emitting summary logs [docs/topics/extensions.rst:93](), [docs/topics/extensions.rst:102-104]().

For detailed documentation on building custom extensions and reference guides for built-in classes, see [Extension System](#11.1) and [Built-in Extensions](#11.2).

Sources: [docs/topics/extensions.rst:78-110]()

---

