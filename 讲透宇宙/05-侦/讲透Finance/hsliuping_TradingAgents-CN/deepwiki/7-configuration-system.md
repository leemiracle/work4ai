<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 7 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/models/config.py](app/models/config.py)
- [app/routers/config.py](app/routers/config.py)
- [core/llm/models.py](core/llm/models.py)
- [core/llm/tool_normalizer.py](core/llm/tool_normalizer.py)
- [frontend/src/api/config.ts](frontend/src/api/config.ts)

</details>



## Purpose and Scope

The Configuration System provides centralized, runtime-updatable configuration management for the TradingAgents-CN platform. It implements a three-tier priority hierarchy (MongoDB > Environment Variables > Code Defaults) that enables dynamic configuration changes without service restarts, supports multiple LLM providers and data sources, and maintains security through API key sanitization and environment-based secrets management.

This page serves as a high-level overview of the configuration management architecture. For deeper technical details on specific subsystems, refer to the child pages:
- [UnifiedConfigManager](#7.1)
- [LLM Provider Configuration](#7.2)
- [Data Source Configuration](#7.3)
- [Runtime Configuration Updates](#7.4)

Sources: [app/routers/config.py:1-57](), [app/models/config.py:1-50]()

---

## System Architecture Overview

The configuration system operates as a layered architecture integrating database storage (`system_configs`, `llm_providers`), environment variables (`.env`), and runtime bridging (`config_bridge`).

```mermaid
graph TB
    subgraph "Configuration Tiers"
        MongoDB[(MongoDB<br/>system_configs)]
        ENV[Environment Variables<br/>.env]
        CodeDefaults[Code Defaults]
    end
    
    subgraph "Management & Bridge Layer"
        UnifiedConfigManager[UnifiedConfigManager<br/>app/core/unified_config.py]
        ConfigService[ConfigService<br/>app/services/config_service.py]
        ConfigBridge[config_bridge.py<br/>reload_bridged_config]
    end
    
    subgraph "API & UI"
        ConfigRouter[FastAPI Router<br/>app/routers/config.py]
        VueFrontend[Vue Frontend<br/>frontend/src/api/config.ts]
    end
    
    MongoDB --> UnifiedConfigManager
    ENV --> UnifiedConfigManager
    CodeDefaults --> UnifiedConfigManager
    
    UnifiedConfigManager --> ConfigService
    ConfigService --> ConfigRouter
    ConfigRouter --> VueFrontend
    
    UnifiedConfigManager --> ConfigBridge
```

Sources: [app/routers/config.py:37-46](), [app/models/config.py:144-157]()

---

## 7.1 UnifiedConfigManager

The `UnifiedConfigManager` core component coordinates configuration resolution across file-based stores, environment variables, and MongoDB collections. It enforces the priority hierarchy where MongoDB configurations override environment variables, which in turn override code defaults. It also provides caching mechanisms and synchronization logic via `config_bridge` to ensure legacy trading components consume updated runtime values [app/routers/config.py:37-46]().

For implementation details, caching strategies, and configuration bridging, see [UnifiedConfigManager](#7.1).

Sources: [app/routers/config.py:37-46](), [app/models/config.py:144-157]()

---

## 7.2 LLM Provider Configuration

The platform supports a diverse ecosystem of LLM providers and model catalogs, managing manufacturer definitions, API keys, endpoints, pricing parameters, and capability levels (`capability_level`, `suitable_roles`) [frontend/src/api/config.ts:38-71](). Providers can be configured via environment variables or managed dynamically through MongoDB collections [app/models/config.py:43-70] with automatic API key inheritance and secure sanitization.

For provider catalogs, capability levels, and API key management, see [LLM Provider Configuration](#7.2).

Sources: [frontend/src/api/config.ts:10-71](), [app/models/config.py:43-101]()

---

## 7.3 Data Source Configuration

Data source management organizes acquisition channels (such as Tushare, AKShare, BaoStock, Finnhub, and Yahoo Finance) into market categories (`market_categories`) and priority groupings (`datasource_groupings`) [frontend/src/api/config.ts:87-128](). This enables intelligent fallbacks and market-specific routing for A-shares, Hong Kong equities, US stocks, and quantitative interfaces like QMT [app/models/config.py:153-177]().

For priority storage rules, market categorization, and datasource group updates, see [Data Source Configuration](#7.3).

Sources: [frontend/src/api/config.ts:87-128](), [app/models/config.py:153-177]()

---

## 7.4 Runtime Configuration Updates

To support zero-downtime operations, the configuration system includes hot-reloading endpoints (`_reload_runtime_bridge`) that refresh environment bindings, clear internal caches, and propagate updates to running worker nodes without requiring a full application restart [app/routers/config.py:37-46]().

For hot-reloading mechanisms, reload endpoints, and cache invalidation workflows, see [Runtime Configuration Updates](#7.4).

Sources: [app/routers/config.py:37-46]()

---

