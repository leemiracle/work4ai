<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/README.md](packages/stopwords/README.md)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



This document provides a comprehensive overview of the Orama monorepo, its purpose as a multi-modal search engine, and the high-level architecture of its components. For detailed information about specific subsystems, refer to:
- Core search engine implementation: [Core Search Engine](#2)
- Plugin architecture and individual plugins: [Plugin System](#3)
- Text processing and language support: [Text Analysis](#4)
- Internal data structures: [Data Structures](#5)
- Cloud deployment options: [Orama Cloud Integration](#6)

## What is Orama

Orama is a complete search engine and Retrieval-Augmented Generation (RAG) pipeline that runs in the browser, server, or edge network. It provides full-text search, vector search, and hybrid search capabilities in a lightweight package (less than 2kb core).

The project is organized as a monorepo containing the core search engine (`@orama/orama`), a comprehensive plugin ecosystem for extending functionality, language processing packages for multilingual support, and framework integrations for popular static site generators.

**Sources**: [package.json:4](), [README.md:1-27]()

## Repository Structure

The Orama repository is organized as a pnpm workspace with the following structure:

```
orama-monorepo/
├── packages/          # Published npm packages
│   ├── orama/        # Core search engine
│   ├── plugin-*/     # Feature and framework plugins
│   ├── stemmers/     # Language stemmers
│   ├── stopwords/    # Stopword lists
│   └── tokenizers/   # CJK tokenizers
└── sandboxes/        # Development sandboxes
```

The monorepo uses pnpm workspaces to manage dependencies across packages, with Turbo for build orchestration. Each package is independently versioned and published to npm.

**Sources**: [package.json:5-8](), [package.json:82]()

## Package Ecosystem

```mermaid
graph TB
    subgraph "Core Engine"
        Core["@orama/orama<br/>Core Search Engine"]
    end
    
    subgraph "Framework Plugins"
        DocV3["@orama/plugin-docusaurus-v3"]
        DocV2["@orama/plugin-docusaurus"]
        VitePress["@orama/plugin-vitepress"]
        Astro["@orama/plugin-astro"]
        Nextra["@orama/plugin-nextra"]
    end
    
    subgraph "Feature Plugins"
        Analytics["@orama/plugin-analytics"]
        Persist["@orama/plugin-data-persistence"]
        ParseDoc["@orama/plugin-parsedoc"]
        SecureProxy["@orama/plugin-secure-proxy"]
        Highlight["@orama/plugin-match-highlight"]
        QPS["@orama/plugin-qps"]
        PT15["@orama/plugin-pt15"]
        Embeddings["@orama/plugin-embeddings"]
    end
    
    subgraph "Language Support"
        Stemmers["@orama/stemmers"]
        Stopwords["@orama/stopwords"]
        Tokenizers["@orama/tokenizers"]
    end
    
    subgraph "Utilities"
        Switch["@orama/switch"]
    end
    
    Core --> DocV3
    Core --> DocV2
    Core --> VitePress
    Core --> Astro
    Core --> Nextra
    Core --> Analytics
    Core --> Persist
    Core --> ParseDoc
    Core --> SecureProxy
    Core --> Highlight
    Core --> QPS
    Core --> PT15
    Core --> Embeddings
    Core --> Switch
```

**Monorepo Package Ecosystem**

The monorepo contains 17+ packages organized into five categories:

| Category | Package | Purpose |
|----------|---------|---------|
| **Core** | `@orama/orama` | Main search engine with full-text, vector, and hybrid search |
| **Framework** | `@orama/plugin-docusaurus` | Docusaurus v2 integration |
| **Framework** | `@orama/plugin-docusaurus-v3` | Docusaurus v3 integration |
| **Framework** | `@orama/plugin-vitepress` | VitePress integration |
| **Framework** | `@orama/plugin-astro` | Astro integration |
| **Framework** | `@orama/plugin-nextra` | Next.js/Nextra integration |
| **Feature** | `@orama/plugin-analytics` | Search telemetry collection |
| **Feature** | `@orama/plugin-data-persistence` | Index serialization (msgpack, dpack, seqproto) |
| **Feature** | `@orama/plugin-parsedoc` | HTML/Markdown document parsing |
| **Feature** | `@orama/plugin-secure-proxy` | Client-side AI integration via Orama Cloud |
| **Feature** | `@orama/plugin-match-highlight` | Search result highlighting |
| **Feature** | `@orama/plugin-qps` | Alternative RadixTree-based indexing |
| **Feature** | `@orama/plugin-pt15` | Alternative position-based indexing |
| **Feature** | `@orama/plugin-embeddings` | Local embedding generation (TensorFlow.js) |
| **Language** | `@orama/stemmers` | Stemming algorithms for 28 languages |
| **Language** | `@orama/stopwords` | Stopword lists for 30 languages |
| **Language** | `@orama/tokenizers` | Japanese, Mandarin, Korean tokenizers |
| **Utility** | `@orama/switch` | Multi-backend query abstraction layer |

**Sources**: [package.json:1-8](), [packages/orama/package.json:1-5](), [packages/plugin-docusaurus/package.json:1-5](), [packages/stemmers/package.json:1-5]()

## Core Architecture

```mermaid
graph TB
    subgraph "Public API"
        Create["create()"]
        Insert["insert() / insertMultiple()"]
        Search["search()"]
        Remove["remove() / removeMultiple()"]
        Update["update() / updateMultiple()"]
        Save["save()"]
        Load["load()"]
    end
    
    subgraph "Component Interfaces"
        IIndex["IIndex"]
        IDocStore["IDocumentsStore"]
        ISorter["ISorter"]
        ITokenizer["Tokenizer"]
    end
    
    subgraph "Index Implementations"
        RadixTree["RadixTree<br/>string indexing"]
        AVLTree["AVLTree<br/>number indexing"]
        FlatTree["FlatTree<br/>enum indexing"]
        BKDTree["BKDTree<br/>geospatial indexing"]
        VectorIndex["VectorIndex<br/>HNSW vector search"]
        ZipTree["ZipTree<br/>alternative numeric"]
    end
    
    subgraph "Search Modes"
        FullText["Full-Text Search<br/>BM25 scoring"]
        Vector["Vector Search<br/>similarity metrics"]
        Hybrid["Hybrid Search<br/>combined scoring"]
    end
    
    Create --> IIndex
    Create --> IDocStore
    Create --> ISorter
    Create --> ITokenizer
    
    IIndex --> RadixTree
    IIndex --> AVLTree
    IIndex --> FlatTree
    IIndex --> BKDTree
    IIndex --> VectorIndex
    IIndex --> ZipTree
    
    Search --> FullText
    Search --> Vector
    Search --> Hybrid
```

**Core Orama Architecture**

The `@orama/orama` core package implements a component-based architecture where functionality is divided into replaceable components implementing standard interfaces:

- **IIndex**: Manages inverted indexes for different data types
- **IDocumentsStore**: Stores and retrieves complete documents
- **ISorter**: Handles custom result sorting
- **Tokenizer**: Processes text for indexing and search

The core supports three search modes:
- **Full-text**: Traditional keyword search with BM25 relevance scoring
- **Vector**: Semantic search using HNSW (Hierarchical Navigable Small World) algorithm
- **Hybrid**: Combined text and vector search with configurable weights

**Sources**: [packages/orama/package.json:8-82](), [README.md:64-118]()

## Multi-Environment Support

```mermaid
graph LR
    subgraph "Source Code"
        TS["TypeScript Source<br/>packages/orama/src/"]
    end
    
    subgraph "Build Outputs"
        ESM["ESM<br/>dist/esm/"]
        CJS["CommonJS<br/>dist/commonjs/"]
        Deno["Deno<br/>dist/deno/"]
        Browser["Browser<br/>dist/browser/"]
    end
    
    subgraph "Runtimes"
        Node["Node.js"]
        DenoRT["Deno Runtime"]
        BrowserRT["Browser"]
        Edge["Edge Workers"]
    end
    
    TS --> ESM
    TS --> CJS
    TS --> Deno
    TS --> Browser
    
    ESM --> Node
    CJS --> Node
    Deno --> DenoRT
    Browser --> BrowserRT
    Browser --> Edge
```

**Multi-Environment Build Strategy**

The core package uses `tshy` to generate multiple distribution formats from a single TypeScript codebase:

- **ESM** (`dist/esm/`): Modern ES modules for Node.js and bundlers
- **CommonJS** (`dist/commonjs/`): Legacy Node.js compatibility
- **Deno** (`dist/deno/`): Deno-specific builds with native module resolution
- **Browser** (`dist/browser/`): Browser-optimized builds with polyfills

The package.json exports field conditionally maps imports based on the runtime environment, ensuring optimal module resolution for each platform.

**Sources**: [packages/orama/package.json:8-82](), [packages/orama/package.json:167-179]()

## Plugin Architecture

```mermaid
graph TB
    subgraph "Plugin Interface"
        GetComponents["getComponents()"]
        BeforeHooks["beforeInsert<br/>beforeSearch<br/>beforeRemove"]
        AfterHooks["afterInsert<br/>afterSearch<br/>afterRemove"]
    end
    
    subgraph "Extension Mechanisms"
        ComponentOverride["Component Replacement"]
        HookInjection["Lifecycle Hooks"]
    end
    
    subgraph "Plugin Types"
        IndexPlugins["Indexing Plugins<br/>QPS, PT15"]
        FeaturePlugins["Feature Plugins<br/>Analytics, Embeddings"]
        ProxyPlugins["Proxy Plugins<br/>Secure Proxy"]
    end
    
    GetComponents --> ComponentOverride
    BeforeHooks --> HookInjection
    AfterHooks --> HookInjection
    
    ComponentOverride --> IndexPlugins
    HookInjection --> FeaturePlugins
    HookInjection --> ProxyPlugins
```

**Plugin System Design**

Orama's plugin architecture provides two primary extension mechanisms:

1. **Component Override**: Plugins can replace entire components (IIndex, IDocumentsStore, etc.) by implementing `getComponents()`. This enables alternative indexing strategies like QPS (RadixTree-based) and PT15 (position-based).

2. **Lifecycle Hooks**: Plugins can inject logic at specific execution points:
   - `beforeInsert/afterInsert`: Document insertion pipeline
   - `beforeSearch/afterSearch`: Search execution pipeline
   - `beforeRemove/afterRemove`: Document removal pipeline

Plugins are registered during database creation via the `plugins` array and execute in registration order. Multiple plugins can be composed without conflicts by targeting different components or hook points.

**Sources**: [README.md:270-283](), [packages/plugin-analytics/README.md:1-35]()

## Language Processing Pipeline

```mermaid
graph LR
    Input["Text Input"]
    
    subgraph "Tokenization"
        Default["Default Tokenizer<br/>whitespace splitting"]
        CJK["CJK Tokenizers<br/>@orama/tokenizers"]
    end
    
    subgraph "Normalization"
        Stemming["Stemming<br/>@orama/stemmers<br/>28 languages"]
        Stopwords["Stopword Removal<br/>@orama/stopwords<br/>30 languages"]
    end
    
    Output["Tokens"]
    
    Input --> Default
    Input --> CJK
    Default --> Stemming
    CJK --> Stemming
    Stemming --> Stopwords
    Stopwords --> Output
```

**Language Processing Architecture**

Orama provides a modular language processing pipeline with three optional extension packages:

- **@orama/tokenizers**: Specialized tokenizers for languages without word boundaries (Japanese via Kuromoji, Mandarin via Jieba, Korean in development)
- **@orama/stemmers**: Stemming algorithms reducing words to root forms for 28 languages including Western (English, Spanish, French, German, etc.), Slavic (Russian, Ukrainian), and Asian languages
- **@orama/stopwords**: Common word filtering for 30 languages (includes Japanese and Mandarin stopwords)

These packages are optional imports, keeping the core lightweight. The default tokenizer handles whitespace-separated languages without additional configuration.

**Sources**: [packages/stemmers/package.json:1-188](), [packages/stopwords/package.json:1-204](), [packages/stemmers/README.md:1-59](), [packages/stopwords/README.md:1-54]()

## Deployment Models

```mermaid
graph TB
    subgraph "Development"
        Schema["Define Schema"]
        Insert["Insert Documents"]
    end
    
    subgraph "OSS Deployment"
        LocalIndex["In-Memory Index"]
        SaveJSON["save() to JSON"]
        LoadJSON["load() from JSON"]
        ClientSearch["Client-Side Search"]
    end
    
    subgraph "Cloud Deployment"
        CloudAPI["Orama Cloud API"]
        CloudIndex["Cloud-Hosted Index"]
        EdgeSearch["Edge-Optimized Search"]
        RAG["Answer Engine / RAG"]
    end
    
    Schema --> Insert
    Insert --> LocalIndex
    Insert --> CloudAPI
    
    LocalIndex --> SaveJSON
    SaveJSON --> LoadJSON
    LoadJSON --> ClientSearch
    
    CloudAPI --> CloudIndex
    CloudIndex --> EdgeSearch
    CloudIndex --> RAG
```

**Dual Deployment Architecture**

Orama supports two deployment models:

**OSS/Self-Hosted**: The core `@orama/orama` package runs entirely in-memory within the application. Indexes can be serialized to JSON via `save()` and restored via `load()`, enabling build-time index generation for static sites. Framework plugins (Docusaurus, VitePress, Astro, Nextra) use this model to provide offline-capable search.

**Cloud-Hosted**: Integration with Orama Cloud offloads indexing infrastructure and enables advanced features:
- Managed index hosting with edge distribution
- Secure embedding generation via `@orama/plugin-secure-proxy`
- Answer Engine capabilities (RAG) with streaming responses
- Analytics and telemetry via `@orama/plugin-analytics`

The `@orama/switch` package provides a unified query interface abstracting the deployment model, allowing applications to switch between OSS and Cloud without code changes.

**Sources**: [README.md:221-264](), [packages/plugin-secure-proxy/README.md:1-71]()

## Build and Development Infrastructure

The monorepo uses the following build tooling:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **pnpm** | Package manager with workspace support | [package.json:82]() |
| **Turbo** | Monorepo build orchestration | [package.json:10]() |
| **tshy** | Multi-format TypeScript builds | [packages/orama/package.json:167-179]() |
| **swc** | Fast TypeScript compilation | [package.json:21-22]() |
| **Biome** | Formatting and linting | [package.json:20]() |
| **tap** | Test framework | [package.json:31]() |
| **c8** | Code coverage | [package.json:25]() |

The build process generates multiple output formats (ESM, CommonJS, Deno, Browser) from a single TypeScript codebase, with conditional exports mapped in package.json for automatic runtime-specific resolution.

**Sources**: [package.json:9-38](), [packages/orama/package.json:94-105]()

## Type System

Orama provides a strongly-typed schema system supporting 10 data types:

| Type | Description | Index Structure |
|------|-------------|-----------------|
| `string` | Text data | RadixTree (prefix/fuzzy search) |
| `number` | Numeric values | AVLTree (range queries) |
| `boolean` | Boolean flags | BoolNode |
| `enum` | Categorical data | FlatTree (exact match) |
| `geopoint` | Coordinates | BKDTree (spatial queries) |
| `vector[size]` | Embeddings | VectorIndex/HNSW (similarity) |
| `string[]` | String arrays | RadixTree per element |
| `number[]` | Number arrays | AVLTree per element |
| `boolean[]` | Boolean arrays | BoolNode per element |
| `enum[]` | Enum arrays | FlatTree per element |

Each type uses an optimized data structure for its access patterns, balancing memory efficiency with query performance.

**Sources**: [README.md:120-133](), [packages/orama/README.md:118-131]()

## Key Features Summary

Orama provides the following capabilities out of the box:

- **Full-Text Search**: BM25 ranking, typo tolerance, prefix matching, field boosting
- **Vector Search**: HNSW algorithm, cosine/euclidean similarity, configurable similarity thresholds
- **Hybrid Search**: Combined text and vector search with normalized score merging
- **Advanced Filtering**: Complex boolean queries with `where` clauses
- **Faceting**: Aggregated counts by field values
- **Geospatial**: Radius and polygon search for location data
- **Result Pinning**: Merchandising rules to promote specific documents
- **Grouping**: Result aggregation with custom reducers
- **Sorting**: Multi-field sorting with locale awareness
- **RAG/Answer Engine**: ChatGPT-like experiences with streaming responses

**Sources**: [README.md:10-25](), [packages/orama/README.md:9-24]()

---

