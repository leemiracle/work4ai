<!-- source: DeepWiki mcp.deepwiki.com · repo HBAI-Ltd/Toonflow-app · page 6 Providers & Models · fetched 2026-11-12 -->

# Providers & Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/providers/index.ts
- packages/providers/package.json

</details>



## Purpose and Scope

This document provides a high-level overview of the `@toonflow/providers` abstraction layer, which standardizes language and media model integrations across the Toonflow platform. The system defines structured provider interfaces, manages model registries, and coordinates server-side initialization, model fetching, and user-configured custom provider persistence.

For detailed documentation on specific sub-topics, refer to the child pages:
- [Provider Package Structure](#6.1)
- [Language Providers & AI Initialization](#6.2)
- [Media Providers](#6.3)

Sources: [packages/providers/index.ts:1-15](), [packages/providers/package.json:1-18]()

---

## 6.1 Provider Package Structure

The `@toonflow/providers` package (`packages/providers`) serves as modular foundation for all AI integrations. It exposes subpath exports for granular consumption, encapsulates provider definitions via `ProviderDefinition` and `ProviderContext` types, and supplies built-in provider tools such as audio conversion utilities backed by `@toonflow/ffmpeg` [packages/providers/package.json:1-18](), [packages/providers/index.ts:1-17]().

Registries like `languageProviders` and `mediaProviders` aggregate active drivers for runtime resolution [packages/providers/index.ts:19-20]().

For details, see [Provider Package Structure](#6.1).

**Diagram: Provider Registry Architecture**

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Index["packages/providers/index.ts"]
        LangReg["languageProviders<br/>(tfRouterLanguage, deepSeek)"]
        MediaReg["mediaProviders<br/>(tfRouterMedia, apiMart, metaso, compshare)"]
        Types["ProviderDefinition & ProviderContext"]
    end

    subgraph "NaturalLanguageSpace"
        LangModels["Language Model Integration"]
        MediaModels["Media Generation Integration"]
    end

    Index --> LangReg
    Index --> MediaReg
    Index --> Types
    LangReg --> LangModels
    MediaReg --> MediaModels
```

Sources: [packages/providers/index.ts:1-20](), [packages/providers/package.json:1-18]()

---

## 6.2 Language Providers & AI Initialization

Toonflow supports versatile language model drivers including `tfRouter` and `deepSeek` [packages/providers/index.ts:19-19](). At application startup, the server invokes initialization routines to refresh and validate model lists [apps/server/src/utils/ai/initialize.ts:53-71](). 

Model metadata and API configurations are synchronized with the persistent JSON store via `conf`, allowing users to manage custom providers, endpoints, and credentials seamlessly through the settings interface [apps/server/src/utils/ai/initialize.ts:36-71]().

For details, see [Language Providers & AI Initialization](#6.2).

**Diagram: AI Initialization Flow**

```mermaid
sequenceDiagram
    participant App as Server Startup
    participant Init as initializeProviderModels()
    participant Refresh as refreshProviderModels()
    participant Store as conf (JSON Store)
    participant Provider as tfRouter / deepSeek

    App->>Init: initializeProviderModels()
    Init->>Refresh: refreshProviderModels()
    Refresh->>Store: get("settings.customProviders")
    Store-->>Refresh: provider configurations
    Refresh->>Provider: fetchProviderModels()
    Provider-->>Refresh: updated model lists
    Refresh->>Store: set("settings.customProviders", providers)
```

Sources: [packages/providers/index.ts:19-19](), [apps/server/src/utils/ai/initialize.ts:36-71]()

---

## 6.3 Media Providers

Media generation relies on dedicated providers (`tfRouter`, `apiMart`, `metaso`, and `compshare`) grouped within `mediaProviders` [packages/providers/index.ts:20-20](). These providers handle request formatting, aspect ratio and size capability declarations, asynchronous task polling, and integration with server-side media generation pipelines [packages/providers/package.json:14-17]().

For details, see [Media Providers](#6.3).

**Diagram: Media Provider Execution Pipeline**

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        MediaReg["mediaProviders<br/>(tfRouterMedia, apiMart, metaso, compshare)"]
        RefreshMedia["refreshMediaProviderModels()"]
        ServerMedia["apps/server/src/utils/media/provider.ts"]
    end

    subgraph "NaturalLanguageSpace"
        TaskPoll["Async Task Polling"]
        ReqShape["Request Shaping & Capabilities"]
    end

    ServerMedia --> MediaReg
    MediaReg --> RefreshMedia
    RefreshMedia --> ReqShape
    ReqShape --> TaskPoll
```

Sources: [packages/providers/index.ts:20-20](), [packages/providers/package.json:14-18](), [apps/server/src/utils/ai/initialize.ts:36-51]()

---

