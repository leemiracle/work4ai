<!-- source: DeepWiki mcp.deepwiki.com · repo scrapy/scrapy · page 7 Settings and Configuration · fetched 2026-11-17 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/topics/downloader-middleware.rst](docs/topics/downloader-middleware.rst)
- [docs/topics/extensions.rst](docs/topics/extensions.rst)
- [docs/topics/request-response.rst](docs/topics/request-response.rst)
- [docs/topics/settings.rst](docs/topics/settings.rst)
- [docs/topics/spider-middleware.rst](docs/topics/spider-middleware.rst)
- [docs/topics/spiders.rst](docs/topics/spiders.rst)
- [scrapy/settings/default_settings.py](scrapy/settings/default_settings.py)

</details>



This document explains Scrapy's hierarchical settings system and configuration management. Settings control the behavior of all Scrapy components, from core engine parameters to middleware, pipelines, and spiders themselves [docs/topics/settings.rst:7-12]().

For details on settings precedence, `SCRAPY_SETTINGS_MODULE`, `custom_settings`, `update_settings`, and the Settings API, see [Settings System Overview](#7.1). For an essential settings reference, see [Core Settings Reference](#7.2). For details on priority dictionaries for middlewares, pipelines, and extensions, see [Component Priority Dictionaries](#7.3).

## Settings System Architecture

Scrapy's settings system provides a global namespace of key-value mappings that components use to retrieve configuration values. The system is hierarchical, with six distinct levels of precedence that merge to form the final settings used during a crawl [docs/topics/settings.rst:10-12]().

### Settings Precedence Hierarchy

The following diagram illustrates how settings from different sources merge. Settings with higher numerical priority override those with lower priority [docs/topics/settings.rst:36-44]().

```mermaid
graph TB
    CLI["1. Command-line Settings (Priority 40)<br/>'scrapy crawl -s LOG_LEVEL=INFO'"]
    Spider["2. Spider Settings (Priority 30)<br/>'custom_settings' / 'update_settings()'"]
    Project["3. Project Settings (Priority 20)<br/>'settings.py'"]
    Addon["4. Add-on Settings (Priority 15)<br/>'AddonManager.update_settings()'"]
    Command["5. Command Defaults (Priority 10)<br/>'Command.default_settings'"]
    Global["6. Global Defaults (Priority 0)<br/>'scrapy.settings.default_settings'"]
    
    Final["Final 'Settings' Object<br/>'scrapy.settings.Settings' instance"]
    
    CLI --> Final
    Spider --> Final
    Project --> Final
    Addon --> Final
    Command --> Final
    Global --> Final
    
    style Final stroke-width:4px
```

Sources: [docs/topics/settings.rst:36-44]()

### Settings Loading Flow

The settings system initializes during crawler creation. Settings can be modified in the `from_crawler` or `update_settings` methods before the engine starts [docs/topics/settings.rst:91-106](), [docs/topics/settings.rst:109-129]().

```mermaid
sequenceDiagram
    participant Cmd as "scrapy.commands"
    participant CP as "scrapy.crawler.CrawlerProcess"
    participant C as "scrapy.crawler.Crawler"
    participant S as "scrapy.settings.Settings"
    participant Spider as "scrapy.spiders.Spider"
    
    Cmd->>CP: Initialize with settings
    CP->>S: Create Settings Instance
    Note over S: Load SCRAPY_SETTINGS_MODULE
    Note over S: Merge scrapy.settings.default_settings
    
    CP->>C: create_crawler(spider_cls)
    C->>S: Copy and Populate Settings
    
    C->>Spider: update_settings(settings)
    Note over Spider: Apply Spider.custom_settings<br/>Call Spider.update_settings()
    
    C->>Spider: from_crawler(crawler)
    Note over Spider: Can modify crawler.settings.set()
    
    Note over S: Settings frozen before Engine starts
```

Sources: [docs/topics/settings.rst:76-129](), [scrapy/settings/default_settings.py:1-14]()

## The Settings Class

Scrapy uses the `Settings` class and its parent `BaseSettings` from `scrapy/settings/__init__.py` to manage configuration. These classes provide a dictionary-like interface with additional methods for type conversion and priority management.

### Settings Class Hierarchy

The `BaseSettings` class implements `MutableMapping` and stores `SettingsAttribute` objects which pair values with their respective priority levels.

```mermaid
graph TB
    subgraph "Code Entities"
        BaseSettings["BaseSettings<br/>'scrapy/settings/__init__.py'"]
        Settings["Settings<br/>'scrapy/settings/__init__.py'"]
        Attr["SettingsAttribute<br/>'scrapy/settings/__init__.py'"]
    end
    
    BaseSettings --> Settings
    BaseSettings "1" *-- "many" Attr : "stores in self.attributes"
    
    subgraph "Key Accessor Methods"
        get["get(name, default=None)"]
        getbool["getbool(name, default=False)"]
        getint["getint(name, default=0)"]
        getfloat["getfloat(name, default=0.0)"]
        getlist["getlist(name, default=None)"]
        getdict["getdict(name, default=None)"]
    end
    
    subgraph "Key Mutation Methods"
        set["set(name, value, priority='project')"]
        update["update(values, priority='project')"]
    end
    
    Settings -.-> get
    Settings -.-> getbool
    Settings -.-> set
    Settings -.-> update
```

Sources: [scrapy/settings/__init__.py:54-78](), [scrapy/settings/__init__.py:81-109](), [scrapy/settings/__init__.py:144-200]()

### Accessing Settings

Components can access settings through different mechanisms depending on their context:

*   **In Spiders:** Settings are available via `self.settings` after initialization [docs/topics/spiders.rst:93-98]().
*   **In Components:** Middlewares, Pipelines, and Extensions typically access settings via the `from_crawler` class method [docs/topics/downloader-middleware.rst:70](), [docs/topics/extensions.rst:79-85]().

For deeper details, see [Settings System Overview](#7.1).

Sources: [docs/topics/settings.rst:209-232](), [docs/topics/spiders.rst:93-98]()

## Defining Settings at Different Levels

For comprehensive coverage of setting scopes, precedence levels, and customization hooks, refer to [Settings System Overview](#7.1). For specific default values of built-in settings, see [Core Settings Reference](#7.2).

## Component Priority Dictionaries

Settings like `DOWNLOADER_MIDDLEWARES`, `SPIDER_MIDDLEWARES`, and `ITEM_PIPELINES` use a "priority dictionary" pattern. Keys are component paths (strings or class objects), and values are integer orders [docs/topics/downloader-middleware.rst:16-19](), [docs/topics/settings.rst:185-204]().

```mermaid
graph LR
    subgraph "Dictionary Merging Logic"
        Base["Base Settings Dictionary<br/>(e.g. 'DOWNLOADER_MIDDLEWARES_BASE')"]
        User["User Settings Dictionary<br/>(e.g. 'DOWNLOADER_MIDDLEWARES')"]
    end
    
    Merged["Merged Dictionary<br/>'build_component_list'"]
    Sorted["Sorted Component List<br/>'MiddlewareManager'"]
    
    Base --> Merged
    User --> Merged
    Merged --> Sorted
    
    Note["Assigning 'None' = Disable component"]
    User -.-> Note
```

**Execution Order:**
*   **Request Path:** Components execute in **increasing** order (e.g., 100 before 200) [docs/topics/downloader-middleware.rst:30-36]().
*   **Response Path:** Components execute in **decreasing** order (e.g., 200 before 100) [docs/topics/downloader-middleware.rst:35-36]().

For complete implementation details on component build helpers and priority handling, see [Component Priority Dictionaries](#7.3).

Sources: [docs/topics/downloader-middleware.rst:28-43](), [docs/topics/spider-middleware.rst:29-44](), [docs/topics/extensions.rst:25-38](), [scrapy/settings/default_settings.py:66-67]()

## Special Configuration Considerations

*   **Picklability:** Setting values must be picklable to support serialization, especially when using `JOBDIR` [docs/topics/settings.rst:185](), [docs/topics/request-response.rst:139-144]().
*   **Import Paths:** When a setting references a callable (like a class), Scrapy supports both string import paths and the objects themselves [docs/topics/settings.rst:185-204]().
*   **Default Overrides:** `startproject` generates a `settings.py` that may set different values from the fallback defaults in `scrapy.settings.default_settings` [docs/topics/settings.rst:173-180]().

Sources: [docs/topics/settings.rst:177-206](), [scrapy/settings/default_settings.py:1-14](), [docs/topics/request-response.rst:139-144]()

---

