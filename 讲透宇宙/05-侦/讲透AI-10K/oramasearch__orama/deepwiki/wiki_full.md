# Page: Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides an overview of the Orama monorepo organization, its package structure, and the relationships between different components. For information about the core search engine architecture, see the [Core Search Engine](#2) page.

## Monorepo Overview

Orama is organized as a monorepo using pnpm workspaces, which enables better dependency management, shared tooling, and coordinated versioning across all packages.

**Monorepo Structure**

```mermaid
graph TD
    Root["Orama Monorepo"]
    Packages["packages/"]
    Sandboxes["sandboxes/"]
    
    Root --> Packages
    Root --> Sandboxes
    
    Packages --> CorePackage["@orama/orama"]
    Packages --> Plugins["Plugins"]
    Packages --> Supporting["Supporting Packages"]
    Packages --> Docs["@orama/docs"]
    
    Plugins --> FrameworkPlugins["Framework Integrations"]
    Plugins --> FeaturePlugins["Feature Plugins"]
    Plugins --> PerformancePlugins["Performance Plugins"]
    
    FrameworkPlugins --> DocusaurusPlugin["@orama/plugin-docusaurus"]
    FrameworkPlugins --> DocusaurusV3Plugin["@orama/plugin-docusaurus-v3"]
    FrameworkPlugins --> AstroPlugin["@orama/plugin-astro"]
    FrameworkPlugins --> NextraPlugin["@orama/plugin-nextra"]
    FrameworkPlugins --> VitepressPlugin["@orama/plugin-vitepress"]
    
    FeaturePlugins --> MatchHighlight["@orama/plugin-match-highlight"]
    FeaturePlugins --> DataPersistence["@orama/plugin-data-persistence"]
    FeaturePlugins --> Parsedoc["@orama/plugin-parsedoc"]
    FeaturePlugins --> Embeddings["@orama/plugin-embeddings"]
    
    PerformancePlugins --> QPS["@orama/plugin-qps"]
    PerformancePlugins --> PT15["@orama/plugin-pt15"]
    
    Supporting --> Stemmers["@orama/stemmers"]
    Supporting --> Stopwords["@orama/stopwords"]
    
    Sandboxes --> DocusaurusV2Sandbox["plugin-docusaurus-v2.4.3-sandbox"]
    Sandboxes --> DocusaurusV3Sandbox["plugin-docusaurus-v3-sandbox"]
```

Sources: [package.json:1-81](), [pnpm-workspace.yaml:1-3]()

## Workspace Configuration

The monorepo is configured using two main files:

1. **package.json**: Defines the workspaces and common development tools
2. **pnpm-workspace.yaml**: Specifies the workspace patterns

The workspaces are organized as follows:

```
orama/
├── packages/           # Contains all Orama packages
│   ├── orama/          # Core search engine
│   ├── docs/           # Documentation site
│   ├── plugin-*/       # Various plugins
│   ├── stemmers/       # Language stemming support
│   ├── stopwords/      # Stopwords for various languages
│   └── ...
├── sandboxes/          # Example applications for testing
│   ├── plugin-docusaurus-v2.4.3-sandbox/
│   └── plugin-docusaurus-v3-sandbox/
└── ...
```

Sources: [package.json:5-5](), [pnpm-workspace.yaml:1-3]()

## Package Dependency Structure

The packages within the Orama ecosystem have specific dependency relationships, with most plugins depending on the core package.

**Package Dependencies**

```mermaid
graph TD
    CorePackage["@orama/orama"]
    
    CorePackage --> Stemmers["@orama/stemmers"]
    CorePackage --> Stopwords["@orama/stopwords"]
    
    MatchHighlight["@orama/plugin-match-highlight"] --> CorePackage
    DataPersistence["@orama/plugin-data-persistence"] --> CorePackage
    Parsedoc["@orama/plugin-parsedoc"] --> CorePackage
    Embeddings["@orama/plugin-embeddings"] --> CorePackage
    Astro["@orama/plugin-astro"] --> CorePackage
    Nextra["@orama/plugin-nextra"] --> CorePackage
    Vitepress["@orama/plugin-vitepress"] --> CorePackage
    Docusaurus["@orama/plugin-docusaurus"] --> CorePackage
    DocusaurusV3["@orama/plugin-docusaurus-v3"] --> CorePackage
    
    Docusaurus --> Parsedoc
    DocusaurusV3 --> Parsedoc
    
    Nextra --> MatchHighlight
    
    Vitepress --> DataPersistence
```

Sources: [packages/plugin-match-highlight/package.json:32-34](), [packages/plugin-data-persistence/package.json:37-40](), [packages/plugin-parsedoc/package.json:34-47](), [packages/plugin-docusaurus/package.json:28-42](), [packages/plugin-nextra/package.json:24-31](), [packages/plugin-vitepress/package.json:747-749]()

## Core Package

The `@orama/orama` package is the foundation of the entire ecosystem. It exposes different builds for various JavaScript environments.

**Core Package Structure**

```mermaid
graph TD
    Core["@orama/orama"]
    
    Core --> Exports["Package Exports"]
    Core --> BuildTargets["Build Targets"]
    
    Exports --> MainAPI["index.ts<br>Main API"]
    Exports --> InternalsAPI["internals.ts<br>Internal Utils"]
    Exports --> ComponentsAPI["components.ts<br>Building Blocks"]
    Exports --> TreesAPI["trees.ts<br>Data Structures"]
    
    BuildTargets --> ESM["ESM<br>(import)"]
    BuildTargets --> CommonJS["CommonJS<br>(require)"]
    BuildTargets --> Browser["Browser<br>Optimized"]
    BuildTargets --> Deno["Deno<br>Runtime"]
```

Sources: [packages/orama/package.json:8-81]()

The core package provides multiple entry points:
- **Main API**: Core functionality like `create()`, `insert()`, `search()`
- **Internals**: Internal utilities and implementation details 
- **Components**: Building blocks of the search engine
- **Trees**: Data structures used for indexing (radix tree, AVL tree, etc.)

Each entry point is available in multiple formats to support different JavaScript environments:
- ESM (ECMAScript modules)
- CommonJS (Node.js)
- Browser-optimized bundle
- Deno-compatible bundle

## Plugin System

Orama employs a plugin architecture that extends the core engine's functionality. Plugins are organized into three main categories.

**Plugin Categories**

```mermaid
graph TD
    Plugins["Orama Plugin System"]
    
    Plugins --> FrameworkIntegrations["Framework Integration Plugins"]
    Plugins --> FeaturePlugins["Feature Enhancement Plugins"]
    Plugins --> PerformancePlugins["Performance Optimization Plugins"]
    
    FrameworkIntegrations --> DocusaurusPlugin["plugin-docusaurus<br>Docusaurus v2 integration"]
    FrameworkIntegrations --> DocusaurusV3Plugin["plugin-docusaurus-v3<br>Docusaurus v3 integration"]
    FrameworkIntegrations --> AstroPlugin["plugin-astro<br>Astro integration"]
    FrameworkIntegrations --> NextraPlugin["plugin-nextra<br>Nextra integration"]
    FrameworkIntegrations --> VitepressPlugin["plugin-vitepress<br>VitePress integration"]
    
    FeaturePlugins --> MatchHighlight["plugin-match-highlight<br>Result highlighting"]
    FeaturePlugins --> DataPersistence["plugin-data-persistence<br>Storage & loading"]
    FeaturePlugins --> Parsedoc["plugin-parsedoc<br>HTML/MD parsing"]
    FeaturePlugins --> Embeddings["plugin-embeddings<br>Vector generation"]
    
    PerformancePlugins --> QPS["plugin-qps<br>Query performance"]
    PerformancePlugins --> PT15["plugin-pt15<br>Performance tuning"]
```

Sources: [packages/plugin-docusaurus/package.json:1-61](), [packages/plugin-docusaurus-v3/src/index.ts:1-367](), [packages/plugin-astro/package.json:1-55](), [packages/plugin-match-highlight/package.json:1-53](), [packages/plugin-data-persistence/package.json:1-63](), [packages/plugin-parsedoc/package.json:1-64]()

### Framework Integration Plugins

These plugins allow Orama to integrate with popular web frameworks and documentation tools:

- **plugin-docusaurus**: For Docusaurus v2 documentation sites
- **plugin-docusaurus-v3**: For Docusaurus v3 documentation sites
- **plugin-astro**: For Astro framework sites
- **plugin-nextra**: For Nextra documentation sites
- **plugin-vitepress**: For VitePress documentation sites

### Feature Enhancement Plugins

These plugins extend the core functionality:

- **plugin-match-highlight**: Highlights search matches in results
- **plugin-data-persistence**: Enables storing and loading Orama indexes
- **plugin-parsedoc**: Parses HTML and Markdown for content extraction
- **plugin-embeddings**: Generates vector embeddings for semantic search

### Performance Optimization Plugins

These plugins focus on improving search performance:

- **plugin-qps**: Optimizes query processing speed
- **plugin-pt15**: Additional performance tuning techniques

## Supporting Packages

The supporting packages provide essential functionality for text processing and language support.

**Supporting Packages Structure**

```mermaid
graph TD
    Supporting["Supporting Packages"]
    
    Supporting --> Stemmers["@orama/stemmers"]
    Supporting --> Stopwords["@orama/stopwords"]
    
    Stemmers --> LanguageExports["Language-specific Exports"]
    Stopwords --> StopwordExports["Language-specific Exports"]
    
    LanguageExports --> English["english/"]
    LanguageExports --> Spanish["spanish/"]
    LanguageExports --> French["french/"]
    LanguageExports --> MoreLanguages["30+ other languages"]
    
    StopwordExports --> EnglishSW["english/"]
    StopwordExports --> SpanishSW["spanish/"]
    StopwordExports --> FrenchSW["french/"]
    StopwordExports --> MoreLanguagesSW["30+ other languages"]
```

Sources: [packages/stemmers/package.json:1-188](), [packages/stopwords/package.json:1-204]()

### Stemmers Package

The `@orama/stemmers` package provides stemming algorithms for 30+ languages. Stemming reduces words to their root forms (e.g., "running" → "run"), improving search quality by matching word variations.

Each language is exported as a separate module:
```javascript
import { stem } from '@orama/stemmers/english'
// or
import { stem } from '@orama/stemmers/spanish'
```

### Stopwords Package

The `@orama/stopwords` package contains lists of common words (like "the", "and", "of") typically filtered out during searching to improve relevance and reduce index size. It supports 30+ languages.

Each language is exported as a separate module:
```javascript
import { stopwords } from '@orama/stopwords/english'
// or
import { stopwords } from '@orama/stopwords/spanish'
```

## Build System

The Orama monorepo uses a sophisticated build system to manage compilation and testing across packages.

**Build Infrastructure**

```mermaid
graph TD
    BuildSystem["Build Infrastructure"]
    
    BuildSystem --> Turbo["Turbo<br>Build orchestration"]
    BuildSystem --> PNPM["PNPM<br>Package management"]
    BuildSystem --> CompilationTools["Compilation Tools"]
    BuildSystem --> TestingTools["Testing Tools"]
    
    CompilationTools --> SWC["SWC<br>Fast TS/JS compiler"]
    CompilationTools --> TSC["TypeScript<br>Type checking"]
    CompilationTools --> TSUP["TSUP<br>Bundle creation"]
    CompilationTools --> TSHY["TSHY<br>TypeScript hybrid packages"]
    
    TestingTools --> TAP["TAP<br>Test framework"]
    TestingTools --> C8["C8<br>Coverage reporting"]
```

Sources: [package.json:6-40](), [packages/orama/package.json:94-106]()

The build process is orchestrated using:

- **turbo**: A high-performance build system for JavaScript/TypeScript monorepos
- **pnpm**: Fast, disk space efficient package manager with workspace support
- **swc**: Speedy TypeScript/JavaScript compiler
- **typescript**: For type checking and declaration file generation
- **tsup**: TypeScript bundler for creating optimized distribution packages
- **tshy**: Tool for creating hybrid ESM/CommonJS packages
- **tap**: Testing framework used for unit and integration tests
- **c8**: Code coverage tool for assessing test coverage

## Development Workflow

The development workflow is standardized across the monorepo using shared scripts and configurations.

Common development tasks include:
- `pnpm build`: Build all packages
- `pnpm lint`: Run linting on all packages
- `pnpm test`: Run tests for all packages
- `pnpm publish-packages`: Publish packages to npm

Individual package builds may use package-specific tools like `swc`, `tsup`, or `tshy` depending on the package requirements.

Sources: [package.json:6-14]()

## Sandboxes

The `sandboxes/` directory contains example applications that demonstrate integration with supported frameworks:

- **plugin-docusaurus-v2.4.3-sandbox**: Example Docusaurus v2 site with Orama search
- **plugin-docusaurus-v3-sandbox**: Example Docusaurus v3 site with Orama search

These sandboxes serve as both integration tests and reference implementations for using Orama in real-world applications.

Sources: [pnpm-workspace.yaml:1-3](), [pnpm-lock.yaml:847-925]()

## Version Management

The monorepo uses synchronized versioning, where all packages share the same version number (currently 3.1.6). This approach ensures compatibility between packages and simplifies the release process.

The release process is managed through the `publish-packages` script, which handles version bumping, changelog generation, and publishing to npm.

Sources: [package.json:3-3](), [packages/orama/package.json:3-3](), [packages/plugin-match-highlight/package.json:3-3]()

---

# Page: Core Search Engine

# Core Search Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



The `@orama/orama` package is the foundational search engine library that provides full-text, vector, and hybrid search capabilities. This page introduces the core architecture, API surface, and component system. For detailed information about specific features, refer to the sub-pages covering database creation, schema design, document operations, and search modes.

This page covers the overall architecture and basic concepts. For information about:
- Creating and configuring instances, see [Database Creation](#2.1)
- Defining data structures, see [Schema System](#2.2)
- Managing documents, see [Document Operations](#2.3)
- Search implementations, see [Full-Text Search](#2.4), [Vector Search](#2.5), [Hybrid Search](#2.6)
- Plugin extension mechanisms, see [Plugin System](#3)

## Multi-Environment Support

The core engine runs in multiple JavaScript environments without modification:

| Environment | Import Method | 
|------------|---------------|
| Node.js/Bun | `import { create, insert, search } from '@orama/orama'` |
| Browser (ESM) | `import { create, insert, search } from 'https://cdn.jsdelivr.net/npm/@orama/orama@latest/+esm'` |
| Deno | `import { create, search, insert } from 'npm:@orama/orama'` |

Sources: [README.md:27-51]()

## Component-Based Architecture

Orama uses a component-based design where five core interfaces define the engine's behavior. Implementations can be swapped via the plugin system.

```mermaid
graph TB
    subgraph "Core Orama Instance"
        API["Public API<br/>create()<br/>insert()<br/>search()"]
        Data["data: { index, docs, sorting, pinning }"]
    end
    
    subgraph "Component Interfaces"
        IIndex["IIndex<br/>create, insert, remove<br/>search, searchByWhereClause"]
        IDocumentsStore["IDocumentsStore<br/>create, get, store<br/>remove, count"]
        ISorter["ISorter<br/>create, insert, remove<br/>sortBy"]
        IPinning["IPinning<br/>create, addRule<br/>getMatchingRules"]
        Tokenizer["Tokenizer<br/>tokenize, language<br/>normalizationCache"]
    end
    
    subgraph "Default Implementations"
        Index["Index<br/>packages/orama/src/components/index.ts"]
        DocumentsStore["DocumentsStore<br/>packages/orama/src/components/documents-store.ts"]
        Sorter["Sorter<br/>packages/orama/src/components/sorter.ts"]
        Pinning["Pinning<br/>packages/orama/src/components/pinning-manager.ts"]
        DefaultTokenizer["DefaultTokenizer<br/>packages/orama/src/components/tokenizer/index.ts"]
    end
    
    API --> IIndex
    API --> IDocumentsStore
    API --> ISorter
    API --> IPinning
    API --> Tokenizer
    
    IIndex -.default.-> Index
    IDocumentsStore -.default.-> DocumentsStore
    ISorter -.default.-> Sorter
    IPinning -.default.-> Pinning
    Tokenizer -.default.-> DefaultTokenizer
    
    Data --> Index
    Data --> DocumentsStore
    Data --> Sorter
    Data --> Pinning
```

**Component Interfaces Overview**

Each component interface defines a contract that implementations must fulfill:

| Interface | Responsibility | Key Methods |
|-----------|----------------|-------------|
| `IIndex` | Manages inverted indexes and search | `create`, `insert`, `remove`, `search`, `searchByWhereClause` |
| `IDocumentsStore` | Stores and retrieves full documents | `create`, `get`, `store`, `remove`, `count` |
| `ISorter` | Provides sorting capabilities | `create`, `insert`, `remove`, `sortBy` |
| `IPinning` | Manages result pinning rules | `create`, `addRule`, `removeRule`, `getMatchingRules` |
| `Tokenizer` | Processes text into searchable tokens | `tokenize` |

Sources: [packages/orama/src/types.ts:934-1103](), [packages/orama/src/components/index.ts:67-77]()

## Index Data Structures

The default `IIndex` implementation uses specialized tree structures for different data types:

```mermaid
graph LR
    subgraph "Index Component"
        IndexStore["Index<br/>indexes: Record<string, Tree><br/>vectorIndexes: Record<string, VectorIndex>"]
    end
    
    subgraph "Tree Types by Schema Type"
        RadixTree["RadixTree<br/>type: 'string'<br/>prefix matching<br/>fuzzy search"]
        AVLTree["AVLTree<br/>type: 'number'<br/>range queries<br/>self-balancing"]
        BoolNode["BoolNode<br/>type: 'boolean'<br/>true/false sets"]
        FlatTree["FlatTree<br/>type: 'enum'<br/>exact matching"]
        BKDTree["BKDTree<br/>type: 'geopoint'<br/>spatial queries"]
        VectorIndex["VectorIndex (HNSW)<br/>type: 'vector[N]'<br/>similarity search"]
    end
    
    IndexStore --> RadixTree
    IndexStore --> AVLTree
    IndexStore --> BoolNode
    IndexStore --> FlatTree
    IndexStore --> BKDTree
    IndexStore --> VectorIndex
```

**Tree Selection Logic**

The `create` function in [packages/orama/src/components/index.ts:138-212]() selects the appropriate tree structure based on schema type:

| Schema Type | Tree Structure | Use Case |
|-------------|----------------|----------|
| `string`, `string[]` | `RadixTree` | Full-text search with tokenization |
| `number`, `number[]` | `AVLTree` | Numeric range queries |
| `boolean`, `boolean[]` | `BoolNode` | Boolean filtering |
| `enum`, `enum[]` | `FlatTree` | Categorical data |
| `geopoint` | `BKDTree` | Geospatial radius/polygon queries |
| `vector[N]` | `VectorIndex` | Similarity-based vector search |

Sources: [packages/orama/src/components/index.ts:177-209]()

## Core API Functions

The primary API surface consists of database lifecycle and CRUD operations:

```mermaid
graph TB
    subgraph "Database Lifecycle"
        create["create(config)<br/>returns Orama instance"]
        save["save(db)<br/>returns RawData"]
        load["load(raw)<br/>returns Orama instance"]
    end
    
    subgraph "Document Operations"
        insert["insert(db, doc)<br/>adds single document"]
        insertMultiple["insertMultiple(db, docs)<br/>batch insert"]
        update["update(db, id, doc)<br/>updates document"]
        remove["remove(db, id)<br/>deletes document"]
    end
    
    subgraph "Search Operations"
        search["search(db, params)<br/>returns Results"]
        searchFullText["fullTextSearch()<br/>BM25 scoring"]
        searchVector["searchVector()<br/>HNSW similarity"]
        searchHybrid["hybridSearch()<br/>combined scoring"]
    end
    
    create --> insert
    create --> search
    insert --> update
    insert --> remove
    
    search --> searchFullText
    search --> searchVector
    search --> searchHybrid
    
    save --> create
    load --> create
```

**Function Signatures**

```typescript
// Database creation
create(config: {
  schema: AnySchema,
  components?: ObjectComponents,
  plugins?: OramaPlugin[]
}): Orama

// Document insertion
insert(db: Orama, doc: TypedDocument): string
insertMultiple(db: Orama, docs: TypedDocument[], batchSize?: number): void

// Search
search(db: Orama, params: SearchParams): Results
```

Sources: [README.md:64-117](), [packages/orama/src/types.ts:291-743]()

## Supported Data Types

Orama's schema system supports ten data types with array variants:

| Type | Description | Example |
|------|-------------|---------|
| `string` | Text for full-text search | `"Hello world"` |
| `number` | Numeric values (int/float) | `42`, `3.14` |
| `boolean` | Boolean values | `true`, `false` |
| `enum` | Categorical values | `"drama"`, `"comedy"` |
| `geopoint` | Geographic coordinates | `{ lat: 40.7128, lon: 74.0060 }` |
| `string[]` | Array of strings | `["red", "green", "blue"]` |
| `number[]` | Array of numbers | `[42, 91, 28.5]` |
| `boolean[]` | Array of booleans | `[true, false, false]` |
| `enum[]` | Array of enums | `["comedy", "action", "romance"]` |
| `vector[N]` | Fixed-size numeric vector | `[0.403, 0.192, 0.830]` |

**Nested Objects**

Schemas support nested object structures with dot-notation access:

```javascript
const db = create({
  schema: {
    title: 'string',
    meta: {
      rating: 'number',
      category: 'string'
    }
  }
})

// Accessed as "meta.rating" and "meta.category" in queries
```

Sources: [README.md:120-133](), [packages/orama/src/types.ts:67-92]()

## Three Search Modes

The search function dispatches to different implementations based on the `mode` parameter:

```mermaid
graph TB
    SearchEntry["search(db, params)"]
    
    ModeCheck{"params.mode"}
    
    FullText["fullTextSearch()<br/>packages/orama/src/methods/search-fulltext.ts"]
    Vector["searchVector()<br/>packages/orama/src/methods/search-vector.ts"]
    Hybrid["hybridSearch()<br/>packages/orama/src/methods/search-hybrid.ts"]
    
    FullTextLogic["• Tokenize query<br/>• Search RadixTree indexes<br/>• Calculate BM25 scores<br/>• Apply WHERE filters<br/>• Sort by relevance"]
    
    VectorLogic["• Query VectorIndex (HNSW)<br/>• Calculate similarity (cosine/euclidean)<br/>• Filter by similarity threshold<br/>• Apply WHERE filters"]
    
    HybridLogic["• Execute full-text search<br/>• Execute vector search<br/>• Normalize scores<br/>• Merge with weights<br/>• Return combined results"]
    
    SearchEntry --> ModeCheck
    
    ModeCheck -->|"'fulltext' (default)"| FullText
    ModeCheck -->|"'vector'"| Vector
    ModeCheck -->|"'hybrid'"| Hybrid
    
    FullText --> FullTextLogic
    Vector --> VectorLogic
    Hybrid --> HybridLogic
```

**Mode Selection**

| Mode | Constant | Use Case |
|------|----------|----------|
| Full-text | `MODE_FULLTEXT_SEARCH` | Keyword-based search with BM25 ranking |
| Vector | `MODE_VECTOR_SEARCH` | Semantic similarity search using embeddings |
| Hybrid | `MODE_HYBRID_SEARCH` | Combined text and vector search |

Sources: [packages/orama/src/methods/search.ts:21-41](), [packages/orama/src/types.ts:288-308]()

## BM25 Scoring Algorithm

Full-text search uses the BM25 (Best Match 25) algorithm for relevance scoring. The implementation calculates term frequency-inverse document frequency with field length normalization.

**BM25 Parameters**

```typescript
type BM25Params = {
  k?: number  // Term frequency saturation (default: 1.2, range: 1.2-2.0)
  b?: number  // Document length impact (default: 0.75, range: 0-1)
  d?: number  // Frequency normalization lower bound (default: 0.5)
}
```

**Score Calculation**

The BM25 function at [packages/orama/src/components/algorithms.ts:116-126]() implements:

```
IDF = log(1 + (N - df + 0.5) / (df + 0.5))
score = (IDF * (d + tf * (k + 1))) / (tf + k * (1 - b + b * fieldLength / avgFieldLength))
```

Where:
- `N` = total document count
- `df` = document frequency (documents containing term)
- `tf` = term frequency in document
- `fieldLength` = number of tokens in document field
- `avgFieldLength` = average field length across all documents

Sources: [packages/orama/src/components/algorithms.ts:116-126](), [packages/orama/src/types.ts:141-145]()

## Search Pipeline

The full-text search pipeline processes queries through multiple stages:

```mermaid
graph TB
    Query["Search Query<br/>{ term: 'laptop', properties: ['title', 'description'] }"]
    
    Tokenize["Tokenize Query<br/>tokenizer.tokenize()"]
    
    IndexLookup["Index Lookup<br/>RadixTree.find()"]
    
    FilterWhere["WHERE Clause Filtering<br/>index.searchByWhereClause()"]
    
    ScoreCalc["BM25 Score Calculation<br/>calculateResultScores()"]
    
    Threshold["Threshold Filtering<br/>all keywords vs any keyword"]
    
    Boost["Field Boosting<br/>multiply by property weights"]
    
    Sort["Sorting<br/>by score or custom sorter"]
    
    Pinning["Apply Pinning Rules<br/>promotional documents"]
    
    Paginate["Pagination<br/>limit + offset"]
    
    FetchDocs["Fetch Documents<br/>documentsStore.get()"]
    
    Results["Results<br/>{ hits, count, elapsed, facets }"]
    
    Query --> Tokenize
    Tokenize --> IndexLookup
    IndexLookup --> FilterWhere
    FilterWhere --> ScoreCalc
    ScoreCalc --> Threshold
    Threshold --> Boost
    Boost --> Sort
    Sort --> Pinning
    Pinning --> Paginate
    Paginate --> FetchDocs
    FetchDocs --> Results
```

**Key Pipeline Functions**

| Stage | Function | Location |
|-------|----------|----------|
| Tokenization | `tokenizer.tokenize()` | [packages/orama/src/components/tokenizer/index.ts]() |
| Index lookup | `RadixTree.find()` | [packages/orama/src/trees/radix.ts]() |
| WHERE filtering | `searchByWhereClause()` | [packages/orama/src/components/index.ts:594-771]() |
| Score calculation | `calculateResultScores()` | [packages/orama/src/components/index.ts:408-455]() |
| Threshold filtering | Logic in `search()` | [packages/orama/src/components/index.ts:538-592]() |
| Sorting | `sorter.sortBy()` | [packages/orama/src/components/sorter.ts]() |
| Pinning | `applyPinningRules()` | [packages/orama/src/components/pinning-manager.ts]() |

Sources: [packages/orama/src/methods/search-fulltext.ts:23-136](), [packages/orama/src/components/index.ts:457-592]()

## Index Metadata for Scoring

The `Index` component maintains metadata structures that enable BM25 scoring:

```mermaid
graph TB
    subgraph "Index Structure"
        Indexes["indexes<br/>Record<string, Tree>"]
        Frequencies["frequencies<br/>FrequencyMap"]
        TokenOccurrences["tokenOccurrences<br/>Record<string, Record<string, number>>"]
        AvgFieldLength["avgFieldLength<br/>Record<string, number>"]
        FieldLengths["fieldLengths<br/>Record<string, Record<InternalDocumentID, number>>"]
    end
    
    subgraph "Scoring Data Flow"
        Insert["insert() operation"]
        InsertDoc["insertDocumentScoreParameters()"]
        InsertToken["insertTokenScoreParameters()"]
        Calculate["calculateResultScores()<br/>during search"]
    end
    
    Insert --> InsertDoc
    Insert --> InsertToken
    
    InsertDoc --> AvgFieldLength
    InsertDoc --> FieldLengths
    InsertDoc --> Frequencies
    
    InsertToken --> Frequencies
    InsertToken --> TokenOccurrences
    
    AvgFieldLength --> Calculate
    FieldLengths --> Calculate
    Frequencies --> Calculate
    TokenOccurrences --> Calculate
```

**Metadata Structures**

| Structure | Type | Purpose |
|-----------|------|---------|
| `frequencies` | `FrequencyMap` | Term frequency (TF) per document per property |
| `tokenOccurrences` | `Record<string, Record<string, number>>` | Document frequency (DF) per token per property |
| `avgFieldLength` | `Record<string, number>` | Average token count per property |
| `fieldLengths` | `Record<string, Record<InternalDocumentID, number>>` | Token count per document per property |

These structures are populated during insertion at [packages/orama/src/components/index.ts:79-119]() and consumed during search scoring at [packages/orama/src/components/index.ts:408-455]().

Sources: [packages/orama/src/components/index.ts:42-77](), [packages/orama/src/components/index.ts:79-136]()

## Query Features

Full-text search supports multiple query features:

**Fuzzy Matching (Tolerance)**

The `tolerance` parameter specifies maximum Levenshtein distance for fuzzy matching:

```javascript
search(db, {
  term: 'laptop',
  tolerance: 2  // Matches "laptpo", "laptp", etc.
})
```

**Exact Matching**

The `exact` parameter disables fuzzy matching and stemming:

```javascript
search(db, {
  term: 'running',
  exact: true  // Only matches "running", not "run" or "runs"
})
```

**Threshold Parameter**

The `threshold` parameter controls how many search terms must match:

```javascript
// threshold: 0 = all terms must match (AND behavior)
search(db, { term: 'red headphones', threshold: 0 })  

// threshold: 1 = any term can match (OR behavior)
search(db, { term: 'red headphones', threshold: 1 })

// threshold: 0-1 = percentage of partial matches to include
search(db, { term: 'red headphones', threshold: 0.5 })
```

The threshold implementation at [packages/orama/src/components/index.ts:538-592]() filters results based on keyword match counts.

Sources: [packages/orama/src/types.ts:329-470](), [packages/orama/tests/threshold.test.ts:1-204]()

## WHERE Clause Filtering

The WHERE clause system supports complex boolean logic and operator-based filtering:

```mermaid
graph TB
    WhereClause["WHERE Clause<br/>{ price: { lt: 100 }, category: 'electronics' }"]
    
    LogicalOps{"Logical Operator?"}
    
    AndOp["AND<br/>setIntersection()"]
    OrOp["OR<br/>setUnion()"]
    NotOp["NOT<br/>setDifference()"]
    PropertyOp["Property Operation"]
    
    TypeCheck{"Tree Type"}
    
    RadixOp["Radix: tokenize + find()"]
    AVLOp["AVL: greaterThan/lessThan/between"]
    BoolOp["Bool: true/false sets"]
    FlatOp["Flat: eq/in/nin operations"]
    BKDOp["BKD: radius/polygon search"]
    
    ResultSet["Set<InternalDocumentID>"]
    
    WhereClause --> LogicalOps
    
    LogicalOps -->|and| AndOp
    LogicalOps -->|or| OrOp
    LogicalOps -->|not| NotOp
    LogicalOps -->|property| PropertyOp
    
    PropertyOp --> TypeCheck
    
    TypeCheck --> RadixOp
    TypeCheck --> AVLOp
    TypeCheck --> BoolOp
    TypeCheck --> FlatOp
    TypeCheck --> BKDOp
    
    RadixOp --> ResultSet
    AVLOp --> ResultSet
    BoolOp --> ResultSet
    FlatOp --> ResultSet
    BKDOp --> ResultSet
    
    AndOp --> ResultSet
    OrOp --> ResultSet
    NotOp --> ResultSet
```

**Supported Operators**

| Data Type | Operators | Example |
|-----------|-----------|---------|
| `number` | `gt`, `gte`, `lt`, `lte`, `eq`, `between` | `{ price: { lt: 100 } }` |
| `string` | Exact match, array of values | `{ category: 'electronics' }` |
| `boolean` | Direct value | `{ inStock: true }` |
| `enum` | `eq`, `in`, `nin` | `{ genre: { in: ['drama', 'comedy'] } }` |
| `enum[]` | `containsAll`, `containsAny` | `{ tags: { containsAll: ['new', 'sale'] } }` |
| `geopoint` | `radius`, `polygon` | `{ location: { radius: { coordinates: {...}, value: 5, unit: 'km' } } }` |

**Logical Operators**

```javascript
// AND: all conditions must match
where: {
  and: [
    { price: { lt: 100 } },
    { category: 'electronics' }
  ]
}

// OR: any condition can match
where: {
  or: [
    { category: 'electronics' },
    { category: 'appliances' }
  ]
}

// NOT: exclude matching documents
where: {
  not: { category: 'discontinued' }
}
```

Sources: [packages/orama/src/components/index.ts:594-771](), [packages/orama/src/types.ts:182-255]()

## Performance Optimizations

The search implementation includes several performance optimizations:

**Early Filtering**

WHERE clause filters are evaluated before scoring to reduce the working set:

```javascript
// Filter applied early, only filtered documents are scored
const whereFiltersIDs = index.searchByWhereClause(index, tokenizer, params.where, language)
```

**Lazy Document Fetching**

Full documents are retrieved only after pagination, not during scoring:

```javascript
// Documents fetched only for the current page
for (let i = offset; i < limit + offset; i++) {
  const fullDoc = documentsStore.get(docs, id)  // Lazy fetch
}
```

**Score Caching**

BM25 scores are calculated once and stored in a `Map` for reuse:

```javascript
const resultsMap = new Map<InternalDocumentID, number>()
// Scores accumulated across properties
resultsMap.set(internalId, resultsMap.get(internalId)! + bm25 * boostPerProperty)
```

**Internal Document IDs**

The `InternalDocumentIDStore` maps string document IDs to numeric internal IDs for efficient array indexing and set operations.

Sources: [packages/orama/src/methods/search-fulltext.ts:58-133](), [packages/orama/src/methods/search.ts:101-137](), [packages/orama/src/components/index.ts:408-455]()

## Vector Search Overview

Vector search uses the HNSW (Hierarchical Navigable Small World) algorithm for approximate nearest neighbor search:

```javascript
const results = search(db, {
  mode: 'vector',
  vector: {
    value: [0.938292, 0.284961, 0.248264],  // Query embedding
    property: 'embedding'  // Schema property containing vectors
  },
  similarity: 0.85  // Minimum similarity threshold (default: 0.8)
})
```

**Similarity Metrics**

The `VectorIndex` implementation supports two distance metrics:
- **Cosine similarity**: Measures angle between vectors (default)
- **Euclidean distance**: Measures straight-line distance

Vector search details are covered in [Vector Search](#2.5).

Sources: [README.md:135-171](), [packages/orama/src/types.ts:646-743]()

## Hybrid Search Overview

Hybrid search combines full-text and vector search with configurable weights:

```javascript
const results = search(db, {
  mode: 'hybrid',
  term: 'noise cancelling headphones',  // For full-text search
  vector: {
    value: [0.1, 0.2, 0.3],  // For vector search
    property: 'embedding'
  },
  hybridWeights: {
    text: 0.7,    // 70% weight to full-text results
    vector: 0.3   // 30% weight to vector results
  }
})
```

The implementation:
1. Executes full-text search
2. Executes vector search
3. Normalizes scores using min-max scaling
4. Merges results with weighted combination
5. Sorts by combined score

Hybrid search details are covered in [Hybrid Search](#2.6).

Sources: [packages/orama/src/types.ts:505-644]()

## Plugin Hook System

Plugins can intercept operations at specific lifecycle points:

```mermaid
graph LR
    subgraph "Document Lifecycle Hooks"
        beforeInsert["beforeInsert(db, id, doc)"]
        afterInsert["afterInsert(db, id, doc)"]
        beforeRemove["beforeRemove(db, id, doc)"]
        afterRemove["afterRemove(db, id, doc)"]
        beforeUpdate["beforeUpdate(db, id, doc)"]
        afterUpdate["afterUpdate(db, id, doc)"]
    end
    
    subgraph "Search Lifecycle Hooks"
        beforeSearch["beforeSearch(db, params, language)"]
        afterSearch["afterSearch(db, params, language, results)"]
    end
    
    subgraph "Database Lifecycle Hooks"
        afterCreate["afterCreate(db)"]
    end
```

**Hook Execution**

Hooks are executed in registration order and can be synchronous or asynchronous. Multiple plugins can register the same hook, forming a chain:

```javascript
const plugin1 = {
  beforeInsert: async (db, id, doc) => {
    // Hook logic 1
  }
}

const plugin2 = {
  beforeInsert: async (db, id, doc) => {
    // Hook logic 2 (executes after plugin1)
  }
}
```

Detailed plugin architecture is covered in [Plugin System](#3) and [Plugin Architecture](#3.1).

Sources: [packages/orama/src/types.ts:875-915](), [packages/orama/src/types.ts:1154-1171]()

## Serialization and Persistence

The `save()` and `load()` functions enable index serialization:

```javascript
// Save entire index to JSON
const raw = await save(db)

// Load from serialized data
const db = await create({ schema })
await load(db, raw)
```

**Serialization Strategy**

Each component implements `save()` and `load()` methods:
- `IIndex.save()` serializes all tree structures
- `IDocumentsStore.save()` serializes document storage
- `ISorter.save()` serializes sorting metadata
- `IPinning.save()` serializes pinning rules

The serialization implementation at [packages/orama/src/components/index.ts:861-904]() converts each tree type to JSON using its `toJSON()` method.

For advanced serialization formats (msgpack, dpack, etc.), see [Data Persistence](#3.5).

Sources: [packages/orama/src/types.ts:1014-1015](), [packages/orama/src/components/index.ts:861-904]()

---

# Page: Database Creation

# Database Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



This document describes the `create()` function, which initializes an Orama database instance. This is the entry point for all Orama operations and establishes the schema, components, and plugin configuration for the search engine.

For information about schema definition and validation, see [Schema System](#2.2). For details about plugin registration and lifecycle hooks, see [Plugin Architecture](#3.1).

## Purpose and Scope

The `create()` function constructs an Orama database instance by:
- Validating and storing the schema definition
- Initializing core components (index, document store, tokenizer, sorter, pinning)
- Processing and merging plugin-provided components
- Setting up lifecycle hook arrays
- Creating internal data structures
- Executing `afterCreate` hooks

**Sources:** [packages/orama/src/methods/create.ts:76-218]()

## Function Signature

The `create()` function accepts a single configuration object of type `CreateArguments`:

```typescript
interface CreateArguments<OramaSchema, TIndex, TDocumentStore, TSorter, TPinning> {
  schema: OramaSchema              // Required: defines document structure and types
  sort?: SorterConfig              // Optional: sorting configuration
  language?: string                // Optional: language for default tokenizer
  components?: Components<...>     // Optional: custom component implementations
  plugins?: OramaPlugin[]          // Optional: array of plugins to register
  id?: string                      // Optional: unique identifier for this instance
}
```

The `schema` property is the only required parameter. All other parameters provide optional customization.

**Sources:** [packages/orama/src/methods/create.ts:26-40]()

## Basic Usage

### Minimal Configuration

The simplest database creation requires only a schema:

```javascript
import { create } from '@orama/orama'

const db = create({
  schema: {
    title: 'string',
    price: 'number',
    inStock: 'boolean'
  }
})
```

This creates a database with:
- Default English tokenizer
- Default index implementation (RadixTree for strings, AVLTree for numbers)
- Default document store
- Default sorter
- Default pinning system

**Sources:** [README.md:68-80](), [packages/orama/README.md:65-78]()

### With Plugins

Plugins are registered during creation and can provide custom components or lifecycle hooks:

```javascript
import { create } from '@orama/orama'
import { pluginQPS } from '@orama/plugin-qps'
import { pluginAnalytics } from '@orama/plugin-analytics'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  plugins: [
    pluginQPS(),
    pluginAnalytics({
      apiKey: 'my-api-key',
      endpoint: 'https://analytics.example.com'
    })
  ]
})
```

**Sources:** [packages/plugin-qps/test/index.test.ts:6-15](), [packages/plugin-analytics/README.md:17-28]()

## Create Function Flow

```mermaid
graph TB
    Input["create(args)"]
    InitComponents["Initialize components object"]
    ProcessPlugins["Process plugins array"]
    GetPluginComponents["Call plugin.getComponents(schema)"]
    MergeComponents["Merge plugin components"]
    CheckConflict{"Component<br/>conflict?"}
    ThrowError["Throw PLUGIN_COMPONENT_CONFLICT"]
    GenerateID["Generate unique ID if not provided"]
    CreateTokenizer["Create or validate tokenizer"]
    CheckLanguage{"Custom tokenizer<br/>+ language?"}
    ThrowLangError["Throw NO_LANGUAGE_WITH_CUSTOM_TOKENIZER"]
    CreateInternalStore["createInternalDocumentIDStore()"]
    InitDefaults["Initialize default components<br/>(index, sorter, documentsStore, pinning)"]
    ValidateComponents["validateComponents()"]
    CreateOramaObject["Construct Orama instance object"]
    InitDataStructures["Initialize data structures:<br/>data.index, data.docs,<br/>data.sorting, data.pinning"]
    RegisterHooks["Register plugin lifecycle hooks"]
    RunAfterCreate["Execute afterCreate hooks"]
    Return["Return Orama instance"]

    Input --> InitComponents
    InitComponents --> ProcessPlugins
    ProcessPlugins --> GetPluginComponents
    GetPluginComponents --> MergeComponents
    MergeComponents --> CheckConflict
    CheckConflict -->|"Conflict"| ThrowError
    CheckConflict -->|"No conflict"| GenerateID
    GenerateID --> CreateTokenizer
    CreateTokenizer --> CheckLanguage
    CheckLanguage -->|"Yes"| ThrowLangError
    CheckLanguage -->|"No"| CreateInternalStore
    CreateInternalStore --> InitDefaults
    InitDefaults --> ValidateComponents
    ValidateComponents --> CreateOramaObject
    CreateOramaObject --> InitDataStructures
    InitDataStructures --> RegisterHooks
    RegisterHooks --> RunAfterCreate
    RunAfterCreate --> Return
```

**Diagram: Create Function Execution Flow**

**Sources:** [packages/orama/src/methods/create.ts:76-218]()

## Component Initialization

### Default Components

When no custom components are provided, Orama initializes default implementations:

| Component Type | Default Implementation | Purpose |
|---------------|------------------------|---------|
| `index` | `createIndex()` | Creates RadixTree, AVLTree, FlatTree, BKDTree, and VectorIndex structures |
| `documentsStore` | `createDocumentsStore()` | Stores complete document objects by internal ID |
| `tokenizer` | `createTokenizer({ language: 'english' })` | Tokenizes text for indexing and search |
| `sorter` | `createSorter()` | Manages sorted document lists for custom ordering |
| `pinning` | `createPinning()` | Manages pinning rules for result promotion |

Additionally, four function components are initialized:
- `validateSchema` - Validates documents against schema
- `getDocumentIndexId` - Extracts document ID
- `getDocumentProperties` - Extracts searchable properties
- `formatElapsedTime` - Formats elapsed time for results

**Sources:** [packages/orama/src/methods/create.ts:128-156](), [packages/orama/src/methods/create.ts:42-74]()

### Component Validation

The `validateComponents()` function ensures all components conform to expected interfaces:

```mermaid
graph TB
    Start["validateComponents(components)"]
    IterateFunctions["Iterate FUNCTION_COMPONENTS"]
    CheckExists{"Component<br/>provided?"}
    CheckType{"Is<br/>function?"}
    ThrowTypeError["Throw COMPONENT_MUST_BE_FUNCTION"]
    AssignDefault["Assign default implementation"]
    IterateAll["Iterate all component keys"]
    CheckValid{"Valid<br/>component?"}
    ThrowUnsupported["Throw UNSUPPORTED_COMPONENT"]
    Done["Validation complete"]

    Start --> IterateFunctions
    IterateFunctions --> CheckExists
    CheckExists -->|"Yes"| CheckType
    CheckExists -->|"No"| AssignDefault
    CheckType -->|"Not function"| ThrowTypeError
    CheckType -->|"Is function"| IterateFunctions
    AssignDefault --> IterateFunctions
    IterateFunctions --> IterateAll
    IterateAll --> CheckValid
    CheckValid -->|"Invalid"| ThrowUnsupported
    CheckValid -->|"Valid"| IterateAll
    IterateAll --> Done
```

**Diagram: Component Validation Process**

The validation checks that:
- Function components (`validateSchema`, `getDocumentIndexId`, etc.) are actual functions
- All provided component keys are recognized (in `OBJECT_COMPONENTS` or `FUNCTION_COMPONENTS`)

**Sources:** [packages/orama/src/methods/create.ts:42-74](), [packages/orama/src/components/hooks.ts:14-21]()

## Plugin Integration

### Plugin Component Merging

Plugins can provide custom component implementations via `getComponents()`:

```mermaid
graph LR
    PluginArray["plugins: OramaPlugin[]"]
    Iterate["For each plugin"]
    HasGetComponents{"Has<br/>getComponents()?"}
    CallGetComponents["pluginComponents =<br/>plugin.getComponents(schema)"]
    CheckConflict["For each key in pluginComponents"]
    ConflictExists{"Key already<br/>in components?"}
    ThrowError["Throw PLUGIN_COMPONENT_CONFLICT"]
    MergeComponents["Merge into components object"]
    Next["Next plugin"]
    Done["Components merged"]

    PluginArray --> Iterate
    Iterate --> HasGetComponents
    HasGetComponents -->|"No"| Next
    HasGetComponents -->|"Yes"| CallGetComponents
    CallGetComponents --> CheckConflict
    CheckConflict --> ConflictExists
    ConflictExists -->|"Yes"| ThrowError
    ConflictExists -->|"No"| MergeComponents
    MergeComponents --> Next
    Next --> Iterate
    Iterate --> Done
```

**Diagram: Plugin Component Merging Process**

Plugins are processed in array order. If multiple plugins attempt to override the same component, an error is thrown with the component name and plugin name.

**Sources:** [packages/orama/src/methods/create.ts:100-122]()

### Example: QPS Plugin Component Override

The QPS plugin replaces the default index implementation for string properties:

```javascript
// packages/plugin-qps/src/index.ts
export function pluginQPS(): OramaPluginSync<unknown> {
  return {
    name: 'qps',
    getComponents(schema: AnySchema) {
      return qpsComponents(schema)  // Returns { index: customIndexImplementation }
    }
  }
}
```

The custom index uses a different algorithm optimized for descriptive text while delegating non-string types to the default implementation.

**Sources:** [packages/plugin-qps/src/index.ts:83-90](), [packages/plugin-qps/src/index.ts:92-350]()

## Tokenizer Configuration

### Language-Based Tokenizer

The `language` parameter creates a default tokenizer for the specified language:

```javascript
const db = create({
  schema: { title: 'string' },
  language: 'spanish'  // Creates Spanish tokenizer
})
```

### Custom Tokenizer

Custom tokenizers can be provided via the `components` parameter:

```javascript
import { createTokenizer } from '@orama/orama'
import { stemmer } from '@orama/stemmers/italian'
import { stopwords } from '@orama/stopwords/italian'

const db = create({
  schema: { title: 'string' },
  components: {
    tokenizer: createTokenizer({
      stemmer,
      stopwords,
      stemming: true
    })
  }
})
```

**Important:** The `language` parameter cannot be used with a custom tokenizer. This combination throws a `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` error.

**Sources:** [packages/orama/src/methods/create.ts:134-148](), [packages/stemmers/README.md:38-52](), [packages/stopwords/README.md:35-47](), [packages/orama/src/errors.ts:7]()

## Internal Data Structure Initialization

After creating the Orama instance object, `create()` initializes the data structures by calling each component's `create()` method:

```mermaid
graph TB
    OramaObject["Orama instance object created"]
    CreateIndex["orama.data.index =<br/>orama.index.create(orama, internalDocStore, schema)"]
    CreateDocs["orama.data.docs =<br/>orama.documentsStore.create(orama, internalDocStore)"]
    CreateSorting["orama.data.sorting =<br/>orama.sorter.create(orama, internalDocStore, schema, sort)"]
    CreatePinning["orama.data.pinning =<br/>orama.pinning.create(internalDocStore)"]
    Complete["Data structures initialized"]

    OramaObject --> CreateIndex
    CreateIndex --> CreateDocs
    CreateDocs --> CreateSorting
    CreateSorting --> CreatePinning
    CreatePinning --> Complete
```

**Diagram: Data Structure Initialization Order**

Each component's `create()` method returns its own data structure:
- **Index**: Creates trees for each schema property (RadixTree for strings, AVLTree for numbers, etc.)
- **Document Store**: Creates an empty document map
- **Sorting**: Creates sorted indexes based on `SorterConfig`
- **Pinning**: Creates an empty rules map

**Sources:** [packages/orama/src/methods/create.ts:201-206]()

## Lifecycle Hook Registration

After data structure initialization, the function registers lifecycle hooks from all plugins:

```javascript
// packages/orama/src/methods/create.ts
for (const hook of AVAILABLE_PLUGIN_HOOKS) {
  orama[hook] = (orama[hook] ?? []).concat(getAllPluginsByHook(orama, hook))
}
```

Available hooks registered during creation:
- `beforeInsert` / `afterInsert`
- `beforeRemove` / `afterRemove`
- `beforeUpdate` / `afterUpdate`
- `beforeUpsert` / `afterUpsert`
- `beforeSearch` / `afterSearch`
- `beforeInsertMultiple` / `afterInsertMultiple`
- `beforeRemoveMultiple` / `afterRemoveMultiple`
- `beforeUpdateMultiple` / `afterUpdateMultiple`
- `beforeUpsertMultiple` / `afterUpsertMultiple`
- `afterCreate`

Each hook array starts empty and is populated with plugin-provided hook functions.

**Sources:** [packages/orama/src/methods/create.ts:208-210](), [packages/orama/src/methods/create.ts:176-194]()

## After Create Hook Execution

The final step executes any registered `afterCreate` hooks:

```javascript
const afterCreate = orama['afterCreate']
if (afterCreate) {
  runAfterCreate(afterCreate, orama)
}
```

The `runAfterCreate()` function handles both synchronous and asynchronous hooks:
- Detects if any hook is async using `isAsyncFunction()`
- If async hooks exist, returns a Promise that executes all hooks sequentially
- Otherwise, executes all hooks synchronously

**Note:** If `afterCreate` hooks are registered, `create()` may return a `Promise<Orama>` instead of `Orama`. Plugin authors should document whether their plugins require async initialization.

**Sources:** [packages/orama/src/methods/create.ts:212-215](), [packages/orama/src/components/hooks.ts:109-123]()

## Orama Instance Structure

The returned Orama instance has the following structure:

```mermaid
graph TB
    Orama["Orama Instance"]
    
    subgraph "Component Implementations"
        Index["index: IIndex"]
        DocumentsStore["documentsStore: IDocumentsStore"]
        Sorter["sorter: ISorter"]
        Tokenizer["tokenizer: Tokenizer"]
        Pinning["pinning: IPinning"]
    end
    
    subgraph "Data Structures"
        DataIndex["data.index: Index<br/>(RadixTree, AVLTree, etc.)"]
        DataDocs["data.docs: DocumentsStore<br/>(Document map)"]
        DataSorting["data.sorting: Sorting<br/>(Sorted document lists)"]
        DataPinning["data.pinning: PinningStore<br/>(Pinning rules map)"]
    end
    
    subgraph "Metadata"
        Schema["schema: Schema"]
        ID["id: string"]
        Version["version: string"]
        Plugins["plugins?: OramaPlugin[]"]
        Caches["caches: {}"]
    end
    
    subgraph "Function Components"
        ValidateSchema["validateSchema()"]
        GetDocumentIndexId["getDocumentIndexId()"]
        GetDocumentProperties["getDocumentProperties()"]
        FormatElapsedTime["formatElapsedTime()"]
    end
    
    subgraph "Lifecycle Hooks"
        BeforeInsert["beforeInsert: Hook[]"]
        AfterInsert["afterInsert: Hook[]"]
        BeforeSearch["beforeSearch: Hook[]"]
        AfterSearch["afterSearch: Hook[]"]
        OtherHooks["... (other hook arrays)"]
    end
    
    subgraph "Internal"
        InternalIDStore["internalDocumentIDStore:<br/>InternalDocumentIDStore"]
    end
    
    Orama --> Index
    Orama --> DocumentsStore
    Orama --> Sorter
    Orama --> Tokenizer
    Orama --> Pinning
    Orama --> DataIndex
    Orama --> DataDocs
    Orama --> DataSorting
    Orama --> DataPinning
    Orama --> Schema
    Orama --> ID
    Orama --> Version
    Orama --> Plugins
    Orama --> Caches
    Orama --> ValidateSchema
    Orama --> GetDocumentIndexId
    Orama --> GetDocumentProperties
    Orama --> FormatElapsedTime
    Orama --> BeforeInsert
    Orama --> AfterInsert
    Orama --> BeforeSearch
    Orama --> AfterSearch
    Orama --> OtherHooks
    Orama --> InternalIDStore
```

**Diagram: Complete Orama Instance Structure**

The instance separates:
- **Component implementations** (`index`, `documentsStore`, etc.) - Interface definitions with methods
- **Data structures** (`data.index`, `data.docs`, etc.) - Actual data storage
- **Function components** - Utility functions for common operations
- **Lifecycle hooks** - Arrays of plugin-provided hook functions
- **Internal structures** - ID mapping and other internal state

**Sources:** [packages/orama/src/methods/create.ts:163-199]()

## Error Handling

The create function validates inputs and throws errors for invalid configurations:

| Error Code | Condition | Solution |
|------------|-----------|----------|
| `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` | Both `language` and custom `tokenizer` provided | Remove `language` parameter |
| `COMPONENT_MUST_BE_FUNCTION` | Function component is not a function | Provide a valid function |
| `UNSUPPORTED_COMPONENT` | Unknown component key provided | Use only recognized component names |
| `PLUGIN_COMPONENT_CONFLICT` | Multiple plugins override same component | Remove one plugin or use different configuration |

**Sources:** [packages/orama/src/errors.ts:7-14](), [packages/orama/src/methods/create.ts:114-116](), [packages/orama/src/methods/create.ts:145-148]()

## Sort Configuration

The optional `sort` parameter configures the sorter for custom result ordering:

```javascript
const db = create({
  schema: {
    title: 'string',
    publishDate: 'number',
    price: 'number'
  },
  sort: {
    enabled: true,
    language: 'en-US'
  }
})
```

The sorter creates sorted indexes for sortable properties (strings and numbers) during document insertion, enabling efficient sorting at search time.

For complete sorting documentation, see [Sorting System](#5.5).

**Sources:** [packages/orama/src/methods/create.ts:28](), [packages/orama/src/methods/create.ts:204]()

## ID Generation

If no `id` is provided, Orama generates a unique identifier using `uniqueId()`:

```javascript
if (!id) {
  id = uniqueId()
}
```

The ID is stored on the instance and can be used to distinguish between multiple Orama databases in the same application.

**Sources:** [packages/orama/src/methods/create.ts:124-126]()

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



The Schema System in Orama serves as the foundation for defining the structure of documents that can be stored, indexed, and searched. It provides a type system that maps document properties to appropriate index structures and enables efficient search operations. This page describes how schemas are defined, the supported data types, and how they interact with the indexing mechanisms.

For information about Document Operations that use these schemas, see [Document Operations](#2.1).

## Overview of the Schema System

The Schema System defines the blueprint for documents stored in Orama. It supports a variety of data types, including scalar types (like strings and numbers), array types, and specialized types for geospatial and vector search. The schema determines which properties are searchable and which index structures are used for each property.

```mermaid
graph TD
    subgraph "Schema System"
        Schema["Schema Definition"]
        TypeSystem["Type System"]
        Validation["Schema Validation"]
    end

    subgraph "Index Components"
        RadixTree["Radix Tree\n(Text Indexing)"]
        AVLTree["AVL Tree\n(Numeric Indexing)"]
        VectorTree["Vector Index\n(Embeddings)"]
        FlatTree["Flat Tree\n(Enum Indexing)"]
        BKDTree["BKD Tree\n(Geospatial Indexing)"]
        BoolNode["Boolean Node\n(Boolean Indexing)"]
    end

    subgraph "Document Operations"
        Insert["insert()"]
        Update["update()"]
        Remove["remove()"]
    end

    Schema --> TypeSystem
    TypeSystem --> Validation
    Schema --> |"Determines indexing"| IndexMapping
    
    IndexMapping["Index Mapping"] --> RadixTree
    IndexMapping --> AVLTree
    IndexMapping --> VectorTree
    IndexMapping --> FlatTree
    IndexMapping --> BKDTree
    IndexMapping --> BoolNode
    
    Validation --> |"Validates documents"| Insert
    Validation --> |"Validates documents"| Update
```

Sources: [packages/orama/src/types.ts:67-132](), [packages/orama/src/components/index.ts:137-211]()

## Schema Definition

A schema in Orama is defined as a JavaScript object where:
- Keys represent property names
- Values represent the data type of the property

Here's an example of a schema definition:

```typescript
const schema = {
  title: 'string',
  description: 'string',
  rating: 'number',
  isPublished: 'boolean',
  tags: 'string[]',
  location: 'geopoint',
  embedding: 'vector[384]',
  category: {
    name: 'string',
    parentId: 'number'
  }
}
```

The schema is provided when creating an Orama instance:

```typescript
const db = create({
  schema: schema
})
```

Sources: [packages/orama/tests/insert.test.ts:21-26](), [packages/orama/tests/create.test.ts:33-40]()

## Supported Schema Types

Orama supports 10 different data types that can be specified in schemas:

| Type             | Description                                                                 | Example                                                                     |
| ---------------- | --------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| `string`         | A string of characters.                                                     | `'Hello world'`                                                             |
| `number`         | A numeric value, either float or integer.                                   | `42`                                                                        |
| `boolean`        | A boolean value.                                                            | `true`                                                                      |
| `enum`           | An enum value.                                                              | `'drama'`                                                                   |
| `geopoint`       | A geopoint value.                                                           | `{ lat: 40.7128, lon: 74.0060 }`                                            |
| `string[]`       | An array of strings.                                                        | `['red', 'green', 'blue']`                                                  |
| `number[]`       | An array of numbers.                                                        | `[42, 91, 28.5]`                                                            |
| `boolean[]`      | An array of booleans.                                                       | `[true, false, false]`                                                      |
| `enum[]`         | An array of enums.                                                          | `['comedy', 'action', 'romance']`                                           |
| `vector[<size>]` | A vector of numbers to perform vector search on.                            | `[0.403, 0.192, 0.830]`                                                     |

**Diagram: Schema Type Classification**

```mermaid
graph TB
    SearchableType["SearchableType"]
    
    ScalarTypes["ScalarSearchableType"]
    ArrayTypes["ArraySearchableType"]
    
    ScalarTypes --> String["'string'"]
    ScalarTypes --> Number["'number'"]
    ScalarTypes --> Boolean["'boolean'"]
    ScalarTypes --> Enum["'enum'"]
    ScalarTypes --> GeoPoint["'geopoint'"]
    
    ArrayTypes --> StringArray["'string[]'"]
    ArrayTypes --> NumberArray["'number[]'"]
    ArrayTypes --> BooleanArray["'boolean[]'"]
    ArrayTypes --> EnumArray["'enum[]'"]
    ArrayTypes --> VectorType["'vector[N]'"]
    
    SearchableType --> ScalarTypes
    SearchableType --> ArrayTypes
```

### Scalar Types

Scalar types represent single values:

- **`string`**: Text values indexed using RadixTree for efficient prefix and fuzzy matching
- **`number`**: Numeric values indexed using AVLTree for range queries
- **`boolean`**: Boolean values indexed using BoolNode with separate sets for true/false
- **`enum`**: Enumerated values indexed using FlatTree for categorical data
- **`geopoint`**: Geographical coordinates (latitude/longitude) indexed using BKDTree for spatial queries

### Array Types

Array types represent multiple values of the same type:

- **`string[]`**: Arrays of text values
- **`number[]`**: Arrays of numeric values
- **`boolean[]`**: Arrays of boolean values
- **`enum[]`**: Arrays of enumerated values
- **`vector[N]`**: Vector embeddings with N dimensions for similarity search

The value of `N` in `vector[N]` must be specified at schema definition time and must match the actual dimensions of vectors stored in that property.

Sources: [README.md:120-133](), [packages/orama/src/types.ts:127-136](), [packages/orama/src/components/index.ts:177-208]()

## Schema Type Mapping to Index Structures

When a schema is created via the `create()` function, Orama's index creation logic maps each property type to the appropriate index structure in the `Index.indexes` and `Index.vectorIndexes` objects:

| Schema Type | Index Structure | Tree Type | Description |
|-------------|----------------|-----------|-------------|
| `string` / `string[]`    | `RadixTree`      | `'Radix'` | Efficiently stores and searches text with prefix/fuzzy matching |
| `number` / `number[]`    | `AVLTree`        | `'AVL'`   | Self-balancing binary search tree for numeric range queries |
| `boolean` / `boolean[]`  | `BoolNode`       | `'Bool'`  | Structure with separate `true` and `false` sets |
| `enum` / `enum[]`        | `FlatTree`       | `'Flat'`  | Map-based structure for enumerated/categorical values |
| `geopoint`               | `BKDTree`        | `'BKD'`   | K-dimensional tree for geospatial radius/polygon searches |
| `vector[N]`              | `VectorIndex`    | `'Vector'`| HNSW-based structure for vector similarity searches |

Array types use the same index structures as their scalar counterparts but set the `isArray` flag to `true` in the `TTree` wrapper, which changes how values are processed during insertion and removal.

**Diagram: Schema Type to Index Structure Mapping**

```mermaid
graph LR
    subgraph "Schema Definition"
        StringProp["property: 'string'"]
        NumberProp["property: 'number'"]
        BoolProp["property: 'boolean'"]
        EnumProp["property: 'enum'"]
        GeoProp["property: 'geopoint'"]
        VectorProp["property: 'vector[384]'"]
    end
    
    subgraph "create() Index Mapping"
        CreateIndex["create()<br/>packages/orama/src/components/index.ts:138-211"]
    end
    
    subgraph "Index.indexes"
        RadixTree["TTree<'Radix', RadixNode>"]
        AVLTree["TTree<'AVL', AVLTree>"]
        BoolNode["TTree<'Bool', BoolNode>"]
        FlatTree["TTree<'Flat', FlatTree>"]
        BKDTree["TTree<'BKD', BKDTree>"]
    end
    
    subgraph "Index.vectorIndexes"
        VectorIndex["TTree<'Vector', VectorIndex>"]
    end
    
    StringProp --> CreateIndex
    NumberProp --> CreateIndex
    BoolProp --> CreateIndex
    EnumProp --> CreateIndex
    GeoProp --> CreateIndex
    VectorProp --> CreateIndex
    
    CreateIndex --> |"case 'string'"| RadixTree
    CreateIndex --> |"case 'number'"| AVLTree
    CreateIndex --> |"case 'boolean'"| BoolNode
    CreateIndex --> |"case 'enum'"| FlatTree
    CreateIndex --> |"case 'geopoint'"| BKDTree
    CreateIndex --> |"isVectorType()"| VectorIndex
```

Sources: [packages/orama/src/components/index.ts:138-211](), [packages/orama/src/components/index.ts:52-65]()

## TypeScript Type Safety and TypedDocument

The Schema System leverages TypeScript's advanced type system to provide compile-time type safety when working with documents. This is achieved through several key type constructs:

### SchemaTypes Mapping

The `SchemaTypes<Value>` type recursively maps schema type strings to their corresponding TypeScript types:

```typescript
export type SchemaTypes<Value> = Value extends 'string'
  ? string
  : Value extends 'string[]'
    ? string[]
    : Value extends 'boolean'
      ? boolean
      : Value extends 'boolean[]'
        ? boolean[]
        : Value extends 'number'
          ? number
          : Value extends 'number[]'
            ? number[]
            : Value extends 'enum'
              ? string | number
              : Value extends 'enum[]'
                ? (string | number)[]
                : Value extends 'geopoint'
                  ? Point
                  : Value extends `vector[${number}]`
                    ? number[]
                    : Value extends object
                      ? { [Key in keyof Value]: SchemaTypes<Value[Key]> }
                      : never
```

This type transformation allows the schema definition to automatically infer the correct document structure.

### TypedDocument Type

The `TypedDocument<T>` type extracts the type-safe document structure from an Orama instance:

```typescript
export type TypedDocument<T extends AnyOrama> = T['typeSchema']
```

Where the `typeSchema` is derived from the schema via:

```typescript
export type Schema<TSchema> = TSchema extends AnySchema
  ? InternalTypedDocument<{
      -readonly [Key in keyof TSchema]: SchemaTypes<TSchema[Key]>
    }>
  : never

export type InternalTypedDocument<TSchema extends object> = 
  { id: DocumentID } & TSchema & { [otherKeys: PropertyKey]: any }
```

This ensures that:
- All schema-defined properties have their correct types
- The `id` field is always present as a `DocumentID` (string)
- Additional non-schema properties are allowed via index signature

### Flattened Property Access

For nested schemas, Orama uses the `Flatten<T>` type to create a flat projection of nested properties, enabling dot-notation access (e.g., `"author.name"`) in search queries:

```typescript
type Flatten<T extends object> = // Complex recursive type that flattens nested objects
```

This flattening is used in types like `FlattenSchemaProperty<T>` to enable type-safe property references in search parameters.

### Usage Example

```typescript
const db = create({
  schema: {
    title: 'string',
    price: 'number',
    metadata: {
      author: 'string',
      rating: 'number'
    }
  }
})

// TypedDocument<typeof db> is inferred as:
// {
//   id: string
//   title: string
//   price: number
//   metadata: {
//     author: string
//     rating: number
//   }
//   [key: string]: any  // Allows additional properties
// }

const results = search(db, {
  term: 'example',
  properties: ['title', 'metadata.author']  // Type-checked!
})
```

Sources: [packages/orama/src/types.ts:67-98](), [packages/orama/src/types.ts:94-105](), [packages/orama/src/types.ts:43-65]()

## Schema Validation

When a document is inserted or updated via `insert()`, `update()`, or related functions, Orama validates it against the schema using the `validateSchema()` function component. The validation process:

1. **Type Checking**: Verifies that property values match their declared schema types
2. **Nested Validation**: Recursively validates nested object properties
3. **Error Reporting**: Returns error messages for invalid properties with codes like `INVALID_DOCUMENT_PROPERTY` or `SCHEMA_VALIDATION_FAILURE`
4. **Permissive Storage**: Allows properties not defined in the schema (stored but not indexed)

**Diagram: Schema Validation Flow**

```mermaid
flowchart TD
    Doc["Document<br/>(to be inserted)"]
    InsertFn["insert()<br/>packages/orama/src/methods/insert.ts"]
    ValidateSchema["validateSchema()<br/>(FunctionComponent)"]
    
    TypeCheck["Type Check:<br/>string vs 'string'<br/>number vs 'number'<br/>etc."]
    
    NestedCheck["Nested Object<br/>Validation"]
    
    ValidDoc["Valid Document"]
    InvalidDoc["Validation Error<br/>INVALID_DOCUMENT_PROPERTY<br/>SCHEMA_VALIDATION_FAILURE"]
    
    IndexInsert["Index.insert()<br/>packages/orama/src/components/index.ts:260-297"]
    
    TypeMapping["Map to Index Structure:<br/>string → RadixTree<br/>number → AVLTree<br/>etc."]
    
    Doc --> InsertFn
    InsertFn --> ValidateSchema
    ValidateSchema --> TypeCheck
    
    TypeCheck --> |"Type mismatch"| InvalidDoc
    TypeCheck --> |"Types match"| NestedCheck
    
    NestedCheck --> |"Invalid nested"| InvalidDoc
    NestedCheck --> |"Valid"| ValidDoc
    
    ValidDoc --> IndexInsert
    IndexInsert --> TypeMapping
```

**Validation Error Examples:**

```typescript
// Schema defines price as 'number'
const schema = { price: 'number' }

// This will throw INVALID_DOCUMENT_PROPERTY error
insert(db, { price: "19.99" })  // String instead of number

// Schema defines nested author
const schema2 = { author: { name: 'string' } }

// This will throw INVALID_DOCUMENT_PROPERTY error
insert(db, { author: { name: 123 } })  // Number instead of string
```

Properties not defined in the schema are stored without validation or indexing, allowing flexible document structures while maintaining type safety for searchable fields.

Sources: [packages/orama/src/methods/insert.ts:1-20](), [packages/orama/src/errors.ts:19-24](), [packages/orama/src/components/index.ts:260-297]()

## Nested Schemas and Property Access

Orama supports nested schemas, where a property can be an object containing its own schema-typed properties:

```typescript
const schema = {
  author: {
    name: 'string',
    bio: 'string',
    social: {
      twitter: 'string',
      github: 'string'
    }
  },
  metadata: {
    rating: 'number'
  }
}
```

### Internal Property Flattening

During index creation in the `create()` function, nested properties are flattened using dot notation as keys in the `Index.indexes` object:

- `author.name` → stored as a separate RadixTree index
- `author.bio` → stored as a separate RadixTree index  
- `author.social.twitter` → stored as a separate RadixTree index
- `author.social.github` → stored as a separate RadixTree index
- `metadata.rating` → stored as a separate AVLTree index

This flattening happens recursively in the `create()` function by checking `typeof type === 'object'` and calling `create()` recursively with a `prefix` parameter:

```typescript
// From packages/orama/src/components/index.ts:138-211
for (const [prop, type] of Object.entries<SearchableType>(schema)) {
  const path = `${prefix}${prefix ? '.' : ''}${prop}`
  
  if (typeof type === 'object' && !Array.isArray(type)) {
    // Nested - recurse
    create(orama, sharedInternalDocumentStore, type, index, path)
    continue
  }
  
  // Create index for the flattened property path
  index.indexes[path] = { /* ... */ }
}
```

### Querying Nested Properties

Flattened properties can be accessed in search operations using dot notation strings:

```typescript
// Search in nested properties
const results = search(db, {
  term: 'example',
  properties: ['author.name', 'author.social.twitter']
})

// Filter by nested properties
const results2 = search(db, {
  term: 'example',
  where: {
    'metadata.rating': { gte: 4.0 }
  }
})

// Boost nested properties
const results3 = search(db, {
  term: 'example',
  boost: {
    'author.name': 2.0,
    'author.bio': 1.5
  }
})
```

The `Flatten<T>` type utility ensures these dot-notation property paths are type-checked at compile time.

Sources: [packages/orama/src/components/index.ts:138-211](), [packages/orama/src/types.ts:43-65](), [packages/orama/src/types.ts:282-283]()

## Schema System and Indexing

The schema system directly determines how documents are indexed. When a document is inserted, the schema is used to:

1. Validate the document
2. Map each property to the correct index structure
3. Process property values (e.g., tokenizing strings, handling arrays)

```mermaid
flowchart LR
    subgraph "Document Insertion"
        Doc["Document"]
        Insert["insert()"]
    end
    
    subgraph "Schema Processing"
        SchemaValidation["Schema Validation"]
        TypeMapping["Type Mapping"]
    end
    
    subgraph "Indexing"
        StringIndex["RadixTree for strings"]
        NumberIndex["AVLTree for numbers"]
        BoolIndex["BoolNode for booleans"]
        EnumIndex["FlatTree for enums"]
        GeoIndex["BKDTree for geopoints"]
        VectorIndex["VectorIndex for vectors"]
    end
    
    Doc --> Insert
    Insert --> SchemaValidation
    SchemaValidation --> TypeMapping
    
    TypeMapping --> |"string"| StringIndex
    TypeMapping --> |"number"| NumberIndex
    TypeMapping --> |"boolean"| BoolIndex
    TypeMapping --> |"enum"| EnumIndex
    TypeMapping --> |"geopoint"| GeoIndex
    TypeMapping --> |"vector[N]"| VectorIndex
```

For string properties, the indexing process includes tokenization, stemming, and stopword removal, enabling efficient full-text search.

Sources: [packages/orama/src/components/index.ts:212-296]()

## Non-Schema Properties

Orama allows documents to contain properties not defined in the schema. These properties have specific behavior:

1. **Stored**: Non-schema properties are stored in the `DocumentsStore` along with schema-defined properties
2. **Retrievable**: They are returned when documents are fetched in search results
3. **Not Indexed**: They are not added to any index structures and cannot be searched or filtered
4. **Type Permissive**: The `InternalTypedDocument` type includes an index signature `[otherKeys: PropertyKey]: any` to allow these properties

This design allows flexible document structures while maintaining efficient indexing only for declared searchable properties.

### Example: Storing Metadata

```typescript
// Schema only includes searchable properties
const schema = {
  title: 'string',
  price: 'number'
}

const db = create({ schema })

// Document includes schema properties + additional metadata
await insert(db, {
  title: 'Product Name',
  price: 19.99,
  // Non-schema properties: stored but not indexed
  metadata: {
    createdAt: '2023-01-01',
    updatedAt: '2023-01-02',
    internalId: 'ABC123'
  },
  _private: {
    notes: 'Internal notes'
  }
})

// Search results will include all properties
const results = search(db, {
  term: 'Product',
  where: {
    price: { lt: 50 }
  }
})
// results.hits[0].document will contain title, price, metadata, and _private
```

### TypeScript Type Signature

The `InternalTypedDocument` type reflects this behavior:

```typescript
export type InternalTypedDocument<TSchema extends object> = 
  { id: DocumentID } & 
  TSchema & 
  { [otherKeys: PropertyKey]: any }  // Allows non-schema properties
```

This combination ensures type safety for schema-defined properties while permitting additional data storage.

Sources: [packages/orama/src/types.ts:102-104](), [packages/orama/src/components/index.ts:260-297]()

## Example: Creating and Using a Schema

Here's a comprehensive example showing how to create a schema and use it:

```typescript
// Define schema
const schema = {
  title: 'string',
  description: 'string',
  price: 'number',
  isInStock: 'boolean',
  categories: 'string[]',
  location: 'geopoint',
  rating: 'number',
  metadata: {
    createdAt: 'string',
    updatedBy: 'string'
  }
}

// Create database with schema
const db = create({ schema })

// Insert document matching schema
await insert(db, {
  title: 'Product Name',
  description: 'Product description',
  price: 19.99,
  isInStock: true,
  categories: ['electronics', 'gadgets'],
  location: { lat: 40.7128, lon: -74.0060 },
  rating: 4.5,
  metadata: {
    createdAt: '2023-01-01',
    updatedBy: 'user123'
  }
})

// Search using schema properties
const results = await search(db, {
  term: 'Product',
  where: {
    price: { lt: 50 },
    isInStock: true,
    location: {
      radius: {
        coordinates: { lat: 40.7, lon: -74.0 },
        value: 10,
        unit: 'km'
      }
    }
  }
})
```

Sources: [packages/orama/tests/search.test.ts:644-672](), [packages/orama/tests/insert.test.ts:175-213]()

## Conclusion

The Schema System is a fundamental component of Orama that defines the structure of documents and determines how they are indexed and searched. By supporting a wide variety of data types and flexible schema structures, it enables powerful search capabilities across text, numbers, booleans, geographical coordinates, and vector embeddings.

Understanding the Schema System is essential for effectively building applications with Orama, as it influences indexing behavior, search capabilities, and document validation.

---

# Page: Document Operations

# Document Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/sync-blocking-checker.ts](packages/orama/src/components/sync-blocking-checker.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/insert.ts](packages/orama/src/methods/insert.ts)
- [packages/orama/src/methods/remove.ts](packages/orama/src/methods/remove.ts)
- [packages/orama/src/methods/update.ts](packages/orama/src/methods/update.ts)
- [packages/orama/src/utils.ts](packages/orama/src/utils.ts)
- [packages/orama/tests/main.test.ts](packages/orama/tests/main.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



This page documents the CRUD (Create, Read, Update, Delete) operations for managing documents in an Orama database instance. These operations include inserting, removing, and updating documents, along with their batch variants. For information about searching documents, see [Full-Text Search](#2.4), [Vector Search](#2.5), and [Hybrid Search](#2.6). For information about how documents are stored, see [Schema System](#2.2).

## Overview

Document operations are the primary methods for managing data in an Orama instance. All operations support both synchronous and asynchronous execution modes, which are automatically determined based on component implementations and plugin hooks. Documents must conform to the schema defined during database creation ([Database Creation](#2.1)) and are validated before any operation.

## Function Overview

The following table summarizes all document operation functions:

| Function | Purpose | Return Type | Single/Batch |
|----------|---------|-------------|--------------|
| `insert()` | Insert a single document | `string \| Promise<string>` | Single |
| `insertMultiple()` | Insert multiple documents | `string[] \| Promise<string[]>` | Batch |
| `remove()` | Remove a single document by ID | `boolean \| Promise<boolean>` | Single |
| `removeMultiple()` | Remove multiple documents by ID | `number \| Promise<number>` | Batch |
| `update()` | Update a document by removing and re-inserting | `string \| Promise<string>` | Single |
| `updateMultiple()` | Update multiple documents | `string[] \| Promise<string[]>` | Batch |

**Sources:** [packages/orama/src/methods/insert.ts:13-37](), [packages/orama/src/methods/remove.ts:10-26](), [packages/orama/src/methods/update.ts:8-28]()

## Document ID Management

### ID Assignment and Internal Mapping

Every document in Orama is identified by a unique string ID. When a document is inserted, Orama determines its ID using the `getDocumentIndexId()` method configured during database creation. By default, IDs are auto-generated using the `uniqueId()` function, which creates IDs based on a timestamp-derived base string and an incrementing counter.

```mermaid
graph TB
    Doc["Document Object"]
    GetID["getDocumentIndexId(doc)"]
    CheckType{"ID is string?"}
    UniqueID["uniqueId()<br/>(baseId + counter)"]
    InternalStore["InternalDocumentIDStore"]
    CreateMapping["getInternalDocumentId()"]
    InternalID["Internal ID (number)"]
    Error["Throw DOCUMENT_ID_MUST_BE_STRING"]
    
    Doc --> GetID
    GetID --> CheckType
    CheckType -->|No| Error
    CheckType -->|Yes| CreateMapping
    CreateMapping --> InternalStore
    InternalStore --> InternalID
    
    UniqueID -.default implementation.-> GetID
    
    style InternalID fill:#f9f9f9
    style Error fill:#f9f9f9
```

**Diagram: Document ID Generation and Mapping**

Internally, Orama maintains a bidirectional mapping between string document IDs and numeric internal IDs through the `InternalDocumentIDStore`. This mapping is managed by:
- `getInternalDocumentId(store, id)` - Maps a string ID to an internal numeric ID
- `getDocumentIdFromInternalId(store, internalId)` - Maps an internal ID back to the string ID

**Sources:** [packages/orama/src/utils.ts:4-5,136-138](), [packages/orama/src/methods/insert.ts:50-56,98-104](), [packages/orama/src/components/internal-document-id-store.ts:4-7]()

### Custom ID Configuration

Developers can provide custom ID generation logic by specifying a `getDocumentIndexId` function during database creation:

```javascript
const db = create({
  schema: { title: 'string' },
  getDocumentIndexId: (doc) => doc.customId // Use custom field as ID
})
```

**Sources:** [packages/orama/src/methods/insert.ts:50,98]()

## Insert Operations

### Single Document Insertion

The `insert()` function adds a single document to the database. It performs schema validation, executes lifecycle hooks, stores the document, and indexes its searchable properties.

```mermaid
graph TB
    Start["insert(orama, doc, language?, skipHooks?, options?)"]
    Validate["validateSchema(doc)"]
    ValidCheck{"Valid?"}
    AsyncCheck{"Async needed?"}
    GetID["getDocumentIndexId(doc)"]
    IDCheck{"ID is string?"}
    InternalID["getInternalDocumentId()"]
    
    BeforeHook["beforeInsert hook"]
    Store["documentsStore.store()"]
    StoreCheck{"Already exists?"}
    IndexProps["Get indexable properties"]
    PropValidate["Validate property types"]
    Index["Index document in all structures"]
    Sort["Add to sorting structures"]
    AfterHook["afterInsert hook"]
    ReturnID["Return document ID"]
    
    ErrorSchema["Throw SCHEMA_VALIDATION_FAILURE"]
    ErrorID["Throw DOCUMENT_ID_MUST_BE_STRING"]
    ErrorExists["Throw DOCUMENT_ALREADY_EXISTS"]
    
    Start --> Validate
    Validate --> ValidCheck
    ValidCheck -->|No| ErrorSchema
    ValidCheck -->|Yes| AsyncCheck
    AsyncCheck -->|Yes| AsyncPath["innerInsertAsync()"]
    AsyncCheck -->|No| SyncPath["innerInsertSync()"]
    
    AsyncPath --> GetID
    SyncPath --> GetID
    GetID --> IDCheck
    IDCheck -->|No| ErrorID
    IDCheck -->|Yes| InternalID
    InternalID --> BeforeHook
    BeforeHook --> Store
    Store --> StoreCheck
    StoreCheck -->|Yes| ErrorExists
    StoreCheck -->|No| IndexProps
    IndexProps --> PropValidate
    PropValidate --> Index
    Index --> Sort
    Sort --> AfterHook
    AfterHook --> ReturnID
    
    style ErrorSchema fill:#f9f9f9
    style ErrorID fill:#f9f9f9
    style ErrorExists fill:#f9f9f9
```

**Diagram: Insert Operation Flow**

The insertion process involves several steps:

1. **Schema Validation**: The document is validated against the schema using `validateSchema(doc, schema)` ([packages/orama/src/methods/insert.ts:20-23]())
2. **Async Detection**: The system checks if any component or hook requires async execution ([packages/orama/src/methods/insert.ts:25-30]())
3. **ID Assignment**: Document ID is extracted or generated and validated as a string ([packages/orama/src/methods/insert.ts:50-54,98-102]())
4. **Hook Execution**: `beforeInsert` hook is executed if not skipped ([packages/orama/src/methods/insert.ts:58-60,106-108]())
5. **Document Storage**: Document is stored in `documentsStore` with both external and internal IDs ([packages/orama/src/methods/insert.ts:62-64,110-112]())
6. **Property Indexing**: Each searchable property is indexed in appropriate data structures ([packages/orama/src/methods/insert.ts:68-79,116-127]())
7. **Indexing Operations**: For each property, the index component's `beforeInsert`, `insert`, and `afterInsert` methods are called ([packages/orama/src/methods/insert.ts:167-207,232-254]())
8. **Sorting Setup**: Sortable properties are added to the sorting component ([packages/orama/src/methods/insert.ts:209-219,256-266]())
9. **Post-Hook**: `afterInsert` hook is executed ([packages/orama/src/methods/insert.ts:83-85,131-133]())

**Sources:** [packages/orama/src/methods/insert.ts:13-136]()

### Property Type Validation

Before indexing, each property value is validated against its expected schema type. The validation handles special cases for geopoints, vectors, arrays, and enums:

```mermaid
graph LR
    Property["Property Value"]
    TypeCheck{"Check Type"}
    Geopoint{"GeoPoint type?<br/>Has lat/lon?"}
    Vector{"Vector type?<br/>Is array?"}
    Array{"Array type?<br/>Is array?"}
    Enum{"Enum type?<br/>String or number?"}
    Match{"Type matches?"}
    Pass["Validation Passes"]
    Error["Throw INVALID_DOCUMENT_PROPERTY"]
    
    Property --> TypeCheck
    TypeCheck --> Geopoint
    Geopoint -->|Yes| Pass
    Geopoint -->|No| Vector
    Vector -->|Yes| Pass
    Vector -->|No| Array
    Array -->|Yes| Pass
    Array -->|No| Enum
    Enum -->|Yes| Pass
    Enum -->|No| Match
    Match -->|Yes| Pass
    Match -->|No| Error
    
    style Error fill:#f9f9f9
```

**Diagram: Property Type Validation Logic**

**Sources:** [packages/orama/src/methods/insert.ts:138-155]()

### Batch Document Insertion

The `insertMultiple()` function efficiently inserts multiple documents using batch processing with configurable batch sizes and optional timeout intervals between batches.

```typescript
function insertMultiple<T extends AnyOrama>(
  orama: T,
  docs: PartialSchemaDeep<TypedDocument<T>>[],
  batchSize?: number,        // Default: 1000
  language?: string,
  skipHooks?: boolean,
  timeout?: number           // Milliseconds between batches
): Promise<string[]> | string[]
```

The batch insertion process:

1. **Batch Division**: Documents are divided into batches of `batchSize` (default 1000) ([packages/orama/src/methods/insert.ts:294,343]())
2. **Sequential Processing**: Each batch is processed sequentially ([packages/orama/src/methods/insert.ts:301-312,351-363]())
3. **AVL Rebalancing**: Each document in a batch is inserted with `avlRebalanceThreshold` set to the batch length to optimize AVL tree rebalancing ([packages/orama/src/methods/insert.ts:306,356]())
4. **Timeout Management**: Optional `timeout` parameter adds delays between batches to prevent blocking ([packages/orama/src/methods/insert.ts:321-327,373-381]())
5. **Hooks**: The `afterInsertMultiple` hook is called once after all documents are inserted ([packages/orama/src/methods/insert.ts:333-335,387-389]())

**Sources:** [packages/orama/src/methods/insert.ts:269-392]()

## Remove Operations

### Single Document Removal

The `remove()` function deletes a document from the database by its ID. It removes the document from the document store, all indexes, and sorting structures.

```mermaid
graph TB
    Start["remove(orama, id, language?, skipHooks?)"]
    AsyncCheck{"Async needed?"}
    GetDoc["documentsStore.get(docs, id)"]
    DocExists{"Document exists?"}
    GetInternal["Get internal ID mapping"]
    BeforeHook["beforeRemove hook"]
    
    LoopStart["For each indexed property"]
    GetValue["Get property value"]
    ValueCheck{"Value defined?"}
    BeforeRemove["index.beforeRemove()"]
    IndexRemove["index.remove()"]
    AfterRemove["index.afterRemove()"]
    
    SortLoop["For each sortable property"]
    SortRemove["sorter.remove()"]
    
    AfterHook["afterRemove hook"]
    DocStoreRemove["documentsStore.remove()"]
    ReturnTrue["Return true"]
    ReturnFalse["Return false"]
    
    Start --> AsyncCheck
    AsyncCheck -->|Yes| AsyncPath["removeAsync()"]
    AsyncCheck -->|No| SyncPath["removeSync()"]
    AsyncPath --> GetDoc
    SyncPath --> GetDoc
    GetDoc --> DocExists
    DocExists -->|No| ReturnFalse
    DocExists -->|Yes| GetInternal
    GetInternal --> BeforeHook
    BeforeHook --> LoopStart
    LoopStart --> GetValue
    GetValue --> ValueCheck
    ValueCheck -->|No| LoopStart
    ValueCheck -->|Yes| BeforeRemove
    BeforeRemove --> IndexRemove
    IndexRemove --> AfterRemove
    AfterRemove --> LoopStart
    LoopStart -->|Done| SortLoop
    SortLoop --> SortRemove
    SortRemove --> SortLoop
    SortLoop -->|Done| AfterHook
    AfterHook --> DocStoreRemove
    DocStoreRemove --> ReturnTrue
    
    style ReturnFalse fill:#f9f9f9
```

**Diagram: Remove Operation Flow**

The removal process:

1. **Document Lookup**: Check if document exists using `documentsStore.get()` ([packages/orama/src/methods/remove.ts:37-40,125-128]())
2. **ID Mapping**: Retrieve internal ID from the ID store ([packages/orama/src/methods/remove.ts:42-44,130-132]())
3. **Before Hook**: Execute `beforeRemove` hook ([packages/orama/src/methods/remove.ts:46-48,134-136]())
4. **Index Removal**: For each indexed property, call `beforeRemove`, `remove`, and `afterRemove` on the index component ([packages/orama/src/methods/remove.ts:50-100,138-170]())
5. **Sorting Removal**: Remove document from all sorting structures ([packages/orama/src/methods/remove.ts:102-110,172-180]())
6. **After Hook**: Execute `afterRemove` hook ([packages/orama/src/methods/remove.ts:112-114,182-184]())
7. **Store Removal**: Remove document from document store ([packages/orama/src/methods/remove.ts:116,186]())

**Sources:** [packages/orama/src/methods/remove.ts:10-189]()

### Batch Document Removal

The `removeMultiple()` function removes multiple documents by their IDs using batch processing.

```typescript
function removeMultiple<T extends AnyOrama>(
  orama: T,
  ids: DocumentID[],
  batchSize?: number,        // Default: 1000
  language?: string,
  skipHooks?: boolean
): Promise<number> | number  // Returns count of successfully removed documents
```

The batch removal process:

1. **Hook Preparation**: If hooks are not skipped, document IDs are collected for hook execution ([packages/orama/src/methods/remove.ts:225-232,283-290]())
2. **Before Hook**: Execute `beforeRemoveMultiple` hook with all IDs ([packages/orama/src/methods/remove.ts:234-236,292-294]())
3. **Batch Processing**: Documents are removed in batches of `batchSize` (default 1000) ([packages/orama/src/methods/remove.ts:238-261,297-311]())
4. **Individual Removal**: Each document is removed using the `remove()` function ([packages/orama/src/methods/remove.ts:248-251,302-305]())
5. **After Hook**: Execute `afterRemoveMultiple` hook ([packages/orama/src/methods/remove.ts:263-265,313-315]())
6. **Return Count**: Returns the number of successfully removed documents ([packages/orama/src/methods/remove.ts:267,317]())

**Sources:** [packages/orama/src/methods/remove.ts:191-318]()

## Update Operations

### Update Implementation Strategy

Update operations in Orama are implemented as a combination of remove and insert operations. This approach ensures that all indexes and data structures are properly updated without complex in-place modification logic.

```mermaid
graph TB
    Start["update(orama, id, doc, language?, skipHooks?)"]
    AsyncCheck{"Async needed?"}
    BeforeHook["beforeUpdate hook"]
    Remove["remove(orama, id)"]
    Insert["insert(orama, doc)"]
    AfterHook["afterUpdate hook"]
    ReturnID["Return new document ID"]
    
    Start --> AsyncCheck
    AsyncCheck -->|Yes| AsyncPath["updateAsync()"]
    AsyncCheck -->|No| SyncPath["updateSync()"]
    AsyncPath --> BeforeHook
    SyncPath --> BeforeHook
    BeforeHook --> Remove
    Remove --> Insert
    Insert --> AfterHook
    AfterHook --> ReturnID
```

**Diagram: Update Operation Flow**

The update process:

1. **Before Hook**: Execute `beforeUpdate` hook with the old document ID ([packages/orama/src/methods/update.ts:37-39,58-60]())
2. **Remove**: Call `remove()` to delete the existing document ([packages/orama/src/methods/update.ts:41,62]())
3. **Insert**: Call `insert()` to add the new document version ([packages/orama/src/methods/update.ts:42,63]())
4. **After Hook**: Execute `afterUpdate` hook with the new document ID ([packages/orama/src/methods/update.ts:44-46,65-67]())

This strategy ensures that:
- All indexes are properly updated
- Document ID may change if the new document has a different ID field
- Schema validation is performed on the new document
- All lifecycle hooks are properly executed

**Sources:** [packages/orama/src/methods/update.ts:8-70]()

### Batch Document Updates

The `updateMultiple()` function updates multiple documents efficiently by performing batch removal followed by batch insertion.

```typescript
function updateMultiple<T extends AnyOrama>(
  orama: T,
  ids: string[],
  docs: PartialSchemaDeep<TypedDocument<T>>[],
  batchSize?: number,
  language?: string,
  skipHooks?: boolean
): Promise<string[]> | string[]
```

The batch update process:

1. **Before Hook**: Execute `beforeUpdateMultiple` hook with old IDs ([packages/orama/src/methods/update.ts:109-111,139-141]())
2. **Schema Validation**: Validate all documents before any removal ([packages/orama/src/methods/update.ts:113-119,143-149]())
3. **Batch Removal**: Call `removeMultiple()` to remove all old documents ([packages/orama/src/methods/update.ts:121,151]())
4. **Batch Insertion**: Call `innerInsertMultiple()` to insert all new documents ([packages/orama/src/methods/update.ts:122,152]())
5. **After Hook**: Execute `afterUpdateMultiple` hook with new IDs ([packages/orama/src/methods/update.ts:124-126,154-156]())

**Sources:** [packages/orama/src/methods/update.ts:72-159]()

## Execution Mode Detection

### Synchronous vs Asynchronous Execution

Orama automatically determines whether to execute operations synchronously or asynchronously by inspecting component methods and lifecycle hooks. This decision is made at runtime for each operation.

```mermaid
graph TB
    Operation["Document Operation Called"]
    Check1{"beforeInsert/Remove/Update<br/>is async?"}
    Check2{"afterInsert/Remove/Update<br/>is async?"}
    Check3{"index.beforeInsert/Remove<br/>is async?"}
    Check4{"index.insert/remove<br/>is async?"}
    Check5{"index.afterInsert/Remove<br/>is async?"}
    Check6{"Multiple operation hooks<br/>are async?"}
    
    AsyncExec["Execute Async Version<br/>(innerInsertAsync, removeAsync, etc.)"]
    SyncExec["Execute Sync Version<br/>(innerInsertSync, removeSync, etc.)"]
    
    Operation --> Check1
    Check1 -->|Yes| AsyncExec
    Check1 -->|No| Check2
    Check2 -->|Yes| AsyncExec
    Check2 -->|No| Check3
    Check3 -->|Yes| AsyncExec
    Check3 -->|No| Check4
    Check4 -->|Yes| AsyncExec
    Check4 -->|No| Check5
    Check5 -->|Yes| AsyncExec
    Check5 -->|No| Check6
    Check6 -->|Yes| AsyncExec
    Check6 -->|No| SyncExec
    
    style AsyncExec fill:#f9f9f9
    style SyncExec fill:#f9f9f9
```

**Diagram: Async/Sync Execution Decision Tree**

The `isAsyncFunction()` utility determines if a function or array of functions contains any async functions:

```javascript
function isAsyncFunction(func: any): boolean {
  if (Array.isArray(func)) {
    return func.some((item) => isAsyncFunction(item))
  }
  return func?.constructor?.name === 'AsyncFunction'
}
```

This detection allows plugins to introduce asynchronous behavior (e.g., for generating embeddings or making API calls) without changing the public API. The operation functions return either the direct result (synchronous) or a Promise (asynchronous).

**Sources:** [packages/orama/src/utils.ts:342-356](), [packages/orama/src/methods/insert.ts:25-36](), [packages/orama/src/methods/remove.ts:16-26](), [packages/orama/src/methods/update.ts:15-28]()

## Lifecycle Hooks

### Hook Execution Order

Document operations trigger lifecycle hooks at specific points in the execution flow. These hooks allow plugins to observe or modify behavior during document operations.

| Hook Name | Timing | Parameters | Used In |
|-----------|--------|------------|---------|
| `beforeInsert` | Before document is stored | `(orama, id, doc)` | `insert()` |
| `afterInsert` | After document is fully indexed | `(orama, id, doc)` | `insert()` |
| `afterInsertMultiple` | After all documents are inserted | `(orama, docs)` | `insertMultiple()` |
| `beforeRemove` | Before document removal begins | `(orama, id)` | `remove()` |
| `afterRemove` | After document is fully removed | `(orama, id)` | `remove()` |
| `beforeRemoveMultiple` | Before batch removal | `(orama, ids)` | `removeMultiple()` |
| `afterRemoveMultiple` | After batch removal | `(orama, ids)` | `removeMultiple()` |
| `beforeUpdate` | Before update begins | `(orama, id)` | `update()` |
| `afterUpdate` | After update completes | `(orama, newId)` | `update()` |
| `beforeUpdateMultiple` | Before batch update | `(orama, ids)` | `updateMultiple()` |
| `afterUpdateMultiple` | After batch update | `(orama, newIds)` | `updateMultiple()` |

**Sources:** [packages/orama/src/methods/insert.ts:58-60,83-85,333-335](), [packages/orama/src/methods/remove.ts:46-48,112-114,234-236,263-265](), [packages/orama/src/methods/update.ts:37-39,44-46,109-111,124-126]()

### Hook Execution Functions

Hooks are executed using utility functions from the hooks component:

- `runSingleHook(hook, orama, ...args)` - Executes a single hook or array of hooks for individual operations ([packages/orama/src/components/hooks.ts]())
- `runMultipleHook(hook, orama, ...args)` - Executes hooks for batch operations ([packages/orama/src/components/hooks.ts]())

These functions handle both synchronous and asynchronous hooks automatically, executing them in registration order.

**Sources:** [packages/orama/src/methods/insert.ts:4](), [packages/orama/src/methods/remove.ts:2]()

### Component-Level Hooks

In addition to Orama-level hooks, index components may define their own hooks:

- `index.beforeInsert` - Called before indexing each property ([packages/orama/src/methods/insert.ts:173-182,239]())
- `index.insert` - Performs the actual indexing ([packages/orama/src/methods/insert.ts:184-196,240-252]())
- `index.afterInsert` - Called after indexing each property ([packages/orama/src/methods/insert.ts:197-206,253]())
- `index.beforeRemove` - Called before removing from index ([packages/orama/src/methods/remove.ts:62-71,150]())
- `index.remove` - Performs the actual removal ([packages/orama/src/methods/remove.ts:73-88,152-167]())
- `index.afterRemove` - Called after removal ([packages/orama/src/methods/remove.ts:90-99,169]())

These component-level hooks enable plugins that replace components (e.g., `@orama/plugin-qps`) to inject custom behavior during indexing.

**Sources:** [packages/orama/src/methods/insert.ts:157-207](), [packages/orama/src/methods/remove.ts:50-100]()

## Batch Processing Configuration

### Batch Size Optimization

The `batchSize` parameter controls how many documents are processed in each batch for `insertMultiple()`, `removeMultiple()`, and `updateMultiple()` operations. The default batch size is 1000 documents.

**Considerations for batch size:**

- **Smaller batches (100-500)**: Better for preventing UI blocking in browser environments
- **Default (1000)**: Balanced for most use cases
- **Larger batches (5000+)**: Higher throughput in Node.js environments, but may cause blocking

**Sources:** [packages/orama/src/methods/insert.ts:294,343](), [packages/orama/src/methods/remove.ts:221,279]()

### Timeout Configuration

The `timeout` parameter in `insertMultiple()` adds delays between batches to prevent long-running operations from blocking the event loop. The timeout specifies milliseconds to wait between batches.

The timeout mechanism:

1. **Async Mode**: Uses `sleep()` function with `SharedArrayBuffer` and `Atomics.wait()` for true blocking ([packages/orama/src/utils.ts:321-327]())
2. **Sync Mode**: Busy-waits by checking elapsed time ([packages/orama/src/methods/insert.ts:373-381]())

**Sources:** [packages/orama/src/methods/insert.ts:297,321-327,373-381](), [packages/orama/src/utils.ts:458-483]()

### AVL Tree Rebalancing Threshold

When inserting documents in batches, each document is inserted with an `InsertOptions` object containing `avlRebalanceThreshold` set to the batch length. This optimizes AVL tree rebalancing by deferring rebalancing operations until the entire batch is inserted.

```typescript
const options = { avlRebalanceThreshold: batch.length }
const id = await insert(orama, doc, language, skipHooks, options)
```

This optimization reduces the number of tree rotations during batch operations, significantly improving insertion performance for numeric and sorted properties.

**Sources:** [packages/orama/src/methods/insert.ts:306,356]()

## Error Handling

### Document Operation Errors

Document operations can throw several types of errors:

| Error Code | Cause | Thrown By |
|------------|-------|-----------|
| `SCHEMA_VALIDATION_FAILURE` | Document doesn't match schema | `insert()`, `updateMultiple()` |
| `DOCUMENT_ID_MUST_BE_STRING` | Document ID is not a string | `insert()` |
| `DOCUMENT_ALREADY_EXISTS` | A document with the same ID already exists | `insert()` |
| `DOCUMENT_DOES_NOT_EXIST` | Document not found during removal/update | `remove()` |
| `INVALID_DOCUMENT_PROPERTY` | Property type doesn't match schema | `insert()` |

Example error handling:

```javascript
try {
  const id = await insert(db, { title: 123 }) // Invalid: title should be string
} catch (error) {
  if (error.code === 'INVALID_DOCUMENT_PROPERTY') {
    console.error('Property type mismatch:', error.message)
  }
}
```

**Sources:** [packages/orama/src/errors.ts:16-24](), [packages/orama/src/methods/insert.ts:20-23,52-54,62-64,138-155]()

## Language Parameter

### Multi-Language Document Processing

All document operations accept an optional `language` parameter that specifies the language for text analysis during indexing. This parameter affects:

- **Tokenization**: How text is split into tokens
- **Stemming**: How words are reduced to root forms
- **Stopword Removal**: Which common words are filtered

The language parameter is passed through to:
- `tokenizer` component during indexing ([packages/orama/src/methods/insert.ts:179,192,204]())
- `index.beforeInsert`, `index.insert`, and `index.afterInsert` methods
- `index.beforeRemove`, `index.remove`, and `index.afterRemove` methods

If not specified, the default language configured during database creation is used. For more information on language support, see [Tokenization](#4.1), [Stemming](#4.2), and [CJK Language Support](#4.4).

**Sources:** [packages/orama/src/methods/insert.ts:16,45,93,179,192,204](), [packages/orama/src/methods/remove.ts:13,31,121]()

## Performance Characteristics

### Operation Complexity

The time complexity of document operations depends on several factors:

**Insert Operations:**
- **Document Storage**: O(1) - Hash map insertion
- **Property Indexing**: Varies by data type:
  - String properties: O(k) where k is string length (RadixTree insertion)
  - Numeric properties: O(log n) where n is document count (AVL tree insertion)
  - Vector properties: O(log n) for HNSW insertion plus O(d) for dimension d
  - Enum properties: O(1) (hash map insertion)
- **Total**: O(p × c) where p is number of properties and c is per-property cost

**Remove Operations:**
- Similar to insert, but retrieves document first: O(1) lookup + removal costs per structure

**Update Operations:**
- Effectively O(remove) + O(insert) since implemented as remove + insert

**Batch Operations:**
- Amortized complexity improved by batching:
  - AVL rebalancing is deferred using `avlRebalanceThreshold`
  - Batch hooks are called once instead of per-document

**Sources:** [packages/orama/src/methods/insert.ts:157-267](), [packages/orama/src/methods/remove.ts:50-110]()

---

Sources: [packages/orama/src/methods/insert.ts](), [packages/orama/src/methods/remove.ts](), [packages/orama/src/methods/update.ts](), [packages/orama/src/utils.ts](), [packages/orama/src/errors.ts](), [packages/orama/src/components/hooks.ts](), [packages/orama/src/components/internal-document-id-store.ts]()

---

# Page: Full-Text Search

# Full-Text Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/components/levenshtein.ts](packages/orama/src/components/levenshtein.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/dataset.test.ts](packages/orama/tests/dataset.test.ts)
- [packages/orama/tests/insert.test.ts](packages/orama/tests/insert.test.ts)
- [packages/orama/tests/issue-866.test.ts](packages/orama/tests/issue-866.test.ts)
- [packages/orama/tests/levenshtein.test.ts](packages/orama/tests/levenshtein.test.ts)
- [packages/orama/tests/search.test.ts](packages/orama/tests/search.test.ts)
- [packages/orama/tests/snapshots/events.json](packages/orama/tests/snapshots/events.json)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [scripts/version.mjs](scripts/version.mjs)

</details>



Full-text search is Orama's primary search mode, designed for traditional keyword-based searching with relevance scoring. This document covers the implementation, algorithms, and configuration options for full-text search operations.

For vector-based semantic search, see [Vector Search](#2.5). For combining full-text and vector search, see [Hybrid Search](#2.6). For database creation and schema configuration, see [Database Creation](#2.1).

## Overview

Full-text search operates on string properties defined in the schema, using tokenization to break text into searchable terms and BM25 scoring to rank results by relevance. This mode is activated by default or explicitly with `mode: 'fulltext'`.

**Search Execution**

```typescript
const results = await search(db, {
  term: 'quick brown fox',
  properties: ['title', 'description'],
  limit: 10
})
```

The search function is defined in [packages/orama/src/methods/search.ts:21-41]() and routes to `fullTextSearch()` for full-text operations at [packages/orama/src/methods/search-fulltext.ts:157-252]().

**Sources**: packages/orama/src/methods/search.ts, packages/orama/src/methods/search-fulltext.ts, packages/orama/src/types.ts:293-503

## Search Pipeline Architecture

```mermaid
graph TB
    Input["search(orama, params)"]
    
    subgraph "Query Processing"
        BeforeHooks["runBeforeSearch()<br/>packages/orama/src/components/hooks.ts"]
        ValidateProps["Property Validation<br/>innerFullTextSearch:35-55"]
        Tokenize["tokenizer.tokenize()<br/>Break term into tokens"]
    end
    
    subgraph "Index Operations"
        WhereFilter["searchByWhereClause()<br/>packages/orama/src/components/index.ts:594-771"]
        RadixSearch["RadixTree.find()<br/>packages/orama/src/trees/radix.ts:240-303"]
        ExactFilter["Exact Match Filter<br/>search-fulltext.ts:92-115"]
    end
    
    subgraph "Scoring"
        BM25Score["calculateResultScores()<br/>BM25 algorithm<br/>packages/orama/src/components/index.ts:408-455"]
        ThresholdFilter["Threshold Filtering<br/>search-fulltext.ts:69-86"]
        BoostApply["Field Boost Application<br/>boost parameter"]
    end
    
    subgraph "Post-Processing"
        Sorting["Sort by score or custom<br/>sortTokenScorePredicate"]
        Pinning["applyPinningRules()<br/>Promotional overrides"]
        Pagination["fetchDocuments()<br/>offset/limit application"]
        Facets["getFacets()<br/>Aggregations"]
    end
    
    Output["Results<ResultDocument>"]
    
    Input --> BeforeHooks
    BeforeHooks --> ValidateProps
    ValidateProps --> Tokenize
    ValidateProps --> WhereFilter
    Tokenize --> RadixSearch
    WhereFilter --> RadixSearch
    RadixSearch --> ExactFilter
    ExactFilter --> BM25Score
    BM25Score --> ThresholdFilter
    ThresholdFilter --> BoostApply
    BoostApply --> Sorting
    Sorting --> Pinning
    Pinning --> Pagination
    Pagination --> Facets
    Facets --> Output
```

**Pipeline Stages**

1. **Query Processing**: Validates properties exist in the schema, tokenizes the search term, and executes WHERE filters
2. **Index Operations**: Searches the RadixTree for matching tokens, optionally filters for exact case-sensitive matches
3. **Scoring**: Applies BM25 relevance scoring, threshold filtering, and field boosting
4. **Post-Processing**: Sorts results, applies pinning rules, paginates, and calculates facets

**Sources**: packages/orama/src/methods/search-fulltext.ts, packages/orama/src/components/index.ts:457-592, packages/orama/src/methods/search.ts:43-99

## Core Components and Data Flow

```mermaid
graph TB
    subgraph "SearchParamsFullText"
        Term["term: string<br/>Search query"]
        Properties["properties: string[]<br/>Fields to search"]
        Exact["exact: boolean<br/>Case-sensitive matching"]
        Tolerance["tolerance: number<br/>Levenshtein distance"]
        Boost["boost: Record<string, number><br/>Field weights"]
        Relevance["relevance: BM25Params<br/>k, b, d parameters"]
        Threshold["threshold: number<br/>0-1 range"]
        Where["where: WhereCondition<br/>Filters"]
    end
    
    subgraph "Index Component"
        IndexStruct["Index<br/>packages/orama/src/components/index.ts:67-77"]
        RadixIndex["indexes[prop]: RadixTree<br/>String property index"]
        FreqMap["frequencies[prop][docID][token]<br/>Term frequency"]
        TokenOcc["tokenOccurrences[prop][token]<br/>Document count"]
        AvgLen["avgFieldLength[prop]<br/>Average token count"]
    end
    
    subgraph "Tokenizer"
        TokenizerFunc["tokenizer.tokenize(text)<br/>packages/orama/src/components/tokenizer/index.ts"]
        Stemming["Optional stemming<br/>@orama/stemmers"]
        Stopwords["Optional stopword removal<br/>@orama/stopwords"]
    end
    
    subgraph "Search Algorithm"
        SearchFunc["index.search()<br/>packages/orama/src/components/index.ts:457-592"]
        FindTokens["RadixTree.find()<br/>Get matching documents"]
        CalcScores["calculateResultScores()<br/>BM25 scoring"]
    end
    
    Term --> TokenizerFunc
    TokenizerFunc --> Stemming
    Stemming --> Stopwords
    Stopwords --> SearchFunc
    
    Properties --> SearchFunc
    Exact --> FindTokens
    Tolerance --> FindTokens
    Boost --> CalcScores
    Relevance --> CalcScores
    Where --> IndexStruct
    
    SearchFunc --> RadixIndex
    RadixIndex --> FindTokens
    FindTokens --> CalcScores
    
    CalcScores --> FreqMap
    CalcScores --> TokenOcc
    CalcScores --> AvgLen
```

**Component Responsibilities**

| Component | Purpose | Location |
|-----------|---------|----------|
| `Index` | Stores RadixTree indexes, BM25 statistics (frequencies, token occurrences, field lengths) | [packages/orama/src/components/index.ts:67-77]() |
| `RadixTree` | Compressed trie for prefix/fuzzy string matching | [packages/orama/src/trees/radix.ts:425-444]() |
| `Tokenizer` | Breaks text into searchable tokens with optional stemming/stopword removal | [packages/orama/src/components/tokenizer/index.ts]() |
| `BM25` | Scores documents using term frequency-inverse document frequency | [packages/orama/src/components/algorithms.ts:116-126]() |

**Sources**: packages/orama/src/components/index.ts:67-77, packages/orama/src/types.ts:293-503, packages/orama/src/trees/radix.ts

## Search Parameters

The `SearchParamsFullText` interface defines all configuration options for full-text search operations.

**Parameter Reference**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `term` | `string` | - | Search query to match against indexed properties |
| `mode` | `'fulltext'` | `'fulltext'` | Explicitly sets full-text search mode |
| `properties` | `string[] \| '*'` | `'*'` | Properties to search; `'*'` searches all string properties |
| `exact` | `boolean` | `false` | Enables case-sensitive exact matching of terms |
| `tolerance` | `number` | `0` | Maximum Levenshtein distance for fuzzy matching |
| `limit` | `number` | `10` | Maximum results to return |
| `offset` | `number` | `0` | Number of results to skip (pagination) |
| `boost` | `Record<string, number>` | `{}` | Score multipliers per property |
| `relevance` | `BM25Params` | `{k:1.2, b:0.75, d:0.5}` | BM25 tuning parameters |
| `threshold` | `number` | `1` | Result filtering: `0` = all keywords required, `1` = any keyword |
| `where` | `WhereCondition` | - | Boolean filters for narrowing results |
| `sortBy` | `SorterParams \| Function` | - | Custom sorting by property or function |
| `facets` | `FacetsParams` | - | Aggregation configuration (see [Facets and Grouping](#2.7)) |
| `groupBy` | `GroupByParams` | - | Result grouping configuration (see [Facets and Grouping](#2.7)) |
| `distinctOn` | `string` | - | Property for deduplication |
| `preflight` | `boolean` | `false` | Returns only count/facets without documents |
| `includeVectors` | `boolean` | `false` | Includes vector properties in results |

**Example Usage**

```typescript
const results = await search(db, {
  term: 'machine learning',
  properties: ['title', 'abstract', 'keywords'],
  exact: false,
  tolerance: 1,
  limit: 20,
  offset: 0,
  boost: {
    title: 2.5,
    keywords: 1.5
  },
  relevance: {
    k: 1.2,
    b: 0.75,
    d: 0.5
  },
  threshold: 0.8,
  where: {
    year: { gte: 2020 }
  }
})
```

**Sources**: packages/orama/src/types.ts:293-503, packages/orama/src/methods/search-fulltext.ts:157-252

## BM25 Scoring Algorithm

Orama uses the BM25 (Best Match 25) algorithm to rank documents by relevance. BM25 is a probabilistic relevance function that considers term frequency, inverse document frequency, and document length normalization.

**BM25 Formula**

```mermaid
graph LR
    subgraph "BM25 Components"
        TF["tf<br/>Term Frequency<br/>frequencies[prop][docID][token]"]
        IDF["idf<br/>Inverse Document Frequency<br/>log(1 + (N - n + 0.5) / (n + 0.5))"]
        DL["fieldLength<br/>Document length<br/>fieldLengths[prop][docID]"]
        AVGDL["avgFieldLength<br/>Average document length<br/>avgFieldLength[prop]"]
    end
    
    subgraph "BM25 Parameters"
        K["k (default: 1.2)<br/>Term frequency saturation"]
        B["b (default: 0.75)<br/>Length normalization"]
        D["d (default: 0.5)<br/>Frequency normalization"]
    end
    
    Formula["BM25 = idf × (d + tf × (k + 1)) / (tf + k × (1 - b + b × DL / AVGDL))"]
    
    TF --> Formula
    IDF --> Formula
    DL --> Formula
    AVGDL --> Formula
    K --> Formula
    B --> Formula
    D --> Formula
```

**Implementation**

The BM25 function is defined at [packages/orama/src/components/algorithms.ts:116-126]():

```typescript
export function BM25(
  tf: number,                    // Term frequency in document
  matchingCount: number,         // Documents containing term
  docsCount: number,             // Total documents in index
  fieldLength: number,           // Length of field in document
  averageFieldLength: number,    // Average field length across all docs
  { k, b, d }: Required<BM25Params>
) {
  const idf = Math.log(1 + (docsCount - matchingCount + 0.5) / (matchingCount + 0.5))
  return (idf * (d + tf * (k + 1))) / (tf + k * (1 - b + (b * fieldLength) / averageFieldLength))
}
```

**Parameter Tuning**

| Parameter | Range | Effect | When to Adjust |
|-----------|-------|--------|----------------|
| `k` | `1.2 - 2.0` | Higher values increase importance of term frequency | Increase for keyword-heavy content (e.g., product descriptions) |
| `b` | `0.0 - 1.0` | Higher values increase length normalization penalty | Increase when document length varies widely; decrease for uniform documents |
| `d` | `0.0 - 1.0` | Higher values boost base relevance | Increase to reduce sensitivity to rare terms |

**Score Calculation Process**

Score calculation occurs in [packages/orama/src/components/index.ts:408-455]():

1. For each token in the search query:
   - Retrieve term frequency (`tf`) from `frequencies[prop][docID][token]`
   - Count documents containing the token from `tokenOccurrences[prop][token]`
   - Get field length from `fieldLengths[prop][docID]`
   - Get average field length from `avgFieldLength[prop]`
   - Calculate BM25 score
   - Multiply by field boost if configured
   - Accumulate scores for each document

**Sources**: packages/orama/src/components/algorithms.ts:116-126, packages/orama/src/components/index.ts:408-455, packages/orama/src/types.ts:141-145

## Threshold Parameter

The `threshold` parameter controls result filtering based on keyword matching completeness. It operates on a scale from `0` (strict) to `1` (permissive).

**Threshold Behavior**

| Threshold | Behavior | Use Case |
|-----------|----------|----------|
| `0` | Returns only documents where ALL query tokens match in at least one property | Precise searches requiring all terms |
| `0.1 - 0.9` | Returns all exact matches + percentage of partial matches | Balanced relevance/recall |
| `1` | Returns documents matching ANY query token | Maximum recall, exploratory searches |

**Implementation Logic**

The threshold logic is implemented in [packages/orama/src/components/index.ts:533-591]():

```mermaid
graph TD
    Start["Results with scores"]
    CheckThreshold{"threshold value?"}
    
    subgraph "Threshold = 1"
        ReturnAll["Return all results<br/>sorted by score"]
    end
    
    subgraph "Threshold = 0"
        CheckTokens{"All tokens<br/>found?"}
        CheckFullMatch{"Any property has<br/>all keywords?"}
        ReturnFull["Return documents<br/>with full matches"]
        ReturnEmpty["Return empty array"]
    end
    
    subgraph "0 < Threshold < 1"
        IdentifyFull["Identify full match<br/>documents"]
        CalcPartial["Calculate additional<br/>partial matches:<br/>Math.ceil(remaining × threshold)"]
        MergeResults["Return full matches +<br/>partial matches"]
    end
    
    Start --> CheckThreshold
    CheckThreshold -->|"= 1"| ReturnAll
    CheckThreshold -->|"= 0"| CheckTokens
    CheckThreshold -->|"0 < t < 1"| IdentifyFull
    
    CheckTokens -->|"No"| ReturnEmpty
    CheckTokens -->|"Yes"| CheckFullMatch
    CheckFullMatch -->|"No"| ReturnEmpty
    CheckFullMatch -->|"Yes"| ReturnFull
    
    IdentifyFull --> CalcPartial
    CalcPartial --> MergeResults
```

**Example Scenarios**

Given a search for `"red t-shirt slim fit"` with 4 tokens:

```typescript
// Threshold = 0: Only documents with all 4 terms in at least one property
const strict = await search(db, {
  term: 'red t-shirt slim fit',
  threshold: 0
})
// Result: Only exact matches

// Threshold = 0.5: All exact matches + 50% of partial matches
const balanced = await search(db, {
  term: 'red t-shirt slim fit', 
  threshold: 0.5
})
// Result: Exact matches + top 50% of documents with 3/4 terms

// Threshold = 1: Any document with at least one matching term
const permissive = await search(db, {
  term: 'red t-shirt slim fit',
  threshold: 1
})
// Result: All documents with any of the 4 terms
```

**Property-Level Matching**

The threshold logic checks if all keywords appear in **at least one property**, not across multiple properties. A document with 2 keywords in `title` and 2 in `description` does not satisfy `threshold: 0` unless one property contains all 4 keywords.

This behavior is implemented by tracking matches per property in [packages/orama/src/components/index.ts:439-443]():

```typescript
const propertyMatches = keywordMatchesMap.get(internalId)!
propertyMatches.set(prop, (propertyMatches.get(prop) || 0) + 1)
```

And filtering at [packages/orama/src/components/index.ts:563-581]():

```typescript
const fullMatches = results.filter(([id]) => {
  const propertyMatches = keywordMatchesMap.get(id)
  if (!propertyMatches) return false
  
  // Check if any property has all keywords
  return Array.from(propertyMatches.values()).some((matches) => matches === keywordsCount)
})
```

**Sources**: packages/orama/src/components/index.ts:533-591, packages/orama/tests/threshold.test.ts, packages/orama/src/types.ts:448-470

## Fuzzy Matching with Tolerance

The `tolerance` parameter enables approximate string matching using bounded Levenshtein distance, allowing searches to match misspelled or variant terms.

**Levenshtein Distance**

Levenshtein distance measures the minimum number of single-character edits (insertions, deletions, substitutions) required to transform one string into another. Orama uses a bounded implementation that terminates early when distance exceeds tolerance.

**Tolerance Configuration**

| Tolerance | Max Edits | Example Matches for "hello" |
|-----------|-----------|------------------------------|
| `0` | None | `hello` (exact only) |
| `1` | 1 edit | `helo`, `hallo`, `hellos` |
| `2` | 2 edits | `helo`, `hllo`, `heelo`, `helllo` |
| `3+` | 3+ edits | `hlo`, `helo`, `hallo`, `heloo` |

**Implementation**

The bounded Levenshtein algorithm is implemented in [packages/orama/src/components/levenshtein.ts:10-73]():

```typescript
function _boundedLevenshtein(term: string, word: string, tolerance: number): number {
  if (tolerance < 0) return -1
  if (term === word) return 0
  
  // Early termination for prefix matches
  if (word.startsWith(term)) return 0
  if (term.startsWith(word)) {
    const diff = Math.abs(term.length - word.length)
    return diff <= tolerance ? diff : -1
  }
  
  // Early termination if length difference exceeds tolerance
  const diff = Math.abs(term.length - word.length)
  if (diff > tolerance) return -1
  
  // Standard dynamic programming matrix with row-wise early termination
  // Returns distance if ≤ tolerance, otherwise -1
}
```

**RadixTree Integration**

The RadixTree uses tolerance during search in [packages/orama/src/trees/radix.ts:174-238]():

```mermaid
graph TB
    FindCall["RadixTree.find({term, exact, tolerance})"]
    
    subgraph "Tolerance Search"
        Stack["Maintain search stack:<br/>[node, index, remaining_tolerance]"]
        
        subgraph "Operations per Node"
            Exact["Match: tolerance unchanged"]
            Delete["Delete: tolerance - 1,<br/>index + 1"]
            Insert["Insert: tolerance - 1,<br/>index unchanged"]
            Substitute["Substitute: tolerance - 1,<br/>index + 1"]
        end
        
        CheckDistance["syncBoundedLevenshtein()<br/>Final validation"]
    end
    
    Results["FindResult:<br/>Record<string, InternalDocumentID[]>"]
    
    FindCall --> Stack
    Stack --> Exact
    Stack --> Delete
    Stack --> Insert
    Stack --> Substitute
    
    Exact --> CheckDistance
    Delete --> CheckDistance
    Insert --> CheckDistance
    Substitute --> CheckDistance
    
    CheckDistance --> Results
```

The search explores the tree with a tolerance budget, trying all possible edit operations (match, delete, insert, substitute) at each step. When reaching terminal nodes, it validates the final Levenshtein distance.

**Example Usage**

```typescript
const db = await create({
  schema: {
    name: 'string'
  }
})

await insert(db, { name: 'Christopher' })
await insert(db, { name: 'Christina' })
await insert(db, { name: 'Chris' })

// Exact match only
const exact = await search(db, {
  term: 'Chris',
  tolerance: 0
})
// Matches: Chris

// Tolerance 1: up to 1 edit
const fuzzy1 = await search(db, {
  term: 'Chris',
  tolerance: 1
})
// Matches: Chris, Chirs (if existed)

// Tolerance 3: up to 3 edits
const fuzzy3 = await search(db, {
  term: 'Chris',
  tolerance: 3
})
// Matches: Chris, Christina (6 chars difference but prefix match = 0 distance)
```

**Performance Considerations**

Higher tolerance values exponentially increase search time as the algorithm explores more tree paths. For production use:
- Keep tolerance ≤ 2 for typical datasets
- Use tolerance 0 (exact/prefix) for large indexes
- Consider using `exact: true` instead of tolerance for case-sensitive matching

**Sources**: packages/orama/src/components/levenshtein.ts:10-96, packages/orama/src/trees/radix.ts:174-238, packages/orama/tests/levenshtein.test.ts

## Field Boosting

Field boosting multiplies BM25 scores for specific properties, allowing prioritization of matches in certain fields (e.g., title over content).

**Boost Configuration**

```typescript
const results = await search(db, {
  term: 'search query',
  properties: ['title', 'description', 'tags'],
  boost: {
    title: 3.0,        // 3x weight
    tags: 1.5,         // 1.5x weight
    description: 1.0   // default weight
  }
})
```

**Boost Application**

Boost multipliers are applied during BM25 calculation in [packages/orama/src/components/index.ts:447-453]():

```typescript
const boostPerProperty = boost[prop] ?? 1
if (boostPerProperty <= 0) {
  throw createError('INVALID_BOOST_VALUE', boostPerProperty)
}

const bm25 = BM25(tf, termOccurrences, docsCount, fieldLengths[internalId]!, avgFieldLength, bm25Relevance)

if (resultsMap.has(internalId)) {
  resultsMap.set(internalId, resultsMap.get(internalId)! + bm25 * boostPerProperty)
} else {
  resultsMap.set(internalId, bm25 * boostPerProperty)
}
```

**Boost Values**

| Boost | Effect | Use Case |
|-------|--------|----------|
| `< 1.0` | De-prioritize property | Reduce weight of noisy fields |
| `1.0` | Default weight | No adjustment |
| `> 1.0` | Prioritize property | Emphasize important fields |
| `0` | Error | Invalid value |

**Score Accumulation**

When a document matches terms in multiple properties, scores from each property are summed after applying their respective boosts:

```
Total Score = (BM25_title × boost_title) + (BM25_description × boost_description) + ...
```

This means a document with strong title match and weak description match may still score higher than a document with moderate matches in both fields, depending on boost configuration.

**Sources**: packages/orama/src/components/index.ts:408-455, packages/orama/src/types.ts:356-375

## Exact Match Mode

The `exact` parameter enables case-sensitive, complete-word matching. When enabled, two filters are applied:

1. **Index-level filtering**: Only exact token matches are retrieved from the RadixTree
2. **Post-processing filtering**: Results are verified to contain the exact search terms as complete words in the original text

**Implementation Stages**

```mermaid
graph TB
    ExactParam["exact: true parameter"]
    
    subgraph "Stage 1: Index Filtering"
        RadixExact["RadixTree.find({term, exact: true})<br/>packages/orama/src/trees/radix.ts:240-303"]
        NoPrefix["Disables prefix matching"]
        CaseSensitive["Case-preserved in index"]
    end
    
    subgraph "Stage 2: Post-Processing"
        VerifyExact["Exact term verification<br/>search-fulltext.ts:92-115"]
        WordBoundary["Word boundary check:<br/>/\\b term \\b/"]
        AllTerms["All search terms required"]
    end
    
    Results["Filtered results"]
    
    ExactParam --> RadixExact
    RadixExact --> NoPrefix
    NoPrefix --> CaseSensitive
    CaseSensitive --> VerifyExact
    VerifyExact --> WordBoundary
    WordBoundary --> AllTerms
    AllTerms --> Results
```

**Index-Level Filtering**

In the RadixTree, `exact: true` disables prefix matching at [packages/orama/src/trees/radix.ts:274-277]():

```typescript
if (exact) {
  // Exact match required but term doesn't end at a node
  return {}
}
```

**Post-Processing Filter**

After index lookup, an additional verification ensures terms appear as complete words in the original document at [packages/orama/src/methods/search-fulltext.ts:92-115]():

```typescript
if (params.exact && term) {
  const searchTerms = term.trim().split(/\s+/)
  uniqueDocsIDs = uniqueDocsIDs.filter(([docId]) => {
    const doc = orama.documentsStore.get(orama.data.docs, docId)
    if (!doc) return false
    
    for (const prop of propertiesToSearch) {
      const propValue = getPropValue(doc, prop)
      if (typeof propValue === 'string') {
        const hasAllTerms = searchTerms.every((searchTerm) => {
          // Word boundary check: \b term \b
          const regex = new RegExp(`\\b${escapeRegex(searchTerm)}\\b`)
          return regex.test(propValue)
        })
        if (hasAllTerms) {
          return true
        }
      }
    }
    return false
  })
}
```

**Behavior Examples**

| Search Term | Document Content | `exact: false` | `exact: true` |
|-------------|------------------|----------------|---------------|
| `"app"` | `"apple"` | ✓ Match | ✗ No match |
| `"app"` | `"the app"` | ✓ Match | ✓ Match |
| `"Test"` | `"test"` | ✓ Match | ✗ No match (case) |
| `"test"` | `"test"` | ✓ Match | ✓ Match |
| `"test"` | `"testing"` | ✓ Match | ✗ No match |

**Interaction with Other Parameters**

- **`tolerance`**: When `exact: true`, tolerance is ignored for the post-processing filter but still affects index lookup
- **`threshold`**: Applies after exact filtering; `threshold: 0` with `exact: true` requires all exact terms

**Sources**: packages/orama/src/methods/search-fulltext.ts:92-115, packages/orama/src/trees/radix.ts:240-303, packages/orama/tests/issue-866.test.ts

## WHERE Clause Filtering

WHERE clauses enable boolean filtering on any indexed property, executed before BM25 scoring to reduce the working set.

**Filter Execution**

The `searchByWhereClause()` function in [packages/orama/src/components/index.ts:594-771]() processes filters and returns a set of matching document IDs. This set is passed to the search function to constrain BM25 calculations.

**Supported Operations**

```mermaid
graph TB
    subgraph "String Filters"
        StrEq["Equality: 'value'<br/>Array: ['val1', 'val2']"]
        StrRadix["RadixTree.find({term, exact: true})"]
    end
    
    subgraph "Number Filters"
        NumOps["gt, gte, lt, lte, eq, between"]
        NumAVL["AVLTree range operations<br/>greaterThan(), lessThan()"]
    end
    
    subgraph "Enum Filters"
        EnumOps["eq, in, nin<br/>containsAll, containsAny (arrays)"]
        EnumFlat["FlatTree.filter()"]
    end
    
    subgraph "Boolean Filters"
        BoolVal["true / false"]
        BoolNode["BoolNode.true / .false sets"]
    end
    
    subgraph "Geospatial Filters"
        GeoRadius["radius: {coordinates, value, unit}"]
        GeoPolygon["polygon: {coordinates}"]
        GeoBKD["BKDTree.searchByRadius()<br/>BKDTree.searchByPolygon()"]
    end
    
    subgraph "Logical Operators"
        And["and: [condition1, condition2]<br/>Set intersection"]
        Or["or: [condition1, condition2]<br/>Set union"]
        Not["not: condition<br/>Set difference"]
    end
```

**Logical Operators**

Logical operators are processed recursively at [packages/orama/src/components/index.ts:600-635]():

```typescript
// AND: intersection of all condition results
if ('and' in filters && filters.and && Array.isArray(filters.and)) {
  const results = andFilters.map((filter) => searchByWhereClause(index, tokenizer, filter, language))
  return setIntersection(...results)
}

// OR: union of all condition results
if ('or' in filters && filters.or && Array.isArray(filters.or)) {
  const results = orFilters.map((filter) => searchByWhereClause(index, tokenizer, filter, language))
  return results.reduce((acc, set) => setUnion(acc, set), new Set<InternalDocumentID>())
}

// NOT: difference from all documents
if ('not' in filters && filters.not) {
  const allDocs = new Set<InternalDocumentID>(/* all doc IDs */)
  const notResult = searchByWhereClause(index, tokenizer, notFilter, language)
  return setDifference(allDocs, notResult)
}
```

**Filter Examples**

**Number range:**
```typescript
where: {
  price: { 
    gte: 100,
    lte: 500
  }
}
```

**Multiple conditions with AND:**
```typescript
where: {
  and: [
    { category: 'electronics' },
    { price: { lt: 1000 } },
    { inStock: true }
  ]
}
```

**Enum array matching:**
```typescript
where: {
  tags: {
    containsAll: ['featured', 'new']  // Must have both tags
  }
}
```

**Geospatial radius:**
```typescript
where: {
  location: {
    radius: {
      coordinates: { lat: 45.4642, lon: 9.1900 },
      value: 5,
      unit: 'km'
    }
  }
}
```

**Complex boolean logic:**
```typescript
where: {
  or: [
    { category: 'electronics' },
    {
      and: [
        { category: 'books' },
        { rating: { gte: 4.5 } }
      ]
    }
  ]
}
```

**Filter-Only Searches**

When no `term` is provided but `where` filters exist, Orama returns all documents matching the filters. For geospatial-only queries, special scoring based on distance is applied (see [packages/orama/src/components/index.ts:1004-1043]()).

**Performance Optimization**

Filters are applied before BM25 scoring, so restrictive WHERE clauses significantly improve performance by reducing the number of documents that require relevance calculation.

**Sources**: packages/orama/src/components/index.ts:594-771, packages/orama/src/types.ts:182-256, packages/orama/tests/search.test.ts:652-701

## String Indexing with RadixTree

The RadixTree (also called Patricia trie or compressed trie) is the primary data structure for indexing string properties, enabling efficient prefix matching and fuzzy search.

**RadixTree Structure**

```mermaid
graph TB
    Root["RadixTree (root)<br/>k: '', s: '', e: false"]
    
    subgraph "Example: 'phone', 'phonogram', 'photography'"
        P["RadixNode<br/>k: 'p', s: 'pho', e: false<br/>w: 'pho'"]
        Root --> P
        
        Pho1["RadixNode<br/>k: 'n', s: 'ne', e: true<br/>w: 'phone'<br/>d: [docID1, docID3]"]
        P --> Pho1
        
        Pho2["RadixNode<br/>k: 't', s: 'tography', e: true<br/>w: 'photography'<br/>d: [docID2]"]
        P --> Pho2
        
        Pho1Gram["RadixNode<br/>k: 'g', s: 'gram', e: true<br/>w: 'phonogram'<br/>d: [docID4]"]
        Pho1 --> Pho1Gram
    end
```

**Node Properties**

| Property | Type | Description |
|----------|------|-------------|
| `k` | `string` | First character of subword (key for parent's child map) |
| `s` | `string` | Subword stored at this node (edge label) |
| `w` | `string` | Complete word from root to this node |
| `e` | `boolean` | True if this node represents a complete word |
| `d` | `Set<InternalDocumentID>` | Document IDs containing this word |
| `c` | `Map<string, RadixNode>` | Child nodes indexed by first character |

**Insertion Algorithm**

Insertion is implemented in [packages/orama/src/trees/radix.ts:95-172]():

1. **Navigate to insertion point**: Traverse tree following matching edge labels
2. **Handle edge split**: If partial match found, split edge into common prefix and diverging suffixes
3. **Create new node**: Insert new node for remaining word characters
4. **Update word path**: Propagate complete word string to all descendant nodes

**Example insertion sequence:**

```typescript
// Initial: empty tree
tree.insert('phone', docID1)
// Structure: root -> [p]hone (end, docID1)

tree.insert('phonogram', docID2)  
// Structure: root -> [p]ho -> [n]e (end, docID1)
//                           -> [g]ram (end, docID2)

tree.insert('photography', docID3)
// Structure: root -> [p]ho -> [n]e (end, docID1)
//                           -> [g]ram (end, docID2)
//                           -> [t]ography (end, docID3)
```

**Search Modes**

The `find()` method supports multiple search modes via parameters:

**Prefix search (default):**
```typescript
tree.find({ term: 'pho', exact: false, tolerance: 0 })
// Returns: { phone: [docID1], phonogram: [docID2], photography: [docID3] }
```

**Exact search:**
```typescript
tree.find({ term: 'phone', exact: true, tolerance: 0 })
// Returns: { phone: [docID1] }
```

**Fuzzy search with tolerance:**
```typescript
tree.find({ term: 'fone', exact: false, tolerance: 1 })
// Returns: { phone: [docID1] }  (1 substitution: f->p)
```

**Search Algorithm**

Exact/prefix search is implemented in [packages/orama/src/trees/radix.ts:240-303]():

1. **Navigate tree**: Follow edge labels matching search term
2. **Handle partial matches**: If term ends mid-edge, decide based on `exact` parameter
3. **Collect results**: Traverse subtree from final node, collecting all end nodes

Fuzzy search is implemented in [packages/orama/src/trees/radix.ts:174-238]():

1. **Maintain search stack**: Track `[node, term_index, remaining_tolerance]`
2. **Try all operations**: At each step, try match, delete, insert, and substitute
3. **Validate distance**: Use bounded Levenshtein for final verification
4. **Early termination**: Abort paths where tolerance budget is exhausted

**Space Efficiency**

RadixTree compresses common prefixes, reducing memory usage for similar strings:

- **Trie**: `"phone"`, `"phonogram"` → 13 nodes (p-h-o-n-e + p-h-o-n-o-g-r-a-m)
- **RadixTree**: `"phone"`, `"phonogram"` → 3 nodes (pho + ne + gram)

**Time Complexity**

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Insert | O(k) | k = key length |
| Exact search | O(k) | k = query length |
| Prefix search | O(k + m) | m = number of results |
| Fuzzy search | O(k × n × t) | n = tree size, t = tolerance |

**Document Removal**

Document removal from the tree is implemented in [packages/orama/src/trees/radix.ts:370-394]():

```typescript
removeDocumentByWord(term: string, docID: InternalDocumentID): boolean {
  // Navigate to node containing term
  // Remove docID from node's document set
  // Clean up nodes with no documents (if they have no children)
}
```

**Sources**: packages/orama/src/trees/radix.ts, packages/orama/src/components/index.ts:213-259, packages/orama/tests/search.test.ts:316-343

---

# Page: Vector Search

# Vector Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)

</details>



## Purpose and Scope

This page documents Orama's vector search capabilities, which enable semantic similarity search using high-dimensional vector embeddings. Vector search allows finding documents based on conceptual similarity rather than keyword matching, making it ideal for natural language queries, image search, and recommendation systems.

For combining vector search with full-text search, see [Hybrid Search](#2.6). For the underlying HNSW data structure, see [Other Data Structures](#5.4). For schema definition including the `vector[size]` type, see [Schema System](#2.2).

**Sources:** [packages/orama/src/methods/search-vector.ts:1-140]()

---

## Vector Schema Type

Orama supports vector properties using the `vector[size]` schema type, where `size` specifies the dimensionality of the vector embeddings. All vectors for a given property must have the same dimension.

```typescript
// Example schema with vector property
const schema = {
  title: 'string',
  description: 'string',
  embedding: 'vector[384]'  // 384-dimensional vectors
}
```

### Type Definition

The vector type is represented as a template literal type in the schema system:

- **Schema Type:** `vector[${number}]` - The number represents the embedding dimension
- **Value Type:** `number[]` or `Float32Array` - Vectors are stored as numeric arrays
- **Vector Size Extraction:** The dimension is parsed from the schema type string at index creation time

Vector properties are indexed separately from other property types in the `vectorIndexes` map, distinct from the regular `indexes` map used for strings, numbers, and other types.

**Sources:** [packages/orama/src/types.ts:127-136](), [packages/orama/src/components/index.ts:168-175]()

---

## Vector Index Architecture

```mermaid
graph TB
    subgraph "Orama Database Structure"
        Index["Index Component<br/>(AnyIndexStore)"]
        Indexes["indexes: Record&lt;string, Tree&gt;<br/>(RadixTree, AVLTree, etc.)"]
        VectorIndexes["vectorIndexes: Record&lt;string, TTree&gt;<br/>(VectorIndex instances)"]
    end
    
    subgraph "Vector Index Storage"
        VectorIndex1["VectorIndex<br/>property: 'embedding'<br/>size: 384"]
        VectorIndex2["VectorIndex<br/>property: 'imageVector'<br/>size: 512"]
    end
    
    subgraph "HNSW Implementation"
        HNSWGraph["HNSW Graph Structure<br/>Hierarchical layers<br/>Navigable small world"]
        VectorNode["Vector Nodes<br/>internalId → Float32Array<br/>connections to neighbors"]
    end
    
    Index --> Indexes
    Index --> VectorIndexes
    VectorIndexes --> VectorIndex1
    VectorIndexes --> VectorIndex2
    VectorIndex1 --> HNSWGraph
    VectorIndex2 --> HNSWGraph
    HNSWGraph --> VectorNode
```

### Index Creation Process

When a schema contains vector properties, Orama creates separate `VectorIndex` instances:

1. **Schema Parsing:** The `create()` function identifies vector types using `isVectorType()` check
2. **Size Extraction:** Vector dimension is extracted via `getVectorSize()` helper
3. **Index Instantiation:** A new `VectorIndex(size)` is created with the specified dimension
4. **Storage Registration:** The index is stored in `index.vectorIndexes[propertyPath]`

```typescript
// Example from index creation
if (isVectorType(type)) {
  index.vectorIndexes[path] = {
    type: 'Vector',
    node: new VectorIndex(getVectorSize(type)),  // e.g., new VectorIndex(384)
    isArray: false
  }
}
```

Each `VectorIndex` maintains its own HNSW graph structure for efficient approximate nearest neighbor search.

**Sources:** [packages/orama/src/components/index.ts:168-175](), [packages/orama/src/components/index.ts:299-307]()

---

## Vector Insertion

```mermaid
sequenceDiagram
    participant Client
    participant insert as "insert()"
    participant indexInsert as "index.insert()"
    participant insertVector as "insertVector()"
    participant VectorIndex as "VectorIndex.add()"
    participant HNSW as "HNSW Graph"

    Client->>insert: "insert(db, doc)"
    insert->>indexInsert: "for each schema property"
    indexInsert->>insertVector: "if isVectorType(schemaType)"
    insertVector->>VectorIndex: "node.add(internalId, value)"
    VectorIndex->>HNSW: "Insert into HNSW graph<br/>with connections"
    HNSW-->>VectorIndex: "Node added"
    VectorIndex-->>insertVector: "Success"
```

### Insertion Flow

Vector insertion follows a specialized path distinct from other data types:

1. **Type Detection:** The `insert()` function checks if `isVectorType(schemaType)` returns true
2. **Early Return:** Vector insertion is handled immediately via `insertVector()`, bypassing scalar insertion logic
3. **Format Conversion:** Vectors are accepted as either `number[]` or `Float32Array`
4. **Graph Update:** `VectorIndex.add(internalId, value)` inserts the vector into the HNSW graph structure
5. **Connection Building:** The HNSW algorithm establishes bidirectional connections to neighboring vectors

The `insertVector()` function is intentionally simple, delegating all complexity to the `VectorIndex` implementation:

```typescript
export function insertVector(
  index: AnyIndexStore,
  prop: string,
  value: number[] | VectorType,
  id: DocumentID,
  internalDocumentId: InternalDocumentID
): void {
  index.vectorIndexes[prop].node.add(internalDocumentId, value)
}
```

**Sources:** [packages/orama/src/components/index.ts:273-275](), [packages/orama/src/components/index.ts:299-307]()

---

## Search Parameters

```mermaid
graph LR
    subgraph "SearchParamsVector Interface"
        Mode["mode: 'vector'<br/>(required)"]
        Vector["vector: {<br/>  value: number[],<br/>  property: string<br/>}<br/>(optional with term)"]
        Term["term?: string<br/>(for proxy plugins)"]
        Similarity["similarity?: number<br/>(default: 0.8)"]
        Where["where?: WhereCondition<br/>(filter documents)"]
        Limit["limit?: number<br/>(default: 10)"]
        Offset["offset?: number<br/>(default: 0)"]
        IncludeVectors["includeVectors?: boolean<br/>(default: false)"]
        Facets["facets?: FacetsParams"]
        GroupBy["groupBy?: GroupByParams"]
    end
    
    Mode --> SearchExecution["Search Execution"]
    Vector --> SearchExecution
    Term --> SearchExecution
    Similarity --> SearchExecution
    Where --> SearchExecution
```

### Parameter Descriptions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | `'vector'` | required | Specifies vector search mode |
| `vector.value` | `number[]` or `VectorType` | required | Query vector embeddings |
| `vector.property` | `string` | required | Schema property name to search |
| `term` | `string` | optional | Search term (converted to vector by plugins) |
| `similarity` | `number` | `0.8` | Minimum similarity threshold (0-1) |
| `where` | `WhereCondition` | `{}` | Filter documents before vector search |
| `limit` | `number` | `10` | Maximum results to return |
| `offset` | `number` | `0` | Number of results to skip |
| `includeVectors` | `boolean` | `false` | Whether to include vector data in results |
| `facets` | `FacetsParams` | undefined | Facet aggregation configuration |
| `groupBy` | `GroupByParams` | undefined | Result grouping configuration |

### Vector Input Validation

The search implementation validates vector parameters before execution:

1. **Structure Check:** Ensures `vector` contains both `value` and `property` keys
2. **Property Existence:** Verifies the specified property exists in `vectorIndexes`
3. **Dimension Validation:** Confirms the query vector dimension matches the indexed dimension
4. **Error Messages:** Provides detailed error information including expected vs actual dimensions

**Sources:** [packages/orama/src/types.ts:646-743](), [packages/orama/src/methods/search-vector.ts:18-36]()

---

## Search Execution Flow

```mermaid
graph TB
    Start["search(orama, params)"]
    ModeCheck{"params.mode === 'vector'?"}
    SearchVector["searchVector(orama, params)"]
    
    subgraph "beforeSearch Hooks"
        BeforeHooks["runBeforeSearch()<br/>(async if any hook is async)"]
    end
    
    subgraph "Core Vector Search"
        InnerSearch["innerVectorSearch()"]
        ValidateVector["Validate vector input<br/>- Check value/property exist<br/>- Verify dimension match"]
        ExtractIndex["Get VectorIndex from<br/>vectorIndexes[property]"]
        ApplyFilters["Apply WHERE filters<br/>(if specified)"]
        VectorFind["vectorIndex.node.find()<br/>HNSW similarity search"]
        Results["TokenScore[] results"]
    end
    
    subgraph "Post-Processing"
        Sort["Sort by score (desc)"]
        ApplyPinning["applyPinningRules()"]
        Facets["Calculate facets (optional)"]
        Groups["Calculate groups (optional)"]
        Paginate["Apply limit/offset"]
        FetchDocs["Fetch document data"]
        RemoveVectors["Remove vectors if<br/>!includeVectors"]
    end
    
    subgraph "afterSearch Hooks"
        AfterHooks["runAfterSearch()<br/>(async if any hook is async)"]
    end
    
    Return["Return Results"]
    
    Start --> ModeCheck
    ModeCheck -->|Yes| BeforeHooks
    BeforeHooks --> SearchVector
    SearchVector --> InnerSearch
    InnerSearch --> ValidateVector
    ValidateVector --> ExtractIndex
    ExtractIndex --> ApplyFilters
    ApplyFilters --> VectorFind
    VectorFind --> Results
    Results --> Sort
    Sort --> ApplyPinning
    ApplyPinning --> Facets
    Facets --> Groups
    Groups --> Paginate
    Paginate --> FetchDocs
    FetchDocs --> RemoveVectors
    RemoveVectors --> AfterHooks
    AfterHooks --> Return
```

### Inner Search Logic

The `innerVectorSearch()` function performs the core vector similarity search:

```typescript
export function innerVectorSearch<T extends AnyOrama, ResultDocument = TypedDocument<T>>(
  orama: T,
  params: Pick<SearchParamsVector<T, ResultDocument>, 'vector' | 'similarity' | 'where'>,
  language: Language | undefined
) {
  // 1. Validate vector input structure
  const vector = params.vector
  if (!('value' in vector) || !('property' in vector)) {
    throw createError('INVALID_VECTOR_INPUT', ...)
  }
  
  // 2. Get the vector index for the specified property
  const vectorIndex = orama.data.index.vectorIndexes[vector.property]
  if (!vectorIndex) {
    throw createError('UNKNOWN_VECTOR_PROPERTY', vector.property)
  }
  
  // 3. Validate vector dimension
  const vectorSize = vectorIndex.node.size
  if (vector.value.length !== vectorSize) {
    throw createError('INVALID_INPUT_VECTOR', ...)
  }
  
  // 4. Apply WHERE filters (optional)
  let whereFiltersIDs: Set<InternalDocumentID> | undefined
  if (Object.keys(params.where ?? {}).length > 0) {
    whereFiltersIDs = orama.index.searchByWhereClause(...)
  }
  
  // 5. Execute HNSW search with similarity threshold
  return vectorIndex.node.find(
    vector.value as Float32Array,
    params.similarity ?? DEFAULT_SIMILARITY,
    whereFiltersIDs
  )
}
```

The search returns a `TokenScore[]` array where each element is `[internalDocumentID, similarityScore]`.

**Sources:** [packages/orama/src/methods/search-vector.ts:13-46](), [packages/orama/src/methods/search-vector.ts:48-139]()

---

## Similarity Metrics and Scoring

### Similarity Threshold

The `similarity` parameter controls which results are returned based on their similarity scores:

- **Range:** 0.0 to 1.0 (inclusive)
- **Default:** 0.8 (defined as `DEFAULT_SIMILARITY` in vector.ts)
- **Behavior:** Only documents with similarity ≥ threshold are returned
- **Score Meaning:** Higher scores indicate greater similarity to the query vector

```typescript
// Example searches with different thresholds
await search(db, {
  mode: 'vector',
  vector: { value: [0.1, 0.2, ...], property: 'embedding' },
  similarity: 0.9  // Very strict - only highly similar results
})

await search(db, {
  mode: 'vector',
  vector: { value: [0.1, 0.2, ...], property: 'embedding' },
  similarity: 0.5  // More permissive - broader result set
})
```

### Supported Distance Metrics

The HNSW implementation in `VectorIndex` supports multiple distance metrics:

1. **Cosine Similarity** - Measures angle between vectors (default for most use cases)
2. **Euclidean Distance** - Measures straight-line distance between vectors

The specific metric is configured when creating the `VectorIndex` instance, though the default implementation uses cosine similarity for normalized vectors.

**Sources:** [packages/orama/src/methods/search-vector.ts:45-46](), [packages/orama/src/types.ts:704-706]()

---

## Vector Storage and Serialization

### In-Memory Storage

Vectors are stored within the `VectorIndex` HNSW graph structure:

```mermaid
graph TB
    subgraph "Serialized Format"
        SavedIndex["index.save()"]
        IndexData["{ indexes, vectorIndexes, ... }"]
        VectorIndexData["vectorIndexes: {<br/>  'embedding': vectorIndex.toJSON(),<br/>  'imageVector': vectorIndex.toJSON()<br/>}"]
    end
    
    subgraph "Load Process"
        LoadFunction["index.load(raw)"]
        RestoreVectorIndexes["VectorIndex.fromJSON(raw)"]
        ReconstructHNSW["Reconstruct HNSW graph<br/>from serialized data"]
    end
    
    SavedIndex --> IndexData
    IndexData --> VectorIndexData
    VectorIndexData --> LoadFunction
    LoadFunction --> RestoreVectorIndexes
    RestoreVectorIndexes --> ReconstructHNSW
```

### Serialization Implementation

The index component handles vector index serialization separately from regular indexes:

```typescript
// From index.save()
export function save<R = unknown>(index: Index): R {
  const dumpVectorIndexes: Record<string, unknown> = {}
  for (const idx of Object.keys(vectorIndexes)) {
    dumpVectorIndexes[idx] = vectorIndexes[idx].node.toJSON()
  }
  
  return {
    indexes: savedIndexes,
    vectorIndexes: dumpVectorIndexes,  // Separate storage
    // ... other fields
  } as R
}

// From index.load()
export function load<R = unknown>(raw: R): Index {
  const vectorIndexes: Index['vectorIndexes'] = {}
  
  for (const idx of Object.keys(rawVectorIndexes)) {
    vectorIndexes[idx] = {
      type: 'Vector',
      isArray: false,
      node: VectorIndex.fromJSON(rawVectorIndexes[idx])
    }
  }
  // ... return reconstructed index
}
```

### includeVectors Parameter

By default, vector data is excluded from search results to reduce payload size:

- **Default Behavior:** `includeVectors: false` replaces vector values with `null` in results
- **When Enabled:** `includeVectors: true` includes the full vector arrays in returned documents
- **Performance Impact:** Including vectors can significantly increase response size for high-dimensional embeddings

**Sources:** [packages/orama/src/components/index.ts:873-876](), [packages/orama/src/components/index.ts:840-846](), [packages/orama/src/methods/search-vector.ts:70-85]()

---

## Integration with WHERE Filters

Vector search supports pre-filtering documents using WHERE clauses before performing similarity search:

```mermaid
sequenceDiagram
    participant SearchVector as "searchVector()"
    participant InnerSearch as "innerVectorSearch()"
    participant WhereClause as "searchByWhereClause()"
    participant VectorIndex as "VectorIndex.find()"
    participant HNSW as "HNSW Algorithm"

    SearchVector->>InnerSearch: "Execute search"
    InnerSearch->>WhereClause: "if where filters exist"
    WhereClause-->>InnerSearch: "Set<InternalDocumentID>"
    InnerSearch->>VectorIndex: "find(vector, similarity, whereFiltersIDs)"
    VectorIndex->>HNSW: "Search with filtered candidates"
    HNSW-->>VectorIndex: "Filtered results"
    VectorIndex-->>InnerSearch: "TokenScore[]"
```

### Filter Application

WHERE filters are applied as a pre-processing step:

1. **Filter Evaluation:** `searchByWhereClause()` evaluates all WHERE conditions (numeric ranges, string matches, boolean values, geospatial queries)
2. **ID Set Creation:** Returns a `Set<InternalDocumentID>` of documents matching the filters
3. **Vector Search Scoping:** The HNSW search only considers documents in the filter set
4. **Performance Benefit:** Reduces the search space for the HNSW algorithm

```typescript
// Example with WHERE filters
await search(db, {
  mode: 'vector',
  vector: { value: embeddings, property: 'embedding' },
  where: {
    category: 'electronics',
    price: { lt: 1000 },
    inStock: true
  },
  similarity: 0.85
})
```

The filter application is efficient because:
- Set intersection is O(n) where n is the number of candidates
- HNSW search skips filtered-out documents during graph traversal
- Filters work with any property type (string, number, boolean, geopoint, enum)

**Sources:** [packages/orama/src/methods/search-vector.ts:38-43](), [packages/orama/tests/search.hybrid.test.ts:32-79]()

---

## Pagination and Result Handling

### Result Processing Pipeline

```typescript
// From searchVector() - post-processing steps
function performSearchLogic(): Results<ResultDocument> {
  // 1. Execute vector search and sort by score
  let results = innerVectorSearch(orama, params, language)
    .sort(sortTokenScorePredicate)  // Descending by score
  
  // 2. Apply pinning rules (promotional boosts)
  results = applyPinningRules(orama, orama.data.pinning, results, undefined)
  
  // 3. Calculate facets if requested
  const shouldCalculateFacets = params.facets && Object.keys(params.facets).length > 0
  if (shouldCalculateFacets) {
    facetsResults = getFacets(orama, results, params.facets!)
  }
  
  // 4. Calculate groups if requested
  if (params.groupBy) {
    groups = getGroups<T, ResultDocument>(orama, results, params.groupBy)
  }
  
  // 5. Apply pagination (limit and offset)
  const limit = params.limit ?? 10
  const offset = params.offset ?? 0
  const docs: Result<ResultDocument>[] = Array.from({ length: limit })
  
  for (let i = 0; i < limit; i++) {
    const result = results[i + offset]
    if (!result) break
    
    // 6. Fetch document and optionally remove vectors
    const doc = orama.data.docs.docs[result[0]]
    if (doc) {
      if (!includeVectors) {
        doc[vectorProperty] = null  // Null out vector data
      }
      docs[i] = {
        id: getDocumentIdFromInternalId(orama.internalDocumentIDStore, result[0]),
        score: result[1],
        document: doc
      }
    }
  }
  
  return {
    count: results.length,  // Total results before pagination
    hits: docs.filter(Boolean),  // Paginated results
    elapsed: { raw, formatted },
    ...(facetsResults ? { facets: facetsResults } : {}),
    ...(groups ? { groups } : {})
  }
}
```

### Pagination Behavior

| Aspect | Behavior |
|--------|----------|
| **count** | Total number of matching results (before pagination) |
| **hits** | Array of results after applying limit/offset |
| **offset** | Zero-indexed position to start returning results |
| **limit** | Maximum number of results to return in hits array |
| **Document Fetching** | Documents are fetched only for the current page (lazy loading) |

**Sources:** [packages/orama/src/methods/search-vector.ts:55-114]()

---

## Facets and Grouping Support

Vector search supports the same faceting and grouping capabilities as full-text search:

### Facets

Facets are calculated on the filtered result set after vector similarity search:

```typescript
await search(db, {
  mode: 'vector',
  vector: { value: embeddings, property: 'embedding' },
  facets: {
    category: {
      limit: 10,
      sort: 'DESC'
    },
    price: {
      ranges: [
        { from: 0, to: 100 },
        { from: 100, to: 500 },
        { from: 500, to: 1000 }
      ]
    }
  }
})
```

### Grouping

Results can be grouped by one or more properties:

```typescript
await search(db, {
  mode: 'vector',
  vector: { value: embeddings, property: 'embedding' },
  groupBy: {
    properties: ['brand', 'category'],
    maxResult: 5,
    reduce: {
      reducer: (values, acc) => { /* custom aggregation */ },
      getInitialValue: () => initialValue
    }
  }
})
```

The facet and grouping calculations use the same implementations as full-text search, ensuring consistent behavior across search modes.

**Sources:** [packages/orama/src/methods/search-vector.ts:63-67](), [packages/orama/src/methods/search-vector.ts:98-100](), [packages/orama/src/types.ts:715-723]()

---

## Usage Examples

### Basic Vector Search

```typescript
import { create, insert, search } from '@orama/orama'

// Create database with vector schema
const db = create({
  schema: {
    title: 'string',
    description: 'string',
    embedding: 'vector[384]'
  }
})

// Insert documents with embeddings
await insert(db, {
  title: 'Smartphone',
  description: 'Latest model with advanced features',
  embedding: [0.1, 0.2, 0.3, ...] // 384-dimensional vector
})

// Perform vector search
const results = await search(db, {
  mode: 'vector',
  vector: {
    value: [0.15, 0.22, 0.31, ...],  // Query embedding
    property: 'embedding'
  },
  similarity: 0.85,
  limit: 10
})
```

### Vector Search with Filters and Facets

```typescript
const results = await search(db, {
  mode: 'vector',
  vector: {
    value: queryEmbedding,
    property: 'embedding'
  },
  similarity: 0.8,
  where: {
    category: 'electronics',
    price: { gte: 100, lte: 500 },
    inStock: true
  },
  facets: {
    brand: { limit: 10, sort: 'DESC' },
    category: { limit: 5 }
  },
  limit: 20,
  offset: 0
})

console.log(`Found ${results.count} total matches`)
console.log(`Returning ${results.hits.length} results`)
console.log('Facets:', results.facets)
```

### Multiple Vector Properties

```typescript
const db = create({
  schema: {
    title: 'string',
    textEmbedding: 'vector[384]',
    imageEmbedding: 'vector[512]'
  }
})

// Search using text embedding
const textResults = await search(db, {
  mode: 'vector',
  vector: { value: textVector, property: 'textEmbedding' },
  similarity: 0.9
})

// Search using image embedding
const imageResults = await search(db, {
  mode: 'vector',
  vector: { value: imageVector, property: 'imageEmbedding' },
  similarity: 0.85
})
```

**Sources:** [packages/orama/tests/search.hybrid.test.ts:5-30]()

---

## Performance Considerations

### HNSW Algorithm Characteristics

| Aspect | Details |
|--------|---------|
| **Time Complexity** | O(log n) average case for search |
| **Space Complexity** | O(n * M) where M is max connections per node |
| **Index Build Time** | O(n * log n) for n documents |
| **Search Speed** | Significantly faster than brute force O(n) |
| **Accuracy** | Approximate nearest neighbor (configurable trade-off) |

### Memory Usage

Vector indexes can consume significant memory:

- **Per Vector:** `dimension * 4 bytes` (Float32Array storage)
- **HNSW Graph:** Additional overhead for node connections and metadata
- **Example:** 100,000 documents with 384-dimensional vectors = ~150 MB minimum (vectors only)

### Optimization Strategies

1. **Exclude Vectors from Results:** Use `includeVectors: false` (default) to reduce response payload
2. **Pre-filter with WHERE:** Apply WHERE filters to reduce HNSW search space
3. **Adjust Similarity Threshold:** Higher thresholds reduce result set size and improve speed
4. **Use Appropriate Dimensions:** Balance embedding quality with memory/performance (384 vs 768 vs 1536)
5. **Pagination:** Use limit/offset to control result set size

**Sources:** [packages/orama/src/methods/search-vector.ts:70-85]()

---

## Plugin Integration

### Secure Proxy Plugin

The `@orama/plugin-secure-proxy` enables vector search using text queries by automatically generating embeddings:

```typescript
import { pluginSecureProxy } from '@orama/plugin-secure-proxy'

const db = await create({
  schema: {
    title: 'string',
    description: 'string',
    embedding: 'vector[384]'
  },
  plugins: [
    await pluginSecureProxy({
      apiKey: 'your-api-key',
      defaultProperty: 'embedding'
    })
  ]
})

// Plugin converts term to vector automatically
const results = await search(db, {
  mode: 'vector',
  term: 'smartphone with good camera',  // Converted to embedding
  similarity: 0.85
})
```

### Embeddings Plugin

The `@orama/plugin-embeddings` provides local embedding generation using TensorFlow.js:

```typescript
import { pluginEmbeddings } from '@orama/plugin-embeddings'

const db = await create({
  schema: {
    title: 'string',
    description: 'string',
    embedding: 'vector[512]'
  },
  plugins: [
    await pluginEmbeddings({
      embeddings: {
        defaultProperty: 'embedding',
        onInsert: {
          generate: true,
          properties: ['title', 'description']
        }
      }
    })
  ]
})

// Embeddings generated automatically on insert
await insert(db, {
  title: 'Product Title',
  description: 'Product description'
  // embedding is generated automatically
})
```

For detailed plugin documentation, see [Secure Proxy Plugin](#6.3) and [Embeddings Plugin](#3.6).

**Sources:** [packages/orama/src/types.ts:655-676]()

---

# Page: Hybrid Search

# Hybrid Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)

</details>



Hybrid Search combines full-text search and vector search into a single query, merging results from both approaches to provide more comprehensive and relevant search outcomes. This mode is particularly useful when you want to leverage both keyword matching (full-text) and semantic similarity (vector) to find documents.

For full-text search only, see [Full-Text Search](#2.4). For vector search only, see [Vector Search](#2.5).

---

## Overview

Hybrid search executes two parallel searches—one using BM25 full-text scoring and another using vector similarity—then normalizes and merges the results based on configurable weights. The merged results combine the precision of keyword matching with the semantic understanding of vector embeddings.

The hybrid search mode is triggered by setting `mode: 'hybrid'` in search parameters and providing both a `term` (for full-text) and optionally a `vector` (for semantic search).

**Sources:** [packages/orama/src/methods/search-hybrid.ts:1-169](), [packages/orama/src/types.ts:505-644]()

---

## Search Parameters

The `SearchParamsHybrid` interface defines the parameters accepted by hybrid search:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `mode` | `'hybrid'` | Yes | Must be set to `'hybrid'` to trigger this search mode |
| `term` | `string` | Yes | Search query for full-text matching |
| `vector` | `{ value: number[], property: string }` | No | Vector for similarity search and target property |
| `properties` | `string[]` or `'*'` | No | Properties to search in for full-text (default: all string properties) |
| `limit` | `number` | No | Maximum results to return (default: 10) |
| `offset` | `number` | No | Number of results to skip (default: 0) |
| `similarity` | `number` | No | Minimum similarity threshold for vector search (default: 0.8) |
| `threshold` | `number` | No | Full-text threshold (0=exact match, 1=any match) (default: 1) |
| `tolerance` | `number` | No | Levenshtein distance for fuzzy matching (default: 0) |
| `relevance` | `BM25Params` | No | BM25 parameters (k, b, d) for full-text scoring |
| `boost` | `Record<string, number>` | No | Property-specific score multipliers for full-text |
| `hybridWeights` | `HybridWeights` | No | Weights for combining text and vector scores |
| `where` | `WhereCondition` | No | Filter conditions to apply before search |
| `facets` | `FacetsParams` | No | Facet configuration |
| `groupBy` | `GroupByParams` | No | Grouping configuration |
| `includeVectors` | `boolean` | No | Whether to include vector values in results (default: false) |

**Sources:** [packages/orama/src/types.ts:505-644]()

---

## Hybrid Search Execution Pipeline

```mermaid
graph TB
    Start["search(orama, params)"]
    Router["MODE_HYBRID_SEARCH Router"]
    HybridSearch["hybridSearch()"]
    
    subgraph "Parallel Execution"
        FullText["innerFullTextSearch()"]
        Vector["innerVectorSearch()"]
    end
    
    subgraph "Full-Text Processing"
        FTTokenize["Tokenize term"]
        FTIndex["Search RadixTree indexes"]
        FTBM25["Calculate BM25 scores"]
        FTResults["TokenScore[] (text results)"]
    end
    
    subgraph "Vector Processing"
        VectorLookup["Look up vectorIndexes[property]"]
        VectorFind["VectorIndex.find() (HNSW)"]
        VectorResults["TokenScore[] (vector results)"]
    end
    
    subgraph "Merging and Ranking"
        Normalize["minMaxScoreNormalization()"]
        Merge["mergeAndRankResults()"]
        ApplyWeights["Apply hybridWeights"]
        CombineScores["Combined TokenScore[]"]
    end
    
    subgraph "Post-Processing"
        Pinning["applyPinningRules()"]
        Faceting["getFacets()"]
        Grouping["getGroups()"]
        Fetch["fetchDocuments()"]
        Results["Results<ResultDocument>"]
    end
    
    Start --> Router
    Router --> HybridSearch
    HybridSearch --> FullText
    HybridSearch --> Vector
    
    FullText --> FTTokenize
    FTTokenize --> FTIndex
    FTIndex --> FTBM25
    FTBM25 --> FTResults
    
    Vector --> VectorLookup
    VectorLookup --> VectorFind
    VectorFind --> VectorResults
    
    FTResults --> Normalize
    VectorResults --> Normalize
    Normalize --> Merge
    Merge --> ApplyWeights
    ApplyWeights --> CombineScores
    
    CombineScores --> Pinning
    Pinning --> Faceting
    Faceting --> Grouping
    Grouping --> Fetch
    Fetch --> Results
```

**Hybrid Search Execution Flow**

The hybrid search pipeline consists of several distinct stages:

1. **Parallel Execution**: Full-text and vector searches execute independently using `innerFullTextSearch()` and `innerVectorSearch()` respectively
2. **Score Normalization**: Both result sets undergo min-max normalization to scale scores to [0, 1]
3. **Result Merging**: `mergeAndRankResults()` combines the normalized scores using configurable weights
4. **Post-Processing**: Results are further processed with pinning rules, facets, grouping, and pagination

**Sources:** [packages/orama/src/methods/search-hybrid.ts:19-103](), [packages/orama/src/methods/search.ts:21-41]()

---

## Score Normalization and Merging

### Min-Max Normalization

Before merging, both full-text and vector results undergo min-max normalization to ensure they're on comparable scales:

```typescript
function minMaxScoreNormalization(results: TokenScore[]): TokenScore[] {
  const maxScore = Math.max(...results.map(extractScore))
  return results.map(([id, score]) => [id, score / maxScore] as TokenScore)
}
```

This transforms all scores to the range [0, 1], where 1 represents the highest score in that result set.

**Sources:** [packages/orama/src/methods/search-hybrid.ts:109-114]()

### Result Merging Strategy

The `mergeAndRankResults()` function combines normalized scores using a weighted sum:

```
hybridScore = (normalizedTextScore × textWeight) + (normalizedVectorScore × vectorWeight)
```

The merging process:

1. Creates a `Map<InternalDocumentID, number>` to accumulate scores
2. Iterates through text results, adding weighted text scores
3. Iterates through vector results, adding weighted vector scores to existing entries or creating new ones
4. Sorts the final map by combined scores in descending order

Documents appearing in only one result set receive a score contribution from that modality only (the other modality contributes 0).

**Sources:** [packages/orama/src/methods/search-hybrid.ts:124-157]()

---

## Hybrid Weights Configuration

```mermaid
graph LR
    subgraph "HybridWeights Type"
        HW["HybridWeights"]
        Text["text: number"]
        Vector["vector: number"]
        HW --> Text
        HW --> Vector
    end
    
    subgraph "Default Weights"
        Default["getQueryWeights()"]
        DefaultText["text: 0.5"]
        DefaultVector["vector: 0.5"]
        Default --> DefaultText
        Default --> DefaultVector
    end
    
    subgraph "Custom Weights Example"
    ...
    Custom["hybridWeights: { text: 0.7, vector: 0.3 }"]
        CustomText["Emphasis on keyword matching"]
        CustomVector["Less emphasis on semantic similarity"]
        Custom --> CustomText
        Custom --> CustomVector
    end
    
    subgraph "Weight Application"
        Builder["hybridScoreBuilder(textWeight, vectorWeight)"]
        Formula["textScore × textWeight + vectorScore × vectorWeight"]
        Builder --> Formula
    end
```

**Hybrid Weights Configuration**

The `HybridWeights` type allows fine-tuning the relative importance of text vs. vector search:

```typescript
type HybridWeights = {
  text: number
  vector: number
}
```

**Default Weights**: When not specified, both weights default to 0.5 (equal importance):

```typescript
function getQueryWeights(query: string): HybridWeights {
  return {
    text: 0.5,
    vector: 0.5
  }
}
```

**Custom Weights Example**:

```typescript
const results = await search(db, {
  mode: 'hybrid',
  term: 'noise cancelling headphones',
  vector: {
    value: embeddingVector,
    property: 'embedding'
  },
  hybridWeights: {
    text: 0.7,  // Prioritize keyword matching
    vector: 0.3  // De-emphasize semantic similarity
  }
})
```

Higher `text` weight emphasizes exact keyword matches, while higher `vector` weight favors semantic similarity. The weights don't need to sum to 1.0, but maintaining that relationship keeps scores more interpretable.

**Sources:** [packages/orama/src/types.ts:35-38](), [packages/orama/src/methods/search-hybrid.ts:120-168](), [packages/orama/tests/search.hybrid.test.ts:167-198]()

---

## Code Entity Mapping

```mermaid
graph TB
    subgraph "Entry Points"
        SearchFunc["search<T>()"]
        ModeCheck["mode === MODE_HYBRID_SEARCH"]
        HybridFunc["hybridSearch<T, ResultDocument>()"]
    end
    
    subgraph "Core Implementation"
        InnerHybrid["innerHybridSearch()"]
        InnerFT["innerFullTextSearch()"]
        InnerVec["innerVectorSearch()"]
    end
    
    subgraph "Type System"
        SearchParamsHybrid["SearchParamsHybrid<T, ResultDocument>"]
        HybridWeights["HybridWeights { text, vector }"]
        TokenScore["TokenScore = [InternalDocumentID, number]"]
        Results["Results<ResultDocument>"]
    end
    
    subgraph "Algorithms"
        MinMax["minMaxScoreNormalization()"]
        MergeRank["mergeAndRankResults()"]
        HybridBuilder["hybridScoreBuilder()"]
    end
    
    subgraph "Data Structures"
        Index["orama.data.index"]
        RadixTree["indexes[prop].node (RadixTree)"]
        VectorIndex["vectorIndexes[prop].node (VectorIndex)"]
        DocsStore["orama.data.docs"]
    end
    
    SearchFunc --> ModeCheck
    ModeCheck --> HybridFunc
    HybridFunc --> InnerHybrid
    InnerHybrid --> InnerFT
    InnerHybrid --> InnerVec
    
    InnerFT --> Index
    InnerFT --> RadixTree
    InnerVec --> Index
    InnerVec --> VectorIndex
    
    InnerFT --> TokenScore
    InnerVec --> TokenScore
    TokenScore --> MinMax
    MinMax --> MergeRank
    MergeRank --> HybridBuilder
    
    HybridFunc --> SearchParamsHybrid
    SearchParamsHybrid --> HybridWeights
    HybridFunc --> Results
    
    MergeRank --> DocsStore
```

**Hybrid Search Code Entities**

Key functions and their locations:

| Entity | Location | Purpose |
|--------|----------|---------|
| `search()` | [packages/orama/src/methods/search.ts:21-41]() | Main entry point, routes to `hybridSearch()` |
| `hybridSearch()` | [packages/orama/src/methods/search-hybrid.ts:31-103]() | Orchestrates hybrid search execution |
| `innerHybridSearch()` | [packages/orama/src/methods/search-hybrid.ts:19-29]() | Executes core hybrid logic |
| `innerFullTextSearch()` | [packages/orama/src/methods/search-fulltext.ts:23-136]() | Full-text component |
| `innerVectorSearch()` | [packages/orama/src/methods/search-vector.ts:13-46]() | Vector component |
| `minMaxScoreNormalization()` | [packages/orama/src/methods/search-hybrid.ts:109-114]() | Normalizes scores to [0, 1] |
| `mergeAndRankResults()` | [packages/orama/src/methods/search-hybrid.ts:124-157]() | Combines and ranks results |
| `hybridScoreBuilder()` | [packages/orama/src/methods/search-hybrid.ts:120-122]() | Creates weighted scoring function |

**Sources:** [packages/orama/src/methods/search.ts:21-41](), [packages/orama/src/methods/search-hybrid.ts:1-169]()

---

## Integration with Other Features

### WHERE Filters

Both full-text and vector searches respect `where` filters independently before merging:

```typescript
const results = await search(db, {
  mode: 'hybrid',
  term: 'headphones',
  vector: { value: embedding, property: 'embedding' },
  where: {
    price: { lt: 100 },
    inStock: true
  }
})
```

Filters are applied during the individual search executions in `innerFullTextSearch()` and `innerVectorSearch()`, ensuring only matching documents are scored.

**Sources:** [packages/orama/tests/search.hybrid.test.ts:32-79]()

### Facets and Grouping

Facets are calculated only on the full-text results:

```typescript
const results = await search(db, {
  mode: 'hybrid',
  term: 'laptop',
  vector: { value: embedding, property: 'embedding' },
  facets: {
    brand: { limit: 10 },
    price: { ranges: [{ from: 0, to: 500 }, { from: 500, to: 1000 }] }
  }
})
```

The `getFacets()` function receives the merged `TokenScore[]` array and calculates facet counts across the final result set.

**Sources:** [packages/orama/src/methods/search-hybrid.ts:44-48]()

### Pinning Rules

Pinning rules are applied after merging but before pagination:

```typescript
// Apply pinning rules after merging results but before pagination
uniqueTokenScores = applyPinningRules(orama, orama.data.pinning, uniqueTokenScores, params.term)
```

This allows promoted documents to override the natural hybrid ranking.

**Sources:** [packages/orama/src/methods/search-hybrid.ts:41-42]()

### Pagination

Pagination (`limit` and `offset`) applies to the final merged result set:

```typescript
const page1 = await search(db, {
  mode: 'hybrid',
  term: 'product',
  vector: { value: embedding, property: 'embedding' },
  limit: 10,
  offset: 0
})

const page2 = await search(db, {
  mode: 'hybrid',
  term: 'product',
  vector: { value: embedding, property: 'embedding' },
  limit: 10,
  offset: 10
})
```

**Sources:** [packages/orama/tests/search.hybrid.test.ts:81-165]()

---

## Performance Considerations

### Parallel Execution

Full-text and vector searches execute in parallel, meaning hybrid search time is approximately:

```
HybridTime ≈ max(FullTextTime, VectorTime) + MergingTime
```

The merging overhead is typically negligible compared to the search times.

### Memory Usage

Hybrid search maintains two result sets in memory before merging:

- Full-text results: `TokenScore[]` with size proportional to matching documents
- Vector results: `TokenScore[]` with size bounded by `limit` parameter
- Merged results: `Map<InternalDocumentID, number>` with size up to sum of both

For large result sets, consider using smaller `limit` values in the query parameters.

### Score Distribution

Min-max normalization can be sensitive to outliers. If one document has a significantly higher score than others, it will receive a normalized score of 1.0, while all others may cluster near 0. In such cases, alternative normalization strategies might be more appropriate (though not currently supported).

**Sources:** [packages/orama/src/methods/search-hybrid.ts:19-103]()

---

## Example Usage

### Basic Hybrid Search

```typescript
import { create, insertMultiple, search } from '@orama/orama'

const db = await create({
  schema: {
    title: 'string',
    description: 'string',
    embedding: 'vector[384]'
  }
})

await insertMultiple(db, [
  { title: 'Wireless Headphones', description: 'Noise cancelling', embedding: [...] },
  { title: 'Bluetooth Speaker', description: 'Portable audio', embedding: [...] },
  { title: 'Wired Headphones', description: 'Studio quality', embedding: [...] }
])

const results = await search(db, {
  mode: 'hybrid',
  term: 'headphones',
  vector: {
    value: queryEmbedding,
    property: 'embedding'
  },
  similarity: 0.8,
  limit: 10
})
```

### Weighted Hybrid Search

```typescript
const results = await search(db, {
  mode: 'hybrid',
  term: 'wireless headphones',
  vector: {
    value: queryEmbedding,
    property: 'embedding'
  },
  hybridWeights: {
    text: 0.8,  // Strong emphasis on keyword match
    vector: 0.2
  },
  boost: {
    title: 2,  // Title matches are more important
    description: 1
  }
})
```

### Hybrid Search with Filters

```typescript
const results = await search(db, {
  mode: 'hybrid',
  term: 'laptop gaming',
  vector: {
    value: queryEmbedding,
    property: 'embedding'
  },
  where: {
    price: { between: [500, 1500] },
    brand: { in: ['Asus', 'MSI', 'Lenovo'] }
  },
  facets: {
    brand: { limit: 10 },
    processor: { limit: 5 }
  },
  limit: 20
})
```

**Sources:** [packages/orama/tests/search.hybrid.test.ts:4-199]()

---

## Hooks Integration

Hybrid search supports the same lifecycle hooks as other search modes:

```typescript
const db = await create({
  schema: { /* ... */ },
  plugins: [
    {
      name: 'hybrid-logger',
      beforeSearch: async (orama, params, language) => {
        if (params.mode === 'hybrid') {
          console.log('Executing hybrid search:', params.term)
        }
      },
      afterSearch: async (orama, params, language, results) => {
        if (params.mode === 'hybrid') {
          console.log('Hybrid search completed:', results.count)
        }
      }
    }
  ]
})
```

Both `beforeSearch` and `afterSearch` hooks are executed once per hybrid search operation, not separately for each component search.

**Sources:** [packages/orama/src/methods/search-hybrid.ts:82-94](), [packages/orama/src/components/hooks.ts:67-107]()

---

# Page: Facets and Grouping

# Facets and Grouping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/defaults.ts](packages/orama/src/components/defaults.ts)
- [packages/orama/src/components/facets.ts](packages/orama/src/components/facets.ts)
- [packages/orama/src/components/groups.ts](packages/orama/src/components/groups.ts)
- [packages/orama/src/components/sorter.ts](packages/orama/src/components/sorter.ts)
- [packages/orama/src/trees/avl.ts](packages/orama/src/trees/avl.ts)
- [packages/orama/src/trees/flat.ts](packages/orama/src/trees/flat.ts)
- [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts)
- [packages/orama/tests/array.test.ts](packages/orama/tests/array.test.ts)
- [packages/orama/tests/create.test.ts](packages/orama/tests/create.test.ts)
- [packages/orama/tests/enum.test.ts](packages/orama/tests/enum.test.ts)
- [packages/orama/tests/facets.test.ts](packages/orama/tests/facets.test.ts)
- [packages/orama/tests/group.test.ts](packages/orama/tests/group.test.ts)
- [packages/orama/tests/remove.test.ts](packages/orama/tests/remove.test.ts)
- [packages/orama/tests/sort.test.ts](packages/orama/tests/sort.test.ts)
- [packages/orama/tests/tree.zip.test.ts](packages/orama/tests/tree.zip.test.ts)
- [packages/orama/tests/update.test.ts](packages/orama/tests/update.test.ts)
- [packages/plugin-astro/src/index.ts](packages/plugin-astro/src/index.ts)

</details>



This page documents Orama's faceting and grouping capabilities for aggregating search results. **Facets** enable counting document distributions across property values (e.g., "how many products in each price range?"), while **grouping** organizes results by property combinations (e.g., "show top 3 products per category"). These features operate on search result sets and are executed post-filtering in the search pipeline.

For information about sorting search results, see [2.8](#2.8) Result Pinning. For filtering results with WHERE clauses, see [2.4](#2.4) Full-Text Search.

---

## Faceting System

Faceting analyzes search results to produce aggregate counts of documents by property values. The system supports string, number, boolean, and enum types, with specialized handling for each.

### Facet Types and Configuration

Orama defines three facet definition types based on property schema types:

| Facet Type | Schema Types | Configuration | Output Format |
|------------|--------------|---------------|---------------|
| `StringFacetDefinition` | `string`, `string[]`, `enum`, `enum[]` | `sort`, `limit`, `offset` | `{ value: count }` |
| `NumberFacetDefinition` | `number`, `number[]` | `ranges: [{ from, to }]` | `{ "min-max": count }` |
| `BooleanFacetDefinition` | `boolean`, `boolean[]` | `{ true, false }` | `{ "true": count, "false": count }` |

**Sources:** [packages/orama/src/types.ts:1-1000](), [packages/orama/src/components/facets.ts:1-32]()

### Facets Calculation Architecture

```mermaid
graph TB
    SearchResults["Search Results<br/>(TokenScore[])"]
    GetDocs["documentsStore.getMultiple()<br/>Fetch Documents"]
    ValidateProps["Validate Facet Properties<br/>Check schema types"]
    
    subgraph "Per Facet Property"
        PropertyLoop["For each facet key"]
        
        subgraph "Type-Specific Calculation"
            StringCalc["String/Enum Facets<br/>calculateBooleanStringOrEnumFacetBuilder()"]
            NumberCalc["Number Facets<br/>calculateNumberFacetBuilder()"]
            BooleanCalc["Boolean Facets<br/>Same as StringCalc"]
            ArrayCalc["Array Types<br/>Iterate array values<br/>Track alreadyInsertedValues"]
        end
        
        ProcessDocs["For each document<br/>Extract nested values<br/>getNested()"]
        UpdateCounts["Update facet.values<br/>Increment counts"]
    end
    
    PostProcess["Post-Processing"]
    SortFacets["Sort string facets<br/>by count (asc/desc)"]
    LimitFacets["Apply limit/offset<br/>(string facets only)"]
    CountValues["Set facet.count<br/>(unique value count)"]
    
    FacetResult["FacetResult<br/>{ [key]: { count, values } }"]
    
    SearchResults --> GetDocs
    GetDocs --> ValidateProps
    ValidateProps --> PropertyLoop
    PropertyLoop --> ProcessDocs
    ProcessDocs --> StringCalc
    ProcessDocs --> NumberCalc
    ProcessDocs --> BooleanCalc
    ProcessDocs --> ArrayCalc
    StringCalc --> UpdateCounts
    NumberCalc --> UpdateCounts
    BooleanCalc --> UpdateCounts
    ArrayCalc --> UpdateCounts
    UpdateCounts --> PostProcess
    PostProcess --> SortFacets
    SortFacets --> LimitFacets
    LimitFacets --> CountValues
    CountValues --> FacetResult
```

**Diagram: Facets Calculation Pipeline**

The `getFacets()` function at [packages/orama/src/components/facets.ts:28-132]() orchestrates this pipeline. Key implementation details:

1. **Document Retrieval**: Converts internal document IDs from `TokenScore[]` results using `documentsStore.getMultiple()` at [packages/orama/src/components/facets.ts:34-35]()
2. **Schema Validation**: Checks each facet property exists in schema at [packages/orama/src/components/facets.ts:38-39]()
3. **Type-Specific Calculation**: Dispatches to specialized builder functions at [packages/orama/src/components/facets.ts:71-109]()
4. **Array Deduplication**: For array properties, uses `alreadyInsertedValues` Set to prevent double-counting at [packages/orama/src/components/facets.ts:78-105]()

**Sources:** [packages/orama/src/components/facets.ts:28-175]()

### String Facets

String facets aggregate categorical data with optional sorting and pagination:

```typescript
// Example: Search with string facets
const results = await search(db, {
  term: 'laptop',
  facets: {
    brand: {
      sort: 'desc',    // Sort by count descending
      limit: 10,       // Return top 10 brands
      offset: 0        // Skip 0 results
    },
    'meta.tag': {}     // Default: sort desc, limit 10
  }
})

// Result structure
results.facets = {
  brand: {
    count: 25,              // Total unique brands
    values: {
      'Dell': 42,           // 42 documents
      'HP': 38,
      'Lenovo': 31,
      // ... up to limit
    }
  },
  'meta.tag': { ... }
}
```

The sorting predicate builder at [packages/orama/src/components/facets.ts:16-26]() provides ascending (`sortAsc`) or descending (`sortDesc`) comparators. String facets are sorted at [packages/orama/src/components/facets.ts:119-128]() using `Object.entries().sort()` followed by slicing for limit/offset.

**Sources:** [packages/orama/src/components/facets.ts:16-132](), [packages/orama/tests/facets.test.ts:4-91]()

### Number Facets

Number facets use range-based bucketing. Users define non-overlapping ranges, and documents are counted into matching buckets:

```typescript
// Example: Price range facets
const results = await search(db, {
  term: 'laptop',
  facets: {
    price: {
      ranges: [
        { from: 0, to: 500 },
        { from: 500, to: 1000 },
        { from: 1000, to: 2000 }
      ]
    }
  }
})

// Result structure
results.facets = {
  price: {
    count: 3,            // Number of ranges
    values: {
      '0-500': 12,       // 12 documents in range
      '500-1000': 28,
      '1000-2000': 15
    }
  }
}
```

Implementation at [packages/orama/src/components/facets.ts:134-157]():
- Range keys are pre-initialized at [packages/orama/src/components/facets.ts:46-54]() to maintain user-specified order
- For each document value, checks `facetValue >= range.from && facetValue <= range.to` at [packages/orama/src/components/facets.ts:146]()
- Array values use deduplication to count each document only once per range at [packages/orama/src/components/facets.ts:137-152]()

**Sources:** [packages/orama/src/components/facets.ts:46-54](), [packages/orama/src/components/facets.ts:134-157](), [packages/orama/tests/facets.test.ts:92-157]()

### Array Property Support

All facet types support array properties (`string[]`, `number[]`, `boolean[]`, `enum[]`). Special handling prevents duplicate counting when a single document has multiple values:

```typescript
// Document with array property
{ 
  colors: ['red', 'blue', 'green'],
  price: [100, 200]  // Multiple prices in array
}

// For string[] facets: Each unique value counted once
facets.colors = {
  values: { 'red': 1, 'blue': 1, 'green': 1 }
}

// For number[] facets with ranges: Each document counted once per range
facets.price = {
  values: { '0-150': 1, '150-250': 1 }  // Same doc in both ranges
}
```

The deduplication mechanism uses `alreadyInsertedValues: Set<string>` at [packages/orama/src/components/facets.ts:78-105]() to track which range/value keys have already been incremented for the current document.

**Sources:** [packages/orama/src/components/facets.ts:77-105](), [packages/orama/tests/array.test.ts:43-113](), [packages/orama/tests/facets.test.ts:159-213]()

---

## Grouping System

Grouping organizes search results into categories based on one or more property values. Unlike facets which return counts, groups return the actual documents or custom aggregations.

### Grouping Architecture

```mermaid
graph TB
    SearchResults["Search Results<br/>(TokenScore[])"]
    ConvertIDs["getDocumentIdFromInternalId()<br/>Convert to external IDs"]
    FetchDocs["documentsStore.getMultiple()<br/>Fetch documents (already sorted)"]
    
    ValidateProps["Validate Properties<br/>Check schema types<br/>(string, number, boolean only)"]
    
    subgraph "Property Value Extraction"
        ExtractValues["For each property:<br/>Collect unique values"]
        BuildGroups["Build PropertyGroup<br/>{ property, perValue: { value: { indexes, count } } }"]
        ApplyLimit["Apply maxResult limit<br/>per value during extraction"]
    end
    
    CalcCombinations["calculateCombination()<br/>Cartesian product of values"]
    
    subgraph "Group Formation"
        IntersectIndexes["intersect() document indexes<br/>across all properties"]
        FilterEmpty["Filter empty groups<br/>(indexes.length === 0)"]
    end
    
    subgraph "Result Aggregation"
        DefaultReduce["DEFAULT_REDUCE<br/>Array of Result objects"]
        CustomReduce["Custom reduce.reducer<br/>User-defined aggregation"]
        CreateResults["For each group:<br/>Map indexes to documents<br/>Apply reducer"]
    end
    
    GroupResult["GroupResult[]<br/>{ values, result }"]
    
    SearchResults --> ConvertIDs
    ConvertIDs --> FetchDocs
    FetchDocs --> ValidateProps
    ValidateProps --> ExtractValues
    ExtractValues --> BuildGroups
    BuildGroups --> ApplyLimit
    ApplyLimit --> CalcCombinations
    CalcCombinations --> IntersectIndexes
    IntersectIndexes --> FilterEmpty
    FilterEmpty --> DefaultReduce
    FilterEmpty --> CustomReduce
    DefaultReduce --> CreateResults
    CustomReduce --> CreateResults
    CreateResults --> GroupResult
```

**Diagram: Grouping Process Flow**

The `getGroups()` function at [packages/orama/src/components/groups.ts:46-175]() implements this pipeline. Critical implementation points:

1. **Allowed Types**: Only scalar types (`string`, `number`, `boolean`) are allowed at [packages/orama/src/components/groups.ts:44-62]()
2. **Index-Based Processing**: Uses document array indexes (not IDs) to maintain sort order at [packages/orama/src/components/groups.ts:67-70]()
3. **Combination Generation**: Recursive `calculateCombination()` at [packages/orama/src/components/groups.ts:177-195]() produces Cartesian product
4. **Intersection Logic**: `intersect()` utility finds common indexes at [packages/orama/src/components/groups.ts:139]()

**Sources:** [packages/orama/src/components/groups.ts:46-196]()

### Basic Grouping

Single-property grouping organizes results by distinct values:

```typescript
// Group products by category
const results = await search(db, {
  term: 't-shirt',
  groupBy: {
    properties: ['category']
  },
  sortBy: {
    property: 'price',
    order: 'DESC'
  }
})

// Result structure
results.groups = [
  {
    values: ['men'],
    result: [
      { id: '1', score: 0.95, document: { category: 'men', ... } },
      { id: '2', score: 0.87, document: { category: 'men', ... } }
    ]
  },
  {
    values: ['women'],
    result: [
      { id: '3', score: 0.91, document: { category: 'women', ... } }
    ]
  }
]
```

The `result` array for each group is sorted according to the `sortBy` parameter because grouping preserves the sorted order from the search pipeline at [packages/orama/src/components/groups.ts:67-70]().

**Sources:** [packages/orama/tests/group.test.ts:4-85](), [packages/orama/src/components/groups.ts:65-70]()

### Multi-Property Grouping

Multiple properties create hierarchical groups via Cartesian product:

```typescript
// Group by design AND rank
const results = await search(db, {
  groupBy: {
    properties: ['design', 'rank']
  }
})

// Creates all combinations
results.groups = [
  { values: ['A', 3], result: [...] },  // design=A, rank=3
  { values: ['A', 4], result: [...] },  // design=A, rank=4
  { values: ['B', 4], result: [...] },  // design=B, rank=4
  { values: ['B', 5], result: [...] }   // design=B, rank=5
  // Empty combinations omitted
]
```

The combination calculation at [packages/orama/src/components/groups.ts:177-195]() recursively builds the product. Empty groups (no matching documents) are filtered at [packages/orama/src/components/groups.ts:142-144]().

**Sources:** [packages/orama/tests/group.test.ts:87-133](), [packages/orama/src/components/groups.ts:119-147]()

### Limiting Results Per Group

The `maxResult` parameter limits documents returned per group combination:

```typescript
const results = await search(db, {
  term: 't-shirt',
  groupBy: {
    properties: ['category'],
    maxResult: 3  // Max 3 items per category
  },
  sortBy: {
    property: 'price',
    order: 'DESC'
  }
})

// Each group contains at most 3 results
results.groups = [
  {
    values: ['men'],
    result: [
      // Top 3 most expensive men's t-shirts
      { id: '1', ... },
      { id: '2', ... },
      { id: '3', ... }
    ]
  }
]
```

The limit is applied during value extraction at [packages/orama/src/components/groups.ts:100-103]() to stop early once `perValue.count >= returnedCount`.

**Sources:** [packages/orama/tests/group.test.ts:48-84](), [packages/orama/src/components/groups.ts:72-117]()

### Custom Reducers

Custom reducers enable arbitrary aggregations beyond returning document arrays:

```typescript
interface AggregationValue {
  type: string
  colors: string[]
  avgPrice: number
}

const results = await search<typeof db, AggregationValue>(db, {
  groupBy: {
    properties: ['type'],
    reduce: {
      reducer: (groupValues, accumulator, item) => {
        const doc = item.document
        accumulator.type ||= doc.type
        accumulator.colors.push(doc.color)
        accumulator.avgPrice = 
          (accumulator.avgPrice * accumulator.count + doc.price) / 
          (accumulator.count + 1)
        accumulator.count++
        return accumulator
      },
      getInitialValue: () => ({ 
        type: '', 
        colors: [], 
        avgPrice: 0,
        count: 0 
      })
    }
  }
})

// Aggregated result per group
results.groups = [
  {
    values: ['t-shirt'],
    result: {  // Single aggregated object
      type: 't-shirt',
      colors: ['red', 'blue', 'green'],
      avgPrice: 24.99,
      count: 15
    }
  }
]
```

The reducer interface at [packages/orama/src/types.ts:1-1000]() defines:
- `reducer(groupValues, accumulator, item, index)`: Aggregation function called per document
- `getInitialValue(length)`: Factory for initial accumulator value

Default reducer at [packages/orama/src/components/groups.ts:36-42]() returns an array of `Result<Document>` objects.

**Sources:** [packages/orama/src/components/groups.ts:36-42](), [packages/orama/src/components/groups.ts:154-171](), [packages/orama/tests/group.test.ts:184-244]()

---

## Implementation Details

### Type System Integration

Both facets and groups validate property types against the schema:

```mermaid
graph LR
    SchemaTypes["Schema Property Types<br/>getSearchablePropertiesWithTypes()"]
    
    subgraph "Facets"
        FacetValidation["getFacets()"]
        FacetAllowed["Allowed:<br/>string, number, boolean, enum<br/>+ array variants"]
        FacetError["Throw: FACET_NOT_SUPPORTED"]
    end
    
    subgraph "Groups"
        GroupValidation["getGroups()"]
        GroupAllowed["Allowed:<br/>string, number, boolean<br/>(scalar only)"]
        GroupError1["Throw: UNKNOWN_GROUP_BY_PROPERTY"]
        GroupError2["Throw: INVALID_GROUP_BY_PROPERTY"]
    end
    
    SchemaTypes --> FacetValidation
    SchemaTypes --> GroupValidation
    FacetValidation --> FacetAllowed
    FacetValidation --> FacetError
    GroupValidation --> GroupAllowed
    GroupValidation --> GroupError1
    GroupValidation --> GroupError2
```

**Diagram: Type Validation in Facets and Groups**

**Facets validation** at [packages/orama/src/components/facets.ts:38-109]() uses a switch statement dispatching to type-specific builders. Unsupported types throw `FACET_NOT_SUPPORTED` error.

**Groups validation** at [packages/orama/src/components/groups.ts:54-63]() checks:
1. Property exists in schema (`UNKNOWN_GROUP_BY_PROPERTY`)
2. Type is in `ALLOWED_TYPES = ['string', 'number', 'boolean']` (`INVALID_GROUP_BY_PROPERTY`)

**Sources:** [packages/orama/src/components/facets.ts:38-109](), [packages/orama/src/components/groups.ts:44-63]()

### Nested Property Access

Both features support dot-notation for nested properties:

```typescript
const db = create({
  schema: {
    meta: {
      category: 'string',
      pricing: {
        range: 'string'
      }
    }
  }
})

// Access nested properties
search(db, {
  facets: {
    'meta.category': {},           // One level
    'meta.pricing.range': {}       // Two levels
  },
  groupBy: {
    properties: ['meta.category']
  }
})
```

The `getNested()` utility at [packages/orama/src/utils.ts:1-1000]() traverses object paths. It's used in:
- Facets at [packages/orama/src/components/facets.ts:67]()
- Groups at [packages/orama/src/components/groups.ts:90]()

**Sources:** [packages/orama/src/components/facets.ts:67](), [packages/orama/src/components/groups.ts:90]()

### Performance Considerations

**Facets Performance:**
- Single pass over result documents at [packages/orama/src/components/facets.ts:62-111]()
- String sorting only applied when needed at [packages/orama/src/components/facets.ts:119-128]()
- Array deduplication uses Set for O(1) lookups at [packages/orama/src/components/facets.ts:78-105]()

**Groups Performance:**
- Leverages pre-sorted results from search pipeline at [packages/orama/src/components/groups.ts:67-70]()
- Early termination with `maxResult` at [packages/orama/src/components/groups.ts:100-103]()
- Intersection uses Set operations for efficiency at [packages/orama/src/components/groups.ts:139]()
- Combination count: O(v₁ × v₂ × ... × vₙ) where vᵢ is unique values for property i

**Sources:** [packages/orama/src/components/facets.ts:62-132](), [packages/orama/src/components/groups.ts:67-175]()

---

## Search Pipeline Integration

Facets and groups execute in the post-processing phase after scoring and filtering:

```mermaid
graph LR
    Query["search() Query"]
    Execute["Execute Search<br/>Full-text/Vector/Hybrid"]
    Filter["WHERE Filtering<br/>Set Operations"]
    Score["BM25/Vector Scoring"]
    Threshold["Threshold Application"]
    Boost["Boost & Pinning"]
    Sort["Custom Sorting<br/>sortBy parameter"]
    
    Facets["getFacets()<br/>Aggregate counts"]
    Groups["getGroups()<br/>Organize results"]
    
    Paginate["Pagination<br/>limit, offset"]
    Fetch["Document Retrieval"]
    
    Results["SearchResult<br/>{ hits, count, facets, groups }"]
    
    Query --> Execute
    Execute --> Filter
    Filter --> Score
    Score --> Threshold
    Threshold --> Boost
    Boost --> Sort
    
    Sort --> Facets
    Sort --> Groups
    
    Facets --> Paginate
    Groups --> Paginate
    Paginate --> Fetch
    Fetch --> Results
```

**Diagram: Facets and Groups in Search Pipeline**

Key points:
1. Both operate on `TokenScore[]` arrays (internal IDs + scores) at [packages/orama/src/components/facets.ts:28-35]() and [packages/orama/src/components/groups.ts:48-65]()
2. Results are already sorted when facets/groups execute, preserving sort order
3. Groups maintain document order via index-based processing at [packages/orama/src/components/groups.ts:106]()
4. Pagination applies to `hits` array, not to facets/groups

**Sources:** [packages/orama/src/components/facets.ts:28-132](), [packages/orama/src/components/groups.ts:46-175]()

---

# Page: Result Pinning

# Result Pinning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)

</details>



Result pinning allows specific documents to be promoted to predetermined positions in search results based on query patterns. This feature enables editorial control over search rankings by defining rules that override natural relevance scoring when specific conditions are met.

For information about general search result ranking and scoring, see [Full-Text Search](#2.4), [Vector Search](#2.5), and [Hybrid Search](#2.6).

## Overview

The pinning system evaluates the search term against a collection of pattern-matching rules. When a rule's conditions match, specified documents are promoted to fixed positions in the result set, regardless of their natural relevance scores. Documents can be promoted from within the result set or injected from outside it.

Pinning is applied after search scoring and result merging but before pagination, ensuring promoted documents appear at their designated positions in the final results.

**Sources**: [packages/orama/src/components/pinning.ts:1-149](), [packages/orama/tests/pinning.test.ts:189-339]()

## Data Structures

### PinRule Structure

```mermaid
graph TB
    PinRule["PinRule"]
    PinRule --> id["id: string<br/>Unique rule identifier"]
    PinRule --> conditions["conditions: PinCondition[]<br/>Pattern matching criteria"]
    PinRule --> consequence["consequence"]
    
    consequence --> promote["promote: PinPromotion[]<br/>Documents to pin"]
    
    conditions --> PinCondition["PinCondition"]
    PinCondition --> anchoring["anchoring: PinAnchoring<br/>'is' | 'starts_with' | 'contains'"]
    PinCondition --> pattern["pattern: string<br/>Match pattern"]
    
    promote --> PinPromotion["PinPromotion"]
    PinPromotion --> doc_id["doc_id: DocumentID<br/>Target document"]
    PinPromotion --> position["position: number<br/>Target position (0-indexed)"]
```

**Sources**: [packages/orama/src/components/pinning.ts:3-21]()

### Anchoring Modes

| Mode | Behavior | Example |
|------|----------|---------|
| `is` | Exact match (case-insensitive) | Pattern `"laptop"` matches term `"laptop"` but not `"laptop bag"` |
| `starts_with` | Prefix match | Pattern `"laptop"` matches `"laptop bag"` and `"laptop computer"` |
| `contains` | Substring match | Pattern `"laptop"` matches `"best laptop"`, `"laptop deals"`, `"buy laptop"` |

All pattern matching is case-insensitive and trims whitespace for normalization.

**Sources**: [packages/orama/src/components/pinning.ts:65-79]()

### PinningStore

```typescript
interface PinningStore {
  sharedInternalDocumentStore: InternalDocumentIDStore
  rules: Map<string, PinRule>
}
```

The `PinningStore` maintains a map of rule IDs to rule definitions and holds a reference to the internal document ID store for ID resolution.

**Sources**: [packages/orama/src/components/pinning.ts:23-26]()

## Rule Management

### Public API Functions

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `insertPin(db, rule)` | Add new pinning rule | [packages/orama/src/components/pinning.ts:35-42]() |
| `updatePin(db, rule)` | Modify existing rule | [packages/orama/src/components/pinning.ts:44-51]() |
| `deletePin(db, ruleId)` | Remove rule | [packages/orama/src/components/pinning.ts:53-55]() |
| `getPin(db, ruleId)` | Retrieve specific rule | [packages/orama/src/components/pinning.ts:57-59]() |
| `getAllPins(db)` | List all rules | [packages/orama/src/components/pinning.ts:61-63]() |

### Rule Lifecycle

```mermaid
graph LR
    Create["insertPin()"]
    Read["getPin() / getAllPins()"]
    Update["updatePin()"]
    Delete["deletePin()"]
    
    Create --> |"Rule stored in<br/>orama.data.pinning.rules"| Store["Map<string, PinRule>"]
    Store --> Read
    Store --> Update
    Store --> Delete
    
    Create -.->|"Throws if ID exists"| ErrorExists["PINNING_RULE_ALREADY_EXISTS"]
    Update -.->|"Throws if ID missing"| ErrorNotFound["PINNING_RULE_NOT_FOUND"]
```

**Sources**: [packages/orama/src/components/pinning.ts:35-63](), [packages/orama/tests/pinning.test.ts:17-186]()

## Pattern Matching System

### Condition Evaluation Flow

```mermaid
graph TD
    Term["Search Term"]
    Normalize["Normalize Term<br/>.toLowerCase().trim()"]
    Rules["Iterate PinningStore.rules"]
    
    Term --> Normalize
    Normalize --> Rules
    
    Rules --> CheckConditions["For each rule:<br/>Check all conditions"]
    
    CheckConditions --> Condition1["Condition 1:<br/>matchesCondition()"]
    CheckConditions --> Condition2["Condition 2:<br/>matchesCondition()"]
    CheckConditions --> ConditionN["Condition N:<br/>matchesCondition()"]
    
    Condition1 --> ANDLogic["AND Logic:<br/>All must match"]
    Condition2 --> ANDLogic
    ConditionN --> ANDLogic
    
    ANDLogic -->|"All match"| RuleMatches["Add to matching rules"]
    ANDLogic -->|"Any fails"| Skip["Skip rule"]
    
    RuleMatches --> Result["Return PinRule[]"]
    Skip --> Rules
```

The `getMatchingRules()` function evaluates all stored rules against the search term, returning only those where all conditions match (AND logic).

**Sources**: [packages/orama/src/components/pinning.ts:65-103]()

### Example: Multiple Conditions

```typescript
const rule: PinRule = {
  id: 'winter_jacket_promo',
  conditions: [
    { anchoring: 'contains', pattern: 'winter' },
    { anchoring: 'contains', pattern: 'jacket' }
  ],
  consequence: {
    promote: [
      { doc_id: 'featured-item-1', position: 0 }
    ]
  }
}
```

This rule matches search terms like `"winter jacket"`, `"buy winter jacket"`, or `"best jacket for winter"`, but NOT `"winter coat"` or `"jacket"` alone.

**Sources**: [packages/orama/tests/pinning.test.ts:430-464]()

## Search Pipeline Integration

### Application Points

```mermaid
graph TB
    subgraph "Full-Text Search"
        FT_Search["innerFullTextSearch()"]
        FT_Scores["TokenScore[] results"]
        FT_Pin["applyPinningRules()"]
        FT_Fetch["fetchDocuments()"]
        
        FT_Search --> FT_Scores
        FT_Scores --> FT_Pin
        FT_Pin --> FT_Fetch
    end
    
    subgraph "Vector Search"
        V_Search["innerVectorSearch()"]
        V_Scores["TokenScore[] results"]
        V_Sort["sort()"]
        V_Pin["applyPinningRules()"]
        V_Fetch["Document retrieval"]
        
        V_Search --> V_Scores
        V_Scores --> V_Sort
        V_Sort --> V_Pin
        V_Pin --> V_Fetch
    end
    
    subgraph "Hybrid Search"
        H_Text["innerFullTextSearch()"]
        H_Vector["innerVectorSearch()"]
        H_Merge["mergeAndRankResults()"]
        H_Pin["applyPinningRules()"]
        H_Fetch["fetchDocuments()"]
        
        H_Text --> H_Merge
        H_Vector --> H_Merge
        H_Merge --> H_Pin
        H_Pin --> H_Fetch
    end
    
    FT_Pin --> Common["Common Logic:<br/>applyPinningRules()"]
    V_Pin --> Common
    H_Pin --> Common
```

Pinning is applied uniformly across all search modes after scoring/sorting but before pagination and document fetching.

**Sources**: [packages/orama/src/methods/search-hybrid.ts:39-42](), [packages/orama/src/methods/search-vector.ts:56-59]()

### applyPinningRules Implementation

The `applyPinningRules` function in the pinning manager component:

1. Retrieves matching rules for the search term via `getMatchingRules()`
2. Collects all promotions from matching rules
3. Creates a map of internal document IDs to their original positions
4. Inserts promoted documents at their specified positions
5. Removes duplicates (promoted documents appear only once)
6. Assigns score 0 to documents promoted from outside the result set

**Sources**: [packages/orama/src/components/pinning-manager.ts]() (imported in [packages/orama/src/methods/search-hybrid.ts:17]())

### Example: Pinning in Hybrid Search

```mermaid
sequenceDiagram
    participant User
    participant hybridSearch
    participant innerHybridSearch
    participant applyPinningRules
    participant pinningStore
    participant fetchDocuments
    
    User->>hybridSearch: search(term: "laptop")
    hybridSearch->>innerHybridSearch: Execute search
    innerHybridSearch->>innerHybridSearch: Merge text + vector results
    Note over innerHybridSearch: Results: [(3, 0.95), (1, 0.89), (5, 0.82)]
    
    innerHybridSearch->>applyPinningRules: Apply pinning
    applyPinningRules->>pinningStore: getMatchingRules("laptop")
    pinningStore-->>applyPinningRules: [Rule: promote doc 7 to pos 0]
    applyPinningRules->>applyPinningRules: Insert doc 7 at position 0
    Note over applyPinningRules: Results: [(7, 0), (3, 0.95), (1, 0.89), (5, 0.82)]
    
    applyPinningRules-->>hybridSearch: Pinned TokenScore[]
    hybridSearch->>fetchDocuments: Fetch with limit/offset
    fetchDocuments-->>User: Results with pinned documents
```

**Sources**: [packages/orama/src/methods/search-hybrid.ts:38-43]()

## Pinning Behavior

### Position Handling

| Scenario | Behavior |
|----------|----------|
| Document in results, pinned to earlier position | Document moved to specified position, original position removed |
| Document in results, pinned to later position | Document moved to specified position, original position removed |
| Document outside results | Document injected at specified position with score 0 |
| Multiple documents pinned to same position | First promotion takes precedence, subsequent promotions shift |
| Position exceeds result length | Document appended at end of results |
| Same document pinned multiple times | Document appears only once at first specified position |

**Sources**: [packages/orama/tests/pinning.test.ts:530-622]()

### Result Count

The `count` field in search results includes both naturally matched documents and promoted documents:

```typescript
// Natural results: 5 documents
// Promoted from outside: 2 documents
// Total count: 7 documents
```

This ensures pagination calculations account for all visible results.

**Sources**: [packages/orama/tests/pinning.test.ts:257-289]()

## Serialization

### Save and Load

The pinning state is included in database serialization:

```typescript
export interface RawData {
  internalDocumentIDStore: unknown
  index: unknown
  docs: unknown
  sorting: unknown
  pinning: unknown  // Serialized pinning rules
  language: Language
}
```

The `IPinning` interface provides `save()` and `load()` methods:

```typescript
function save<R = unknown>(store: PinningStore): R {
  return {
    rules: Array.from(store.rules.entries())
  } as R
}

function load<R = unknown>(
  sharedInternalDocumentStore: InternalDocumentIDStore, 
  raw: R
): PinningStore {
  const rawStore = raw as SerializablePinningStore
  return {
    sharedInternalDocumentStore,
    rules: new Map(rawStore?.rules ?? [])
  }
}
```

Pinning rules persist across save/load operations, maintaining promotional configurations.

**Sources**: [packages/orama/src/components/pinning.ts:105-122](), [packages/orama/src/methods/serialization.ts:4-31](), [packages/orama/tests/pinning.test.ts:466-528]()

## Component Initialization

```mermaid
graph TB
    create["create() function"]
    createPinning["createPinning()"]
    IPinning["IPinning interface"]
    PinningStore["PinningStore instance"]
    
    create --> createPinning
    createPinning --> IPinning
    
    IPinning --> |"Returns implementation"| Impl["Implementation object:<br/>create, addRule, updateRule,<br/>removeRule, getRule,<br/>getAllRules, getMatchingRules,<br/>load, save"]
    
    Impl --> |"Stored in"| oramaPinning["orama.pinning"]
    
    oramaPinning --> |"create() called"| PinningStore
    PinningStore --> |"Stored in"| oramaData["orama.data.pinning"]
    
    OBJECT_COMPONENTS["OBJECT_COMPONENTS array"] -.-> |"Includes 'pinning'"| Validation["Component validation"]
```

The pinning component follows the standard Orama component pattern:

1. `createPinning()` returns an `IPinning` interface implementation
2. During database creation, `orama.pinning` stores the component
3. `orama.pinning.create()` initializes the `PinningStore`
4. The store is saved in `orama.data.pinning`

**Sources**: [packages/orama/src/methods/create.ts:9](), [packages/orama/src/methods/create.ts:132](), [packages/orama/src/methods/create.ts:155](), [packages/orama/src/methods/create.ts:205](), [packages/orama/src/components/hooks.ts:14]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



Serialization in Orama provides the ability to persist an entire database instance to a portable format and restore it later. This enables use cases such as pre-building indexes at build-time for client-side search, creating database backups, or transferring indexes between environments.

For advanced serialization formats and file system operations, see the `@orama/plugin-data-persistence` plugin (covered in [3.5](#3.5)). This page covers the core serialization APIs built into `@orama/orama`.

---

## Purpose and Scope

The core serialization system exports two primary functions: `save()` and `load()`. These functions serialize and deserialize all components of an Orama instance, including:

- **Index structures** (RadixTree, AVLTree, VectorIndex, etc.)
- **Document storage**
- **Sorting data**
- **Pinning rules**
- **Internal document ID mappings**
- **Tokenizer language configuration**

The serialization format is component-agnostic, meaning each component (index, documents store, sorter, pinning) is responsible for its own serialization logic.

Sources: [packages/orama/src/methods/serialization.ts:1-32]()

---

## RawData Format

The `RawData` interface defines the structure of a serialized Orama instance. This is the return type of `save()` and the input type of `load()`.

```typescript
interface RawData {
  internalDocumentIDStore: unknown
  index: unknown
  docs: unknown
  sorting: unknown
  pinning: unknown
  language: Language
}
```

### RawData Structure

```mermaid
graph TB
    RawData["RawData Object"]
    
    InternalDocIDStore["internalDocumentIDStore<br/>Document ID mappings"]
    Index["index<br/>All index structures"]
    Docs["docs<br/>Document storage"]
    Sorting["sorting<br/>Sort indices"]
    Pinning["pinning<br/>Pinning rules"]
    Language["language<br/>Tokenizer language"]
    
    RawData --> InternalDocIDStore
    RawData --> Index
    RawData --> Docs
    RawData --> Sorting
    RawData --> Pinning
    RawData --> Language
    
    Index --> RadixTrees["RadixTree nodes<br/>for strings"]
    Index --> AVLTrees["AVLTree nodes<br/>for numbers"]
    Index --> VectorIndexes["VectorIndex (HNSW)<br/>for vectors"]
    Index --> FlatTrees["FlatTree<br/>for enums"]
    Index --> BKDTrees["BKDTree<br/>for geopoints"]
    
    Docs --> DocMap["Document map<br/>id -> document"]
    
    Sorting --> SortIndices["Sort indices<br/>per property"]
    
    Pinning --> Rules["PinRule array"]
```

Each field in `RawData` is typed as `unknown` because the actual structure depends on the component implementations. This design allows plugins to override components with custom serialization formats.

Sources: [packages/orama/src/methods/serialization.ts:4-11]()

---

## Save Function

The `save()` function serializes an Orama instance by delegating to each component's `save()` method.

### Save Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant save["save(orama)"]
    participant IDStore["internalDocumentIDStore.save()"]
    participant Index["index.save()"]
    participant Docs["documentsStore.save()"]
    participant Sorter["sorter.save()"]
    participant Pin["pinning.save()"]
    participant RawData["RawData object"]
    
    User->>save: save(orama)
    save->>IDStore: save(internalDocumentIDStore)
    IDStore-->>save: serialized ID mappings
    save->>Index: save(orama.data.index)
    Index-->>save: serialized indexes
    save->>Docs: save(orama.data.docs)
    Docs-->>save: serialized documents
    save->>Sorter: save(orama.data.sorting)
    Sorter-->>save: serialized sort data
    save->>Pin: save(orama.data.pinning)
    Pin-->>save: serialized pinning rules
    save->>RawData: construct RawData
    RawData-->>User: return serialized data
```

### Implementation

The `save()` function is straightforward, calling each component's save method and collecting the results:

```typescript
export function save<T extends AnyOrama>(orama: T): RawData {
  return {
    internalDocumentIDStore: orama.internalDocumentIDStore.save(orama.internalDocumentIDStore),
    index: orama.index.save(orama.data.index),
    docs: orama.documentsStore.save(orama.data.docs),
    sorting: orama.sorter.save(orama.data.sorting),
    pinning: orama.pinning.save(orama.data.pinning),
    language: orama.tokenizer.language
  }
}
```

The serialized `RawData` object is typically JSON-serializable, though specific component implementations may use binary formats or other representations.

Sources: [packages/orama/src/methods/serialization.ts:22-31]()

---

## Load Function

The `load()` function deserializes a `RawData` object into an existing Orama instance. Unlike `save()`, which creates a new object, `load()` mutates the provided Orama instance.

### Load Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant load["load(orama, raw)"]
    participant IDStore["internalDocumentIDStore.load()"]
    participant Index["index.load()"]
    participant Docs["documentsStore.load()"]
    participant Sorter["sorter.load()"]
    participant Pin["pinning.load()"]
    participant Orama["orama instance"]
    
    User->>load: load(orama, rawData)
    load->>IDStore: load(orama, raw.internalDocumentIDStore)
    IDStore-->>load: restored
    load->>Index: load(internalDocumentIDStore, raw.index)
    Index-->>load: restored index
    load->>Orama: orama.data.index = restored
    load->>Docs: load(internalDocumentIDStore, raw.docs)
    Docs-->>load: restored docs
    load->>Orama: orama.data.docs = restored
    load->>Sorter: load(internalDocumentIDStore, raw.sorting)
    Sorter-->>load: restored sorting
    load->>Orama: orama.data.sorting = restored
    load->>Pin: load(internalDocumentIDStore, raw.pinning)
    Pin-->>load: restored pinning
    load->>Orama: orama.data.pinning = restored
    load->>Orama: orama.tokenizer.language = raw.language
    load-->>User: void (orama mutated)
```

### Implementation

The `load()` function restores the Orama instance by loading each component:

```typescript
export function load<T extends AnyOrama>(orama: T, raw: RawData): void {
  orama.internalDocumentIDStore.load(orama, raw.internalDocumentIDStore)
  orama.data.index = orama.index.load(orama.internalDocumentIDStore, raw.index)
  orama.data.docs = orama.documentsStore.load(orama.internalDocumentIDStore, raw.docs)
  orama.data.sorting = orama.sorter.load(orama.internalDocumentIDStore, raw.sorting)
  orama.data.pinning = orama.pinning.load(orama.internalDocumentIDStore, raw.pinning)
  orama.tokenizer.language = raw.language
}
```

**Important**: The target Orama instance must be created with the same schema and components as the original. The `load()` function does not validate schema compatibility.

Sources: [packages/orama/src/methods/serialization.ts:13-20]()

---

## Component Serialization Contract

Each component in Orama implements a `save()` and `load()` method as part of its interface. This enables the core serialization system to be component-agnostic.

### Component Save/Load Contract

| Component | Save Method | Load Method |
|-----------|-------------|-------------|
| **internalDocumentIDStore** | `save(store): unknown` | `load(orama, raw): void` |
| **index** | `save(index): unknown` | `load(store, raw): Index` |
| **documentsStore** | `save(docs): unknown` | `load(store, raw): DocumentsStore` |
| **sorter** | `save(sorting): unknown` | `load(store, raw): Sorter` |
| **pinning** | `save(pinning): unknown` | `load(store, raw): PinningStore` |

### Shared InternalDocumentIDStore

A critical aspect of deserialization is that the `internalDocumentIDStore` is loaded first and passed to all other components during load. This is because internal document IDs are used as keys throughout the index structures, and components need the restored ID mappings to properly reconstruct their internal state.

```mermaid
graph TB
    LoadProcess["load() function"]
    
    IDStore["1. Load internalDocumentIDStore<br/>Restore ID mappings"]
    
    IndexLoad["2. index.load(idStore, raw.index)<br/>Uses ID mappings"]
    DocsLoad["2. documentsStore.load(idStore, raw.docs)<br/>Uses ID mappings"]
    SortLoad["2. sorter.load(idStore, raw.sorting)<br/>Uses ID mappings"]
    PinLoad["2. pinning.load(idStore, raw.pinning)<br/>Uses ID mappings"]
    
    LoadProcess --> IDStore
    IDStore --> IndexLoad
    IDStore --> DocsLoad
    IDStore --> SortLoad
    IDStore --> PinLoad
```

Sources: [packages/orama/src/methods/serialization.ts:13-20]()

---

## Plugin-Specific Serialization

Plugins that override components (such as `@orama/plugin-qps` and `@orama/plugin-pt15`) provide custom `save()` and `load()` implementations to handle their specialized data structures.

### QPS Plugin Serialization

The QPS plugin uses a hybrid approach: it serializes non-string indexes using the default implementation and custom serialization for RadixTree-based string indexes.

**QPS Save Implementation:**
- Separates string indexes (RadixTree) from non-string indexes
- Serializes non-string indexes using default `Index.save()`
- Serializes RadixTree nodes using `RadixNode.toJSON()`
- Includes BM25 statistics (token quantums, token lengths)
- Returns a two-part array: `[nonStringData, stringData]`

**QPS Load Implementation:**
- Deserializes non-string indexes using default `Index.load()`
- Reconstructs RadixTree nodes using `RadixNode.fromJSON()`
- Restores BM25 statistics (converting token lengths back to Map)
- Merges both parts back into a single index structure

Sources: [packages/plugin-qps/src/index.ts:284-350]()

### PT15 Plugin Serialization

The PT15 plugin similarly separates string (position-based) indexes from other types:

**PT15 Save Implementation:**
- Filters indexes by type: "Position" vs others
- Serializes non-position indexes using default `Index.save()`
- Serializes position-based indexes as plain objects
- Returns a two-part array: `[nonStringData, positionIndexesArray]`

**PT15 Load Implementation:**
- Deserializes non-string indexes using default `Index.load()`
- Restores position-based indexes from plain objects
- Merges both parts back into unified index structure

Sources: [packages/plugin-pt15/src/index.ts:233-258]()

### Plugin Serialization Architecture

```mermaid
graph TB
    subgraph "Default Serialization"
        DefaultSave["Index.save()<br/>Handles all index types"]
        DefaultLoad["Index.load()<br/>Reconstructs all indexes"]
    end
    
    subgraph "QPS Plugin Serialization"
        QPSSave["qpsComponents.index.save()"]
        QPSLoad["qpsComponents.index.load()"]
        
        QPSSave --> SplitQPS["Split by type"]
        SplitQPS --> NonStringQPS["Non-string indexes<br/>Use Index.save()"]
        SplitQPS --> StringQPS["RadixTree indexes<br/>Use RadixNode.toJSON()"]
        SplitQPS --> StatsQPS["BM25 statistics<br/>tokenQuantums, tokensLength"]
        
        QPSLoad --> MergeQPS["Merge parts"]
        NonStringQLd["Deserialize non-string<br/>Index.load()"] --> MergeQPS
        StringQLd["Deserialize RadixTree<br/>RadixNode.fromJSON()"] --> MergeQPS
        StatsQLd["Restore statistics<br/>Map reconstruction"] --> MergeQPS
    end
    
    subgraph "PT15 Plugin Serialization"
        PT15Save["pt15Components.index.save()"]
        PT15Load["pt15Components.index.load()"]
        
        PT15Save --> SplitPT15["Split by type"]
        SplitPT15 --> NonStringPT15["Non-position indexes<br/>Use Index.save()"]
        SplitPT15 --> PosPT15["Position indexes<br/>Plain objects"]
        
        PT15Load --> MergePT15["Merge parts"]
        NonStringPLd["Deserialize non-position<br/>Index.load()"] --> MergePT15
        PosPLd["Restore positions<br/>Object.fromEntries()"] --> MergePT15
    end
```

Sources: [packages/plugin-qps/src/index.ts:284-350](), [packages/plugin-pt15/src/index.ts:233-258]()

---

## Usage Examples

### Basic Save and Load

```javascript
import { create, insertMultiple, save, load, search } from '@orama/orama'

// Create and populate database
const db = create({
  schema: {
    title: 'string',
    year: 'number'
  }
})

await insertMultiple(db, [
  { title: 'The Matrix', year: 1999 },
  { title: 'Inception', year: 2010 }
])

// Serialize
const rawData = save(db)

// Persist (e.g., to JSON)
const serialized = JSON.stringify(rawData)

// Later, restore
const db2 = create({
  schema: {
    title: 'string',
    year: 'number'
  }
})

load(db2, JSON.parse(serialized))

// Search works immediately
const results = await search(db2, { term: 'matrix' })
```

### Save and Load with Plugins

```javascript
import { create, save, load } from '@orama/orama'
import { pluginQPS } from '@orama/plugin-qps'

// Create with plugin
const db = create({
  schema: {
    name: 'string',
    age: 'number'
  },
  plugins: [pluginQPS()]
})

// ... insert documents ...

const rawData = save(db)

// Restore with same plugin
const db2 = create({
  schema: {
    name: 'string',
    age: 'number'
  },
  plugins: [pluginQPS()]
})

load(db2, rawData)
```

**Critical**: When loading a serialized database that used a plugin, you must create the target instance with the same plugin. Otherwise, the `load()` function will not know how to deserialize the custom component formats.

Sources: [packages/plugin-qps/test/index.test.ts:29-42]()

---

## Serialization in Framework Plugins

Framework integration plugins like `@orama/plugin-docusaurus-v3` and `@orama/plugin-vitepress` use serialization at build time to generate pre-built indexes that can be loaded client-side.

### Docusaurus Build-Time Serialization Flow

```mermaid
graph LR
    BuildTime["Build Time<br/>(Server)"]
    
    CreateDB["create() with<br/>DOCS_PRESET_SCHEMA"]
    Insert["insertMultiple()<br/>parsed content"]
    SaveDB["save()<br/>serialize to RawData"]
    Compress["gzip compression"]
    WriteFile["Write to<br/>orama-search-index-*.json.gz"]
    
    Runtime["Runtime<br/>(Browser)"]
    
    Fetch["Fetch gzipped file"]
    Decompress["Decompress"]
    CreateDB2["create() with<br/>same schema"]
    LoadDB["load(db, rawData)"]
    Search["search() ready"]
    
    BuildTime --> CreateDB
    CreateDB --> Insert
    Insert --> SaveDB
    SaveDB --> Compress
    Compress --> WriteFile
    
    WriteFile -.transferred.-> Fetch
    
    Runtime --> Fetch
    Fetch --> Decompress
    Decompress --> CreateDB2
    CreateDB2 --> LoadDB
    LoadDB --> Search
```

This pattern enables instant search without client-side indexing. The entire index is pre-computed at build time, serialized, compressed, and shipped as a static asset.

Sources: [README.md:1-289](), High-level architecture diagrams

---

## Pinning Rules Serialization

Pinning rules are serialized as part of the `RawData.pinning` field. The pinning component stores rules in a `Map<string, PinRule>`, which is serialized as an array of entries.

### Pinning Serialization Format

```typescript
// In-memory format
interface PinningStore {
  sharedInternalDocumentStore: InternalDocumentIDStore
  rules: Map<string, PinRule>
}

// Serialized format
type SerializablePinningStore = {
  rules: Array<[string, PinRule]>
}
```

The `save()` function converts the Map to an array of entries:

```typescript
export function save<R = unknown>(store: PinningStore): R {
  return {
    rules: Array.from(store.rules.entries())
  } as R
}
```

The `load()` function reconstructs the Map:

```typescript
export function load<R = unknown>(sharedInternalDocumentStore: InternalDocumentIDStore, raw: R): PinningStore {
  const rawStore = raw as SerializablePinningStore
  
  return {
    sharedInternalDocumentStore,
    rules: new Map(rawStore?.rules ?? [])
  }
}
```

Pinning rules are fully preserved through serialization, ensuring that promotional rules configured in the original database are restored in the loaded instance.

Sources: [packages/orama/src/components/pinning.ts:105-122](), [packages/orama/tests/pinning.test.ts:467-528]()

---

## Performance Considerations

### Serialization Performance

The `save()` operation traverses all index structures and documents, making it O(n) in the size of the database. For large databases (>100k documents), serialization may take several seconds.

**Optimization strategies:**
- Serialize at build time rather than runtime for production deployments
- Consider using `@orama/plugin-data-persistence` for binary formats (msgpack, dpack) which are more compact and faster to serialize/deserialize
- Compress serialized output (gzip typically achieves 60-80% reduction)

### Deserialization Performance

The `load()` operation is also O(n) and must reconstruct all tree structures. For client-side applications:
- Pre-compress serialized data (gzip)
- Consider lazy loading strategies for very large indexes
- Use service workers to cache deserialized instances

Sources: [packages/orama/src/methods/serialization.ts:1-32]()

---

## Common Patterns

### Build-Time Serialization Pattern

```javascript
// build-script.js (Node.js)
import { create, insertMultiple, save } from '@orama/orama'
import { writeFileSync } from 'node:fs'
import { gzipSync } from 'node:zlib'

// Build index
const db = create({ /* schema */ })
await insertMultiple(db, documents)

// Serialize
const rawData = save(db)
const json = JSON.stringify(rawData)
const compressed = gzipSync(json)

// Write to file
writeFileSync('dist/search-index.json.gz', compressed)
```

```javascript
// app.js (Browser)
import { create, load, search } from '@orama/orama'
import { gunzipSync } from 'fflate'

// Fetch and decompress
const response = await fetch('/search-index.json.gz')
const compressed = await response.arrayBuffer()
const json = gunzipSync(new Uint8Array(compressed))
const rawData = JSON.parse(new TextDecoder().decode(json))

// Restore
const db = create({ /* same schema */ })
load(db, rawData)

// Ready to search
const results = await search(db, { term: 'query' })
```

This pattern is used by all framework plugins (Docusaurus, VitePress, Astro, Nextra) to provide instant client-side search.

Sources: High-level architecture diagrams

---

## Limitations and Constraints

### Schema Compatibility

The `load()` function does not validate that the target Orama instance has a compatible schema with the serialized data. Loading incompatible data will cause runtime errors.

**Best practice**: Version your serialized data and verify schema compatibility before loading.

### Plugin Consistency

If the original database used custom components via plugins, the target instance must be created with the same plugins. There is no runtime validation of this requirement.

### Language Configuration

The tokenizer language is serialized and restored, but the tokenizer configuration (stemmer, stopwords, custom tokenizer function) is not. These must be provided when creating the target instance.

### Vector Indexes

Vector indexes (HNSW) serialize the entire graph structure, which can be very large for high-dimensional vectors. Consider the `includeVectors: false` option during search to exclude vector data from results if not needed.

Sources: [packages/orama/src/methods/serialization.ts:1-32](), [packages/orama/src/errors.ts:1-65]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



## Overview

The Orama Plugin System provides two primary extension mechanisms: **component override** and **lifecycle hooks**. Plugins can replace core components (such as the index, document store, or tokenizer) with custom implementations, or inject custom logic at specific points in the document and search lifecycle.

This page documents the plugin architecture, the `OramaPlugin` interface, component override mechanisms, lifecycle hooks, and provides examples of how plugins integrate with the core engine.

For information about specific official plugins, see [Plugin Architecture](#3.1).

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/components/hooks.ts:14-21]()

## Plugin Interface

### OramaPlugin Type

Plugins in Orama implement the `OramaPlugin` interface, which defines two optional methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `getComponents(schema)` | Returns components to override defaults | `Partial<ObjectComponents>` |
| Lifecycle hooks | Various hooks like `beforeInsert`, `afterSearch`, etc. | Functions registered via hook arrays |

A plugin object has a `name` property and can optionally provide:
- Component overrides via `getComponents()`
- Hook implementations that are automatically registered

### Plugin Structure

```typescript
interface OramaPlugin {
  name: string
  getComponents?: (schema: AnySchema) => Partial<ObjectComponents>
  // Lifecycle hooks are registered automatically via hook arrays
}
```

**Component Override Example** (plugin-qps):
```typescript
export function pluginQPS(): OramaPluginSync<unknown> {
  return {
    name: 'qps',
    getComponents(schema: AnySchema) {
      return qpsComponents(schema)
    }
  }
}
```

Sources: [packages/plugin-qps/src/index.ts:83-90](), [packages/orama/src/methods/create.ts:100-122]()

## Component Override Mechanism

### Replaceable Components

Orama defines several core components that plugins can replace. The `OBJECT_COMPONENTS` array defines which components are replaceable:

| Component | Purpose | Default Implementation |
|-----------|---------|------------------------|
| `tokenizer` | Text tokenization and normalization | `createTokenizer()` |
| `index` | Document indexing and search | `createIndex()` |
| `documentsStore` | Document storage | `createDocumentsStore()` |
| `sorter` | Result sorting | `createSorter()` |
| `pinning` | Result pinning rules | `createPinning()` |

### Component Registration Flow

**Diagram: Component Override During Database Creation**

```mermaid
flowchart TD
    A["create(options)"] --> B["Initialize default components"]
    B --> C["Loop through plugins"]
    C --> D{"Plugin has getComponents()?"}
    D -->|No| C
    D -->|Yes| E["Call plugin.getComponents(schema)"]
    E --> F["Get plugin components"]
    F --> G{"Component already defined?"}
    G -->|Yes| H["Throw PLUGIN_COMPONENT_CONFLICT error"]
    G -->|No| I["Merge plugin components"]
    I --> C
    C --> J["Components merged into Orama instance"]
    J --> K["Initialize data structures"]
    K --> L["Register hooks"]
    L --> M["Return Orama instance"]
```

When `create()` is called, plugins are processed in order:

1. Each plugin's `getComponents()` method is called with the schema
2. Returned components are checked for conflicts (same component defined by multiple plugins)
3. Plugin components override defaults
4. The merged components are used to initialize the database

**Conflict Detection**: If multiple plugins try to override the same component, an error is thrown:

```
PLUGIN_COMPONENT_CONFLICT: The component "index" is already defined. 
The plugin "plugin-name" is trying to redefine it.
```

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/components/hooks.ts:14](), [packages/orama/src/errors.ts:47]()

### Example: Plugin QPS Component Override

The QPS plugin (`@orama/plugin-qps`) demonstrates component override by replacing the default `index` component:

**Plugin Structure**:
```typescript
function qpsComponents(schema: AnySchema): Partial<ObjectComponents> {
  return {
    index: {
      create: function create() { /* custom implementation */ },
      insert: function insert(...) { /* custom implementation */ },
      remove: function remove(...) { /* custom implementation */ },
      search: function search(...) { /* custom implementation */ },
      searchByWhereClause: function searchByWhereClause(...) { /* custom implementation */ },
      getSearchableProperties: function(...) { /* custom implementation */ },
      load: function load(...) { /* custom implementation */ },
      save: function save(...) { /* custom implementation */ }
    }
  }
}
```

The QPS index component:
- Replaces string indexing with a RadixTree-based approach optimized for descriptive text
- Delegates non-string types (numbers, booleans, etc.) to default implementations
- Provides custom search algorithms with different performance characteristics

Sources: [packages/plugin-qps/src/index.ts:92-350]()

## Lifecycle Hooks

### Available Hooks

Orama provides lifecycle hooks that allow plugins to inject custom logic at specific execution points. The `AVAILABLE_PLUGIN_HOOKS` constant defines all available hooks:

| Hook | Execution Point | Parameters | Use Case |
|------|-----------------|------------|----------|
| `beforeInsert` | Before a document is inserted | `(orama, id, doc)` | Modify document, generate embeddings |
| `afterInsert` | After a document is inserted | `(orama, id, doc)` | Trigger side effects, logging |
| `beforeRemove` | Before a document is removed | `(orama, id)` | Cleanup, validation |
| `afterRemove` | After a document is removed | `(orama, id)` | Logging, cache invalidation |
| `beforeUpdate` | Before a document is updated | `(orama, id, doc)` | Modify document |
| `afterUpdate` | After a document is updated | `(orama, id, doc)` | Index recalculation |
| `beforeSearch` | Before a search is executed | `(orama, params, language)` | Modify query, generate embeddings |
| `afterSearch` | After a search is executed | `(orama, params, language, results)` | Send analytics, modify results |
| `beforeInsertMultiple` | Before batch insert | `(orama, docs)` | Batch preprocessing |
| `afterInsertMultiple` | After batch insert | `(orama, docs)` | Batch post-processing |
| `afterCreate` | After database creation | `(orama)` | Initialize plugin state |

### Hook Registration

Hooks are automatically registered when plugins are passed to `create()`:

**Diagram: Hook Registration Flow**

```mermaid
flowchart TD
    A["create(options)"] --> B["Merge plugin components"]
    B --> C["Initialize data structures"]
    C --> D["Loop through AVAILABLE_PLUGIN_HOOKS"]
    D --> E["For each hook type"]
    E --> F["Call getAllPluginsByHook(orama, hookType)"]
    F --> G["Collect all plugin functions for this hook"]
    G --> H["Append to orama[hookType] array"]
    H --> D
    D --> I["Execute afterCreate hooks"]
    I --> J["Return Orama instance"]
```

Plugins expose hooks by implementing them as methods. During `create()`, these hooks are collected and stored in arrays on the Orama instance:

```typescript
for (const hook of AVAILABLE_PLUGIN_HOOKS) {
  orama[hook] = (orama[hook] ?? []).concat(getAllPluginsByHook(orama, hook))
}
```

### Hook Execution

Hooks are executed in registration order. The execution can be synchronous or asynchronous:

**Synchronous Execution**: If no hooks are async, they execute synchronously in a loop.

**Asynchronous Execution**: If any hook is async, all hooks are awaited sequentially.

**Example: beforeSearch Hook Execution**

```typescript
async function executeSearchAsync(): Promise<Results<ResultDocument>> {
  if (orama.beforeSearch) {
    await runBeforeSearch(orama.beforeSearch, orama, params, language)
  }
  
  const results = performSearchLogic()
  
  if (orama.afterSearch) {
    await runAfterSearch(orama.afterSearch, orama, params, language, results)
  }
  
  return results
}
```

The `runBeforeSearch()` function iterates through all registered hooks:

```typescript
export function runBeforeSearch<T extends AnyOrama>(
  hooks: BeforeSearch<T>[],
  db: T,
  params: SearchParams<T, TypedDocument<any>>,
  language: string | undefined
): Promise<void> | void {
  const needAsync = hooks.some(isAsyncFunction)
  if (needAsync) {
    return (async () => {
      for (const hook of hooks) {
        await hook(db, params, language)
      }
    })()
  } else {
    for (const hook of hooks) {
      hook(db, params, language)
    }
  }
}
```

Sources: [packages/orama/src/methods/create.ts:208-215](), [packages/orama/src/components/hooks.ts:89-107](), [packages/orama/src/methods/search-hybrid.ts:82-94]()

### Example: Embeddings Plugin Hook Usage

The `@orama/plugin-embeddings` plugin demonstrates hook usage without component override. It uses `beforeInsert` and `beforeSearch` hooks to generate embeddings:

**beforeInsert Hook**: Generates embeddings for document properties and stores them in the specified vector field.

**beforeSearch Hook**: When `mode` is `'vector'` or `'hybrid'`, generates an embedding for the search term and injects it into the search parameters.

This allows the plugin to add vector search capabilities without replacing any core components.

Sources: [README.md:173-217](), [packages/orama/README.md:173-214]()

## Plugin Execution Flow

### Search Pipeline with Hooks

**Diagram: Search Execution with Plugin Hooks**

```mermaid
flowchart TD
    A["search(db, params)"] --> B{"beforeSearch hooks exist?"}
    B -->|Yes| C["Execute beforeSearch hooks sequentially"]
    B -->|No| D["Start search logic"]
    C --> D
    D --> E["innerHybridSearch / innerFullTextSearch / innerVectorSearch"]
    E --> F["Merge and rank results"]
    F --> G["applyPinningRules"]
    G --> H["Calculate facets if requested"]
    H --> I["Apply grouping if requested"]
    I --> J["Apply pagination (offset, limit)"]
    J --> K["Fetch documents from documentsStore"]
    K --> L["removeVectorsFromHits if needed"]
    L --> M{"afterSearch hooks exist?"}
    M -->|Yes| N["Execute afterSearch hooks sequentially"]
    M -->|No| O["Return results"]
    N --> O
```

This flow shows how hooks integrate into the search pipeline:
1. `beforeSearch` hooks execute before any search logic
2. Core search logic executes (with potential custom components)
3. `afterSearch` hooks execute after results are prepared
4. Results are returned

Sources: [packages/orama/src/methods/search-hybrid.ts:82-103](), [packages/orama/src/components/hooks.ts:67-87]()

### Insert Pipeline with Hooks

**Diagram: Document Insert with Plugin Hooks**

```mermaid
flowchart TD
    A["insert(db, doc)"] --> B{"beforeInsert hooks exist?"}
    B -->|Yes| C["Execute beforeInsert hooks"]
    B -->|No| D["Validate document against schema"]
    C --> D
    D --> E["Get or assign document ID"]
    E --> F["Store document in documentsStore"]
    F --> G["Index document properties"]
    G --> H["Update sorting structures"]
    H --> I{"afterInsert hooks exist?"}
    I -->|Yes| J["Execute afterInsert hooks"]
    I -->|No| K["Return document ID"]
    J --> K
```

The insert pipeline demonstrates:
1. `beforeInsert` hooks can modify the document (e.g., generate embeddings)
2. Core insert logic stores and indexes the document
3. `afterInsert` hooks can trigger side effects (e.g., analytics)

Sources: [packages/orama/src/methods/create.ts:176-195]()

## Plugin Examples

### Component Override: QPS Plugin

The QPS plugin (`@orama/plugin-qps`) demonstrates pure component override without using hooks. It replaces the default index component with a custom RadixTree-based implementation optimized for string search:

**Key Implementation Details**:

| Method | Purpose | Custom Behavior |
|--------|---------|-----------------|
| `create()` | Initialize index structure | Creates `QPSIndex` with RadixTree nodes for strings |
| `insert()` | Insert document values | Uses `insertString()` for strings, delegates to default for other types |
| `remove()` | Remove document values | Uses `removeString()` for strings, delegates to default for other types |
| `search()` | Execute search | Custom search algorithm via `searchString()` |
| `searchByWhereClause()` | Filter by WHERE conditions | Custom string filtering, delegates non-strings to default |

**Selective Override**: The QPS plugin only overrides string indexing. For other data types (numbers, booleans, geopoints, vectors), it delegates to the default `Index` implementation:

```typescript
if (!(schemaType === 'string' || schemaType === 'string[]')) {
  return Index.insert(
    implementation as unknown as IIndex<Index.Index>,
    indexDatastorage as unknown as Index.Index,
    prop, id, internalId, value, schemaType, language, tokenizer, docsCount
  )
}
```

**Save/Load Support**: The plugin implements custom serialization for its RadixTree structures while using default serialization for non-string indexes.

Sources: [packages/plugin-qps/src/index.ts:92-350]()

### Hook Usage: Analytics Plugin

The `@orama/plugin-analytics` plugin demonstrates hook-only usage via the `afterSearch` hook to send search telemetry without modifying core components:

**Configuration**:
```javascript
import { pluginAnalytics } from '@orama/plugin-analytics'

const db = await create({
  schema: { /* ... */ },
  plugins: [
    pluginAnalytics({
      apiKey: '<API-KEY>',
      endpoint: '<ENDPOINT>'
    })
  ]
})
```

**Behavior**: After each search completes, the plugin sends analytics data to a configured endpoint. This happens asynchronously without affecting search performance or results.

Sources: [packages/plugin-analytics/README.md:13-29]()

### Hook Usage: Secure Proxy Plugin

The `@orama/plugin-secure-proxy` plugin uses multiple hooks to provide AI-powered features:

**beforeInsert Hook**: Generates embeddings for documents by calling a secure API endpoint.

**beforeSearch Hook**: When vector or hybrid search is requested, generates embeddings for the search term.

**Configuration**:
```javascript
import { pluginSecureProxy } from '@orama/plugin-secure-proxy'

const db = await create({
  schema: {
    title: 'string',
    description: 'string',
    embeddings: 'vector[384]'
  },
  plugins: [
    pluginSecureProxy({
      apiKey: 'xyz',
      embeddings: {
        defaultProperty: 'embeddings',
        model: 'orama/gte-small',
        onInsert: {
          generate: true,
          properties: ['title', 'description']
        }
      },
      chat: {
        model: 'openai/gpt-4o'
      }
    })
  ]
})
```

The plugin enables:
- Automatic embedding generation at insert-time
- Automatic embedding generation at search-time for vector/hybrid searches
- Chat/RAG capabilities via answer sessions

Sources: [packages/plugin-secure-proxy/README.md:13-41](), [README.md:222-262]()

## Writing Custom Plugins

### Basic Plugin Structure

A minimal plugin requires only a `name` property:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin'
  }
}
```

### Adding Component Override

To override components, implement `getComponents()`:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin',
    getComponents(schema: AnySchema) {
      return {
        tokenizer: {
          tokenize(text: string, language?: string): string[] {
            // Custom tokenization logic
            return text.toLowerCase().split(/\s+/)
          },
          language: 'custom'
        }
      }
    }
  }
}
```

### Adding Lifecycle Hooks

Hooks are implemented as methods on the plugin object. During `create()`, Orama automatically detects and registers them:

```typescript
export function myPlugin(): OramaPlugin {
  return {
    name: 'my-plugin',
    
    async beforeInsert(orama, id, doc) {
      // Modify document before insertion
      doc.timestamp = Date.now()
    },
    
    async afterSearch(orama, params, language, results) {
      // Send analytics after search
      console.log(`Search for "${params.term}" returned ${results.count} results`)
    }
  }
}
```

### Plugin Composition

Multiple plugins can be used together. They are processed in order, and their hooks execute in registration order:

```typescript
const db = create({
  schema: { /* ... */ },
  plugins: [
    pluginQPS(),         // Component override: custom index
    pluginAnalytics(),   // Hook: afterSearch for telemetry
    pluginEmbeddings()   // Hooks: beforeInsert, beforeSearch for vectors
  ]
})
```

**Execution Order**:
1. Component overrides are merged (conflicts throw errors)
2. Hooks from all plugins are collected
3. During operations, hooks execute in plugin registration order

Sources: [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/methods/create.ts:208-210]()

## Official Plugins

Orama provides several official plugins for common use cases:

### Indexing Algorithm Plugins

| Plugin | Description | Override |
|--------|-------------|----------|
| `@orama/plugin-qps` | RadixTree-based indexing for descriptive text | `index` component |
| `@orama/plugin-pt15` | Position-based storage indexing | `index` component |

See [Indexing Algorithm Plugins](#3.4) for details.

### Feature Plugins

| Plugin | Description | Mechanism |
|--------|-------------|-----------|
| `@orama/plugin-embeddings` | Local embedding generation via TensorFlow.js | `beforeInsert`, `beforeSearch` hooks |
| `@orama/plugin-secure-proxy` | Secure AI integration (embeddings, chat) | `beforeInsert`, `beforeSearch` hooks |
| `@orama/plugin-analytics` | Search telemetry collection | `afterSearch` hook |
| `@orama/plugin-match-highlight` | Search result highlighting | Result post-processing |

See [Embeddings Plugin](#3.6), [Secure Proxy Plugin](#6.3), [Analytics Plugin](#3.7), [Match Highlighting](#3.9) for details.

### Data Management Plugins

| Plugin | Description | Mechanism |
|--------|-------------|-----------|
| `@orama/plugin-data-persistence` | Index serialization (msgpack, dpack, seqproto) | Extends `save()`/`load()` |
| `@orama/plugin-parsedoc` | HTML/Markdown parsing for indexing | Document preprocessing |

See [Data Persistence](#3.5), [Document Parsing](#3.8) for details.

### Framework Integration Plugins

| Plugin | Description |
|--------|-------------|
| `@orama/plugin-docusaurus-v3` | Docusaurus v3 integration |
| `@orama/plugin-vitepress` | VitePress integration |
| `@orama/plugin-astro` | Astro integration |
| `@orama/plugin-nextra` | Nextra integration |

See [Docusaurus Integration](#3.2), [Framework Plugins](#3.3) for details.

Sources: [README.md:270-282]()

## Summary

The Orama Plugin System provides a flexible and extensible architecture for enhancing the core search engine functionality. Through various plugin categories, Orama can be integrated with different web frameworks, enhanced with additional features, and extended with data management capabilities.

For more information about specific plugins, please refer to the relevant documentation pages:
- For Docusaurus integration, see [Docusaurus Integration](#3.1)
- For VitePress integration, see [Vitepress Integration](#3.2)
- For match highlighting, see [Match Highlighting](#3.3)
- For data persistence, see [Data Persistence](#3.4)
- For embeddings generation, see [Embeddings Generation](#3.5)

Sources: [package.json:1-81]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



This document describes Orama's plugin architecture, which provides two primary extension mechanisms: **component override** for replacing core data structures and algorithms, and **lifecycle hooks** for injecting custom logic at specific execution points. This architecture enables modular extensibility without modifying the core engine.

For information about specific plugins (QPS, PT15, embeddings, etc.), see their individual pages under sections [3.2](#3.2) through [3.9](#3.9). For information about the core component interfaces being replaced, see [2.1](#2.1) (Database Creation).

---

## Plugin Interface

Orama plugins implement the `OramaPlugin` or `OramaPluginSync` interface, which defines two extension mechanisms:

```
OramaPlugin {
  name: string
  getComponents?: (schema) => Partial<ObjectComponents>
  beforeInsert?: Hook[]
  afterInsert?: Hook[]
  beforeSearch?: Hook[]
  afterSearch?: Hook[]
  // ... other hooks
}
```

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `name` | `string` | Plugin identifier, used in error messages and conflict detection |
| `getComponents()` | `function` | Returns replacement components (index, documentsStore, sorter, pinning, tokenizer) |
| `beforeInsert`, `afterInsert`, etc. | `Hook[]` | Lifecycle hook functions executed at specific operation points |

**Sources:** [packages/orama/src/types.ts:1-100](), [packages/orama/src/components/plugins.ts:1-50]()

---

## Component Override Mechanism

The component override mechanism allows plugins to replace entire subsystems by providing alternative implementations of core interfaces. During database initialization, `create()` calls each plugin's `getComponents()` function and merges the returned components.

### Component Merging Process

```mermaid
graph TB
    subgraph "create() Initialization"
        Start["Plugin Registration"]
        CheckMethod["Check plugin.getComponents exists"]
        CallMethod["Call plugin.getComponents(schema)"]
        ValidateKeys["Validate component keys"]
        CheckConflict["Check for component conflicts"]
        Merge["Merge into components object"]
        Error["Throw PLUGIN_COMPONENT_CONFLICT"]
    end
    
    subgraph "Component Types"
        ObjectComps["Object Components<br/>index, documentsStore,<br/>sorter, pinning, tokenizer"]
        FunctionComps["Function Components<br/>validateSchema, getDocumentIndexId,<br/>getDocumentProperties, formatElapsedTime"]
    end
    
    Start --> CheckMethod
    CheckMethod -->|exists| CallMethod
    CheckMethod -->|missing| Merge
    CallMethod --> ValidateKeys
    ValidateKeys --> CheckConflict
    CheckConflict -->|conflict detected| Error
    CheckConflict -->|no conflict| Merge
    
    CallMethod -.returns.-> ObjectComps
    ObjectComps --> Merge
    FunctionComps -.not overrideable by plugins.-> Merge
```

**Sources:** [packages/orama/src/methods/create.ts:100-122]()

### Implementation Details

The component merging logic in `create()` enforces strict conflict detection:

```typescript
// From create.ts lines 100-122
for (const plugin of plugins ?? []) {
  if (!('getComponents' in plugin)) {
    continue
  }
  
  const pluginComponents = plugin.getComponents(schema)
  const keys = Object.keys(pluginComponents)
  
  for (const key of keys) {
    if (components![key]) {
      throw createError('PLUGIN_COMPONENT_CONFLICT', key, plugin.name)
    }
  }
  
  components = {
    ...components,
    ...pluginComponents
  }
}
```

This ensures only one plugin can override each component, preventing undefined behavior from conflicting implementations.

**Overrideable Components:**

| Component | Interface | Purpose |
|-----------|-----------|---------|
| `index` | `IIndex` | Search index data structures and algorithms |
| `documentsStore` | `IDocumentsStore` | Document storage and retrieval |
| `sorter` | `ISorter` | Result sorting implementation |
| `pinning` | `IPinning` | Result pinning/promotion |
| `tokenizer` | `Tokenizer` | Text tokenization and processing |

**Sources:** [packages/orama/src/methods/create.ts:76-158](), [packages/orama/src/components/hooks.ts:14]()

### Example: QPS Plugin Component Override

The QPS plugin demonstrates selective component override, replacing only the string indexing algorithm while delegating other types to the default implementation:

```mermaid
graph LR
    subgraph "QPS Plugin getComponents()"
        QPSCreate["create()<br/>Initialize QPSIndexStorage"]
        QPSInsert["insert()<br/>If string/string[] use QPSIndex<br/>Else delegate to Index.insert"]
        QPSSearch["search()<br/>Use QPSIndex for strings<br/>BM25 scoring logic"]
        QPSLoad["load() / save()<br/>Serialize QPSIndex state"]
    end
    
    subgraph "QPSIndex Data Structure"
        RadixTree["RadixTree<br/>String token storage"]
        Stats["Statistics<br/>tokenQuantums, tokensLength"]
    end
    
    subgraph "Default Components"
        AVLTree["AVLTree<br/>Number indexing"]
        FlatTree["FlatTree<br/>Enum indexing"]
        BKDTree["BKDTree<br/>Geopoint indexing"]
    end
    
    QPSCreate --> QPSInsert
    QPSInsert --> QPSSearch
    QPSSearch --> QPSLoad
    
    QPSInsert -.string types.-> RadixTree
    QPSInsert -.other types.-> AVLTree
    QPSInsert -.other types.-> FlatTree
    
    RadixTree --> Stats
```

**Code Structure:**

```typescript
// From plugin-qps/src/index.ts lines 83-90
export function pluginQPS(): OramaPluginSync<unknown> {
  return {
    name: 'qps',
    getComponents(schema: AnySchema) {
      return qpsComponents(schema)
    }
  }
}
```

The `qpsComponents()` function returns an object with a single `index` property containing all required `IIndex` methods. String properties use the QPSIndex RadixTree-based algorithm, while non-string properties call the default `Index.insert()`, `Index.remove()`, etc.

**Sources:** [packages/plugin-qps/src/index.ts:83-350](), [packages/plugin-qps/src/algorithm.ts:1-100]()

---

## Lifecycle Hooks

Lifecycle hooks allow plugins to inject custom logic at specific execution points without replacing entire components. Hooks can be synchronous or asynchronous, and multiple plugins can register hooks for the same event.

### Available Hooks

Orama defines hooks for all major operations:

| Hook | Trigger Point | Parameters | Use Cases |
|------|---------------|------------|-----------|
| `afterCreate` | After database initialization | `(db)` | Resource allocation, external service initialization |
| `beforeInsert` | Before inserting a document | `(db, id, doc)` | Document preprocessing, validation |
| `afterInsert` | After inserting a document | `(db, id, doc)` | Cache invalidation, indexing side effects |
| `beforeSearch` | Before executing search | `(db, params, language)` | Query preprocessing, embedding generation |
| `afterSearch` | After search completes | `(db, params, language, results)` | Analytics, result post-processing |
| `beforeRemove`, `afterRemove` | Document removal | `(db, id, doc?)` | Cleanup operations |
| `beforeUpdate`, `afterUpdate` | Document updates | `(db, id, doc)` | Change tracking |
| `beforeUpsert`, `afterUpsert` | Upsert operations | `(db, id, doc)` | Conditional logic |
| `beforeInsertMultiple`, etc. | Batch operations | `(db, docsOrIds)` | Batch processing optimizations |

**Sources:** [packages/orama/src/components/plugins.ts:1-50](), [packages/orama/src/types.ts:200-300]()

### Hook Execution Model

Hooks execute in registration order with automatic async detection:

```mermaid
graph TB
    subgraph "Hook Registration (create)"
        PluginA["Plugin A"]
        PluginB["Plugin B"]
        PluginC["Plugin C"]
        Aggregate["Aggregate all hooks<br/>orama.beforeSearch = [A, B, C]"]
    end
    
    subgraph "Hook Execution (search)"
        DetectAsync["Detect if any hook is async<br/>hooks.some(isAsyncFunction)"]
        SyncPath["Synchronous Loop<br/>for (hook of hooks) hook()"]
        AsyncPath["Async Loop<br/>for (hook of hooks) await hook()"]
        Return["Continue to next phase"]
    end
    
    PluginA --> Aggregate
    PluginB --> Aggregate
    PluginC --> Aggregate
    
    Aggregate --> DetectAsync
    DetectAsync -->|all sync| SyncPath
    DetectAsync -->|any async| AsyncPath
    SyncPath --> Return
    AsyncPath --> Return
```

**Implementation:**

```typescript
// From hooks.ts lines 89-107
export function runBeforeSearch<T extends AnyOrama>(
  hooks: BeforeSearch<T>[],
  db: T,
  params: SearchParams<T, TypedDocument<any>>,
  language: string | undefined
): Promise<void> | void {
  const needAsync = hooks.some(isAsyncFunction)
  
  if (needAsync) {
    return (async () => {
      for (const hook of hooks) {
        await hook(db, params, language)
      }
    })()
  } else {
    for (const hook of hooks) {
      hook(db, params, language)
    }
  }
}
```

This pattern ensures synchronous operations remain fast while supporting asynchronous plugins when needed. Hooks execute sequentially in registration order, allowing later plugins to observe or modify the effects of earlier ones.

**Sources:** [packages/orama/src/components/hooks.ts:27-123](), [packages/orama/src/methods/search-hybrid.ts:82-102]()

### Hook Registration During Initialization

During `create()`, Orama aggregates hooks from all registered plugins:

```typescript
// From create.ts lines 208-210
for (const hook of AVAILABLE_PLUGIN_HOOKS) {
  orama[hook] = (orama[hook] ?? []).concat(getAllPluginsByHook(orama, hook))
}
```

This creates arrays of hook functions on the Orama instance, which are then executed at the appropriate points during operations like `search()`, `insert()`, etc.

**Sources:** [packages/orama/src/methods/create.ts:208-216]()

---

## Plugin Examples by Type

### Component Override: PT15 Plugin

The PT15 plugin provides an alternative indexing algorithm based on position storage rather than RadixTree:

**Architecture:**

```mermaid
graph TB
    subgraph "PT15 Plugin Components"
        PT15Create["create()<br/>Initialize PT15IndexStore"]
        PT15Insert["insert()<br/>Use PositionsStorage for strings"]
        PT15Search["search()<br/>Position-based matching"]
    end
    
    subgraph "PositionsStorage"
        TokenMap["Map<token, Map<docId, score>>"]
    end
    
    subgraph "Limitations"
        NoTolerance["Fuzzy matching not supported"]
        NoExact["Exact match not implemented"]
        NoFilters["String WHERE filters unsupported"]
    end
    
    PT15Create --> PT15Insert
    PT15Insert --> PT15Search
    PT15Insert --> TokenMap
    
    PT15Search -.throws on.-> NoTolerance
    PT15Search -.throws on.-> NoExact
    PT15Search -.throws on.-> NoFilters
```

**Sources:** [packages/plugin-pt15/src/index.ts:30-258](), [packages/plugin-pt15/src/algorithm.ts:1-100]()

### Hook-Based: Embeddings Plugin

The embeddings plugin uses `beforeInsert` and `beforeSearch` hooks to generate vector embeddings automatically:

```mermaid
graph LR
    subgraph "Plugin Configuration"
        Config["pluginEmbeddings({<br/>embeddings: {<br/>  defaultProperty: 'embeddings',<br/>  onInsert: { generate: true },<br/>  properties: ['description']<br/>}})"]
    end
    
    subgraph "beforeInsert Hook"
        Concat["Concatenate properties"]
        TFModel["TensorFlow.js<br/>Universal Sentence Encoder"]
        SetVector["Set document.embeddings"]
    end
    
    subgraph "beforeSearch Hook"
        CheckMode["Check if mode = vector/hybrid"]
        GenQuery["Generate query embedding"]
        SetParams["Set params.vector.value"]
    end
    
    Config --> Concat
    Concat --> TFModel
    TFModel --> SetVector
    
    Config --> CheckMode
    CheckMode --> GenQuery
    GenQuery --> SetParams
```

The plugin operates transparently, modifying documents and search parameters without replacing any core components.

**Sources:** [README.md:173-217](), [packages/orama/README.md:171-214]()

### Hook-Based: Analytics Plugin

The analytics plugin uses `afterSearch` hooks to collect telemetry:

```typescript
// Conceptual implementation
{
  name: 'analytics',
  afterSearch: async (db, params, language, results) => {
    await fetch(analyticsEndpoint, {
      method: 'POST',
      body: JSON.stringify({
        query: params.term,
        resultsCount: results.count,
        elapsed: results.elapsed.raw
      })
    })
  }
}
```

This pattern allows plugins to observe search behavior without affecting search logic or results.

**Sources:** [packages/plugin-analytics/README.md:1-36](), [README.md:274]()

---

## Plugin Composition

Multiple plugins can be registered simultaneously, with their effects combining:

```mermaid
graph TB
    subgraph "Example: Docusaurus Plugin Stack"
        ParseDoc["@orama/plugin-parsedoc<br/>Hooks: HTML/Markdown parsing"]
        Highlight["@orama/plugin-match-highlight<br/>Hooks: Result highlighting"]
        Analytics["@orama/plugin-analytics<br/>Hook: afterSearch telemetry"]
        SecureProxy["@orama/plugin-secure-proxy<br/>Hooks: Embedding generation"]
    end
    
    subgraph "Hook Execution Order"
        Create["create() merges all plugins"]
        BeforeInsert["beforeInsert: [ParseDoc, SecureProxy]"]
        AfterSearch["afterSearch: [Highlight, Analytics]"]
    end
    
    ParseDoc --> Create
    Highlight --> Create
    Analytics --> Create
    SecureProxy --> Create
    
    Create --> BeforeInsert
    Create --> AfterSearch
```

**Rules for Composition:**

1. **Component conflicts are forbidden**: Only one plugin may provide each component
2. **Hooks aggregate**: Multiple plugins can register hooks for the same event
3. **Execution order is registration order**: First plugin registered executes first
4. **Async detection is per-hook-type**: If any `beforeSearch` hook is async, all execute in async mode

**Example from Docusaurus v3:**

```typescript
// From plugin-docusaurus-v3 (conceptual)
const db = create({
  schema: DOCS_PRESET_SCHEMA,
  plugins: [
    pluginParsedoc(),      // Provides document parsing
    pluginHighlight(),     // Adds result highlighting
    pluginAnalytics({...}),// Adds telemetry
    pluginSecureProxy({...})// Adds AI capabilities
  ]
})
```

All four plugins work together without conflicts because:
- None override components (all use hooks)
- Their hooks operate on different data (parsing modifies docs, highlighting modifies results)
- Execution order doesn't create dependencies (each hook is independent)

**Sources:** [packages/plugin-docusaurus-v3/package.json:1-50](), [README.md:270-283]()

---

## Error Handling

The plugin system includes validation and error handling:

**Conflict Detection:**

```typescript
// From create.ts lines 113-116
for (const key of keys) {
  if (components![key]) {
    throw createError('PLUGIN_COMPONENT_CONFLICT', key, plugin.name)
  }
}
```

**Supported Components Validation:**

```typescript
// From create.ts lines 69-73
for (const rawKey of Object.keys(components)) {
  if (!OBJECT_COMPONENTS.includes(rawKey) && !FUNCTION_COMPONENTS.includes(rawKey)) {
    throw createError('UNSUPPORTED_COMPONENT', rawKey)
  }
}
```

**Error Codes:**

| Error Code | Trigger | Resolution |
|------------|---------|------------|
| `PLUGIN_COMPONENT_CONFLICT` | Multiple plugins override same component | Remove one plugin or combine their logic |
| `UNSUPPORTED_COMPONENT` | Plugin returns invalid component name | Fix component name in `getComponents()` |
| `PLUGIN_CRASHED` | Plugin initialization throws | Fix plugin implementation |

**Sources:** [packages/orama/src/errors.ts:1-65](), [packages/orama/src/methods/create.ts:42-74]()

---

## Summary

Orama's plugin architecture provides two complementary extension mechanisms:

1. **Component Override** (`getComponents()`): Replace core data structures and algorithms for alternative implementations (e.g., QPS/PT15 indexing)

2. **Lifecycle Hooks**: Inject custom logic at specific operation points without replacing components (e.g., embeddings generation, analytics)

This design enables modular extensibility while maintaining backward compatibility and preventing conflicts through strict validation. Plugins can be composed freely as long as they don't conflict on component overrides.

**Key Files:**
- Plugin interface: [packages/orama/src/types.ts:1-300]()
- Registration logic: [packages/orama/src/methods/create.ts:76-216]()
- Hook execution: [packages/orama/src/components/hooks.ts:1-124]()
- Example plugins: [packages/plugin-qps/src/index.ts](), [packages/plugin-pt15/src/index.ts]()

---

# Page: Docusaurus Integration

# Docusaurus Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/package.json](packages/plugin-docusaurus-v3/package.json)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [packages/plugin-vitepress/package.json](packages/plugin-vitepress/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



This document describes the Orama integration for Docusaurus documentation sites through the `@orama/plugin-docusaurus-v3` package. The plugin adds full-text, vector, and hybrid search capabilities to Docusaurus v3 websites by indexing documentation content and providing a search interface. For integration with Docusaurus v2, see the original `@orama/plugin-docusaurus` package.

## Overview

The `@orama/plugin-docusaurus-v3` package integrates Orama search functionality into Docusaurus v3 documentation sites. The plugin operates in two phases: a build-time phase that processes content and creates search indexes, and a runtime phase that provides search UI components. It supports both self-hosted (OSS) and cloud-hosted deployment models.

The plugin implements the Docusaurus `Plugin` interface, hooking into lifecycle methods `allContentLoaded` and `postBuild` to process documentation content during site builds. At runtime, it provides theme components that replace the default Docusaurus search bar.

**Package Architecture: Code Entity Mapping**

```mermaid
graph TB
    subgraph "Build-Time Entities"
        OramaPluginDocusaurus["OramaPluginDocusaurus()<br/>Plugin Factory"]
        allContentLoaded["allContentLoaded()<br/>Lifecycle Hook"]
        fetchOramaDocs["fetchOramaDocs()"]
        generateDocs["generateDocs()"]
        parseHTMLContent["parseHTMLContent()"]
        createOramaInstance["createOramaInstance()"]
        createOramaGzip["createOramaGzip()"]
        syncOramaIndex["syncOramaIndex()"]
        CloudManager["CloudManager<br/>@oramacloud/client"]
    end
    
    subgraph "Runtime Entities"
        OramaSearchWrapper["OramaSearchWrapper<br/>Theme Component"]
        useOrama["useOrama()<br/>Hook"]
        OramaSearchBox["OramaSearchBox<br/>@orama/react-components"]
        OramaSearchButton["OramaSearchButton<br/>@orama/react-components"]
        CollectionManager["CollectionManager<br/>@orama/core"]
    end
    
    subgraph "Docusaurus APIs"
        PluginInterface["Plugin<br/>Interface"]
        actions["actions.setGlobalData()"]
        usePluginData["usePluginData()"]
    end
    
    OramaPluginDocusaurus --> PluginInterface
    OramaPluginDocusaurus --> allContentLoaded
    allContentLoaded --> fetchOramaDocs
    fetchOramaDocs --> generateDocs
    generateDocs --> parseHTMLContent
    allContentLoaded --> createOramaInstance
    allContentLoaded --> createOramaGzip
    allContentLoaded --> syncOramaIndex
    syncOramaIndex --> CloudManager
    allContentLoaded --> actions
    
    OramaSearchWrapper --> usePluginData
    OramaSearchWrapper --> useOrama
    useOrama --> OramaSearchBox
    useOrama --> OramaSearchButton
    useOrama --> CollectionManager
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:311-380](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:120-140](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-128]()

## Installation and Configuration

### Installation

To add search functionality to your Docusaurus v3 site, install the plugin:

```bash
npm install @orama/plugin-docusaurus-v3
```

### Configuration

Add the plugin to your `docusaurus.config.js`:

```javascript
module.exports = {
  // ... other config
  plugins: [
    [
      '@orama/plugin-docusaurus-v3',
      {
        // Local (OSS) mode - default
        // No additional config needed
        
        // OR for cloud mode:
        cloud: {
          indexId: 'your-index-id',
          apiKey: 'your-api-key',
          deploy: 'default' // or 'snapshot-only'
        },
        
        // Optional: customize search UI
        searchbox: {
          placeholder: 'Search docs...',
          // other OramaSearchBox props
        },
        searchButton: {
          text: 'Search',
          // other button props
        },
        // Optional: analytics configuration
        plugins: {
          analytics: {
            enabled: true,
            apiKey: 'your-analytics-api-key',
            indexId: 'your-index-id'
          }
        }
      }
    ]
  ]
}
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:301-367](), [packages/plugin-docusaurus-v3/src/types.ts:1-64]()

## Build-Time Content Processing

The plugin's `allContentLoaded` lifecycle hook processes all Docusaurus content during site builds. This section details the complete build pipeline with code entity references.

**Build Pipeline Flow**

```mermaid
flowchart TD
    allContentLoaded["allContentLoaded({ actions, allContent })"]
    fetchOramaDocs["fetchOramaDocs(searchDataConfig, context)"]
    generateDocs["generateDocs({ siteDir, version, category, data })"]
    
    subgraph "Content Parsing"
        readFileSync["fs.readFileSync(source)"]
        matter["gray-matter(fileContent)"]
        writeMarkdownHeadingId["writeMarkdownHeadingId()"]
        MarkdownIt["new MarkdownIt().render()"]
        parseHTMLContent["parseHTMLContent({ html, path, ... })"]
    end
    
    subgraph "HTML Section Extraction"
        JSDOM["new JSDOM(html)"]
        querySelectorAll["document.querySelectorAll('h1, h2, ...')"]
        parseMarkdownHeadingId["parseMarkdownHeadingId(headerText)"]
    end
    
    subgraph "Index Generation"
        createOramaInstance["createOramaInstance(oramaDocs)"]
        create["create({ schema })"]
        insertMultiple["insertMultiple(db, oramaDocs)"]
    end
    
    subgraph "OSS Mode"
        save["save(oramaInstance)"]
        gzip["pako.gzip(serialized)"]
        writeFileSync["fs.writeFileSync()"]
    end
    
    subgraph "Cloud Mode"
        CloudManager["new CloudManager({ api_key })"]
        indexEmpty["index.empty()"]
        insertChunkDocumentsIntoIndex["insertChunkDocumentsIntoIndex()"]
        indexDeploy["index.deploy()"]
    end
    
    allContentLoaded --> fetchOramaDocs
    fetchOramaDocs --> generateDocs
    generateDocs --> readFileSync
    readFileSync --> matter
    matter --> writeMarkdownHeadingId
    writeMarkdownHeadingId --> MarkdownIt
    MarkdownIt --> parseHTMLContent
    
    parseHTMLContent --> JSDOM
    JSDOM --> querySelectorAll
    querySelectorAll --> parseMarkdownHeadingId
    
    parseHTMLContent --> createOramaInstance
    createOramaInstance --> create
    createOramaInstance --> insertMultiple
    
    insertMultiple --> save
    insertMultiple --> CloudManager
    
    save --> gzip
    gzip --> writeFileSync
    
    CloudManager --> indexEmpty
    indexEmpty --> insertChunkDocumentsIntoIndex
    insertChunkDocumentsIntoIndex --> indexDeploy
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:331-378](), [packages/plugin-docusaurus-v3/src/index.ts:17-106](), [packages/plugin-docusaurus-v3/src/index.ts:116-172]()

### Content Collection

The `fetchOramaDocs()` function processes three content sources from the `allContent` object:

| Content Source | Key in allContent | Processing |
|----------------|-------------------|------------|
| Documentation | `docusaurus-plugin-content-docs` | Iterates through `loadedVersions` and `docs` arrays |
| Blog Posts | `docusaurus-plugin-content-blog` | Processes `blogPosts` array with `metadata` |
| Static Pages | `docusaurus-plugin-content-pages` | Processes page array directly |

For each content item, `fetchOramaDocs()` calls `generateDocs()` with context including `siteDir`, `version`, `category`, and content `data`.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:191-282]()

### Markdown to Searchable Sections

The `generateDocs()` function implements a multi-stage transformation pipeline:

1. **File Reading**: Uses `readFileSync()` to load source files from disk
2. **Frontmatter Extraction**: `gray-matter` separates YAML frontmatter from content
3. **Heading ID Injection**: `writeMarkdownHeadingId()` adds explicit IDs to headings for anchor generation
4. **HTML Conversion**: `MarkdownIt().render()` converts Markdown to HTML
5. **Section Parsing**: `parseHTMLContent()` splits HTML into searchable sections

Sources: [packages/plugin-docusaurus-v3/src/index.ts:17-40]()

### HTML Section Extraction

The `parseHTMLContent()` function uses JSDOM to parse rendered HTML and extract sections:

```mermaid
flowchart LR
    HTML["HTML String"]
    JSDOM["new JSDOM(html)"]
    querySelectorAll["querySelectorAll('h1, h2, h3, h4, h5, h6')"]
    
    subgraph "For Each Header"
        parseId["parseMarkdownHeadingId(headerText)"]
        extractContent["Traverse nextElementSibling<br/>until next header"]
        createSection["Create OramaDoc<br/>{ title, content, path, ... }"]
    end
    
    HTML --> JSDOM
    JSDOM --> querySelectorAll
    querySelectorAll --> parseId
    parseId --> extractContent
    extractContent --> createSection
```

Each section becomes an `OramaDoc` with a `path` that includes a fragment identifier for direct navigation (e.g., `/docs/intro#getting-started`). The function uses `parseMarkdownHeadingId()` from `@docusaurus/utils` to extract clean titles and section IDs.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:42-106]()

### Index Creation

After all sections are extracted, the plugin creates an Orama database instance:

- **Schema**: Uses `DOCS_PRESET_SCHEMA` with fields: `title` (string), `content` (string), `path` (string), `section` (string), `category` (string), `version` (enum)
- **Bulk Insertion**: `insertMultiple(db, oramaDocs)` adds all documents in a single batch operation
- **Plugins**: Optionally includes `pluginAnalytics` if analytics configuration is provided

Sources: [packages/plugin-docusaurus-v3/src/utils.ts:53-64](), [packages/plugin-docusaurus-v3/src/constants.ts:1-10]()

## Search Modes

The plugin supports two modes of operation:

### Local (OSS) Mode

In local mode, the search index is:
1. Created during build time
2. Compressed using gzip
3. Included in the built site as a static asset
4. Loaded by the client when the search component is initialized

### Cloud Mode

In cloud mode, the plugin:
1. Creates the search index during build time
2. Uploads the index to Orama Cloud
3. Optionally deploys the index (`deploy: 'default'`)
4. Configures the client to use the cloud endpoint

The cloud mode provides additional features such as analytics and potentially the answer engine capabilities.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:116-148](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-118]()

## Client-Side Search UI

The plugin provides theme components that integrate with Docusaurus's theming system. These components are registered via `getThemePath()` and `getTypeScriptThemePath()` methods, which point to `dist/theme` and `src/theme` respectively.

### Component Hierarchy and Code Entities

```mermaid
flowchart TD
    OramaSearchWrapper["OramaSearchWrapper<br/>Default Export<br/>src/theme/SearchBar/index.tsx"]
    usePluginData["usePluginData('@orama/plugin-docusaurus-v3')"]
    useLocation["useLocation()<br/>@docusaurus/router"]
    
    OramaSearchWithDocs["OramaSearchWithDocs({ pluginId })"]
    OramaSearchNoDocs["OramaSearchNoDocs()"]
    
    useOrama["useOrama()<br/>Custom Hook"]
    useVersions["useVersions(pluginId)<br/>@docusaurus/plugin-content-docs/client"]
    useActiveVersion["useActiveVersion(pluginId)"]
    getPreferredVersion["getPreferredVersion(clientInstance)"]
    
    OramaSearchButton["OramaSearchButton<br/>@orama/react-components"]
    OramaSearchBox["OramaSearchBox<br/>@orama/react-components"]
    
    formatSearchParams["formatSearchParams(versionName, collectionManager)"]
    getColorMode["getColorMode()<br/>Reads html[data-theme]"]
    
    OramaSearchWrapper --> usePluginData
    OramaSearchWrapper --> useLocation
    OramaSearchWrapper --> OramaSearchWithDocs
    OramaSearchWrapper --> OramaSearchNoDocs
    
    OramaSearchWithDocs --> useOrama
    OramaSearchWithDocs --> useVersions
    OramaSearchWithDocs --> useActiveVersion
    OramaSearchWithDocs --> getPreferredVersion
    OramaSearchWithDocs --> formatSearchParams
    OramaSearchWithDocs --> getColorMode
    
    OramaSearchNoDocs --> useOrama
    OramaSearchNoDocs --> formatSearchParams
    OramaSearchNoDocs --> getColorMode
    
    OramaSearchWithDocs --> OramaSearchButton
    OramaSearchWithDocs --> OramaSearchBox
    OramaSearchNoDocs --> OramaSearchButton
    OramaSearchNoDocs --> OramaSearchBox
```

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:1-141]()

### Version-Aware Search Filtering

The `OramaSearchWithDocs` component implements version filtering through a series of fallbacks:

1. **Active Version**: Retrieved via `useActiveVersion(pluginId)` - the version currently being viewed
2. **Preferred Version**: Retrieved via `getPreferredVersion()` - user's saved preference from localStorage
3. **Default Version**: First version in `useVersions(pluginId)` array

The `formatSearchParams()` function adapts the query format based on whether `CollectionManager` (OramaCore) or legacy client is used:

```typescript
// OramaCore format (simpler)
{ version: versionName }

// Legacy format (Orama query syntax)
{ version: { eq: versionName } }
```

These parameters are passed to `OramaSearchBox` via the `searchParams.where` property, filtering results to the active documentation version.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:35-118](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts:12-36]()

### Dynamic Loading with useOrama Hook

The `useOrama()` hook manages search index initialization and configuration:

```mermaid
stateDiagram-v2
    [*] --> CheckBrowser
    CheckBrowser --> DetermineMode: isBrowser === true
    
    DetermineMode --> CloudMode: isCloudData(oramaData)
    DetermineMode --> OSSInMemory: oramaData.oramaDocs exists
    DetermineMode --> OSSFromFile: else
    
    CloudMode --> ConfigureCollectionManager: collectionId present
    CloudMode --> ConfigureLegacyEndpoint: else
    
    OSSInMemory --> CreateOramaInstance: createOramaInstance(oramaDocs)
    OSSFromFile --> FetchGzip: fetch(indexGzipURL)
    FetchGzip --> Ungzip: pako.ungzip()
    Ungzip --> CreateAndLoad: create() + load()
    
    ConfigureCollectionManager --> SetConfig
    ConfigureLegacyEndpoint --> SetConfig
    CreateOramaInstance --> SetConfig
    CreateAndLoad --> SetConfig
    
    SetConfig --> [*]
```

The hook constructs a `searchBoxConfig` object with two parts:

1. **basic**: Core configuration (clientInstance, collectionManager, or endpoint)
2. **custom**: User-provided overrides from `options.searchbox`

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-128]()

### Search Box Configuration

The final configuration passed to `OramaSearchBox` includes:

| Property | Source | Description |
|----------|--------|-------------|
| `clientInstance` | OSS mode | Local Orama instance with loaded index |
| `collectionManager` | Cloud mode (OramaCore) | `CollectionManager` instance for API calls |
| `index.endpoint` / `index.api_key` | Cloud mode (Legacy) | Direct API endpoint configuration |
| `facetProperty` | Plugin default | Set to `'category'` for faceted search |
| `disableChat` | Plugin logic | `true` for OSS, `false` for Cloud |
| `colorScheme` | `getColorMode()` | Current theme from `html[data-theme]` |
| `searchParams.where` | Version filtering | Active version filter |
| Custom overrides | `options.searchbox` | User-provided configuration |

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:108-116](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:59-70]()

## Runtime Initialization Sequence

The search index initialization follows a different sequence for each deployment mode. The `useOrama()` hook orchestrates this process on the client side.

**OSS Mode: Local Index Loading**

```mermaid
sequenceDiagram
    participant Browser
    participant useOrama
    participant fetch
    participant pako
    participant OramaCore
    
    Browser->>useOrama: Component mount
    useOrama->>useOrama: useBaseUrl('orama-search-index-current.json.gz')
    useOrama->>fetch: fetch(indexGzipURL)
    fetch-->>useOrama: ArrayBuffer (compressed)
    
    useOrama->>pako: ungzip(buffer, { to: 'string' })
    pako-->>useOrama: JSON string
    
    useOrama->>useOrama: JSON.parse(deflatedString)
    useOrama->>OramaCore: create({ schema, plugins })
    useOrama->>OramaCore: load(db, parsedData)
    
    OramaCore-->>useOrama: Orama instance
    useOrama->>useOrama: setSearchBoxConfig({ clientInstance: db })
    useOrama-->>Browser: Config ready
```

The `getOramaLocalData()` function handles decompression and loading. The index file path is resolved using `useBaseUrl()` to ensure correct path resolution in different Docusaurus base URL configurations.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:30-55](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:71-106]()

**Cloud Mode: Client Configuration**

```mermaid
sequenceDiagram
    participant Browser
    participant useOrama
    participant usePluginData
    participant CollectionManager
    participant OramaCore
    
    Browser->>useOrama: Component mount
    useOrama->>usePluginData: Get global data
    usePluginData-->>useOrama: indexConfig { endpoint, api_key, collection_id }
    
    alt OramaCore Path
        useOrama->>CollectionManager: new CollectionManager({ collectionID, apiKey })
        CollectionManager-->>useOrama: Manager instance
        useOrama->>useOrama: setSearchBoxConfig({ collectionManager })
    else Legacy Path
        useOrama->>useOrama: setSearchBoxConfig({ index: { endpoint, api_key } })
    end
    
    useOrama-->>Browser: Config ready
    
    Note over Browser,OramaCore: Search queries happen later via API
    Browser->>CollectionManager: search(query)
    CollectionManager->>OramaCore: HTTP request
    OramaCore-->>CollectionManager: Results
    CollectionManager-->>Browser: Formatted results
```

Cloud mode initialization is lightweight - it only configures the client, not the index itself. Search queries are executed server-side via API calls.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:79-99]()

**Global Data Flow**

The plugin uses `actions.setGlobalData()` during build to pass configuration to the client:

```typescript
// Build time
actions.setGlobalData({
  oramaMode: 'cloud' | 'oss',
  indexConfig: { endpoint, api_key, collection_id }, // Cloud only
  oramaDocs: OramaDoc[],                              // OSS only
  docsInstances: string[],
  ...otherOptions
})

// Runtime
const oramaData = usePluginData('@orama/plugin-docusaurus-v3')
```

This allows the client-side code to determine which initialization path to follow.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:355-373](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:69]()

## Schema Definition and Document Structure

The plugin uses `DOCS_PRESET_SCHEMA` constant combined with runtime additions for the Orama schema.

**Complete Schema Structure**

```typescript
// From constants.ts
export const DOCS_PRESET_SCHEMA = {
  title: 'string',
  content: 'string',
  path: 'string',
  section: 'string',
  category: 'string'
}

// Extended at runtime in createOramaInstance()
const schema = {
  ...DOCS_PRESET_SCHEMA,
  version: 'enum'  // Added for version filtering
}
```

**Schema Fields Reference**

| Field | Type | Indexed | Source | Example |
|-------|------|---------|--------|---------|
| `title` | string | Yes | Section header text | `"Getting Started"` |
| `content` | string | Yes | Text content between headers | `"To install Orama, run..."` |
| `path` | string | No | URL with fragment | `"/docs/intro#installation"` |
| `section` | string | No | Original document title | `"Introduction"` |
| `category` | string | No | Content type | `"docs"`, `"blog"`, `"pages"` |
| `version` | enum | Yes | Documentation version | `"current"`, `"v2.0"` |

The `title` and `content` fields are full-text indexed for search queries. The `version` field uses enum type to enable efficient filtering via WHERE clauses.

Sources: [packages/plugin-docusaurus-v3/src/constants.ts:1-10](), [packages/plugin-docusaurus-v3/src/utils.ts:53-64](), [packages/plugin-docusaurus-v3/src/types.ts:33-40]()

**OramaDoc TypeScript Interface**

```typescript
export interface OramaDoc {
  title: string      // Clean section title
  content: string    // Section text content
  path: string       // Full URL path with anchor
  section: string    // Parent document title
  category: string   // Content category
  version: string    // Documentation version
}
```

Documents are constructed in `parseHTMLContent()` after extracting sections from HTML. Each header in the document creates a separate searchable `OramaDoc`.

Sources: [packages/plugin-docusaurus-v3/src/types.ts:33-40](), [packages/plugin-docusaurus-v3/src/index.ts:66-103]()

## Cloud Deployment Details

Cloud integration provides two paths: legacy Orama Cloud using `indexId`, and newer OramaCore using `collectionId`. The plugin determines which path to use based on configuration.

### CloudConfig Type Definition

```typescript
export type CloudConfig = {
  deploy?: DeployType          // 'default' | 'snapshot-only'
  indexId: string              // Legacy Orama Cloud identifier
  apiKey: string               // Authentication token
  collectionId: string         // OramaCore collection identifier
}

export enum DeployType {
  SNAPSHOT_ONLY = 'snapshot-only',  // Upload but don't deploy
  DEFAULT = 'default'                // Upload and deploy
}
```

Sources: [packages/plugin-docusaurus-v3/src/types.ts:3-14]()

### Legacy Orama Cloud Workflow

**Upload and Deploy Process:**

```mermaid
flowchart TD
    syncOramaIndex["syncOramaIndex({ oramaDocs, cloudConfig })"]
    CloudManager["new CloudManager({<br/>api_key,<br/>baseURL: env.ORAMA_CLOUD_BASE_URL || default<br/>})"]
    getIndex["cloudManager.index(indexId)"]
    
    empty["index.empty()<br/>HTTP DELETE to clear documents"]
    insert["insertChunkDocumentsIntoIndex(index, oramaDocs)<br/>Batch size: 50 documents"]
    
    checkDeploy{"deploy === 'default'?"}
    deploy["index.deploy()<br/>Make snapshot live"]
    
    fetchEndpointConfig["fetchEndpointConfig(baseUrl, apiKey, indexId)<br/>GET /indexes/get-index"]
    
    returnConfig["Return {<br/>endpoint: api_endpoint,<br/>api_key,<br/>collection_id: ''<br/>}"]
    
    syncOramaIndex --> CloudManager
    CloudManager --> getIndex
    getIndex --> empty
    empty --> insert
    insert --> checkDeploy
    checkDeploy -->|Yes| deploy
    checkDeploy -->|No| fetchEndpointConfig
    deploy --> fetchEndpointConfig
    fetchEndpointConfig --> returnConfig
```

The `insertChunkDocumentsIntoIndex()` recursive function implements chunked uploads:

```typescript
async function insertChunkDocumentsIntoIndex(
  oramaIndex: any,
  docs: any[],
  limit = 50,      // Documents per batch
  offset = 0
) {
  const chunk = docs.slice(offset, offset + limit)
  if (chunk.length > 0) {
    await oramaIndex.insert(chunk)
    await insertChunkDocumentsIntoIndex(oramaIndex, docs, limit, offset + limit)
  }
}
```

This prevents timeout errors when indexing large documentation sites.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:116-152](), [packages/plugin-docusaurus-v3/src/index.ts:161-172]()

### OramaCore Path

When `collectionId` is present, the plugin skips upload entirely:

```typescript
if (!collectionId) {
  // Legacy upload process
  // ...
} else {
  // OramaCore: just return configuration
  return {
    api_key: apiKey,
    endpoint: 'https://collections.orama.com',
    collection_id: collectionId
  }
}
```

OramaCore handles index management separately - the plugin only configures the client to connect to an existing collection.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:154-159]()

### API Endpoint Resolution

The `fetchEndpointConfig()` utility retrieves the index's API endpoint:

```typescript
async function fetchEndpointConfig(
  baseUrl: string,
  APIKey: string,
  indexId: string
): Promise<IndexConfig> {
  const result = await restFetcher(`${baseUrl}/indexes/get-index?id=${indexId}`, {
    headers: { Authorization: `Bearer ${APIKey}` }
  })
  
  return {
    endpoint: result?.api_endpoint,
    api_key: result?.api_key,
    collection_id: ''
  }
}
```

This allows the plugin to discover the correct search endpoint without hardcoding URLs.

Sources: [packages/plugin-docusaurus-v3/src/utils.ts:38-51]()

## Analytics Integration

The plugin optionally includes `@orama/plugin-analytics` to track search telemetry. Analytics are configured through the `plugins.analytics` option and only apply to OSS mode (cloud mode has built-in analytics).

### Analytics Configuration

```typescript
// In docusaurus.config.js
{
  plugins: {
    analytics: {
      enabled: boolean    // Enable/disable tracking
      apiKey: string      // Analytics API key
      indexId: string     // Target index ID
    }
  }
}
```

### Integration in Index Creation

The `getOramaPlugins()` helper conditionally includes the analytics plugin:

```typescript
function getOramaPlugins(plugins: OramaPlugins | undefined): any[] {
  const pluginsArray = []
  
  if (plugins?.analytics) {
    pluginsArray.push(
      pluginAnalytics({
        apiKey: plugins.analytics.apiKey,
        indexId: plugins.analytics.indexId,
        enabled: plugins.analytics.enabled
      })
    )
  }
  
  return pluginsArray
}

// Used in getOramaLocalData()
const db = create({
  schema: { ...DOCS_PRESET_SCHEMA, version: 'enum' },
  plugins: getOramaPlugins(plugins)
})
```

The `pluginAnalytics` hooks into Orama's lifecycle to capture search events (`afterSearch` hook) and sends telemetry data to the configured endpoint.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:14-28](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:43-46]()

## Performance Optimizations

### Index Size Reduction Strategies

The plugin implements multiple techniques to minimize index size:

**Section-Based Chunking:**

Instead of indexing complete pages, `parseHTMLContent()` splits documents at header boundaries (`h1-h6`). This creates smaller, more focused search results:

```typescript
// Each section becomes a separate document
headers.forEach((header) => {
  const sectionTitle = parseMarkdownHeadingId(headerText).text
  let sectionContent = ''
  
  // Collect content until next header
  let sibling = header.nextElementSibling
  while (sibling && !['H1', 'H2', 'H3', 'H4', 'H5', 'H6'].includes(sibling.tagName)) {
    sectionContent += sibling.textContent?.trim() + '\n'
    sibling = sibling.nextElementSibling
  }
  
  sections.push({ title: sectionTitle, content: sectionContent, ... })
})
```

This approach:
- Reduces individual document size
- Improves search result relevance
- Enables direct linking to sections

Sources: [packages/plugin-docusaurus-v3/src/index.ts:67-103]()

**Compression Pipeline:**

OSS mode uses gzip compression to reduce index file size:

| Step | Function | Compression Ratio |
|------|----------|-------------------|
| Serialize | `JSON.stringify(save(oramaInstance))` | Baseline |
| Compress | `pako.gzip(serializedOrama)` | ~70-80% reduction |
| Decompress (client) | `pako.ungzip(buffer, { to: 'string' })` | Original size |

The compressed index is served as a static asset (`orama-search-index-current.json.gz`), minimizing initial download time.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:174-189](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:39-40]()

### Build-Time Optimizations

**Chunked Cloud Uploads:**

The `insertChunkDocumentsIntoIndex()` function prevents timeout errors during large uploads:

```typescript
// Default batch size: 50 documents
async function insertChunkDocumentsIntoIndex(
  oramaIndex: any,
  docs: any[],
  limit = 50,
  offset = 0
) {
  const chunk = docs.slice(offset, offset + limit)
  if (chunk.length > 0) {
    await loggedOperation(
      `Orama: Start documents insertion (range ${offset + 1}-${offset + chunk.length})`,
      async () => await oramaIndex.insert(chunk),
      'Orama: insert created successfully'
    )
    await insertChunkDocumentsIntoIndex(oramaIndex, docs, limit, offset + limit)
  }
}
```

This recursive approach ensures reliable uploads for documentation sites with thousands of sections.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:161-172]()

**Parallel Content Processing:**

The `fetchOramaDocs()` function uses `Promise.all()` to process all content items concurrently:

```typescript
const allOramaDocsPromises: Promise<any>[] = []

// Queue all document generation tasks
versions.forEach(version => {
  currentVersion.docs.forEach(data => {
    allOramaDocsPromises.push(
      generateDocs({ siteDir, version, category, data })
    )
  })
})

// Execute in parallel and flatten
const oramaDocs = (await Promise.all(allOramaDocsPromises)).flat()
```

This parallelization significantly reduces build time for large sites.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:191-266]()

### Runtime Performance

**Lazy Component Loading:**

Search UI components are loaded lazily to reduce initial bundle size:

```typescript
const OramaSearchButton = lazy(
  () => import('@orama/react-components').then((module) => ({
    default: module.OramaSearchButton
  }))
)

const OramaSearchBox = lazy(
  () => import('@orama/react-components').then((module) => ({
    default: module.OramaSearchBox
  }))
)
```

This defers loading the search UI until the user interacts with the search button.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:12-31]()

**Conditional Index Loading:**

The `useOrama()` hook only initializes the search index when in a browser environment:

```typescript
useEffect(() => {
  async function loadOrama() { /* ... */ }
  
  if (!isBrowser) {
    return  // Skip during SSR
  }
  
  loadOrama().catch(console.error)
}, [isBrowser])
```

This prevents unnecessary index loading during server-side rendering.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:118-125]()

## Integration with Docusaurus Lifecycle

The plugin hooks into Docusaurus build process at specific points:

1. **allContentLoaded**: Extracts content, creates the index, and either saves locally or syncs to cloud
2. **postBuild**: Copies the index file to the build output directory (for local mode)

The plugin also registers theme components that override Docusaurus's default search.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:301-367]()

---

# Page: Framework Plugins

# Framework Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus-v3/package.json](packages/plugin-docusaurus-v3/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/plugin-vitepress/package.json](packages/plugin-vitepress/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



This page documents the three framework integration plugins that enable Orama search functionality in static site generators and documentation frameworks: **@orama/plugin-vitepress**, **@orama/plugin-astro**, and **@orama/plugin-nextra**. These plugins provide build-time content indexing and runtime search interfaces for their respective frameworks.

For information about the Docusaurus plugin, see [Docusaurus Integration](#3.2). For general plugin architecture concepts, see [Plugin Architecture](#3.1).

## Overview

The framework plugins bridge Orama's core search engine with popular static site generators by:
- Processing content during the build phase to extract searchable text
- Creating pre-built search indexes that can be loaded at runtime
- Providing framework-specific UI components for search interfaces
- Integrating with each framework's routing and content structure

Each plugin follows a similar two-phase architecture but adapts to the specific conventions and APIs of its target framework.

## Architecture Comparison

```mermaid
graph TB
    subgraph VitePress["@orama/plugin-vitepress"]
        VPBuild["Build-Time<br/>Vite Plugin Hook"]
        VPParse["Content Parser<br/>markdown-it + JSDOM"]
        VPIndex["Orama Index Creation"]
        VPSerialize["Serialize with<br/>@orama/plugin-data-persistence"]
        VPClient["Client Component<br/>Search.vue"]
        VPLoad["Load Index Runtime"]
        
        VPBuild --> VPParse
        VPParse --> VPIndex
        VPIndex --> VPSerialize
        VPClient --> VPLoad
    end
    
    subgraph Astro["@orama/plugin-astro"]
        AstroBuild["Build-Time<br/>Astro Integration Hook"]
        AstroParse["Content Parser<br/>html-to-text"]
        AstroIndex["Orama Index Creation"]
        AstroEmbed["Embed in Build Output"]
        AstroClient["Client-side Search"]
        AstroLoad["Load Embedded Index"]
        
        AstroBuild --> AstroParse
        AstroParse --> AstroIndex
        AstroIndex --> AstroEmbed
        AstroClient --> AstroLoad
    end
    
    subgraph Nextra["@orama/plugin-nextra"]
        NextraBuild["Build-Time<br/>Next.js/Nextra Processing"]
        NextraIndex["Orama Index Creation"]
        NextraHighlight["@orama/plugin-match-highlight"]
        NextraClient["React Search Component"]
        NextraSearch["Runtime Search with Highlighting"]
        
        NextraBuild --> NextraIndex
        NextraIndex --> NextraHighlight
        NextraClient --> NextraSearch
        NextraSearch --> NextraHighlight
    end
```

**Sources**: [packages/plugin-vitepress/package.json:1-60](), [packages/plugin-astro/package.json:1-63](), [packages/plugin-nextra/package.json:1-48]()

## Plugin Comparison Table

| Feature | VitePress | Astro | Nextra |
|---------|-----------|-------|--------|
| **Framework** | VitePress (Vue-based) | Astro | Next.js with Nextra |
| **UI Framework** | Vue 3 | Framework-agnostic | React |
| **Content Parsing** | markdown-it, JSDOM | html-to-text | Built-in |
| **Index Persistence** | @orama/plugin-data-persistence | Embedded in build | Runtime-loaded |
| **UI Component** | Search.vue | Custom integration | React components |
| **Search UI Library** | @orama/searchbox | Custom | Native with highlighting |
| **Additional Plugins** | Data persistence | None | Match highlight |
| **Peer Dependencies** | vue ^3.0.0 | astro ^2.0.4 | react, react-dom ^18.3.1 |

**Sources**: [packages/plugin-vitepress/package.json:32-59](), [packages/plugin-astro/package.json:43-62](), [packages/plugin-nextra/package.json:29-48]()

## VitePress Plugin

### Purpose and Integration

The VitePress plugin integrates Orama search into VitePress documentation sites by hooking into Vite's build pipeline. It processes Markdown content, creates a searchable index, and provides a Vue component for the search interface.

### Build-Time Processing

```mermaid
graph LR
    subgraph "Build Phase"
        ViteHook["Vite Plugin Hook<br/>transformIndexHtml"]
        ReadFiles["Read Markdown Files<br/>from content directory"]
        ParseMD["Parse Markdown<br/>markdown-it"]
        ExtractHTML["Extract HTML<br/>JSDOM"]
        Slugify["Generate Slugs<br/>slugify"]
        CreateDB["create Orama DB"]
        InsertDocs["insertMultiple documents"]
        Persist["persist.save<br/>@orama/plugin-data-persistence"]
        OutputFile["Write .orama file"]
    end
    
    ViteHook --> ReadFiles
    ReadFiles --> ParseMD
    ParseMD --> ExtractHTML
    ExtractHTML --> Slugify
    Slugify --> CreateDB
    CreateDB --> InsertDocs
    InsertDocs --> Persist
    Persist --> OutputFile
```

**Sources**: [packages/plugin-vitepress/package.json:32-40]()

### Runtime Components

The plugin provides a `Search.vue` component that integrates with VitePress's theme system.

**Key Dependencies**:
- `@orama/orama`: Core search engine
- `@orama/plugin-data-persistence`: Serialization/deserialization of indexes
- `@orama/searchbox`: Pre-built search UI components
- `jsdom`: HTML parsing during build
- `markdown-it`: Markdown to HTML conversion
- `slugify`: URL slug generation

**Configuration**: The plugin integrates as a Vite plugin and requires Vue 3 as a peer dependency.

**Sources**: [packages/plugin-vitepress/package.json:1-60]()

## Astro Plugin

### Purpose and Integration

The Astro plugin provides search functionality for Astro-based websites by integrating with Astro's build lifecycle. It processes HTML content from Astro pages and creates an embedded search index.

### Build-Time Architecture

```mermaid
graph TB
    subgraph "Astro Integration Lifecycle"
        AstroHook["astro:config:setup<br/>Integration Hook"]
        ScanPages["Scan Built Pages<br/>HTML output"]
        HTMLToText["Convert HTML to Text<br/>html-to-text library"]
        ExtractMeta["Extract Title, Path,<br/>Description"]
        BuildIndex["Create Orama Index<br/>create + insertMultiple"]
        EmbedCode["Generate Client Code<br/>with embedded index"]
        InjectScript["Inject into<br/>Astro pages"]
    end
    
    AstroHook --> ScanPages
    ScanPages --> HTMLToText
    HTMLToText --> ExtractMeta
    ExtractMeta --> BuildIndex
    BuildIndex --> EmbedCode
    EmbedCode --> InjectScript
```

**Sources**: [packages/plugin-astro/package.json:1-63]()

### Key Features

**Minimal Dependencies**: Unlike VitePress and Nextra, the Astro plugin has minimal dependencies:
- `@orama/orama`: Core search engine
- `astro`: Framework integration
- `html-to-text`: Content extraction

**Client Integration**: The plugin exports from `@orama/plugin-astro/client`, providing framework-agnostic client-side search capabilities.

**Exports**:
- Main export: Build-time integration [packages/plugin-astro/package.json:22-25]()
- Client export: Runtime search components [packages/plugin-astro/package.json:26-29]()

**Sources**: [packages/plugin-astro/package.json:21-30](), [packages/plugin-astro/package.json:43-47]()

## Nextra Plugin

### Purpose and Integration

The Nextra plugin provides search functionality for Nextra-based documentation sites (built on Next.js). It focuses on providing a React-based search interface with result highlighting.

### Architecture

```mermaid
graph TB
    subgraph "Nextra Plugin Components"
        NextraBuildHook["Build-Time Processing<br/>Next.js integration"]
        ContentIndex["Index Nextra Content<br/>MDX/Markdown pages"]
        OramaDB["Create Orama Database"]
        HighlightPlugin["@orama/plugin-match-highlight<br/>Highlight configuration"]
        
        NextraBuildHook --> ContentIndex
        ContentIndex --> OramaDB
        OramaDB --> HighlightPlugin
    end
    
    subgraph "Runtime Components"
        ReactSearchBox["React Search Component"]
        UserQuery["User Types Query"]
        SearchExec["Execute Search<br/>with highlighting"]
        RenderResults["Render Highlighted Results"]
        
        ReactSearchBox --> UserQuery
        UserQuery --> SearchExec
        SearchExec --> HighlightPlugin
        HighlightPlugin --> RenderResults
    end
```

**Sources**: [packages/plugin-nextra/package.json:1-48]()

### Key Dependencies

The Nextra plugin composes Orama's match highlighting functionality:

- `@orama/orama`: Core search engine [packages/plugin-nextra/package.json:30]()
- `@orama/plugin-match-highlight`: Search result highlighting [packages/plugin-nextra/package.json:31]()
- `next`: Next.js framework [packages/plugin-nextra/package.json:33]()
- `react` and `react-dom`: UI rendering [packages/plugin-nextra/package.json:34-35]()
- `classnames`: CSS class management [packages/plugin-nextra/package.json:32]()

For details on the match highlighting plugin, see [Match Highlighting](#3.9).

**Sources**: [packages/plugin-nextra/package.json:29-36]()

### Component Structure

The plugin provides React components that integrate with Nextra's theme system, allowing users to add search functionality with minimal configuration. The search interface uses `classnames` for dynamic CSS class management, enabling theme customization.

**Sources**: [packages/plugin-nextra/package.json:1-48]()

## Build System Integration

All three plugins use different build toolchains reflecting their framework's conventions:

### VitePress
- **Build Tool**: SWC for transpilation [packages/plugin-vitepress/package.json:28]()
- **Type Generation**: TypeScript compiler for declaration files [packages/plugin-vitepress/package.json:29]()
- **Asset Copying**: Copies `Search.vue` to dist [packages/plugin-vitepress/package.json:29]()

### Astro
- **Build Tool**: SWC with TypeScript extensions [packages/plugin-astro/package.json:36-38]()
- **Output Format**: ESM modules [packages/plugin-astro/package.json:19]()
- **Exports**: Main and client entry points [packages/plugin-astro/package.json:21-30]()

### Nextra
- **Build Tool**: SWC with TypeScript/TSX support [packages/plugin-nextra/package.json:26]()
- **Framework**: Requires Next.js 14+ [packages/plugin-nextra/package.json:33]()
- **Output Format**: ESM modules [packages/plugin-nextra/package.json:11]()

**Sources**: [packages/plugin-vitepress/package.json:27-31](), [packages/plugin-astro/package.json:35-42](), [packages/plugin-nextra/package.json:25-28]()

## Common Patterns

### Index Creation Flow

All three plugins follow a similar pattern for index creation:

```mermaid
flowchart TD
    Start["Framework Build Initiated"]
    Hook["Plugin Hook Executed"]
    Collect["Collect Content Files"]
    Parse["Parse Content<br/>Framework-specific"]
    Schema["Define Orama Schema"]
    Create["create Orama DB"]
    Insert["insertMultiple documents"]
    Persist["Persist/Embed Index"]
    Output["Include in Build Output"]
    
    Start --> Hook
    Hook --> Collect
    Collect --> Parse
    Parse --> Schema
    Schema --> Create
    Create --> Insert
    Insert --> Persist
    Persist --> Output
```

### Runtime Search Flow

```mermaid
flowchart TD
    LoadPage["Page Loads"]
    InitSearch["Initialize Search Component"]
    LoadIndex["Load Pre-built Index"]
    RenderUI["Render Search UI"]
    UserInput["User Types Query"]
    ExecuteSearch["Execute search<br/>on local index"]
    ProcessResults["Process Results<br/>highlighting, filtering"]
    DisplayResults["Display Results"]
    
    LoadPage --> InitSearch
    InitSearch --> LoadIndex
    LoadIndex --> RenderUI
    RenderUI --> UserInput
    UserInput --> ExecuteSearch
    ExecuteSearch --> ProcessResults
    ProcessResults --> DisplayResults
```

**Sources**: [packages/plugin-vitepress/package.json:32-40](), [packages/plugin-astro/package.json:43-47](), [packages/plugin-nextra/package.json:29-36]()

## Configuration and Usage

### VitePress Configuration

VitePress plugin integrates through Vite's plugin system and requires configuration in `.vitepress/config.js` or `.vitepress/config.ts`. The plugin processes VitePress's content directory during build and generates a persistent index file.

### Astro Configuration

Astro plugin follows Astro's integration pattern, typically configured in `astro.config.mjs`:

```typescript
// astro.config.mjs
import orama from '@orama/plugin-astro'

export default {
  integrations: [orama()]
}
```

The plugin exports two entry points:
- Main export: Build-time integration
- `/client`: Runtime client-side search functionality

### Nextra Configuration

Nextra plugin integrates with Next.js configuration and Nextra's theme system. It provides React components that can be imported and used within Nextra's MDX pages.

**Sources**: [packages/plugin-vitepress/package.json:1-60](), [packages/plugin-astro/package.json:1-63](), [packages/plugin-nextra/package.json:1-48]()

## Plugin Composition

### VitePress Dependencies

VitePress is the most feature-complete plugin, composing multiple Orama packages:

```mermaid
graph TD
    VitePress["@orama/plugin-vitepress"]
    Core["@orama/orama"]
    Persistence["@orama/plugin-data-persistence"]
    Searchbox["@orama/searchbox"]
    
    VitePress --> Core
    VitePress --> Persistence
    VitePress --> Searchbox
    
    Persistence --> Core
    Searchbox --> Core
```

**Sources**: [packages/plugin-vitepress/package.json:32-35]()

### Astro Dependencies

Astro plugin has the simplest dependency graph:

```mermaid
graph TD
    Astro["@orama/plugin-astro"]
    Core["@orama/orama"]
    
    Astro --> Core
```

**Sources**: [packages/plugin-astro/package.json:43-47]()

### Nextra Dependencies

Nextra plugin composes the highlighting plugin:

```mermaid
graph TD
    Nextra["@orama/plugin-nextra"]
    Core["@orama/orama"]
    Highlight["@orama/plugin-match-highlight"]
    
    Nextra --> Core
    Nextra --> Highlight
    
    Highlight --> Core
```

**Sources**: [packages/plugin-nextra/package.json:29-36]()

## File Structure and Exports

### VitePress Package Structure

```
@orama/plugin-vitepress/
├── dist/
│   ├── index.js          # Main plugin export
│   ├── index.d.ts        # Type definitions
│   └── Search.vue        # Vue search component
```

**Sources**: [packages/plugin-vitepress/package.json:23-26]()

### Astro Package Structure

```
@orama/plugin-astro/
├── dist/
│   ├── index.js          # Build-time integration
│   ├── index.d.ts        # Type definitions
│   ├── client.js         # Client-side runtime
│   └── client.d.ts       # Client types
```

**Sources**: [packages/plugin-astro/package.json:21-30]()

### Nextra Package Structure

```
@orama/plugin-nextra/
├── dist/
│   ├── index.js          # Main plugin export
│   └── index.d.ts        # Type definitions
```

**Sources**: [packages/plugin-nextra/package.json:20-24]()

## Testing and Development

### VitePress Development

- No automated tests defined [packages/plugin-vitepress/package.json:27-31]()
- Build process: SWC transpilation followed by TypeScript declaration generation

### Astro Development

- Integration tests: `test/integration.ts` [packages/plugin-astro/package.json:39-41]()
- Test packing: Pre-test script validates package structure [packages/plugin-astro/package.json:39]()
- Uses tap-mocha-reporter for test output formatting

### Nextra Development

- No automated tests defined [packages/plugin-nextra/package.json:25-28]()
- Build process: SWC transpilation with TSX support

**Sources**: [packages/plugin-vitepress/package.json:27-31](), [packages/plugin-astro/package.json:39-42](), [packages/plugin-nextra/package.json:25-28]()

## Summary

The three framework plugins demonstrate Orama's adaptability to different static site generator ecosystems:

- **VitePress**: Full-featured integration with Vue-based search UI, persistent indexes, and pre-built searchbox components
- **Astro**: Minimal, framework-agnostic integration with HTML content extraction and embedded indexes
- **Nextra**: React-focused integration with built-in result highlighting for Next.js documentation sites

Each plugin handles the framework-specific concerns (routing, content structure, UI framework) while delegating search functionality to the core Orama engine, demonstrating the plugin architecture's flexibility described in [Plugin Architecture](#3.1).

**Sources**: [packages/plugin-vitepress/package.json:1-60](), [packages/plugin-astro/package.json:1-63](), [packages/plugin-nextra/package.json:1-48]()

---

# Page: Indexing Algorithm Plugins

# Indexing Algorithm Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/hooks.ts](packages/orama/src/components/hooks.ts)
- [packages/orama/src/components/pinning.ts](packages/orama/src/components/pinning.ts)
- [packages/orama/src/methods/create.ts](packages/orama/src/methods/create.ts)
- [packages/orama/src/methods/search-hybrid.ts](packages/orama/src/methods/search-hybrid.ts)
- [packages/orama/src/methods/search-vector.ts](packages/orama/src/methods/search-vector.ts)
- [packages/orama/src/methods/serialization.ts](packages/orama/src/methods/serialization.ts)
- [packages/orama/tests/pinning.test.ts](packages/orama/tests/pinning.test.ts)
- [packages/orama/tests/search.hybrid.test.ts](packages/orama/tests/search.hybrid.test.ts)
- [packages/plugin-embeddings/package.json](packages/plugin-embeddings/package.json)
- [packages/plugin-pt15/package.json](packages/plugin-pt15/package.json)
- [packages/plugin-pt15/src/index.ts](packages/plugin-pt15/src/index.ts)
- [packages/plugin-qps/package.json](packages/plugin-qps/package.json)
- [packages/plugin-qps/src/index.ts](packages/plugin-qps/src/index.ts)
- [packages/plugin-qps/test/index.test.ts](packages/plugin-qps/test/index.test.ts)

</details>



This document describes the indexing algorithm plugins available in Orama: `@orama/plugin-qps` and `@orama/plugin-pt15`. These plugins provide alternative indexing strategies for string properties by replacing the core `IIndex` component implementation. For information about the general plugin architecture and lifecycle hooks, see [Plugin Architecture](#3.1). For information about the default index structures (RadixTree, AVLTree, etc.), see [Data Structures](#5).

## Purpose and Scope

The indexing algorithm plugins allow developers to swap out Orama's default string indexing implementation with alternative algorithms optimized for specific use cases. Both QPS and PT15 are designed for descriptive text workloads and provide different trade-offs in terms of performance, memory usage, and search capabilities.

These plugins demonstrate the component override pattern where a plugin replaces one of the core components (`index`) while delegating non-string property indexing back to the default implementation.

**Sources:** [packages/plugin-qps/package.json:1-53](), [packages/plugin-pt15/package.json:1-53]()

## Plugin Overview

```mermaid
graph TB
    subgraph "Core Orama"
        CoreCreate["create()"]
        DefaultIndex["Default IIndex<br/>Implementation"]
    end
    
    subgraph "Plugin Registration"
        PluginQPS["pluginQPS()"]
        PluginPT15["pluginPT15()"]
        GetComponents["getComponents(schema)"]
    end
    
    subgraph "Component Override"
        QPSComponents["qpsComponents()<br/>Returns custom index"]
        PT15Components["createComponents()<br/>Returns custom index"]
    end
    
    subgraph "Index Implementations"
        QPSIndex["QPSIndex<br/>RadixTree-based"]
        PT15Index["PT15IndexStore<br/>PositionsStorage-based"]
        DefaultForNonString["Delegates to Default<br/>for non-string types"]
    end
    
    CoreCreate -->|plugins param| PluginQPS
    CoreCreate -->|plugins param| PluginPT15
    
    PluginQPS --> GetComponents
    PluginPT15 --> GetComponents
    
    GetComponents --> QPSComponents
    GetComponents --> PT15Components
    
    QPSComponents --> QPSIndex
    PT15Components --> PT15Index
    
    QPSIndex -->|non-string types| DefaultForNonString
    PT15Index -->|non-string types| DefaultForNonString
    
    QPSIndex -.replaces.-> DefaultIndex
    PT15Index -.replaces.-> DefaultIndex
```

**Diagram: Plugin Registration and Component Override Flow**

Both plugins implement the `OramaPluginSync` interface and override the `index` component through the `getComponents()` method. The plugins selectively handle string and string[] types while delegating all other types to the default implementation.

**Sources:** [packages/plugin-qps/src/index.ts:83-90](), [packages/plugin-pt15/src/index.ts:30-38](), [packages/orama/src/methods/create.ts:100-122]()

## QPS Plugin

The QPS (Query Processing System) plugin provides an alternative string indexing algorithm optimized for descriptive texts. It maintains RadixTree-based storage with custom statistics tracking.

### Data Structure

```mermaid
graph LR
    subgraph "QPSIndexStorage"
        Indexes["indexes: {}<br/>Property → Tree mapping"]
        VectorIndexes["vectorIndexes: {}"]
        SearchableProps["searchableProperties: []"]
        SearchableTypes["searchablePropertiesWithTypes: {}"]
        Stats["stats: {}<br/>Property → Statistics"]
    end
    
    subgraph "Per-Property Storage"
        RadixNode["RadixNode<br/>from RadixTree"]
        TokenQuantums["tokenQuantums:<br/>InternalDocID → Token Scores"]
        TokensLength["tokensLength:<br/>Map<InternalDocID, number>"]
    end
    
    Indexes --> RadixNode
    Stats --> TokenQuantums
    Stats --> TokensLength
```

**Diagram: QPS Index Data Structure**

The `QPSIndexStorage` type extends the base index structure with custom statistics tracking. For each searchable property, it maintains a RadixTree node along with per-document token statistics.

**Sources:** [packages/plugin-qps/src/index.ts:94-106]()

### Component Implementation

The QPS plugin implements the full `IIndex` interface with the following key methods:

| Method | Behavior |
|--------|----------|
| `create()` | Initializes `QPSIndexStorage` and recursively creates index structure from schema |
| `insert()` | For string/string[] types: inserts into RadixTree with statistics tracking. Other types: delegates to default `Index.insert()` |
| `remove()` | For string/string[] types: removes from RadixTree and updates statistics. Other types: delegates to default `Index.remove()` |
| `search()` | Custom search implementation using tokenization and RadixTree lookup with BM25-like scoring |
| `searchByWhereClause()` | Handles string filters separately, then intersects with non-string filter results |
| `load()` / `save()` | Custom serialization that splits RadixTree data from other index types |

**Sources:** [packages/plugin-qps/src/index.ts:92-350]()

### Search Algorithm

```mermaid
graph TB
    SearchTerm["Search Term"]
    Tokenize["tokenizer.tokenize()"]
    
    subgraph "Per-Property Search"
        RadixLookup["RadixTree.find()<br/>with exact/tolerance"]
        StatsLookup["Retrieve stats for property"]
        Boost["Apply boost per property"]
        Accumulate["Accumulate scores<br/>in resultMap"]
    end
    
    Merge["Merge all property results"]
    Convert["Convert Map to TokenScore[]"]
    Return["Return sorted results"]
    
    SearchTerm --> Tokenize
    Tokenize --> RadixLookup
    RadixLookup --> StatsLookup
    StatsLookup --> Boost
    Boost --> Accumulate
    Accumulate --> Merge
    Merge --> Convert
    Convert --> Return
```

**Diagram: QPS Search Flow**

The QPS search function [packages/plugin-qps/src/index.ts:31-81]() tokenizes the search term, then iterates through each property to search. It performs RadixTree lookups with tolerance support and accumulates scores across all properties, respecting per-property boost values.

**Sources:** [packages/plugin-qps/src/index.ts:31-81]()

### String Filter Support

Unlike the default implementation, QPS provides special handling for string filters in WHERE clauses:

```mermaid
graph TB
    WhereClause["WHERE clause filters"]
    Split["Split string vs non-string filters"]
    
    subgraph "String Filter Processing"
        TokenizeFilter["Tokenize each filter value"]
        RadixFind["RadixTree.find()<br/>exact match"]
        CollectIDs["Collect matching InternalDocIDs"]
        Intersect["Intersect across string properties"]
    end
    
    subgraph "Non-String Processing"
        DefaultWhere["Index.searchByWhereClause()<br/>for non-string filters"]
    end
    
    FinalIntersect["Intersect string & non-string IDs"]
    Return["Return Set<InternalDocumentID>"]
    
    WhereClause --> Split
    Split --> TokenizeFilter
    Split --> DefaultWhere
    
    TokenizeFilter --> RadixFind
    RadixFind --> CollectIDs
    CollectIDs --> Intersect
    
    Intersect --> FinalIntersect
    DefaultWhere --> FinalIntersect
    FinalIntersect --> Return
```

**Diagram: QPS WHERE Clause Processing**

The `searchByWhereClause` implementation [packages/plugin-qps/src/index.ts:209-277]() separates string and non-string filters, processes them independently, then intersects the results using `setIntersection()`.

**Sources:** [packages/plugin-qps/src/index.ts:209-277]()

### Usage Example

```typescript
import { create, insertMultiple, search } from '@orama/orama'
import { pluginQPS } from '@orama/plugin-qps'

const db = create({
  schema: {
    title: 'string',
    description: 'string',
    price: 'number'
  },
  plugins: [pluginQPS()]
})

await insertMultiple(db, [
  { title: 'Product A', description: 'High quality item', price: 100 },
  { title: 'Product B', description: 'Budget friendly', price: 50 }
])

const results = await search(db, {
  term: 'quality',
  where: {
    title: 'Product A'  // String filter supported by QPS
  }
})
```

**Sources:** [packages/plugin-qps/test/index.test.ts:5-56](), [packages/plugin-qps/test/index.test.ts:58-97]()

## PT15 Plugin

The PT15 plugin implements a position-based indexing strategy for strings. Unlike QPS which uses RadixTree, PT15 uses `PositionsStorage` to track token positions within documents.

### Data Structure

The `PT15IndexStore` type is structured similarly to the default index but uses `PositionsStorage` nodes for string properties:

```mermaid
graph LR
    subgraph "PT15IndexStore"
        Indexes["indexes: {}<br/>Property → Tree mapping"]
        VectorIndexes["vectorIndexes: {}"]
        SearchableProps["searchableProperties: []"]
        SearchableTypes["searchablePropertiesWithTypes: {}"]
    end
    
    subgraph "Position Storage"
        PositionsStorage["PositionsStorage<br/>Token → Position data"]
        TokenPositions["Tracks token occurrences<br/>and positions"]
    end
    
    Indexes -->|string types| PositionsStorage
    Indexes -->|other types| DefaultTrees["Default Trees<br/>AVL, Flat, etc."]
```

**Diagram: PT15 Index Structure**

**Sources:** [packages/plugin-pt15/src/index.ts:42-53]()

### Component Implementation

The PT15 plugin follows a similar structure to QPS but with key differences:

| Method | PT15 Behavior |
|--------|---------------|
| `create()` | Initializes `PT15IndexStore` using `recursiveCreate()` |
| `insert()` | For string/string[] types: calls `insertString()` with PositionsStorage. Other types: delegates to `Index.insert()` |
| `remove()` | For string/string[] types: calls `removeString()`. Other types: delegates to `Index.remove()` |
| `search()` | Custom search using `searchString()` function that works with PositionsStorage |
| `searchByWhereClause()` | **Does not support string filters** - throws error if string filters are present |
| `load()` / `save()` | Serializes PositionsStorage separately from default index structures |

**Sources:** [packages/plugin-pt15/src/index.ts:40-258]()

### Limitations

The PT15 plugin has several notable limitations:

1. **No Tolerance Support**: The `search` method throws an error if `tolerance !== 0` [packages/plugin-pt15/src/index.ts:160-162]()
2. **No Exact Match Support**: Throws an error if `exact === true` [packages/plugin-pt15/src/index.ts:163-165]()
3. **No String Filters**: The `searchByWhereClause` method throws an error if WHERE clause contains string filters [packages/plugin-pt15/src/index.ts:219-223]()

These limitations indicate that PT15 is optimized for specific use cases where these features are not required.

**Sources:** [packages/plugin-pt15/src/index.ts:160-165](), [packages/plugin-pt15/src/index.ts:219-223]()

### Search Algorithm

```mermaid
graph TB
    SearchInput["Search term + properties"]
    Tokenize["Tokenizer.tokenize()"]
    
    subgraph "Per-Property Loop"
        GetStorage["Get PositionsStorage for property"]
        GetBoost["Get boost value"]
        SearchString["searchString()<br/>Returns Map<docID, score>"]
        TrackMax["Track property with max results"]
    end
    
    ChooseBase["Choose map with most results as base"]
    
    subgraph "Merge Results"
        IterateMaps["Iterate remaining maps"]
        AddScores["Add scores to base map"]
    end
    
    ConvertArray["Convert Map to TokenScore[]"]
    Return["Return results"]
    
    SearchInput --> Tokenize
    Tokenize --> GetStorage
    GetStorage --> GetBoost
    GetBoost --> SearchString
    SearchString --> TrackMax
    TrackMax --> ChooseBase
    ChooseBase --> IterateMaps
    IterateMaps --> AddScores
    AddScores --> ConvertArray
    ConvertArray --> Return
```

**Diagram: PT15 Search Flow**

The PT15 search algorithm [packages/plugin-pt15/src/index.ts:147-208]() searches each property independently, finds the property with the most results, and uses it as the base for merging scores from other properties.

**Sources:** [packages/plugin-pt15/src/index.ts:147-208]()

## Component Override Mechanism

Both plugins leverage Orama's component override system to replace the default index implementation:

```mermaid
graph TB
    subgraph "Plugin Definition"
        PluginFunc["pluginQPS() or pluginPT15()"]
        PluginObject["OramaPluginSync object<br/>{ name, getComponents }"]
    end
    
    subgraph "create() Function Processing"
        IteratePlugins["Iterate plugins array"]
        CallGetComponents["Call plugin.getComponents(schema)"]
        CheckConflicts["Check for component conflicts"]
        MergeComponents["Merge plugin components<br/>with user components"]
    end
    
    subgraph "Component Initialization"
        UseCustomIndex["Use plugin's custom index"]
        OrDefault["Or use default if not provided"]
        InitializeData["Initialize orama.data.index"]
    end
    
    PluginFunc --> PluginObject
    PluginObject --> IteratePlugins
    IteratePlugins --> CallGetComponents
    CallGetComponents --> CheckConflicts
    CheckConflicts --> MergeComponents
    MergeComponents --> UseCustomIndex
    UseCustomIndex --> InitializeData
```

**Diagram: Component Override Process in create()**

The `create()` function [packages/orama/src/methods/create.ts:100-122]() iterates through registered plugins, calls `getComponents()` on each, and merges the returned components. If a component conflict is detected (two plugins trying to override the same component), an error is thrown.

**Sources:** [packages/orama/src/methods/create.ts:100-122](), [packages/orama/src/methods/create.ts:152-155]()

## Type Delegation Strategy

Both QPS and PT15 use a type-based delegation strategy where string types are handled by the plugin and all other types fall back to the default implementation:

```mermaid
graph TB
    InsertCall["index.insert() called"]
    CheckType["Check schemaType"]
    
    IsString{{"schemaType === 'string'<br/>or 'string[]'?"}}
    
    PluginInsert["Plugin's custom<br/>insertString() logic"]
    DefaultInsert["Index.insert()<br/>from default implementation"]
    
    InsertCall --> CheckType
    CheckType --> IsString
    IsString -->|Yes| PluginInsert
    IsString -->|No| DefaultInsert
```

**Diagram: Type-Based Delegation in Insert**

This pattern is implemented consistently across `insert`, `remove`, and `search` operations. For QPS, see [packages/plugin-qps/src/index.ts:120-133]() and [packages/plugin-qps/src/index.ts:167-180](). For PT15, see [packages/plugin-pt15/src/index.ts:67-80]() and [packages/plugin-pt15/src/index.ts:105-118]().

**Sources:** [packages/plugin-qps/src/index.ts:120-133](), [packages/plugin-qps/src/index.ts:167-180](), [packages/plugin-pt15/src/index.ts:67-80](), [packages/plugin-pt15/src/index.ts:105-118]()

## Serialization

Both plugins implement custom serialization to handle their specialized data structures:

### QPS Serialization

```mermaid
graph LR
    subgraph "save() Process"
        SplitIndexes["Split indexes by type"]
        NonString["Non-string indexes"]
        StringIndexes["String indexes<br/>with RadixTree"]
        DefaultSave["Index.save()<br/>for non-string"]
        CustomFormat["Custom format:<br/>[prop, isArray, type, node.toJSON()]"]
        StatsSave["Serialize stats with<br/>tokensLength as Array"]
    end
    
    subgraph "Output"
        Dump1["dump1: Default index data"]
        Dump2["dump2: { radixTrees, stats }"]
        Return["Return [dump1, dump2]"]
    end
    
    NonString --> DefaultSave
    StringIndexes --> CustomFormat
    CustomFormat --> StatsSave
    DefaultSave --> Dump1
    StatsSave --> Dump2
    Dump1 --> Return
    Dump2 --> Return
```

**Diagram: QPS Serialization Structure**

The QPS `save()` function [packages/plugin-qps/src/index.ts:326-347]() returns a two-element array where the first element contains default index data and the second contains QPS-specific RadixTree and statistics data. The `load()` function [packages/plugin-qps/src/index.ts:284-325]() reverses this process, reconstructing RadixNodes from JSON and converting statistics arrays back into Maps.

**Sources:** [packages/plugin-qps/src/index.ts:284-325](), [packages/plugin-qps/src/index.ts:326-347]()

### PT15 Serialization

PT15 follows a similar two-part serialization strategy but with simpler data:

```mermaid
graph LR
    subgraph "save()"
        FilterIndexes["Filter indexes by type"]
        NonStringPT15["Non-Position indexes"]
        StringPT15["Position-type indexes"]
        SaveDefault["Index.save()<br/>for non-Position"]
        SavePositions["Save Position indexes<br/>as entries"]
    end
    
    Output1["dump1: Default data"]
    Output2["dump2: Position entries"]
    ReturnPT15["Return [dump1, dump2]"]
    
    NonStringPT15 --> SaveDefault
    StringPT15 --> SavePositions
    SaveDefault --> Output1
    SavePositions --> Output2
    Output1 --> ReturnPT15
    Output2 --> ReturnPT15
```

**Diagram: PT15 Serialization Structure**

The PT15 serialization [packages/plugin-pt15/src/index.ts:244-255]() is simpler than QPS, storing Position indexes as direct entries without additional statistics tracking.

**Sources:** [packages/plugin-pt15/src/index.ts:233-243](), [packages/plugin-pt15/src/index.ts:244-255]()

## Integration with Core Search Pipeline

The indexing plugins integrate seamlessly with Orama's search pipeline:

```mermaid
graph TB
    SearchCall["search() or searchVector() or hybridSearch()"]
    InnerSearch["innerFullTextSearch()"]
    
    subgraph "Index Lookup"
        GetIndex["orama.data.index"]
        CallSearch["orama.index.search()"]
        CustomImpl["Plugin's custom search()<br/>or default Index.search()"]
    end
    
    TokenScores["Returns TokenScore[]"]
    
    subgraph "Post-Processing"
        Pinning["applyPinningRules()"]
        Facets["getFacets()"]
        Groups["getGroups()"]
        Pagination["Apply offset/limit"]
        FetchDocs["fetchDocuments()"]
    end
    
    Results["Return Results object"]
    
    SearchCall --> InnerSearch
    InnerSearch --> GetIndex
    GetIndex --> CallSearch
    CallSearch --> CustomImpl
    CustomImpl --> TokenScores
    TokenScores --> Pinning
    Pinning --> Facets
    Facets --> Groups
    Groups --> Pagination
    Pagination --> FetchDocs
    FetchDocs --> Results
```

**Diagram: Search Pipeline with Plugin Integration**

The search functions call `orama.index.search()`, which dispatches to either the plugin's custom implementation or the default. The returned `TokenScore[]` array flows through the same post-processing pipeline regardless of which index implementation was used.

**Sources:** [packages/orama/src/methods/search-hybrid.ts:19-29](), [packages/orama/src/methods/search-vector.ts:13-46]()

## Comparison Table

| Feature | Default Index | QPS Plugin | PT15 Plugin |
|---------|--------------|------------|-------------|
| **String Storage** | RadixTree | RadixTree with custom stats | PositionsStorage |
| **Fuzzy Search** | ✓ (via tolerance) | ✓ | ✗ (throws error) |
| **Exact Search** | ✓ | ✓ | ✗ (throws error) |
| **String WHERE Filters** | Basic | Enhanced with tokenization | ✗ (throws error) |
| **Non-String Types** | Native support | Delegates to default | Delegates to default |
| **Statistics Tracking** | Per-token IDF | Per-document token quantums | Position-based |
| **Optimization Target** | General purpose | Descriptive texts | Descriptive texts |
| **Serialization** | Standard | Two-part with RadixTree JSON | Two-part with Position entries |

**Sources:** [packages/plugin-qps/src/index.ts:1-351](), [packages/plugin-pt15/src/index.ts:1-259]()

## Plugin Selection Guidelines

Choose the **default index** when:
- You need full support for all search features (tolerance, exact match, filters)
- You're working with general-purpose text content
- You need maximum compatibility

Choose **QPS plugin** when:
- You have descriptive text that benefits from enhanced tokenization statistics
- You need advanced string filtering capabilities in WHERE clauses
- You want RadixTree-based indexing with custom scoring

Choose **PT15 plugin** when:
- You have descriptive text with position-based relevance
- You don't need fuzzy search or exact match features
- You don't use string properties in WHERE clauses
- You're optimizing for specific workload characteristics where position tracking is beneficial

**Note:** Both plugins are marked as experimental/optimized for specific use cases. Benchmark with your actual data before using in production.

**Sources:** [packages/plugin-qps/package.json:4](), [packages/plugin-pt15/package.json:4]()

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



The `@orama/plugin-data-persistence` package provides functionality to save and load Orama search indexes to various storage destinations. This documentation covers the API, supported formats, and common usage patterns for persisting Orama indexes.

## Overview

Data persistence is essential for applications that need to maintain search capabilities across sessions or deployments without rebuilding indexes from scratch. The data persistence plugin allows you to:

- Save a full Orama index to disk, memory, or any custom storage
- Load previously saved indexes quickly
- Use different serialization formats for different use cases
- Implement custom storage adapters for specialized needs

Sources: `packages/plugin-data-persistence/package.json`

## Plugin Architecture

```mermaid
flowchart TD
    subgraph "Orama Core"
        OramaDB["Orama DB Instance"]
    end
    
    subgraph "Data Persistence Plugin"
        Save["save()"]
        Load["load()"]
        
        subgraph "Serialization Formats"
            JSON["JSON Format"]
            MSGPACK["MessagePack Format"]
            CUSTOM["Custom Format"]
        end
        
        subgraph "Storage Adapters"
            FS["File System\n(Node.js only)"]
            MEMORY["In-Memory"]
            CustomStorage["Custom Storage"]
        end
    end
    
    OramaDB --> Save
    Save --> JSON
    Save --> MSGPACK
    Save --> CUSTOM
    
    JSON --> FS
    JSON --> MEMORY
    JSON --> CustomStorage
    
    MSGPACK --> FS
    MSGPACK --> MEMORY
    MSGPACK --> CustomStorage
    
    CUSTOM --> FS
    CUSTOM --> MEMORY
    CUSTOM --> CustomStorage
    
    FS --> LoadedDB["Loaded Orama DB"]
    MEMORY --> LoadedDB
    CustomStorage --> LoadedDB
    
    LoadedDB --> Load
    Load --> OramaDB
```

Sources: `packages/plugin-data-persistence/package.json`

## Installation and Setup

To use the data persistence plugin, you need to install it alongside the core Orama package:

```bash
npm install @orama/orama @orama/plugin-data-persistence
```

Then import and use the plugin in your application:

```javascript
import { create, insert } from '@orama/orama';
import { save, load } from '@orama/plugin-data-persistence';
```

Sources: `packages/plugin-data-persistence/package.json`

## Saving an Index

The plugin provides a `save` function that serializes an Orama index and stores it in the specified location.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Plugin as "Data Persistence Plugin"
    participant Format as "Serialization Format"
    participant Storage as "Storage Adapter"
    
    App->>Plugin: save(db, options)
    Plugin->>Plugin: Validate options
    Plugin->>Format: Serialize DB (JSON/MessagePack)
    Format->>Plugin: Return serialized data
    Plugin->>Storage: Write data to storage
    Storage->>Plugin: Confirm storage complete
    Plugin->>App: Return result
```

Basic usage example:

```javascript
import { create, insert } from '@orama/orama';
import { save } from '@orama/plugin-data-persistence';

// Create and populate an Orama index
const db = await create({
  schema: {
    title: 'string',
    content: 'string'
  }
});

await insert(db, {
  id: '1',
  title: 'Hello World',
  content: 'This is a test document'
});

// Save the index to a file (Node.js environment)
await save(db, {
  format: 'json', // or 'msgpack' for binary format
  path: './my-search-index.json'
});

// Alternatively, save to memory
const savedData = await save(db, {
  format: 'json',
  storage: 'memory'
});
```

Sources: `packages/plugin-data-persistence/package.json`

## Loading an Index

The `load` function restores a previously saved index:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Plugin as "Data Persistence Plugin"
    participant Storage as "Storage Adapter"
    participant Format as "Deserialization Format"
    
    App->>Plugin: load(options)
    Plugin->>Plugin: Validate options
    Plugin->>Storage: Read data from storage
    Storage->>Plugin: Return stored data
    Plugin->>Format: Deserialize data (JSON/MessagePack)
    Format->>Plugin: Return DB object structure
    Plugin->>App: Return reconstructed DB
```

Basic usage example:

```javascript
import { search } from '@orama/orama';
import { load } from '@orama/plugin-data-persistence';

// Load an index from a file (Node.js environment)
const db = await load({
  format: 'json', // or 'msgpack' if saved in that format
  path: './my-search-index.json'
});

// Now you can use the loaded index
const results = await search(db, {
  term: 'hello'
});

// Alternatively, load from memory data
const db = await load({
  format: 'json',
  storage: 'memory',
  data: savedData // data previously saved with save()
});
```

Sources: `packages/plugin-data-persistence/package.json`

## Serialization Formats

The plugin supports multiple serialization formats, each with different characteristics:

| Format | Description | Size | Speed | Cross-platform |
|--------|-------------|------|-------|---------------|
| JSON | Human-readable text format | Larger | Slower | Excellent |
| MessagePack | Binary format | Smaller | Faster | Good |
| Custom | User-defined format | Varies | Varies | Depends on implementation |

### JSON Format

The JSON format is the default and most compatible option. It's human-readable and works in all JavaScript environments.

### MessagePack Format

MessagePack is a binary format that produces smaller files and offers faster serialization/deserialization than JSON. It's particularly useful for larger indexes.

```javascript
await save(db, {
  format: 'msgpack',
  path: './my-search-index.msgpack'
});
```

Sources: `packages/plugin-data-persistence/package.json`

## Storage Options

### File System (Node.js only)

```javascript
await save(db, {
  format: 'json',
  path: './my-search-index.json'
});

const db = await load({
  format: 'json',
  path: './my-search-index.json'
});
```

### In-Memory

```javascript
const savedData = await save(db, {
  format: 'json',
  storage: 'memory'
});

const db = await load({
  format: 'json',
  storage: 'memory',
  data: savedData
});
```

### Custom Storage

You can implement custom storage adapters for specific needs, such as browser's IndexedDB, cloud storage, or databases:

```javascript
// Custom storage example (simplified)
await save(db, {
  format: 'json',
  storage: 'custom',
  store: async (data) => {
    // Custom logic to store data
    localStorage.setItem('orama-index', data);
  }
});

const db = await load({
  format: 'json',
  storage: 'custom',
  retrieve: async () => {
    // Custom logic to retrieve data
    return localStorage.getItem('orama-index');
  }
});
```

Sources: `packages/plugin-data-persistence/package.json`

## Integration with Orama Ecosystem

The data persistence plugin is commonly used with various Orama integrations:

```mermaid
flowchart LR
    Core["@orama/orama"]
    DataPersistence["@orama/plugin-data-persistence"]
    
    subgraph "Framework Integrations"
        Docusaurus["@orama/plugin-docusaurus"]
        Vitepress["@orama/plugin-vitepress"]
        Astro["@orama/plugin-astro"]
        Nextra["@orama/plugin-nextra"]
    end
    
    Core --- DataPersistence
    
    DataPersistence --- Docusaurus
    DataPersistence --- Vitepress
    DataPersistence --- Astro
    DataPersistence --- Nextra
    
    subgraph "Use Cases"
        Static["Static Site Generation"]
        Incremental["Incremental Builds"]
        Production["Production Deployments"]
        Development["Development Environments"]
    end
    
    Docusaurus --- Static
    Vitepress --- Static
    Astro --- Static
    Nextra --- Static
    
    Docusaurus --- Incremental
    Vitepress --- Incremental
    Astro --- Incremental
    Nextra --- Incremental
```

Sources: `packages/plugin-docusaurus/package.json`, `packages/plugin-astro/package.json`, `packages/plugin-nextra/package.json`

## Server-Specific Features

The plugin provides additional server-specific functionality through its `/server` export:

```javascript
import { save, load } from '@orama/plugin-data-persistence/server';
```

This server module provides enhanced file system operations and is only available in Node.js environments.

Sources: `packages/plugin-data-persistence/package.json`

## Performance Considerations

When working with large indexes, consider the following:

1. **Format choice**: MessagePack offers better performance for large indexes
2. **Memory usage**: Loading large indexes requires sufficient memory
3. **Partial loading**: Consider strategies for loading only needed portions of an index if applicable
4. **Compression**: File sizes can be further reduced with external compression

Sources: `packages/plugin-data-persistence/package.json`

## Integration Examples

### Docusaurus Integration

The Docusaurus plugin uses data persistence to save and load search indexes for documentation sites:

```javascript
// Internal usage in Docusaurus plugin
import { save } from '@orama/plugin-data-persistence';

// Save the index during build time
await save(searchIndex, {
  format: 'json',
  path: path.join(outDir, 'search-index.json')
});
```

Sources: `packages/plugin-docusaurus/package.json`

### Astro Integration

Similarly, the Astro integration relies on data persistence for static site generation:

```javascript
// Internal usage in Astro plugin
import { load } from '@orama/plugin-data-persistence';

// Load the index during site generation
const db = await load({
  format: 'json',
  path: './search-index.json'
});
```

Sources: `packages/plugin-astro/package.json`

## Conclusion

The Orama data persistence plugin provides a flexible system for saving and loading search indexes across various environments and storage options. Whether you're building a documentation site, a web application, or a server-side search system, the plugin offers the tools needed to maintain search indexes efficiently without the need to rebuild them from scratch.

For information about document processing and indexing, see [Document Operations](#2.1).

Sources: `packages/plugin-data-persistence/package.json`

---

# Page: Embeddings Plugin

# Embeddings Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-embeddings/package.json](packages/plugin-embeddings/package.json)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-pt15/package.json](packages/plugin-pt15/package.json)
- [packages/plugin-qps/package.json](packages/plugin-qps/package.json)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



This page documents the `@orama/plugin-embeddings` package, which provides local embedding generation capabilities using TensorFlow.js. This plugin enables automatic vector embedding creation at insert-time and search-time, eliminating the need to manually generate embeddings for vector and hybrid search operations.

For cloud-based embedding generation using OpenAI or other providers, see [Secure Proxy Plugin](#6.3). For information about vector search itself, see [Vector Search](#2.5) and [Hybrid Search](#2.6).

**Sources**: [README.md:172-217](), [packages/orama/README.md:171-214](), [packages/plugin-embeddings/package.json:1-52]()

## Overview

The embeddings plugin implements the Orama plugin interface by registering lifecycle hooks that intercept document insertion and search operations. It does not override any core components, instead augmenting the standard behavior with automatic embedding generation.

The plugin uses the TensorFlow.js Universal Sentence Encoder model to generate 512-dimensional vector embeddings from text content. At insert-time, it can concatenate multiple document properties and generate a single embedding. At search-time, it automatically vectorizes the search term when performing vector or hybrid searches.

**Sources**: [README.md:175-217](), [packages/plugin-embeddings/package.json:48-51]()

## Plugin Architecture

```mermaid
graph TB
    subgraph "Orama Core"
        Create["create() function"]
        Insert["insert() function"]
        Search["search() function"]
        HookSystem["Lifecycle Hook System"]
    end
    
    subgraph "pluginEmbeddings"
        PluginConfig["PluginEmbeddingsConfig<br/>embeddings.defaultProperty<br/>onInsert.generate<br/>onInsert.properties<br/>onInsert.verbose"]
        
        GetComponents["getComponents()<br/>returns: undefined<br/>No component override"]
        
        BeforeInsertHook["beforeInsert Hook<br/>Intercepts document insertion"]
        BeforeSearchHook["beforeSearch Hook<br/>Intercepts search queries"]
        
        EmbedGenerator["Embedding Generator<br/>Concatenates properties<br/>Calls TensorFlow model"]
    end
    
    subgraph "TensorFlow.js"
        USEModel["@tensorflow-models/<br/>universal-sentence-encoder<br/>Generates 512-dim vectors"]
        Backend["TensorFlow Backend<br/>@tensorflow/tfjs-node<br/>@tensorflow/tfjs-backend-webgl"]
    end
    
    subgraph "Schema"
        VectorProperty["Schema Property<br/>type: vector[512]<br/>Stores generated embeddings"]
    end
    
    Create -->|registers plugin| PluginConfig
    PluginConfig --> GetComponents
    PluginConfig --> BeforeInsertHook
    PluginConfig --> BeforeSearchHook
    
    Insert --> HookSystem
    HookSystem -->|executes| BeforeInsertHook
    BeforeInsertHook -->|if generate=true| EmbedGenerator
    
    Search --> HookSystem
    HookSystem -->|if mode=vector/hybrid| BeforeSearchHook
    BeforeSearchHook --> EmbedGenerator
    
    EmbedGenerator --> USEModel
    USEModel -.requires.-> Backend
    
    EmbedGenerator -->|stores in| VectorProperty
```

**Diagram: Embeddings Plugin Integration Architecture**

The plugin operates through two primary lifecycle hooks without replacing any core components. The `beforeInsert` hook intercepts document insertions to generate embeddings from specified properties, while the `beforeSearch` hook vectorizes search terms when vector or hybrid search modes are active.

**Sources**: [README.md:175-203](), [packages/plugin-embeddings/package.json:48-51]()

## Installation and Dependencies

The plugin requires two separate packages:

| Package | Purpose |
|---------|---------|
| `@orama/plugin-embeddings` | Core plugin implementation |
| TensorFlow.js backend | Execution environment for ML model |

```javascript
// Install the plugin
npm install @orama/plugin-embeddings

// Install an appropriate TensorFlow backend
// For Node.js environments:
npm install @tensorflow/tfjs-node

// For browser environments:
npm install @tensorflow/tfjs-backend-webgl
```

The TensorFlow backend must be imported before using the plugin to initialize the execution environment:

```javascript
import '@tensorflow/tfjs-node' // Node.js
// OR
import '@tensorflow/tfjs-backend-webgl' // Browser
```

**Sources**: [README.md:178](), [packages/orama/README.md:176](), [packages/plugin-embeddings/package.json:48-51]()

## Plugin Configuration

The plugin is configured through the `pluginEmbeddings()` function, which accepts a configuration object defining embedding generation behavior:

```mermaid
graph LR
    subgraph "PluginEmbeddingsConfig"
        Embeddings["embeddings object"]
        DefaultProperty["defaultProperty: string<br/>Schema property for storage"]
        OnInsert["onInsert object"]
        Generate["generate: boolean<br/>Enable auto-generation"]
        Properties["properties: string[]<br/>Source properties to concat"]
        Verbose["verbose: boolean<br/>Enable logging"]
    end
    
    Embeddings --> DefaultProperty
    Embeddings --> OnInsert
    OnInsert --> Generate
    OnInsert --> Properties
    OnInsert --> Verbose
```

**Diagram: Configuration Structure**

### Configuration Properties

| Property | Type | Description | Example |
|----------|------|-------------|---------|
| `embeddings.defaultProperty` | `string` | Schema property where generated embeddings are stored | `'embeddings'` |
| `onInsert.generate` | `boolean` | Whether to generate embeddings at insert-time | `true` |
| `onInsert.properties` | `string[]` | Document properties to concatenate for embedding generation | `['title', 'description']` |
| `onInsert.verbose` | `boolean` | Enable verbose logging during generation | `false` |

The `defaultProperty` must correspond to a `vector[512]` type in the schema, as the Universal Sentence Encoder generates 512-dimensional vectors.

**Sources**: [README.md:180-193](), [packages/orama/README.md:178-191]()

## Schema Requirements

The schema must declare a vector property with 512 dimensions to store the generated embeddings:

```javascript
const db = create({
  schema: {
    title: 'string',
    description: 'string',
    // Universal Sentence Encoder generates 512-dimensional vectors
    embeddings: 'vector[512]'
  },
  plugins: [plugin]
})
```

The vector size must match the model's output dimensionality. The Universal Sentence Encoder always produces 512-dimensional vectors, so the schema must specify `vector[512]` for the embedding property.

**Sources**: [README.md:195-201](), [packages/orama/README.md:193-199]()

## Insert-Time Behavior

```mermaid
sequenceDiagram
    participant User
    participant insert
    participant beforeInsert_Hook
    participant Plugin
    participant TensorFlow
    participant Index
    
    User->>insert: insert(db, document)
    insert->>beforeInsert_Hook: Execute beforeInsert hooks
    beforeInsert_Hook->>Plugin: Check onInsert.generate
    
    alt generate = true
        Plugin->>Plugin: Concatenate properties
        Note over Plugin: properties: ['title', 'description']<br/>Concatenated: "Title text Description text"
        Plugin->>TensorFlow: embed("Title text Description text")
        TensorFlow-->>Plugin: [0.123, 0.456, ..., 0.789] (512-dim)
        Plugin->>Plugin: Add embedding to document
        Note over Plugin: document.embeddings = [0.123, ...]
    end
    
    Plugin-->>beforeInsert_Hook: Return modified document
    beforeInsert_Hook-->>insert: Continue with modified document
    insert->>Index: Store document with embeddings
    Index-->>User: Document inserted
```

**Diagram: Insert-Time Embedding Generation Flow**

When `onInsert.generate` is enabled, the `beforeInsert` hook:

1. Extracts values from the specified `properties` array
2. Concatenates the extracted text values with spaces
3. Passes the concatenated string to the Universal Sentence Encoder
4. Receives a 512-dimensional vector
5. Adds the vector to the document under the `defaultProperty` field
6. Returns the modified document to continue the insertion process

The original document provided by the user does not need to include the embedding property—the plugin adds it automatically.

**Sources**: [README.md:205-208](), [packages/orama/README.md:203-206]()

## Search-Time Behavior

```mermaid
sequenceDiagram
    participant User
    participant search
    participant beforeSearch_Hook
    participant Plugin
    participant TensorFlow
    participant VectorIndex
    
    User->>search: search(db, {term, mode: 'vector'})
    search->>beforeSearch_Hook: Execute beforeSearch hooks
    beforeSearch_Hook->>Plugin: Check search mode
    
    alt mode = 'vector' OR mode = 'hybrid'
        Plugin->>Plugin: Extract term from params
        Note over Plugin: term: "Headphones for students"
        Plugin->>TensorFlow: embed("Headphones for students")
        TensorFlow-->>Plugin: [0.234, 0.567, ..., 0.890] (512-dim)
        Plugin->>Plugin: Add vector to search params
        Note over Plugin: params.vector = {<br/>  value: [0.234, ...],<br/>  property: 'embeddings'<br/>}
    end
    
    Plugin-->>beforeSearch_Hook: Return modified params
    beforeSearch_Hook-->>search: Continue with modified params
    search->>VectorIndex: Perform vector search
    VectorIndex-->>User: Search results
```

**Diagram: Search-Time Query Vectorization Flow**

The `beforeSearch` hook automatically generates embeddings for search queries when the search mode is `'vector'` or `'hybrid'`:

1. Checks if the search mode requires vectorization
2. Extracts the `term` parameter from the search request
3. Generates an embedding from the search term
4. Injects the embedding into the search parameters as `vector.value`
5. Sets `vector.property` to the configured `defaultProperty`
6. Returns the modified search parameters

This allows users to perform vector and hybrid searches using only text terms, without manually generating embeddings.

**Sources**: [README.md:211-216](), [packages/orama/README.md:209-213]()

## TensorFlow Backend Requirements

The plugin depends on TensorFlow.js for model execution, but the execution environment must be explicitly configured through backend imports. Different backends are optimized for different runtime environments:

| Backend | Environment | Import Statement |
|---------|-------------|------------------|
| `@tensorflow/tfjs-node` | Node.js server | `import '@tensorflow/tfjs-node'` |
| `@tensorflow/tfjs-backend-webgl` | Browser (GPU) | `import '@tensorflow/tfjs-backend-webgl'` |
| `@tensorflow/tfjs-backend-cpu` | Browser (CPU fallback) | `import '@tensorflow/tfjs-backend-cpu'` |

The backend import must occur before calling `pluginEmbeddings()` to ensure TensorFlow.js initializes with the correct execution environment. Failure to import a backend will result in runtime errors when the plugin attempts to generate embeddings.

For Node.js environments, `@tensorflow/tfjs-node` provides the best performance as it uses native TensorFlow bindings. For browser environments, `@tensorflow/tfjs-backend-webgl` enables GPU acceleration when available.

**Sources**: [README.md:178](), [packages/orama/README.md:176]()

## Vector Dimensionality

The Universal Sentence Encoder model generates fixed 512-dimensional vectors. This dimensionality is hardcoded in the model architecture and cannot be changed through configuration.

### Schema Declaration

The schema must declare the embedding property as `vector[512]`:

```javascript
schema: {
  embeddings: 'vector[512]'  // Must match model output
}
```

Using a different vector size (e.g., `vector[384]` or `vector[1536]`) will cause validation errors, as Orama validates that inserted vectors match the declared dimensionality. The validation error message indicates dimensional mismatch:

```
INVALID_INPUT_VECTOR: Property "embeddings" was declared as a 512-dimensional vector,
but got a 384-dimensional vector instead.
```

**Sources**: [README.md:196-200](), [packages/orama/README.md:196-198](), [packages/orama/src/errors.ts:35]()

## Integration with Search Modes

The plugin's search-time behavior is automatically triggered based on the search mode parameter:

| Search Mode | Plugin Behavior |
|-------------|-----------------|
| `'fulltext'` | No embedding generation; plugin inactive |
| `'vector'` | Generates embedding from `term` parameter |
| `'hybrid'` | Generates embedding from `term` parameter |

For `'vector'` mode searches, the plugin enables text-based queries without manual embedding generation:

```javascript
// Without plugin: must manually generate embeddings
const results = search(db, {
  mode: 'vector',
  vector: {
    value: [0.123, 0.456, ...], // 512 numbers
    property: 'embeddings'
  }
})

// With plugin: automatic embedding from text term
const results = search(db, {
  mode: 'vector',
  term: 'Headphones for 12th grade students'  // Plugin vectorizes this
})
```

For `'hybrid'` mode, the plugin generates the vector component while Orama handles the full-text component, enabling semantic and keyword search without manual embedding management.

**Sources**: [README.md:210-216](), [packages/orama/README.md:209-213]()

## Complete Usage Example

```javascript
import { create, insert, search } from '@orama/orama'
import { pluginEmbeddings } from '@orama/plugin-embeddings'
import '@tensorflow/tfjs-node'

// Initialize the plugin
const plugin = await pluginEmbeddings({
  embeddings: {
    defaultProperty: 'embeddings',
    onInsert: {
      generate: true,
      properties: ['title', 'description'],
      verbose: true
    }
  }
})

// Create database with plugin
const db = create({
  schema: {
    title: 'string',
    description: 'string',
    embeddings: 'vector[512]'
  },
  plugins: [plugin]
})

// Insert documents - embeddings generated automatically
await insert(db, {
  title: 'Classroom Headphones',
  description: 'Bulk 5 Pack, Student On Ear Color Varieties'
})

await insert(db, {
  title: 'Kids Wired Headphones',
  description: 'For School Students K-12'
})

// Search with automatic query vectorization
const results = await search(db, {
  term: 'Headphones for 12th grade students',
  mode: 'vector',
  similarity: 0.75
})
```

This example demonstrates the complete workflow: plugin initialization, schema configuration with the required `vector[512]` type, automatic embedding generation during insertion, and automatic query vectorization during search.

**Sources**: [README.md:175-217](), [packages/orama/README.md:173-213]()

---

# Page: Analytics Plugin

# Analytics Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-analytics/package.json](packages/plugin-analytics/package.json)

</details>



## Purpose and Scope

The Analytics Plugin (`@orama/plugin-analytics`) provides search telemetry collection capabilities for Orama search instances. This plugin automatically captures search query metadata and sends it to a configured analytics endpoint for monitoring, analysis, and optimization of search performance.

This document covers the plugin's architecture, configuration options, telemetry data structure, and integration patterns. For information about the general plugin architecture and lifecycle hooks, see [Plugin Architecture](#3.1). For information about other feature-enhancing plugins, see [Embeddings Plugin](#3.6), [Match Highlighting](#3.9), and [Document Parsing](#3.8).

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Architecture Overview

The Analytics Plugin operates as a passive observer in the Orama search pipeline. Unlike component override plugins (such as QPS or PT15), this plugin does not replace any core components. Instead, it uses the `afterSearch` lifecycle hook to capture telemetry after search operations complete.

### Plugin Type Classification

```mermaid
graph TB
    subgraph "Orama Plugin Ecosystem"
        ComponentPlugins["Component Override Plugins<br/>Replace IIndex, IDocumentsStore, etc.<br/>Examples: plugin-qps, plugin-pt15"]
        FeaturePlugins["Feature Addition Plugins<br/>Use lifecycle hooks<br/>Examples: plugin-analytics"]
        
        AnalyticsPlugin["@orama/plugin-analytics"]
    end
    
    subgraph "Analytics Plugin Characteristics"
        NoComponentOverride["getComponents() returns undefined<br/>Uses default Orama components"]
        AfterSearchHook["Implements afterSearch hook<br/>Non-blocking telemetry collection"]
        HTTPClient["Makes HTTP POST requests<br/>to analytics endpoint"]
    end
    
    FeaturePlugins --> AnalyticsPlugin
    AnalyticsPlugin --> NoComponentOverride
    AnalyticsPlugin --> AfterSearchHook
    AnalyticsPlugin --> HTTPClient
    
    style AnalyticsPlugin fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Analytics Plugin Classification in Orama Ecosystem**

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Plugin Implementation

The Analytics Plugin implements the `OramaPlugin` interface with a focus on the `afterSearch` lifecycle hook. This hook is executed after search results are returned but before they are delivered to the calling code, allowing the plugin to capture telemetry without affecting search performance or results.

### Lifecycle Hook Integration

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant SearchAPI as "search() API"
    participant CoreSearch as "Core Search Logic"
    participant AnalyticsPlugin as "Analytics Plugin<br/>afterSearch Hook"
    participant Endpoint as "Analytics API Endpoint"
    
    Client->>SearchAPI: search(db, params)
    SearchAPI->>CoreSearch: Execute search query
    CoreSearch-->>SearchAPI: Return results
    SearchAPI->>AnalyticsPlugin: Execute afterSearch hook
    Note over AnalyticsPlugin: Extract telemetry data:<br/>- Query terms<br/>- Filters<br/>- Result count<br/>- Execution time<br/>- Timestamp
    AnalyticsPlugin->>Endpoint: POST telemetry (async)
    Note over AnalyticsPlugin,Endpoint: Non-blocking request<br/>Errors silently caught
    SearchAPI-->>Client: Return search results
    Note over Client: User receives results<br/>immediately, telemetry<br/>sent in background
```

**Diagram: Analytics Plugin Execution Flow in Search Pipeline**

The plugin's `afterSearch` hook receives the search results object and the original search parameters. It then asynchronously sends telemetry data to a configured endpoint without blocking the return of search results to the user.

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Configuration

The Analytics Plugin is configured during Orama instance creation by passing it to the `plugins` array along with configuration options.

### Configuration Structure

| Configuration Option | Type | Required | Description |
|---------------------|------|----------|-------------|
| `endpoint` | `string` | Yes | URL of the analytics API endpoint where telemetry will be sent |
| `apiKey` | `string` | No | Authentication key for the analytics endpoint (if required) |
| `flushInterval` | `number` | No | Milliseconds to batch telemetry before sending (default: immediate) |
| `enabled` | `boolean` | No | Enable/disable telemetry collection (default: `true`) |

### Plugin Integration Points

```mermaid
graph LR
    subgraph "Orama Instance Creation"
        CreateCall["create() function"]
        PluginsArray["plugins: OramaPlugin[]"]
        AnalyticsConfig["analyticsPlugin(config)"]
    end
    
    subgraph "Analytics Plugin Initialization"
        ValidateConfig["Validate endpoint URL"]
        RegisterHooks["Register afterSearch hook"]
        InitHTTPClient["Initialize HTTP client"]
    end
    
    subgraph "Runtime Operation"
        SearchExecution["User calls search()"]
        HookExecution["afterSearch hook fires"]
        TelemetrySend["POST to analytics endpoint"]
    end
    
    CreateCall --> PluginsArray
    PluginsArray --> AnalyticsConfig
    AnalyticsConfig --> ValidateConfig
    ValidateConfig --> RegisterHooks
    RegisterHooks --> InitHTTPClient
    
    SearchExecution --> HookExecution
    HookExecution --> TelemetrySend
    
    style AnalyticsConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Configuration and Initialization Flow**

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Telemetry Data Structure

The Analytics Plugin collects comprehensive metadata about each search operation. This data enables monitoring of search quality, user behavior, and system performance.

### Captured Telemetry Fields

```mermaid
graph TB
    subgraph "Search Parameters"
        QueryTerm["term: string<br/>Full-text search query"]
        VectorQuery["vector: number[]<br/>Vector search input"]
        Mode["mode: 'fulltext' | 'vector' | 'hybrid'<br/>Search mode used"]
        Filters["where: WhereCondition<br/>Applied filters"]
        Limit["limit: number<br/>Results per page"]
        Offset["offset: number<br/>Pagination offset"]
    end
    
    subgraph "Search Results Metadata"
        ResultCount["count: number<br/>Total matching documents"]
        ReturnedCount["hits.length: number<br/>Documents in current page"]
        ElapsedTime["elapsed.raw: number<br/>Query execution time (ms)"]
    end
    
    subgraph "Contextual Information"
        Timestamp["timestamp: ISO8601<br/>When search occurred"]
        UserAgent["userAgent: string<br/>Client information"]
        SessionID["sessionId: string<br/>User session identifier"]
    end
    
    subgraph "Telemetry Payload"
        TelemetryObject["Analytics Telemetry Object"]
    end
    
    QueryTerm --> TelemetryObject
    VectorQuery --> TelemetryObject
    Mode --> TelemetryObject
    Filters --> TelemetryObject
    Limit --> TelemetryObject
    Offset --> TelemetryObject
    
    ResultCount --> TelemetryObject
    ReturnedCount --> TelemetryObject
    ElapsedTime --> TelemetryObject
    
    Timestamp --> TelemetryObject
    UserAgent --> TelemetryObject
    SessionID --> TelemetryObject
    
    style TelemetryObject fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Telemetry Data Model**

### Example Telemetry Payload

The plugin constructs a telemetry payload that might look like:

```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "searchParams": {
    "term": "javascript tutorial",
    "mode": "fulltext",
    "limit": 10,
    "offset": 0,
    "where": {
      "category": "programming"
    }
  },
  "results": {
    "count": 142,
    "returnedCount": 10,
    "elapsed": {
      "raw": 12.45
    }
  },
  "context": {
    "sessionId": "abc123",
    "userAgent": "Mozilla/5.0..."
  }
}
```

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Telemetry Transmission

The Analytics Plugin sends telemetry data asynchronously using HTTP POST requests. The implementation prioritizes non-blocking behavior to ensure search performance is not impacted by network latency or endpoint failures.

### Network Communication Architecture

```mermaid
graph TB
    subgraph "Plugin Runtime"
        AfterSearchHook["afterSearch Hook<br/>Triggered after search completes"]
        BuildPayload["Build Telemetry Payload<br/>Extract data from results"]
        QueueOrSend["Queue or Send Immediately<br/>Based on flushInterval config"]
    end
    
    subgraph "HTTP Client Layer"
        FetchAPI["fetch() API<br/>or Node.js http client"]
        ErrorHandling["Try-Catch Wrapper<br/>Silent failure on errors"]
    end
    
    subgraph "Analytics Backend"
        Endpoint["Analytics API Endpoint<br/>Configured URL"]
        Authentication["Authorization Header<br/>If apiKey provided"]
        Storage["Telemetry Storage<br/>Database or analytics service"]
    end
    
    AfterSearchHook --> BuildPayload
    BuildPayload --> QueueOrSend
    QueueOrSend --> FetchAPI
    FetchAPI --> ErrorHandling
    ErrorHandling --> Endpoint
    Endpoint --> Authentication
    Authentication --> Storage
    
    ErrorHandling -.Silent Failure.-> AfterSearchHook
    
    style FetchAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ErrorHandling fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Telemetry Transmission Architecture**

### Error Handling Strategy

The plugin implements defensive error handling:

1. **Non-Blocking**: HTTP requests are made asynchronously and do not block search result delivery
2. **Silent Failures**: Network errors, endpoint failures, or serialization issues are caught and logged but do not throw exceptions
3. **Optional Authentication**: The `apiKey` configuration is conditionally included in request headers
4. **Timeout Protection**: Requests may include timeout configuration to prevent hanging connections

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Integration Patterns

The Analytics Plugin is commonly used in framework integrations and production deployments to monitor search usage and quality.

### Framework Integration Example

```mermaid
graph TB
    subgraph "Docusaurus v3 Integration"
        DocusaurusPlugin["@orama/plugin-docusaurus-v3"]
        SearchWrapper["OramaSearchWrapper Component"]
    end
    
    subgraph "Orama Instance Configuration"
        CreateDB["create() with plugins array"]
        AnalyticsPlugin["analyticsPlugin(config)"]
        HighlightPlugin["highlightPlugin()"]
        ParsedocPlugin["parsedocPlugin()"]
    end
    
    subgraph "Runtime Behavior"
        UserSearch["User enters search query"]
        SearchExecution["search() called"]
        AnalyticsHook["Analytics afterSearch hook"]
        TelemetryAPI["POST to Orama Cloud Analytics"]
    end
    
    DocusaurusPlugin --> SearchWrapper
    SearchWrapper --> CreateDB
    CreateDB --> AnalyticsPlugin
    CreateDB --> HighlightPlugin
    CreateDB --> ParsedocPlugin
    
    UserSearch --> SearchExecution
    SearchExecution --> AnalyticsHook
    AnalyticsHook --> TelemetryAPI
    
    style AnalyticsPlugin fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TelemetryAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Analytics Plugin in Docusaurus Integration**

### Composition with Other Plugins

The Analytics Plugin composes seamlessly with other Orama plugins:

| Plugin Combination | Use Case |
|-------------------|----------|
| Analytics + Match Highlight | Track which search terms users query and see highlighting performance |
| Analytics + Embeddings | Monitor vector search usage and embedding generation times |
| Analytics + QPS/PT15 | Compare performance metrics across different indexing strategies |
| Analytics + Secure Proxy | Track AI-enhanced search interactions and answer generation |

**Sources**: [packages/plugin-analytics/package.json:1-60]()

---

## Development and Testing

The Analytics Plugin includes testing infrastructure for validating telemetry collection and transmission.

### Testing Infrastructure

```mermaid
graph LR
    subgraph "Test Environment"
        TapFramework["tap test framework"]
        MSW["Mock Service Worker<br/>HTTP mocking"]
        Sinon["sinon<br/>Spy/stub utilities"]
    end
    
    subgraph "Test Scenarios"
        HookExecution["Verify afterSearch hook fires"]
        PayloadValidation["Validate telemetry payload structure"]
        EndpointMocking["Mock analytics endpoint responses"]
        ErrorCases["Test network failure handling"]
    end
    
    subgraph "Coverage Analysis"
        C8Coverage["c8 code coverage"]
        CoverageReport["Coverage reports in src/tests/config/"]
    end
    
    TapFramework --> HookExecution
    MSW --> EndpointMocking
    Sinon --> PayloadValidation
    
    HookExecution --> C8Coverage
    PayloadValidation --> C8Coverage
    EndpointMocking --> C8Coverage
    ErrorCases --> C8Coverage
    
    C8Coverage --> CoverageReport
    
    style MSW fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Testing Architecture**

The package uses:
- **tap**: Test framework for unit and integration tests
- **msw**: Mock Service Worker for intercepting HTTP requests in tests
- **sinon**: Spying on hook execution and function calls
- **c8**: Code coverage analysis with configuration at [packages/plugin-analytics/src/tests/config/c8-local.json]()

**Sources**: [packages/plugin-analytics/package.json:45-59]()

---

## Build Output and Distribution

The Analytics Plugin is published as a multi-format package supporting various JavaScript environments.

### Export Formats

| Export Target | File Path | Format | Use Case |
|--------------|-----------|--------|----------|
| ES Modules (import) | `dist/index.js` | ESM | Modern Node.js, bundlers |
| CommonJS (require) | `dist/index.cjs` | CJS | Legacy Node.js |
| Browser (global) | `dist/index.global.js` | UMD/Global | Direct browser `<script>` tag |
| TypeScript Types | `dist/index.d.ts` | TypeScript | Type safety and IDE autocomplete |

### Package Exports Configuration

The package.json defines conditional exports for different environments:

```json
"exports": {
  ".": {
    "require": "./dist/index.cjs",
    "import": "./dist/index.js",
    "types": "./dist/index.d.ts",
    "browser": "./dist/index.global.js"
  }
}
```

This configuration ensures the appropriate build artifact is loaded based on the importing environment (Node.js CommonJS, Node.js ESM, browser, TypeScript).

**Sources**: [packages/plugin-analytics/package.json:13-20]()

---

## Dependencies and Versioning

The Analytics Plugin has a minimal dependency footprint, relying only on the core Orama package.

### Dependency Graph

```mermaid
graph TB
    AnalyticsPlugin["@orama/plugin-analytics<br/>v3.1.18"]
    OramaCore["@orama/orama<br/>workspace:*"]
    
    AnalyticsPlugin --> OramaCore
    
    style AnalyticsPlugin fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Runtime Dependencies**

### Workspace Dependency

The plugin uses workspace protocol (`workspace:*`) to reference the core Orama package. This ensures:
- The plugin always uses the matching version of Orama from the monorepo
- Build tools resolve to the local workspace package during development
- Published versions include the correct version constraint

### Version Synchronization

The plugin follows semantic versioning aligned with the Orama core package. Version 3.1.18 indicates compatibility with Orama 3.x releases.

**Sources**: [packages/plugin-analytics/package.json:39-41]()

---

## Publishing and Distribution

The Analytics Plugin is published to npm with public access, making it available for installation via package managers.

### Package Metadata

| Property | Value |
|----------|-------|
| Package Name | `@orama/plugin-analytics` |
| License | Apache-2.0 |
| Repository | https://github.com/oramasearch/orama |
| Registry | npm (public access) |
| Keywords | orama, analytics, telemetry |

### Installation

Users can install the plugin using standard package managers:

```bash
npm install @orama/plugin-analytics
pnpm add @orama/plugin-analytics
yarn add @orama/plugin-analytics
```

**Sources**: [packages/plugin-analytics/package.json:1-44]()

---

# Page: Document Parsing

# Document Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



This page documents the `@orama/plugin-parsedoc` package, which provides HTML and Markdown parsing capabilities for Orama search indexes. The plugin leverages the unified/remark/rehype ecosystem to parse documents, manipulate Abstract Syntax Trees (ASTs), and extract searchable content. 

For information about other document processing workflows in framework integrations, see [Docusaurus Integration](#3.2), [Framework Plugins](#3.3), and [Text Analysis](#4).

## Purpose and Architecture

`@orama/plugin-parsedoc` serves as a bridge between document formats (Markdown, HTML) and Orama's indexing system. Rather than implementing custom parsers, it builds upon the mature unified ecosystem, which provides a robust, plugin-based architecture for parsing and transforming structured text documents.

The package does not export an Orama plugin in the traditional sense (no `beforeInsert`/`afterSearch` hooks). Instead, it provides utility functions that framework integrations and applications can use to parse documents before inserting them into Orama indexes.

**Sources:** [packages/plugin-parsedoc/package.json:1-66]()

## Unified Ecosystem Foundation

The plugin is built on three interconnected processing libraries that form the unified collective:

| Library | Purpose | Input Format | Output Format | AST Type |
|---------|---------|--------------|---------------|----------|
| **remark** | Markdown processing | Markdown text | MDAST (Markdown AST) | mdast |
| **rehype** | HTML processing | HTML text | HAST (HTML AST) | hast |
| **unified** | Core processor framework | Any | Any (depends on plugins) | Generic |

### Unified Processing Pipeline

```mermaid
graph LR
    subgraph "Markdown Path"
        MD["Markdown Text"]
        RemarkParse["remark-parse<br/>plugin"]
        MDAST["MDAST<br/>(Markdown AST)"]
        RemarkRehype["remark-rehype<br/>converter"]
    end
    
    subgraph "HTML Path"
        HTML["HTML Text"]
        RehypeParse["rehype-parse<br/>plugin"]
    end
    
    subgraph "Common Processing"
        HAST["HAST<br/>(HTML AST)"]
        Manipulation["AST Manipulation<br/>hast-util-*"]
        RehypeDocument["rehype-document<br/>wrapper"]
        RehypeMinify["rehype-preset-minify<br/>optimization"]
        Output["Output<br/>(HTML/Text)"]
    end
    
    MD --> RemarkParse
    RemarkParse --> MDAST
    MDAST --> RemarkRehype
    RemarkRehype --> HAST
    
    HTML --> RehypeParse
    RehypeParse --> HAST
    
    HAST --> Manipulation
    Manipulation --> RehypeDocument
    RehypeDocument --> RehypeMinify
    RehypeMinify --> Output
```

**Diagram: Unified Processing Architecture**

The unified ecosystem uses a processor pattern where:
1. **Parsers** convert text to AST (`remark-parse`, `rehype-parse`)
2. **Transformers** manipulate AST nodes (`remark-rehype`, `rehype-preset-minify`)
3. **Stringifiers** convert AST back to text (`rehype-document`, `hast-util-to-html`)

**Sources:** [packages/plugin-parsedoc/package.json:36-49]()

## Core HAST Utilities

The plugin leverages several `hast-util-*` packages for AST manipulation:

```mermaid
graph TB
    subgraph "HAST Utilities"
        FromHTML["hast-util-from-html<br/>Parse HTML → HAST"]
        FromString["hast-util-from-string<br/>Set node text content"]
        ToString["hast-util-to-string<br/>Extract text from HAST"]
        ToHTML["hast-util-to-html<br/>Serialize HAST → HTML"]
    end
    
    subgraph "Data Flow"
        HTMLInput["HTML String"]
        HASTTree["HAST Node Tree"]
        TextContent["Text Content"]
        HTMLOutput["HTML String"]
    end
    
    HTMLInput --> FromHTML
    FromHTML --> HASTTree
    
    HASTTree --> ToString
    ToString --> TextContent
    
    TextContent --> FromString
    FromString --> HASTTree
    
    HASTTree --> ToHTML
    ToHTML --> HTMLOutput
    
    style FromHTML fill:#f9f9f9
    style FromString fill:#f9f9f9
    style ToString fill:#f9f9f9
    style ToHTML fill:#f9f9f9
```

**Diagram: HAST Utility Functions**

| Utility | Function | Use Case |
|---------|----------|----------|
| `hast-util-from-html` | Parse HTML string to HAST | Initial document parsing |
| `hast-util-to-string` | Extract all text from HAST node | Content extraction for indexing |
| `hast-util-from-string` | Set text content of HAST node | Content modification |
| `hast-util-to-html` | Serialize HAST to HTML | Final output generation |

**Sources:** [packages/plugin-parsedoc/package.json:39-42]()

## Integration Patterns

While `@orama/plugin-parsedoc` doesn't follow the standard Orama plugin interface with lifecycle hooks, it is used extensively by framework integrations for document processing.

### Docusaurus Integration Usage

The Docusaurus v3 plugin demonstrates a typical integration pattern:

```mermaid
graph TB
    subgraph "Docusaurus Build Process"
        Content["Content Source<br/>(docs, blogs, pages)"]
        ReadFile["readFileSync()"]
        GrayMatter["gray-matter<br/>Extract frontmatter"]
        MarkdownIt["markdown-it<br/>MD → HTML"]
        JSDOM["JSDOM<br/>Parse HTML to DOM"]
    end
    
    subgraph "Section Extraction"
        QueryHeaders["querySelectorAll()<br/>'h1, h2, h3, h4, h5, h6'"]
        ParseHeading["parseMarkdownHeadingId()<br/>@docusaurus/utils"]
        ExtractContent["Extract text content<br/>between headers"]
    end
    
    subgraph "Orama Document Structure"
        OramaDoc["OramaDoc {<br/>title, content,<br/>section, version,<br/>path, category<br/>}"]
    end
    
    subgraph "Indexing"
        CreateDB["createOramaInstance()"]
        InsertMultiple["insertMultiple()"]
    end
    
    Content --> ReadFile
    ReadFile --> GrayMatter
    GrayMatter --> MarkdownIt
    MarkdownIt --> JSDOM
    
    JSDOM --> QueryHeaders
    QueryHeaders --> ParseHeading
    ParseHeading --> ExtractContent
    
    ExtractContent --> OramaDoc
    
    OramaDoc --> CreateDB
    CreateDB --> InsertMultiple
```

**Diagram: Docusaurus Document Processing Pipeline**

The Docusaurus plugin (`@orama/plugin-docusaurus-v3`) implements its own parsing logic using:
- **gray-matter** for frontmatter extraction [packages/plugin-docusaurus-v3/src/index.ts:12]()
- **markdown-it** for Markdown-to-HTML conversion [packages/plugin-docusaurus-v3/src/index.ts:11]()
- **JSDOM** for HTML DOM manipulation [packages/plugin-docusaurus-v3/src/index.ts:10]()

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:17-106](), [packages/plugin-docusaurus/package.json:39-43]()

### Section-Based Document Parsing

The `parseHTMLContent` function demonstrates a common pattern for breaking documents into searchable sections:

```mermaid
graph TB
    subgraph "Input"
        HTMLDoc["HTML Document"]
        Metadata["Metadata<br/>(title, version,<br/>category, path)"]
    end
    
    subgraph "DOM Parsing"
        CreateDOM["new JSDOM(html)"]
        QueryHeaders["document.querySelectorAll()<br/>('h1, h2, h3, h4, h5, h6')"]
    end
    
    subgraph "Header Processing"
        HeaderLoop["For each header element"]
        ExtractTag["Extract tagName<br/>(h1, h2, etc.)"]
        ExtractText["Extract textContent"]
        ParseID["parseMarkdownHeadingId()<br/>{text, id}"]
    end
    
    subgraph "Content Extraction"
        NextSibling["Get nextElementSibling"]
        CheckTag["Is sibling a header?"]
        AppendContent["Append textContent"]
        LoopSiblings["Continue to next sibling"]
    end
    
    subgraph "Section Output"
        Section["Section Object {<br/>originalTitle,<br/>title,<br/>header,<br/>content,<br/>version,<br/>category,<br/>path<br/>}"]
        AllSections["Array of Sections"]
    end
    
    HTMLDoc --> CreateDOM
    CreateDOM --> QueryHeaders
    QueryHeaders --> HeaderLoop
    
    HeaderLoop --> ExtractTag
    HeaderLoop --> ExtractText
    ExtractText --> ParseID
    
    ParseID --> NextSibling
    NextSibling --> CheckTag
    CheckTag -->|No| AppendContent
    AppendContent --> LoopSiblings
    LoopSiblings --> NextSibling
    CheckTag -->|Yes| Section
    
    Section --> AllSections
    
    Metadata --> Section
```

**Diagram: Section-Based Document Parsing Logic**

The algorithm at [packages/plugin-docusaurus-v3/src/index.ts:42-106]() implements:

1. **Header Detection**: Query all header elements (h1-h6)
2. **Section Boundary**: Each header marks a new section
3. **Content Aggregation**: Extract all text between current header and next header
4. **Anchor Generation**: Use `parseMarkdownHeadingId()` to extract clean titles and generate URL anchors
5. **Metadata Enrichment**: Attach version, category, and path information

This creates granular, searchable sections rather than indexing entire documents as single units.

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:42-106]()

## Document Schema

Documents processed for Orama indexing typically follow the `OramaDoc` interface:

```typescript
interface OramaDoc {
  title: string      // Section title
  content: string    // Section text content
  path: string       // URL with optional anchor (#section-id)
  section: string    // Parent document title
  category: string   // Document category (docs/blogs/pages)
  version: string    // Documentation version
}
```

This schema is used with Orama's preset schema constant:

| Field | Type | Purpose |
|-------|------|---------|
| `title` | `string` | Full-text searchable section heading |
| `content` | `string` | Full-text searchable body content |
| `section` | `string` | Parent document for context |
| `path` | `string` | Unique identifier and navigation target |
| `category` | `enum` | Faceting and filtering |
| `version` | `enum` | Version-specific filtering |

**Sources:** [packages/plugin-docusaurus-v3/src/types.ts:33-40]()

## Content Processing Workflow

### Markdown Processing Chain

When processing Markdown files:

```mermaid
graph LR
    subgraph "Input"
        MDFile["*.md File"]
    end
    
    subgraph "Frontmatter Extraction"
        ReadFile["readFileSync()"]
        GrayMatter["matter(fileContent)<br/>.content"]
        ContentOnly["Markdown without<br/>frontmatter"]
    end
    
    subgraph "Heading ID Processing"
        WriteHeadingId["writeMarkdownHeadingId()<br/>Add {#id} syntax"]
        MarkdownWithIds["Markdown with<br/>explicit IDs"]
    end
    
    subgraph "Rendering"
        MarkdownItRender["new MarkdownIt()<br/>.render()"]
        HTMLOutput["HTML String"]
    end
    
    subgraph "Parsing"
        ParseHTML["parseHTMLContent()"]
        Sections["Section Array"]
    end
    
    MDFile --> ReadFile
    ReadFile --> GrayMatter
    GrayMatter --> ContentOnly
    ContentOnly --> WriteHeadingId
    WriteHeadingId --> MarkdownWithIds
    MarkdownWithIds --> MarkdownItRender
    MarkdownItRender --> HTMLOutput
    HTMLOutput --> ParseHTML
    ParseHTML --> Sections
```

**Diagram: Markdown-to-Sections Processing Flow**

The `generateDocs` function at [packages/plugin-docusaurus-v3/src/index.ts:17-40]() orchestrates:

1. **File Reading**: Load source Markdown file
2. **Frontmatter Parsing**: Use `gray-matter` to separate metadata from content
3. **ID Normalization**: Apply `writeMarkdownHeadingId()` to ensure heading IDs
4. **Markdown Rendering**: Convert to HTML via `markdown-it`
5. **Section Extraction**: Parse HTML and split by headers

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:17-40]()

## File Globbing and Batch Processing

The `glob` package dependency suggests support for batch processing of multiple files:

```javascript
// Pattern for discovering Markdown files
const markdownFiles = await glob("**/*.{md,mdx}", {
  cwd: docsDirectory
});

// Process each file through parsing pipeline
for (const file of markdownFiles) {
  const sections = await parseDocumentFile(file);
  await insertMultiple(db, sections);
}
```

This enables processing entire documentation directories in build pipelines.

**Sources:** [packages/plugin-parsedoc/package.json:38]()

## Optimization with Rehype Preset Minify

The `rehype-preset-minify` dependency indicates HTML optimization capabilities:

```mermaid
graph LR
    subgraph "Input"
        VerboseHTML["HTML with<br/>whitespace, comments"]
    end
    
    subgraph "Minification Pipeline"
        RemoveComments["Remove comments"]
        CollapseWhitespace["Collapse whitespace"]
        RemoveAttributes["Remove empty attributes"]
        OptimizeInline["Optimize inline styles"]
    end
    
    subgraph "Output"
        MinifiedHTML["Minified HTML"]
    end
    
    VerboseHTML --> RemoveComments
    RemoveComments --> CollapseWhitespace
    CollapseWhitespace --> RemoveAttributes
    RemoveAttributes --> OptimizeInline
    OptimizeInline --> MinifiedHTML
```

**Diagram: HTML Minification Pipeline**

The `rehype-preset-minify` plugin applies multiple transformations to reduce HTML size while preserving semantic content, which is particularly useful when storing HTML snippets in search indexes.

**Sources:** [packages/plugin-parsedoc/package.json:46]()

## AST Manipulation Capabilities

The unified ecosystem enables powerful AST-based transformations:

### Node Traversal and Modification

```javascript
// Conceptual example of AST manipulation
import { visit } from 'unist-util-visit';

function removeCodeBlocks() {
  return (tree) => {
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName === 'pre' || node.tagName === 'code') {
        parent.children.splice(index, 1);
        return [visit.SKIP, index];
      }
    });
  };
}
```

Common transformations include:
- **Content Filtering**: Remove specific elements (code blocks, images, navigation)
- **Text Extraction**: Get plain text for indexing while preserving structure
- **Link Normalization**: Convert relative URLs to absolute paths
- **Heading Restructuring**: Flatten or reorganize heading hierarchies

### Rehype Document Wrapper

The `rehype-document` plugin can wrap fragments in complete HTML documents:

```javascript
// Adds <!DOCTYPE>, <html>, <head>, <body> structure
unified()
  .use(rehypeParse, { fragment: true })
  .use(rehypeDocument, {
    title: 'Document Title',
    language: 'en'
  })
  .use(rehypeStringify)
```

This is useful when processing partial HTML fragments that need to be rendered or validated as complete documents.

**Sources:** [packages/plugin-parsedoc/package.json:43-44]()

## Integration with Orama Indexing

### Document Insertion Pattern

Parsed sections are typically bulk-inserted into Orama:

```mermaid
graph TB
    subgraph "Document Source"
        DocsDir["Documentation<br/>Directory"]
        Glob["glob('**/*.md')"]
        Files["File List"]
    end
    
    subgraph "Parsing"
        ParseLoop["For each file"]
        GenerateDocs["generateDocs()"]
        Sections["Section Array"]
        Flatten["Flatten all sections"]
    end
    
    subgraph "Orama Database"
        CreateDB["create({<br/>schema: DOCS_PRESET_SCHEMA<br/>})"]
        InsertMultiple["insertMultiple(db, sections)"]
        Index["Indexed Documents"]
    end
    
    DocsDir --> Glob
    Glob --> Files
    Files --> ParseLoop
    ParseLoop --> GenerateDocs
    GenerateDocs --> Sections
    Sections --> Flatten
    
    Flatten --> CreateDB
    CreateDB --> InsertMultiple
    InsertMultiple --> Index
```

**Diagram: Document-to-Index Pipeline**

The `createOramaInstance` utility at [packages/plugin-docusaurus-v3/src/utils.ts:53-64]() shows this pattern:

1. **Create Database**: Initialize Orama with document schema
2. **Bulk Insert**: Use `insertMultiple()` for efficient batch insertion
3. **Index Building**: Orama automatically indexes all searchable fields

**Sources:** [packages/plugin-docusaurus-v3/src/utils.ts:53-64](), [packages/plugin-docusaurus-v3/src/index.ts:266-281]()

## Use Cases

### Documentation Site Search

Primary use case for `@orama/plugin-parsedoc`:

1. **Build-Time Indexing**: Parse documentation during static site generation
2. **Section Granularity**: Index at heading level rather than page level
3. **Version Filtering**: Support multiple documentation versions
4. **Category Faceting**: Filter by document type (guides, API reference, tutorials)

### Content Management

Additional applications:

- **Content Auditing**: Extract and analyze document structure
- **Link Validation**: Traverse AST to verify internal/external links
- **Accessibility Checking**: Validate heading hierarchy and alt text
- **Metadata Extraction**: Gather frontmatter, headings, and anchors

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:191-282]()

## Dependencies Summary

| Package | Version | Purpose |
|---------|---------|---------|
| `unified` | ^10.1.2 | Core processing framework |
| `remark-parse` | ^10.0.1 | Markdown parser |
| `remark-rehype` | ^10.1.0 | Markdown-to-HTML converter |
| `rehype` | ^12.0.1 | HTML processor |
| `rehype-parse` | ^8.0.4 | HTML parser |
| `rehype-document` | ^6.1.0 | Document wrapper |
| `rehype-preset-minify` | ^6.0.0 | HTML minification |
| `hast-util-from-html` | ^1.0.1 | HTML to HAST parser |
| `hast-util-to-string` | ^2.0.0 | Text extractor |
| `hast-util-from-string` | ^2.0.0 | Content setter |
| `hast-util-to-html` | ^8.0.4 | HAST to HTML serializer |
| `glob` | ^8.1.0 | File pattern matching |

**Sources:** [packages/plugin-parsedoc/package.json:36-49]()

---

# Page: Match Highlighting

# Match Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



This document describes the `@orama/plugin-match-highlight` package, which provides functionality for highlighting matched terms in search results. The plugin identifies which portions of document text matched a user's search query and returns metadata that can be used to visually emphasize these matches in the user interface.

For information about the broader plugin architecture and lifecycle hooks, see [Plugin Architecture](#3.1). For framework-specific search UI implementations that consume highlighting data, see [Docusaurus Integration](#3.2) and [Framework Plugins](#3.3).

**Sources**: [packages/plugin-match-highlight/package.json:1-61]()

## Overview

The match highlighting plugin operates as an `afterSearch` hook that post-processes search results to identify matched text spans. It does not modify the core search algorithm or scoring; instead, it annotates results with position information indicating where query terms appear in the original document fields.

The plugin exports multiple formats to support different deployment environments:

| Export Format | Path | Use Case |
|--------------|------|----------|
| ESM | `dist/index.js` | Node.js, modern bundlers |
| CommonJS | `dist/index.cjs` | Legacy Node.js environments |
| Browser | `dist/index.global.js` | Direct browser `<script>` tags |
| TypeScript | `dist/index.d.ts` | Type definitions |

**Sources**: [packages/plugin-match-highlight/package.json:22-31]()

## Package Structure

```mermaid
graph TB
    subgraph "Package Ecosystem"
        MatchPlugin["@orama/plugin-match-highlight"]
        OramaCore["@orama/orama<br/>(workspace dependency)"]
        
        Nextra["@orama/plugin-nextra"]
        Docusaurus["@orama/plugin-docusaurus"]
        OramaHighlight["@orama/highlight<br/>(external package v0.1.5)"]
    end
    
    MatchPlugin --> OramaCore
    Nextra --> MatchPlugin
    Docusaurus --> OramaHighlight
    
    Note1["Note: Docusaurus uses<br/>separate @orama/highlight package"]
    
    style MatchPlugin fill:#f9f,stroke:#333,stroke-width:2px
    style Note1 fill:#ffe,stroke:#333,stroke-width:1px
```

**Diagram**: Match Highlighting Package Dependencies

The package structure reveals that `@orama/plugin-match-highlight` is distinct from `@orama/highlight`. The Nextra plugin uses `@orama/plugin-match-highlight` from the monorepo workspace, while the Docusaurus plugin depends on the external `@orama/highlight` package (version 0.1.5).

**Sources**: [packages/plugin-match-highlight/package.json:40-42](), [packages/plugin-nextra/package.json:29-31](), [packages/plugin-docusaurus/package.json:32]()

## Build and Distribution

```mermaid
graph LR
    subgraph "Build Pipeline"
        Source["Source Files<br/>(TypeScript)"]
        TSUP["tsup<br/>(TypeScript Bundler)"]
        Config["tsup.lib.js<br/>(Configuration)"]
        
        ESM["dist/index.js"]
        CJS["dist/index.cjs"]
        Browser["dist/index.global.js"]
        Types["dist/index.d.ts"]
    end
    
    Source --> TSUP
    Config --> TSUP
    
    TSUP --> ESM
    TSUP --> CJS
    TSUP --> Browser
    TSUP --> Types
```

**Diagram**: Build Pipeline Architecture

The build system uses `tsup`, a TypeScript bundler powered by esbuild, configured via `tsup.lib.js`. The build script generates four output formats from a single TypeScript source, enabling the plugin to run in Node.js (both ESM and CommonJS), Deno, and browser environments without modification.

**Sources**: [packages/plugin-match-highlight/package.json:36]()

## Plugin Architecture Integration

```mermaid
graph TB
    subgraph "Orama Core"
        SearchFn["search() function"]
        HookSystem["Lifecycle Hook System"]
        Results["SearchResult object"]
    end
    
    subgraph "Plugin Implementation"
        PluginDef["OramaPlugin Definition"]
        AfterSearchHook["afterSearch() Hook"]
        Highlighter["Match Highlighting Logic"]
    end
    
    subgraph "Output"
        AnnotatedResults["Annotated Results<br/>with match positions"]
    end
    
    SearchFn --> Results
    Results --> HookSystem
    HookSystem --> AfterSearchHook
    PluginDef --> AfterSearchHook
    AfterSearchHook --> Highlighter
    Highlighter --> AnnotatedResults
```

**Diagram**: Plugin Lifecycle Integration

The match highlighting plugin implements the `OramaPlugin` interface and registers an `afterSearch` lifecycle hook. This hook executes after the core search algorithm completes scoring and ranking but before results are returned to the caller. The hook receives the search results object and augments it with highlighting metadata without modifying the original document content or search scores.

**Sources**: [packages/plugin-match-highlight/package.json:4]()

## Integration Patterns

### Nextra Integration

The Nextra plugin directly depends on `@orama/plugin-match-highlight` and uses it to enhance search results in Next.js documentation sites.

```mermaid
graph TB
    subgraph "Nextra Plugin"
        NextraPlugin["@orama/plugin-nextra"]
        SearchUI["Search UI Components"]
    end
    
    subgraph "Dependencies"
        MatchHighlight["@orama/plugin-match-highlight"]
        OramaCore["@orama/orama"]
    end
    
    subgraph "Runtime"
        UserQuery["User Query"]
        SearchExec["Search Execution"]
        HighlightedResults["Highlighted Results"]
        Display["Visual Display<br/>(marked text spans)"]
    end
    
    NextraPlugin --> MatchHighlight
    NextraPlugin --> OramaCore
    NextraPlugin --> SearchUI
    
    UserQuery --> SearchExec
    SearchExec --> MatchHighlight
    MatchHighlight --> HighlightedResults
    SearchUI --> Display
    HighlightedResults --> Display
```

**Diagram**: Nextra Plugin Integration Flow

**Sources**: [packages/plugin-nextra/package.json:29-31]()

### Comparison with Docusaurus

The Docusaurus and Nextra integrations use different highlighting packages:

| Plugin | Highlighting Package | Version | Source |
|--------|---------------------|---------|--------|
| Nextra | `@orama/plugin-match-highlight` | workspace:* | Monorepo workspace |
| Docusaurus | `@orama/highlight` | ^0.1.5 | External npm package |

This divergence suggests that `@orama/highlight` may be an earlier implementation that predates the monorepo plugin, or it may provide a different API or feature set. The Nextra plugin represents the current monorepo-integrated approach.

**Sources**: [packages/plugin-nextra/package.json:31](), [packages/plugin-docusaurus/package.json:32]()

## Testing Infrastructure

```mermaid
graph LR
    subgraph "Test Execution"
        TestRunner["Node.js --test"]
        TSX["tsx loader<br/>(TypeScript execution)"]
        TestFiles["test/*.test.ts"]
        TestConfig["test/config/tap.yml"]
    end
    
    TestRunner --> TSX
    TSX --> TestFiles
    TestConfig -.configures.-> TestRunner
```

**Diagram**: Test Infrastructure

The plugin uses Node.js's native test runner (available in Node.js 20+) with the `tsx` loader for direct TypeScript execution. Test files are located in the `test/` directory with the `*.test.ts` naming convention. The `tap.yml` configuration file extends the Tap test framework configuration for consistent test output formatting.

**Sources**: [packages/plugin-match-highlight/package.json:38](), [packages/plugin-match-highlight/package.json:58-60]()

## Type Safety

The package provides TypeScript type definitions in `dist/index.d.ts`, generated during the build process. All export paths include explicit `types` fields:

```mermaid
graph TB
    subgraph "Type Resolution"
        ImportStatement["import { ... } from '@orama/plugin-match-highlight'"]
        TypeField["types: './dist/index.d.ts'"]
        Definitions["TypeScript Definitions"]
    end
    
    subgraph "Runtime Resolution"
        ESMField["import: './dist/index.js'"]
        CJSField["require: './dist/index.cjs'"]
        BrowserField["browser: './dist/index.global.js'"]
    end
    
    ImportStatement --> TypeField
    ImportStatement --> ESMField
    ImportStatement --> CJSField
    ImportStatement --> BrowserField
    
    TypeField --> Definitions
```

**Diagram**: Module Resolution with Type Definitions

TypeScript's module resolution first looks up the `types` field to locate type definitions, then resolves the appropriate runtime file based on the module system (ESM, CommonJS) or environment (browser). This dual-path resolution ensures that IDEs provide accurate autocompletion and type checking while the correct JavaScript variant is loaded at runtime.

**Sources**: [packages/plugin-match-highlight/package.json:23-29]()

## Development Workflow

The package includes separate development and production build scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `tsup --config tsup.lib.js` | Production build with all output formats |
| `lint` | `exit 0` | Placeholder (no linting configured) |
| `test` | `node --test --import tsx test/*.test.ts` | Execute test suite |

The absence of a `dev` script suggests this package is typically built once and consumed by framework plugins rather than being actively developed in watch mode alongside application code. The `exit 0` lint script indicates that linting may be handled at the monorepo root level rather than per-package.

**Sources**: [packages/plugin-match-highlight/package.json:35-38]()

## Multi-Environment Support

```mermaid
graph TB
    subgraph "Target Environments"
        NodeESM["Node.js ESM"]
        NodeCJS["Node.js CommonJS"]
        Deno["Deno Runtime"]
        Browser["Browser Environment"]
    end
    
    subgraph "Build Artifacts"
        IndexJS["dist/index.js"]
        IndexCJS["dist/index.cjs"]
        IndexGlobal["dist/index.global.js"]
    end
    
    subgraph "Package Exports"
        ImportField["import condition"]
        RequireField["require condition"]
        BrowserField["browser condition"]
    end
    
    NodeESM --> ImportField
    Deno --> ImportField
    NodeCJS --> RequireField
    Browser --> BrowserField
    
    ImportField --> IndexJS
    RequireField --> IndexCJS
    BrowserField --> IndexGlobal
```

**Diagram**: Multi-Environment Build Targets

The package exports configuration uses conditional exports to serve the appropriate file based on the runtime environment. Node.js automatically selects between `import` (ESM) and `require` (CommonJS) conditions. Deno and modern browsers use the `import` condition. The explicit `browser` condition provides an alternative build optimized for browser environments, potentially with tree-shaking or polyfill differences.

**Sources**: [packages/plugin-match-highlight/package.json:23-29]()

## Plugin Composition

```mermaid
graph TB
    subgraph "Framework Plugin Layer"
        Nextra["Nextra Plugin"]
        CustomPlugin["Custom User Plugin"]
    end
    
    subgraph "Feature Plugin Layer"
        MatchHighlight["@orama/plugin-match-highlight"]
        Analytics["@orama/plugin-analytics"]
        Persistence["@orama/plugin-data-persistence"]
    end
    
    subgraph "Core Layer"
        OramaCore["@orama/orama Core"]
    end
    
    Nextra --> MatchHighlight
    Nextra --> OramaCore
    
    CustomPlugin --> MatchHighlight
    CustomPlugin --> Analytics
    CustomPlugin --> OramaCore
    
    MatchHighlight --> OramaCore
    Analytics --> OramaCore
    Persistence --> OramaCore
```

**Diagram**: Plugin Composition Architecture

Multiple plugins can be registered with a single Orama instance. Framework plugins like Nextra compose multiple feature plugins to provide comprehensive functionality. The match highlighting plugin operates independently of other feature plugins, ensuring that highlighting works whether or not analytics tracking or data persistence is enabled.

**Sources**: [packages/plugin-match-highlight/package.json:1-61](), [packages/plugin-nextra/package.json:29-31]()

## Semantic Versioning

The package version (3.1.18) follows the monorepo's coordinated versioning strategy. All packages in the workspace share the same version number, which simplifies dependency management and ensures compatibility across the ecosystem. When `@orama/orama` releases version 3.1.18, all plugins are simultaneously released with matching version numbers.

**Sources**: [packages/plugin-match-highlight/package.json:3](), [package.json:3]()

## Keywords and Discoverability

The package.json includes search-oriented keywords for npm discoverability:

- `full-text search`
- `search`
- `fuzzy search`
- `typo-tolerant search`
- `full-text`

These keywords align with Orama's core search capabilities and help developers discover the highlighting plugin when searching for search-related npm packages.

**Sources**: [packages/plugin-match-highlight/package.json:5-10]()

---

# Page: Text Analysis

# Text Analysis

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



This document describes Orama's text analysis pipeline, which transforms user queries and document text into searchable tokens. Text analysis encompasses tokenization, stemming, and stopword removal—the linguistic processing operations that enable effective full-text search across multiple languages. This document covers the architecture, language support tiers, and configuration of text analysis components.

For information about how these tokens are indexed and searched, see [Full-Text Search](#2.4). For vector-based semantic search that bypasses text analysis, see [Vector Search](#2.5).

## Architecture Overview

Orama implements a language-agnostic core with optional linguistic processing through a modular component system. The text analysis pipeline consists of three primary stages:

1. **Tokenization**: Splits text into individual tokens (words or morphemes)
2. **Normalization**: Converts tokens to lowercase, removes punctuation
3. **Linguistic Processing** (optional): Applies stemming and stopword removal

The `Tokenizer` component interface defines the contract for all text processing:

```mermaid
graph TB
    Input["Input Text<br/>'Best noise cancelling headphones'"]
    
    Tokenizer["Tokenizer Component<br/>tokenize(text): string[]"]
    
    Normalization["Normalization<br/>lowercase, trim"]
    
    Stemming["Stemming (optional)<br/>running → run<br/>cancelling → cancel"]
    
    Stopwords["Stopword Removal (optional)<br/>Remove: 'the', 'is', 'a'"]
    
    Output["Token Array<br/>['best', 'nois', 'cancel', 'headphon']"]
    
    Input --> Tokenizer
    Tokenizer --> Normalization
    Normalization --> Stemming
    Stemming --> Stopwords
    Stopwords --> Output
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Tokenizer fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Sources**: [packages/orama/src/errors.ts:1-11](), Diagram 6 from high-level architecture

The pipeline executes at two critical moments:
- **Insert Time**: Document text is tokenized and indexed
- **Search Time**: Query text is tokenized to generate search terms

Both operations use the same tokenizer configuration to ensure consistency.

## Language Support Tiers

Orama provides three tiers of language support, each with increasing linguistic sophistication:

| Tier | Languages | Components | Use Case |
|------|-----------|------------|----------|
| **Tier 1: Default** | English (basic), space-separated languages | Default tokenizer with normalization only | Simple English search without stemming |
| **Tier 2: Western Languages** | 28 languages with stemmers, 30 with stopwords | `@orama/stemmers` + `@orama/stopwords` | European and other alphabetic languages |
| **Tier 3: CJK Languages** | Japanese, Mandarin, Korean (in progress) | `@orama/tokenizers` with specialized algorithms | Languages without word boundaries |

### Tier 2: Supported Languages

The `@orama/stemmers` package supports 28 languages with algorithmic stemming:

Arabic, Armenian, Bulgarian, Danish, Dutch, English, Finnish, French, German, Greek, Hindi, Hungarian, Indonesian, Irish, Italian, Lithuanian, Nepali, Norwegian, Portuguese, Romanian, Russian, Sanskrit, Serbian, Spanish, Swedish, Tamil, Turkish, Ukrainian

The `@orama/stopwords` package extends this to 30 languages by including Japanese, Mandarin, and Slovenian stopword lists (even though stemmers are not applicable for Japanese and Mandarin due to their non-alphabetic writing systems).

**Sources**: [packages/stemmers/README.md:1-59](), [packages/stopwords/README.md:1-54](), [packages/orama/src/errors.ts:1-11]()

## Tokenizer Component Interface

The tokenizer is a replaceable component that adheres to a simple function signature:

```mermaid
graph LR
    Interface["Tokenizer Interface<br/>function(text: string): string[]"]
    
    Default["Default Implementation<br/>Whitespace splitting<br/>+ normalization"]
    
    Stemmed["Western Language Tokenizer<br/>+ stemming<br/>+ stopword removal"]
    
    CJK["CJK Tokenizer<br/>Morphological analysis<br/>(Kuromoji, Jieba)"]
    
    Custom["Custom Tokenizer<br/>User-defined logic"]
    
    Interface --> Default
    Interface --> Stemmed
    Interface --> CJK
    Interface --> Custom
    
    style Interface fill:#e8e8e8,stroke:#333,stroke-width:2px
```

The interface enables complete customization while maintaining compatibility with all search modes (full-text, vector, hybrid).

**Default Tokenizer Behavior**:
- Splits on whitespace using regex patterns
- Converts to lowercase
- Trims leading/trailing whitespace
- Returns array of normalized tokens

No stemming or stopword removal is applied unless explicitly configured.

**Sources**: [packages/orama/src/errors.ts:7-11](), Diagram 2 from high-level architecture

## Configuration Patterns

Text analysis is configured through the `components.tokenizer` property in the `create()` function. Three primary configuration patterns exist:

### Pattern 1: Default Configuration

```javascript
import { create } from '@orama/orama'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  }
  // Uses default tokenizer (whitespace splitting + normalization)
})
```

This configuration provides basic tokenization suitable for simple English text or when linguistic processing is not required.

### Pattern 2: Language-Specific Configuration with Stemming

```javascript
import { create } from '@orama/orama'
import { stemmer } from '@orama/stemmers/italian'
import { stopwords } from '@orama/stopwords/italian'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer: stemmer,
      stopWords: stopwords
    }
  }
})
```

This pattern imports language-specific stemmers and stopwords from separate packages, keeping the core lightweight. The error message at [packages/orama/src/errors.ts:10]() explicitly instructs users to import stemmers: "As of version 1.0.0 @orama/orama does not ship non English stemmers by default."

### Pattern 3: CJK Language Configuration

For languages without word boundaries, specialized tokenizers are required:

```javascript
import { create } from '@orama/orama'
import { createTokenizer } from '@orama/tokenizers/japanese'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: await createTokenizer()
  }
})
```

CJK tokenizers use morphological analysis to identify word boundaries:
- **Japanese**: Kuromoji-based tokenizer for morpheme segmentation
- **Mandarin**: Jieba-based tokenizer for word segmentation
- **Korean**: In development

**Sources**: [packages/stemmers/README.md:38-54](), [packages/stopwords/README.md:35-47](), [packages/orama/src/errors.ts:7-11]()

## Text Analysis in the Search Pipeline

The following diagram shows how text analysis integrates into Orama's search execution:

```mermaid
graph TB
    subgraph "Insert Time"
        Doc["Document<br/>{title: 'Running shoes'}"]
        InsertTokenize["Tokenizer.tokenize()<br/>'Running shoes'"]
        InsertTokens["Tokens: ['run', 'shoe']<br/>(with stemming)"]
        Index["RadixTree Index<br/>Stores token→docID mappings"]
    end
    
    subgraph "Search Time"
        Query["Search Query<br/>{term: 'running shoe'}"]
        SearchTokenize["Tokenizer.tokenize()<br/>'running shoe'"]
        SearchTokens["Tokens: ['run', 'shoe']<br/>(with stemming)"]
        Lookup["Index Lookup<br/>Find matching documents"]
    end
    
    Config["Tokenizer Configuration<br/>(shared between insert & search)"]
    
    Doc --> InsertTokenize
    InsertTokenize --> InsertTokens
    InsertTokens --> Index
    
    Query --> SearchTokenize
    SearchTokenize --> SearchTokens
    SearchTokens --> Lookup
    Index --> Lookup
    
    Config -.configures.-> InsertTokenize
    Config -.configures.-> SearchTokenize
    
    style Config fill:#e8e8e8,stroke:#333,stroke-width:2px
    style Index fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The same tokenizer configuration must be used for both insertion and search to ensure consistency. If a document is inserted with stemming enabled, searches must also use stemming to match the stemmed tokens in the index.

**Key Invariants**:
1. **Configuration Persistence**: Tokenizer settings are part of the database instance and apply to all operations
2. **Bidirectional Consistency**: Insert-time and search-time tokenization must produce identical tokens for exact matches
3. **Statelessness**: Tokenizers are pure functions with no internal state (except for dictionary-based CJK tokenizers which load reference data at initialization)

**Sources**: Diagram 3 from high-level architecture, [packages/orama/src/errors.ts:7-8]()

## Error Handling

Text analysis configuration errors are surfaced at database creation time with explicit error codes:

| Error Code | Condition | Resolution |
|------------|-----------|------------|
| `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` | Both `language` option and custom tokenizer provided | Remove `language` option when using custom tokenizer |
| `LANGUAGE_NOT_SUPPORTED` | Unsupported language code passed to `language` option | Use supported language code or provide custom tokenizer |
| `INVALID_STEMMER_FUNCTION_TYPE` | `stemmer` property is not a function | Import correct stemmer function from `@orama/stemmers` |
| `MISSING_STEMMER` | Non-English language requires stemmer import | Install and import from `@orama/stemmers/<language>` |
| `CUSTOM_STOP_WORDS_MUST_BE_FUNCTION_OR_ARRAY` | Invalid stopWords format | Provide array of strings or import from `@orama/stopwords` |

The `SUPPORTED_LANGUAGES` constant at [packages/orama/src/errors.ts:1]() contains the canonical list of supported language codes, which is used to generate helpful error messages when an unsupported language is requested.

**Sources**: [packages/orama/src/errors.ts:1-14]()

## Package Architecture

Text analysis capabilities are distributed across three npm packages:

```mermaid
graph TB
    Core["@orama/orama<br/>(Core Package)<br/>Default tokenizer only"]
    
    Stemmers["@orama/stemmers<br/>28 language stemmers<br/>Import: '@orama/stemmers/english'"]
    
    Stopwords["@orama/stopwords<br/>30 language stopword lists<br/>Import: '@orama/stopwords/english'"]
    
    Tokenizers["@orama/tokenizers<br/>CJK tokenizers<br/>Import: '@orama/tokenizers/japanese'"]
    
    User["User Application"]
    
    User --> Core
    User -.optional.-> Stemmers
    User -.optional.-> Stopwords
    User -.optional.-> Tokenizers
    
    Core -.uses if provided.-> Stemmers
    Core -.uses if provided.-> Stopwords
    Core -.uses if provided.-> Tokenizers
    
    style Core fill:#e8e8e8,stroke:#333,stroke-width:2px
```

This architecture keeps the core package small (under 2kb minified) while providing extensive language support through optional dependencies. Users only pay the bundle-size cost for languages they actually use.

**Package Exports**:
- `@orama/stemmers/<language>`: Named export `stemmer` function and `language` code
- `@orama/stopwords/<language>`: Named export `stopwords` string array  
- `@orama/tokenizers/<language>`: Default export `createTokenizer()` async function

Each package is tree-shakable, allowing bundlers to include only the specific language modules imported by the application.

**Sources**: [packages/stemmers/package.json:1-188](), [packages/stopwords/package.json:1-204](), Diagram 1 and Diagram 6 from high-level architecture

## Performance Characteristics

Text analysis performance varies by configuration:

| Configuration | Insert Performance | Search Performance | Memory Overhead |
|---------------|-------------------|-------------------|-----------------|
| Default (no stemming) | Fastest | Fast | Minimal |
| Stemming + Stopwords | Moderate | Fast | Low (stemmer algorithm only) |
| CJK Tokenizers | Slower | Moderate | High (dictionary data structures) |

**Performance Notes**:
- Stemming algorithms (Porter, Snowball) are algorithmic and do not require dictionary lookups
- Stopword removal is a simple set membership check
- CJK tokenizers (Kuromoji for Japanese, Jieba for Mandarin) load large dictionaries and perform morphological analysis, which is computationally intensive
- All tokenization happens synchronously on the main thread

For high-throughput scenarios, consider:
1. Using default tokenization without stemming when acceptable
2. Pre-tokenizing documents before insertion in worker threads
3. Caching tokenized queries for frequently-searched terms

**Sources**: Diagram 6 from high-level architecture, [packages/stemmers/README.md:1-59]()

## Integration with Search Modes

Text analysis applies only to full-text and hybrid search modes:

```mermaid
graph LR
    SearchMode["Search Mode"]
    
    FullText["mode: 'fulltext'<br/>Uses tokenization<br/>Applies stemming/stopwords"]
    
    Vector["mode: 'vector'<br/>No tokenization<br/>Uses embeddings directly"]
    
    Hybrid["mode: 'hybrid'<br/>Tokenization for text component<br/>Embeddings for vector component"]
    
    SearchMode --> FullText
    SearchMode --> Vector
    SearchMode --> Hybrid
    
    FullText --> TextAnalysis["Text Analysis Pipeline"]
    Hybrid --> TextAnalysis
    Vector --> NoTextAnalysis["Bypasses Text Analysis"]
    
    style TextAnalysis fill:#e8e8e8,stroke:#333,stroke-width:2px
```

**Mode-Specific Behavior**:
- **Full-Text Mode**: Query `term` field is tokenized and matched against the index
- **Vector Mode**: Query `vector.value` field bypasses tokenization entirely
- **Hybrid Mode**: Both `term` (tokenized) and `vector.value` (untokenized) are used, with results merged according to `hybridWeights`

For vector and hybrid search, text analysis may still occur if using the `@orama/plugin-embeddings` or `@orama/plugin-secure-proxy` plugins to automatically generate embeddings from text. However, the generated embeddings are not subject to stemming or stopword removal—these operations apply only to the full-text component of hybrid search.

**Sources**: [README.md:135-171](), Diagram 3 from high-level architecture

---

**Related Documentation**:
- For tokenization implementation details, see [Tokenization](#4.1)
- For stemming algorithms and language-specific configuration, see [Stemming](#4.2)
- For stopword lists and removal logic, see [Stop Words](#4.3)
- For CJK language tokenizers, see [CJK Language Support](#4.4)

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)
- [packages/tokenizers/README.md](packages/tokenizers/README.md)

</details>



## Purpose and Scope

Tokenization is the first step in Orama's text analysis pipeline. It transforms raw text strings into discrete tokens (individual words or units) that can be indexed and searched. This page documents the `Tokenizer` component interface, the default whitespace-based tokenizer, text normalization operations, and how to configure custom tokenization behavior.

For information about language-specific word reduction, see [Stemming](#4.2). For filtering common words, see [Stop Words](#4.3). For tokenization of languages without word boundaries (Japanese, Mandarin, Korean), see [CJK Language Support](#4.4).

---

## Overview

Tokenization converts text into searchable units. For example, the string `"Best noise cancelling headphones"` becomes the tokens `["best", "noise", "cancelling", "headphones"]`. This process includes:

1. **Splitting**: Breaking text into individual words
2. **Normalization**: Converting to lowercase, removing special characters
3. **Optional Processing**: Applying stemming, stopword removal, or language-specific segmentation

The tokenizer is a pluggable component in Orama's architecture, allowing different implementations for different linguistic requirements.

```mermaid
graph TD
    RawText["Raw Text<br/>'Best Noise-Cancelling Headphones!'"]
    Tokenizer["Tokenizer Component"]
    Split["Split Phase<br/>Break into words"]
    Normalize["Normalization Phase<br/>Lowercase, cleanup"]
    Stemmer["Stemmer (optional)<br/>Word reduction"]
    Stopwords["Stopword Filter (optional)<br/>Remove common words"]
    Tokens["Final Tokens<br/>['best', 'nois', 'cancel', 'headphon']"]
    
    RawText --> Tokenizer
    Tokenizer --> Split
    Split --> Normalize
    Normalize --> Stemmer
    Stemmer --> Stopwords
    Stopwords --> Tokens
    
    style RawText fill:#f9f9f9
    style Tokens fill:#f9f9f9
```

**Sources**: [README.md:24](), [packages/orama/README.md:23]()

---

## Tokenizer Component Interface

Orama's core defines a component-based architecture where the tokenizer is one of several replaceable components. The tokenizer must implement a simple interface that accepts text and returns an array of tokens.

### Component Structure

```mermaid
graph LR
    subgraph "Orama Instance"
        Components["components object"]
        TokenizerComp["tokenizer: Tokenizer"]
        IndexComp["index: IIndex"]
        DocStoreComp["documentsStore: IDocumentsStore"]
    end
    
    subgraph "Tokenizer Interface"
        TokenizeFn["tokenize(text: string)<br/>returns: string[]"]
        Config["Configuration<br/>language, stemming, stopwords"]
    end
    
    Components --> TokenizerComp
    Components --> IndexComp
    Components --> DocStoreComp
    TokenizerComp --> TokenizeFn
    TokenizerComp --> Config
```

The tokenizer component is configured during database creation using the `components.tokenizer` property or the deprecated `language` shorthand.

**Sources**: [packages/stemmers/README.md:42-51](), [packages/stopwords/README.md:39-46]()

---

## Default Tokenizer Implementation

The default tokenizer provides basic whitespace-based tokenization with case normalization. It is suitable for languages that use spaces to separate words, such as English, Spanish, French, and German (when used without stemming or stopwords).

### Default Behavior

The default implementation:

1. **Splits on whitespace**: Treats spaces, tabs, and newlines as token boundaries
2. **Converts to lowercase**: Normalizes case for case-insensitive search
3. **Removes punctuation**: Strips special characters from token boundaries
4. **Trims whitespace**: Removes leading/trailing spaces from each token

This implementation is automatically used when no custom tokenizer is specified in the configuration.

```mermaid
flowchart TD
    Input["Input: 'Hello, World!'"]
    Split["Split by whitespace<br/>['Hello,', 'World!']"]
    Clean["Remove punctuation<br/>['Hello', 'World']"]
    Lower["Convert to lowercase<br/>['hello', 'world']"]
    Output["Output: ['hello', 'world']"]
    
    Input --> Split
    Split --> Clean
    Clean --> Lower
    Lower --> Output
```

**Sources**: [packages/orama/src/errors.ts:1](), [README.md:64-117]()

---

## Text Normalization

Normalization ensures that textually similar inputs produce matching tokens. The default tokenizer applies several normalization steps:

### Normalization Operations

| Operation | Input | Output | Purpose |
|-----------|-------|--------|---------|
| Case folding | `"ORAMA"` | `"orama"` | Case-insensitive matching |
| Punctuation removal | `"don't"` | `"dont"` | Simplify token matching |
| Whitespace trimming | `"  token  "` | `"token"` | Clean boundaries |
| Multiple spaces | `"hello    world"` | `["hello", "world"]` | Consistent splitting |

### Language-Agnostic Design

The core tokenizer implementation makes no assumptions about language-specific rules. This design allows the same tokenizer to work across multiple languages with different scripts (Latin, Cyrillic, Greek, etc.) as long as they use whitespace for word boundaries.

For languages requiring morphological analysis (Japanese) or word segmentation (Mandarin), specialized tokenizers are available in the `@orama/tokenizers` package (see [CJK Language Support](#4.4)).

**Sources**: [packages/orama/src/errors.ts:1-4](), [packages/stemmers/README.md:1-54]()

---

## Configuration

The tokenizer is configured during database creation. Orama supports multiple configuration approaches for different use cases.

### Basic Configuration

```mermaid
graph TB
    subgraph "create() function"
        CreateCall["create({ schema, components })"]
    end
    
    subgraph "Components Configuration"
        ComponentsObj["components: {}"]
        TokenizerConfig["tokenizer: {}"]
        
        subgraph "Tokenizer Options"
            Language["language: string"]
            Stemming["stemming: boolean"]
            StemmerFn["stemmer: function"]
            StopwordsList["stopwords: string[] | function"]
        end
    end
    
    CreateCall --> ComponentsObj
    ComponentsObj --> TokenizerConfig
    TokenizerConfig --> Language
    TokenizerConfig --> Stemming
    TokenizerConfig --> StemmerFn
    TokenizerConfig --> StopwordsList
```

### Configuration Options

| Option | Type | Description | Example |
|--------|------|-------------|---------|
| `language` | `string` | Language code for built-in support | `'english'`, `'spanish'` |
| `stemming` | `boolean` | Enable/disable stemming | `true` |
| `stemmer` | `function` | Custom stemmer function | See [Stemming](#4.2) |
| `stopwords` | `string[] \| function` | List or filter function for stopwords | See [Stop Words](#4.3) |

### Supported Languages

Orama recognizes language codes for 30+ languages through the `SUPPORTED_LANGUAGES` constant. However, the core package does not include language-specific stemmers or stopwords by default. These must be imported separately from `@orama/stemmers` and `@orama/stopwords`.

**Error Handling**: If an unsupported language code is provided, Orama throws an error with code `LANGUAGE_NOT_SUPPORTED` listing all available languages.

**Sources**: [packages/orama/src/errors.ts:1-8](), [packages/stemmers/README.md:5-36](), [packages/stopwords/README.md:3-33]()

---

## Integration with Stemming and Stopwords

While tokenization splits text into words, additional linguistic processing can refine the tokens further. The tokenizer component coordinates with stemming and stopword removal features.

### Pipeline Integration

```mermaid
graph LR
    subgraph "Insert Pipeline"
        DocText["Document Text"]
        Tokenize["tokenize()"]
        StemCheck{"Stemming<br/>enabled?"}
        ApplyStem["Apply stemmer"]
        StopCheck{"Stopwords<br/>configured?"}
        FilterStop["Filter stopwords"]
        FinalTokens["Final Tokens"]
        Index["Add to RadixTree"]
    end
    
    DocText --> Tokenize
    Tokenize --> StemCheck
    StemCheck -->|Yes| ApplyStem
    StemCheck -->|No| StopCheck
    ApplyStem --> StopCheck
    StopCheck -->|Yes| FilterStop
    StopCheck -->|No| FinalTokens
    FilterStop --> FinalTokens
    FinalTokens --> Index
```

### Example: English with Stemming and Stopwords

```js
// Example configuration from @orama/stemmers and @orama/stopwords packages
import { create } from '@orama/orama'
import { stemmer } from '@orama/stemmers/english'
import { stopwords } from '@orama/stopwords/english'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer,
      stopwords
    }
  }
})
```

In this configuration:
1. Text is tokenized into words
2. Each word is stemmed using the English stemmer (`running` → `run`)
3. Common English words (`the`, `is`, `at`) are filtered out
4. Remaining tokens are indexed

**Sources**: [packages/stemmers/README.md:38-52](), [packages/stopwords/README.md:35-46]()

---

## Custom Tokenizer Implementation

For specialized requirements, you can implement a custom tokenizer that replaces the default implementation entirely. This is useful for:

- Custom text preprocessing (e.g., handling special notation)
- Domain-specific tokenization rules (e.g., product codes, scientific notation)
- Integration with external NLP libraries
- Languages not supported by the default tokenizer

### Implementation Requirements

A custom tokenizer must implement the `Tokenizer` interface:

```mermaid
classDiagram
    class Tokenizer {
        +tokenize(text: string) string[]
    }
    
    class CustomTokenizer {
        +tokenize(text: string) string[]
        -preprocessText(text: string) string
        -splitTokens(text: string) string[]
        -normalizeToken(token: string) string
    }
    
    Tokenizer <|-- CustomTokenizer
```

### Custom Tokenizer Example Structure

A custom tokenizer receives raw text and must return an array of strings. The implementation can include:

1. **Preprocessing**: Custom cleanup, normalization
2. **Splitting**: Custom word boundary detection
3. **Post-processing**: Custom filtering or transformation

### Configuration with Custom Tokenizer

```js
// Conceptual example of custom tokenizer configuration
const customTokenizer = {
  tokenize: (text) => {
    // Custom implementation
    // 1. Preprocess text
    // 2. Split into tokens
    // 3. Normalize tokens
    // 4. Return string array
  }
}

const db = create({
  schema: { /* ... */ },
  components: {
    tokenizer: customTokenizer
  }
})
```

**Constraint**: When using a custom tokenizer, the `language` configuration option cannot be used simultaneously. Orama will throw error code `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` if both are specified.

**Sources**: [packages/orama/src/errors.ts:7-8](), [packages/tokenizers/README.md:10-25]()

---

## Advanced: CJK Language Tokenization

Languages like Japanese, Mandarin, and Korean do not use whitespace to separate words. These require specialized tokenization algorithms. The `@orama/tokenizers` package provides `createTokenizer()` functions for these languages.

### CJK Tokenizer Integration

```mermaid
graph TB
    subgraph "Default Tokenizer"
        WhitespaceInput["'hello world'"]
        WhitespaceSplit["Split on spaces"]
        WhitespaceOutput["['hello', 'world']"]
        
        WhitespaceInput --> WhitespaceSplit
        WhitespaceSplit --> WhitespaceOutput
    end
    
    subgraph "CJK Tokenizer"
        CJKInput["'日本語のテキスト'"]
        MorphAnalysis["Morphological Analysis<br/>(Kuromoji for Japanese)<br/>(Jieba for Mandarin)"]
        CJKOutput["['日本語', 'の', 'テキスト']"]
        
        CJKInput --> MorphAnalysis
        MorphAnalysis --> CJKOutput
    end
```

### Usage Example

From the `@orama/tokenizers` package:

```js
import { create } from '@orama/orama'
import { createTokenizer } from '@orama/tokenizers/mandarin'

const db = await create({
  schema: {
    title: 'string',
    content: 'string'
  },
  components: {
    tokenizer: await createTokenizer()
  }
})
```

**Note**: The `createTokenizer()` function is asynchronous because it loads morphological analysis dictionaries.

For complete details on CJK tokenization, see [CJK Language Support](#4.4).

**Sources**: [packages/tokenizers/README.md:1-28]()

---

## Tokenization in Search and Indexing

The tokenizer is invoked during both document insertion and search query processing to ensure consistent token generation.

### Document Insertion Flow

```mermaid
sequenceDiagram
    participant User
    participant insert
    participant Tokenizer
    participant RadixTree
    
    User->>insert: insert(db, { title: "Best Headphones" })
    insert->>Tokenizer: tokenize("Best Headphones")
    Tokenizer-->>insert: ["best", "headphones"]
    insert->>RadixTree: Add "best" → docId
    insert->>RadixTree: Add "headphones" → docId
```

### Search Query Flow

```mermaid
sequenceDiagram
    participant User
    participant search
    participant Tokenizer
    participant RadixTree
    participant BM25
    
    User->>search: search(db, { term: "best headphones" })
    search->>Tokenizer: tokenize("best headphones")
    Tokenizer-->>search: ["best", "headphones"]
    search->>RadixTree: Find docs with "best"
    search->>RadixTree: Find docs with "headphones"
    RadixTree-->>search: Document IDs
    search->>BM25: Calculate scores
    BM25-->>User: Ranked results
```

### Consistency Requirements

The tokenizer must produce identical tokens for identical input text during both indexing and searching. Inconsistent tokenization will cause search misses. For example:

- **Indexing**: `"Hello"` → `["hello"]`
- **Searching**: `"Hello"` → `["hello"]`
- **Result**: Match found ✓

If tokenization differs:

- **Indexing**: `"Hello"` → `["Hello"]` (uppercase preserved)
- **Searching**: `"Hello"` → `["hello"]` (lowercased)
- **Result**: No match ✗

**Sources**: [README.md:64-117]()

---

## Error Handling

The tokenizer subsystem defines several error codes for configuration validation:

| Error Code | Condition | Message Template |
|------------|-----------|------------------|
| `NO_LANGUAGE_WITH_CUSTOM_TOKENIZER` | Using both `language` and custom tokenizer | "Do not pass the language option..." |
| `LANGUAGE_NOT_SUPPORTED` | Invalid language code | "Language '%s' is not supported..." |
| `INVALID_STEMMER_FUNCTION_TYPE` | Stemmer is not a function | "config.stemmer property must be a function" |
| `MISSING_STEMMER` | Language requires external stemmer | "...please explicitly import...from @orama/stemmers" |
| `CUSTOM_STOP_WORDS_MUST_BE_FUNCTION_OR_ARRAY` | Invalid stopwords type | "Custom stop words array must only contain strings" |

These errors are thrown during the `create()` function execution when validating tokenizer configuration.

**Sources**: [packages/orama/src/errors.ts:1-14]()

---

## Summary

The tokenizer component is responsible for converting text into searchable tokens through splitting and normalization. Key points:

- **Interface**: Simple `tokenize(text: string): string[]` function
- **Default Implementation**: Whitespace-based splitting with lowercase normalization
- **Configuration**: Set via `components.tokenizer` during `create()`
- **Extensibility**: Supports custom implementations for specialized needs
- **Integration**: Works with stemming ([Stemming](#4.2)), stopwords ([Stop Words](#4.3)), and CJK tokenizers ([CJK Language Support](#4.4))
- **Consistency**: Must produce identical tokens during indexing and searching

The tokenizer is the foundation of Orama's text analysis pipeline, enabling accurate full-text search across multiple languages and use cases.

**Sources**: [README.md:24](), [packages/orama/src/errors.ts:1-14](), [packages/stemmers/README.md:1-54](), [packages/stopwords/README.md:1-53](), [packages/tokenizers/README.md:1-28]()

---

# Page: Stemming

# Stemming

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



## Purpose and Scope

This page documents the stemming capabilities provided by the `@orama/stemmers` package. Stemming is a linguistic normalization technique that reduces words to their root forms, improving search recall and reducing index size. This document covers the package structure, supported languages, configuration methods, and integration with Orama's tokenization pipeline.

For information about the broader tokenization process, see [Tokenization](#4.1). For stopword removal, see [Stop Words](#4.3).

**Sources**: [packages/stemmers/README.md:1-59](), [README.md:24]()

---

## What is Stemming

Stemming is the process of reducing inflected or derived words to their word stem or root form. For example:
- "running", "runs", "ran" → "run"
- "developer", "developing", "developed" → "develop"

This normalization provides two key benefits:

1. **Improved Search Recall**: Users searching for "running" will match documents containing "run", "runs", or "ran"
2. **Reduced Index Size**: Multiple word forms are stored as a single token, reducing memory footprint

Orama implements stemming as an optional component in the text analysis pipeline. As of version 1.0.0, stemmers are not included in the core `@orama/orama` package to keep the bundle size minimal. Instead, they are distributed as a separate `@orama/stemmers` package that developers can import selectively.

**Sources**: [packages/stemmers/README.md:3](), [packages/orama/src/errors.ts:10]()

---

## The @orama/stemmers Package

The `@orama/stemmers` package is a standalone module in the Orama monorepo that provides stemming algorithms for 28 languages. It is designed with the following characteristics:

- **Optional Dependency**: Not required for basic Orama functionality
- **Language-Specific Imports**: Each language is imported separately to avoid loading unnecessary code
- **Multi-Format Support**: Provides ESM (`.js`), CommonJS (`.cjs`), and TypeScript definitions (`.d.ts`)
- **Zero Dependencies**: Standalone implementation with no external dependencies

The package structure follows a consistent pattern where each language is accessed via a named import path:

```
@orama/stemmers/english
@orama/stemmers/french
@orama/stemmers/german
... (and 25 more)
```

**Sources**: [packages/stemmers/package.json:1-188](), [packages/stemmers/README.md:1-59]()

---

## Supported Languages

The `@orama/stemmers` package provides stemming algorithms for the following 28 languages:

| Language    | Import Path                    | ISO Code |
|-------------|--------------------------------|----------|
| Arabic      | `@orama/stemmers/arabic`       | ar       |
| Armenian    | `@orama/stemmers/armenian`     | am       |
| Bulgarian   | `@orama/stemmers/bulgarian`    | bg       |
| Danish      | `@orama/stemmers/danish`       | dk       |
| Dutch       | `@orama/stemmers/dutch`        | nl       |
| English     | `@orama/stemmers/english`      | en       |
| Finnish     | `@orama/stemmers/finnish`      | fi       |
| French      | `@orama/stemmers/french`       | fr       |
| German      | `@orama/stemmers/german`       | de       |
| Greek       | `@orama/stemmers/greek`        | gr       |
| Hungarian   | `@orama/stemmers/hungarian`    | hu       |
| Indian      | `@orama/stemmers/indian`       | in       |
| Indonesian  | `@orama/stemmers/indonesian`   | id       |
| Irish       | `@orama/stemmers/irish`        | ie       |
| Italian     | `@orama/stemmers/italian`      | it       |
| Lithuanian  | `@orama/stemmers/lithuanian`   | lt       |
| Nepali      | `@orama/stemmers/nepali`       | np       |
| Norwegian   | `@orama/stemmers/norwegian`    | no       |
| Portuguese  | `@orama/stemmers/portuguese`   | pt       |
| Romanian    | `@orama/stemmers/romanian`     | ro       |
| Russian     | `@orama/stemmers/russian`      | ru       |
| Sanskrit    | `@orama/stemmers/sanskrit`     | sk       |
| Serbian     | `@orama/stemmers/serbian`      | rs       |
| Spanish     | `@orama/stemmers/spanish`      | es       |
| Swedish     | `@orama/stemmers/swedish`      | se       |
| Tamil       | `@orama/stemmers/tamil`        | ta       |
| Turkish     | `@orama/stemmers/turkish`      | tr       |
| Ukrainian   | `@orama/stemmers/ukrainian`    | uk       |

**Note**: Languages like Japanese and Mandarin Chinese do not use stemming due to their linguistic structure. For these languages, specialized tokenizers are available in the `@orama/tokenizers` package. See [CJK Language Support](#4.4) for details.

**Sources**: [packages/stemmers/package.json:9-150](), [packages/stemmers/README.md:5-37]()

---

## Configuration

### Basic Configuration

To enable stemming for a specific language, import the stemmer and configure it in the tokenizer component during database creation:

```javascript
import { create } from '@orama/orama'
import { stemmer } from '@orama/stemmers/english'

const db = create({
  schema: {
    title: 'string',
    description: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer
    }
  }
})
```

### Language Module Exports

Each language module exports two items:

1. **`stemmer`**: A function that performs the stemming algorithm
2. **`language`** (optional): A language identifier string

Example import:

```javascript
import { stemmer, language } from '@orama/stemmers/italian'
```

The `stemmer` function signature is typically:

```typescript
function stemmer(word: string): string
```

It takes a normalized word and returns its stemmed form.

### Complete Example with Multiple Languages

```javascript
import { create } from '@orama/orama'
import { stemmer as frenchStemmer } from '@orama/stemmers/french'

const frenchDB = create({
  schema: {
    titre: 'string',
    contenu: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer: frenchStemmer
    }
  }
})
```

**Sources**: [packages/stemmers/README.md:38-52](), [packages/orama/src/errors.ts:10]()

---

## Integration with Tokenizer

Stemming is applied as part of the tokenization pipeline during both indexing and search operations. The integration occurs at the `Tokenizer` component level.

### Tokenization Pipeline Order

```mermaid
graph LR
    Input["Raw Text Input"]
    Normalize["Normalization<br/>(lowercase, trim)"]
    Split["Word Splitting<br/>(whitespace/language-specific)"]
    Stopwords["Stopword Removal<br/>(optional)"]
    Stemming["Stemming<br/>(optional)"]
    Output["Token Array"]
    
    Input --> Normalize
    Normalize --> Split
    Split --> Stopwords
    Stopwords --> Stemming
    Stemming --> Output
```

**Stemming Pipeline Flow**

When `stemming: true` is configured, the stemmer function is applied to each token after stopword removal but before final indexing.

**Sources**: [packages/stemmers/README.md:3](), [packages/orama/src/errors.ts:1-11]()

---

## Stemmer Package Architecture

```mermaid
graph TB
    subgraph "Package: @orama/stemmers"
        MainExport["Main Export<br/>(English by default)"]
        
        subgraph "Language Modules"
            English["english<br/>stemmer, language"]
            French["french<br/>stemmer, language"]
            German["german<br/>stemmer, language"]
            Italian["italian<br/>stemmer, language"]
            Spanish["spanish<br/>stemmer, language"]
            Others["... 23 more languages"]
        end
        
        subgraph "Build Output"
            ESM["ESM Format<br/>dist/*.js"]
            CJS["CommonJS Format<br/>dist/*.cjs"]
            Types["TypeScript Definitions<br/>dist/*.d.ts"]
        end
    end
    
    subgraph "Consumer Application"
        Import["import { stemmer }<br/>from '@orama/stemmers/french'"]
        CreateDB["create() with<br/>tokenizer config"]
        Index["Indexing Operations"]
        Search["Search Operations"]
    end
    
    French --> ESM
    French --> CJS
    French --> Types
    
    ESM --> Import
    Import --> CreateDB
    CreateDB --> Index
    CreateDB --> Search
    
    Index -.applies.-> French
    Search -.applies.-> French
```

**Stemmer Package Structure and Usage Flow**

The diagram illustrates how language-specific stemmers are imported and integrated into the Orama tokenization pipeline. Each language module is built into multiple formats and can be selectively imported to minimize bundle size.

**Sources**: [packages/stemmers/package.json:1-188](), [packages/stemmers/README.md:38-52]()

---

## Stemming in Action: Indexing and Search

```mermaid
graph TB
    subgraph "Indexing Phase"
        Doc1["Document:<br/>'developing applications'"]
        Index_Tokenize["Tokenizer.tokenize()"]
        Index_Stem["stemmer('developing')<br/>→ 'develop'"]
        Index_Store["RadixTree.insert()<br/>token: 'develop'"]
    end
    
    subgraph "Search Phase"
        Query["User Query:<br/>'developer tools'"]
        Search_Tokenize["Tokenizer.tokenize()"]
        Search_Stem["stemmer('developer')<br/>→ 'develop'"]
        Search_Lookup["RadixTree.find()<br/>token: 'develop'"]
        Match["Match Found!<br/>Same stem: 'develop'"]
    end
    
    Doc1 --> Index_Tokenize
    Index_Tokenize --> Index_Stem
    Index_Stem --> Index_Store
    
    Query --> Search_Tokenize
    Search_Tokenize --> Search_Stem
    Search_Stem --> Search_Lookup
    Search_Lookup -.matches.-> Index_Store
    Search_Lookup --> Match
```

**Stemming During Indexing and Search Operations**

This diagram demonstrates how stemming enables "developing" and "developer" to match despite different word forms. Both are reduced to the stem "develop" before index storage and lookup, ensuring semantic matches.

**Sources**: [packages/stemmers/README.md:3](), [README.md:90-117]()

---

## Error Handling

If a stemmer is not provided when required, Orama will throw an error:

```
MISSING_STEMMER: As of version 1.0.0 @orama/orama does not ship non English 
stemmers by default. To solve this, please explicitly import and specify the 
"<language>" stemmer from the package @orama/stemmers.
```

This error is triggered when:
- A non-English language is specified without providing a corresponding stemmer
- The `language` parameter is set but no `stemmer` function is provided

To resolve, always import and provide the appropriate stemmer when configuring a specific language.

**Sources**: [packages/orama/src/errors.ts:10]()

---

## Build System

The `@orama/stemmers` package uses a custom build process defined in [packages/stemmers/scripts/build.js](). The build system:

1. Processes each language's stemmer implementation
2. Generates ESM, CommonJS, and TypeScript definition files
3. Creates separate entry points for each language to enable tree-shaking
4. Outputs to the `dist/` directory with language-specific filenames (e.g., `en.js`, `fr.js`)

The build is triggered via:
```bash
npm run build
```

**Sources**: [packages/stemmers/package.json:162]()

---

## Installation

The `@orama/stemmers` package is typically installed as a devDependency in projects using Orama:

```bash
npm install @orama/stemmers
# or
pnpm add @orama/stemmers
# or
yarn add @orama/stemmers
```

It is already included as a workspace dependency in the Orama monorepo for testing purposes.

**Sources**: [packages/orama/package.json:138]()

---

## Performance Considerations

Stemming introduces a computational overhead during tokenization, as each word must be processed through the stemming algorithm. However, this overhead is typically offset by:

1. **Reduced Index Size**: Fewer unique tokens need to be stored in the RadixTree
2. **Improved Search Recall**: More documents match user queries, improving user experience
3. **Optimized Queries**: Fewer index lookups may be required when multiple word forms collapse to the same stem

For applications with strict performance requirements, stemming can be disabled by setting `stemming: false` or omitting the stemmer configuration entirely.

**Sources**: [packages/stemmers/README.md:3]()

---

## Related Components

Stemming works in conjunction with other text analysis components:

- **Tokenization** ([#4.1](#4.1)): The broader text processing pipeline that includes stemming
- **Stop Words** ([#4.3](#4.3)): Common word filtering that occurs before stemming
- **CJK Tokenizers** ([#4.4](#4.4)): Alternative tokenization for Japanese, Mandarin, and Korean
- **Default Tokenizer** (see [#4.1](#4.1)): The base tokenizer that applies stemming when configured

**Sources**: [packages/stemmers/README.md:1-59](), [packages/orama/src/errors.ts:1-11]()

---

# Page: Stop Words

# Stop Words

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



This document describes the `@orama/stopwords` package, which provides stopword lists for filtering common words during text analysis in Orama search operations. Stopwords are frequently occurring words (e.g., "the", "is", "at") that typically carry minimal semantic value and can be removed during indexing and search to improve performance and relevance.

For information about the broader tokenization system, see [Tokenization](#4.1). For complementary linguistic processing, see [Stemming](#4.2).

## Overview

Stopword removal is an optional text preprocessing step that filters out high-frequency, low-information words before indexing or searching. This reduces index size, improves search performance, and can enhance result relevance by focusing on content-bearing terms.

The `@orama/stopwords` package is a standalone, optional dependency that provides pre-compiled stopword lists for 30 languages. It is distributed separately from the core `@orama/orama` package to keep the core lightweight for applications that don't require language-specific processing.

**Sources**: [packages/stopwords/README.md:1-54](), [packages/stopwords/package.json:1-204]()

## Package Structure

The `@orama/stopwords` package follows a language-specific export pattern where each supported language has a dedicated module export path:

| Export Path | Language | ISO Code | Example Import |
|-------------|----------|----------|----------------|
| `./english` | English | en | `import { stopwords } from '@orama/stopwords/english'` |
| `./spanish` | Spanish | es | `import { stopwords } from '@orama/stopwords/spanish'` |
| `./french` | French | fr | `import { stopwords } from '@orama/stopwords/french'` |
| `./german` | German | de | `import { stopwords } from '@orama/stopwords/german'` |
| `./italian` | Italian | it | `import { stopwords } from '@orama/stopwords/italian'` |
| `./portuguese` | Portuguese | pt | `import { stopwords } from '@orama/stopwords/portuguese'` |
| ... | ... | ... | ... |

Each language export provides both ESM (`.js`) and CommonJS (`.cjs`) formats with corresponding TypeScript type definitions.

**Sources**: [packages/stopwords/package.json:9-164]()

## Supported Languages

The package provides stopword lists for 30 languages, covering major world languages and several regional varieties:

**European Languages**: Bulgarian, Danish, Dutch, English, Finnish, French, German, Greek, Hungarian, Irish, Italian, Lithuanian, Norwegian, Portuguese, Romanian, Russian, Serbian, Slovenian, Spanish, Swedish, Ukrainian

**Asian Languages**: Arabic, Armenian, Chinese (Mandarin), Hindi, Indonesian, Japanese, Nepali, Sanskrit, Tamil, Turkish

Note that while Japanese and Mandarin stopwords are provided, these languages typically require specialized tokenizers from the `@orama/tokenizers` package for proper word segmentation (see [CJK Language Support](#4.4)).

**Sources**: [packages/stopwords/README.md:3-33](), [packages/stopwords/package.json:9-164]()

## Integration with Tokenizer

### Stopword Processing Pipeline

The following diagram illustrates how stopwords fit into Orama's text processing pipeline:

```mermaid
graph LR
    Input["Raw Text Input"]
    Normalize["Normalization<br/>(lowercase, trim)"]
    Split["Token Splitting<br/>(whitespace/custom)"]
    StopFilter["Stopword Filtering"]
    Stem["Stemming<br/>(optional)"]
    Output["Final Tokens"]
    
    Input --> Normalize
    Normalize --> Split
    Split --> StopFilter
    StopFilter --> Stem
    Stem --> Output
    
    StopwordList["@orama/stopwords<br/>Language Arrays"]
    StopwordList -.provides.-> StopFilter
    
    CustomList["Custom Stopwords<br/>(string[] or function)"]
    CustomList -.provides.-> StopFilter
```

Stopwords are applied after initial tokenization but before stemming. This order is important because:
1. Normalization ensures consistent matching (e.g., "The" → "the")
2. Stopword removal reduces the token set early, improving stemming performance
3. Stemming operates on content-bearing terms only

**Sources**: [packages/stopwords/README.md:35-47]()

### Configuration in Database Creation

Stopwords are configured during database creation by passing them to the tokenizer component. The tokenizer accepts stopwords as either a predefined array or a custom filtering function:

```mermaid
graph TB
    Create["create() function"]
    Config["Database Configuration"]
    Components["components.tokenizer"]
    
    Create --> Config
    Config --> Components
    
    StopwordsConfig["stopwords:<br/>string[] | function"]
    Components --> StopwordsConfig
    
    Predefined["Predefined Lists<br/>@orama/stopwords"]
    Custom["Custom Arrays<br/>or Functions"]
    
    Predefined -.option 1.-> StopwordsConfig
    Custom -.option 2.-> StopwordsConfig
    
    Tokenizer["Tokenizer Instance<br/>(ITokenizer)"]
    StopwordsConfig --> Tokenizer
    
    IndexOps["Index Operations<br/>insert(), search()"]
    Tokenizer --> IndexOps
```

**Sources**: [packages/stopwords/README.md:35-47]()

## Usage Examples

### Using Predefined Stopword Lists

To use a predefined stopword list from the `@orama/stopwords` package:

```javascript
import { create } from '@orama/orama'
import { stopwords as italianStopwords } from '@orama/stopwords/italian'

const db = create({
  schema: {
    title: 'string',
    content: 'string'
  },
  components: {
    tokenizer: {
      stopWords: italianStopwords
    }
  }
})
```

The `stopwords` export from each language module is a simple string array containing common words to be filtered.

**Sources**: [packages/stopwords/README.md:35-47]()

### Using Custom Stopword Lists

Developers can provide custom stopword arrays for specialized domains or to extend existing lists:

```javascript
import { create } from '@orama/orama'
import { stopwords as englishStopwords } from '@orama/stopwords/english'

// Extend with domain-specific stopwords
const customStopwords = [
  ...englishStopwords,
  'lorem',
  'ipsum',
  'placeholder'
]

const db = create({
  schema: {
    article: 'string'
  },
  components: {
    tokenizer: {
      stopWords: customStopwords
    }
  }
})
```

Custom stopword arrays must contain only strings. Attempting to pass non-string values will result in an error.

**Sources**: [packages/orama/src/errors.ts:11]()

### Using Stopword Functions

For dynamic filtering logic, stopwords can be provided as a function that determines whether a token should be filtered:

```javascript
const db = create({
  schema: {
    content: 'string'
  },
  components: {
    tokenizer: {
      stopWords: (token) => {
        // Filter tokens shorter than 3 characters
        if (token.length < 3) return false
        
        // Filter numeric tokens
        if (/^\d+$/.test(token)) return false
        
        // Keep the token
        return true
      }
    }
  }
})
```

The function receives a normalized token string and returns `true` to keep the token or `false` to filter it.

**Sources**: [packages/orama/src/errors.ts:11]()

## Language-Specific Export Map

The following diagram shows the complete export structure and build artifacts for the stopwords package:

```mermaid
graph TB
    Package["@orama/stopwords<br/>Package Root"]
    
    Main["Main Export<br/>./dist/en.cjs<br/>./dist/en.d.ts"]
    Package --> Main
    
    subgraph "Language Exports"
        Arabic["./arabic<br/>ar.js/ar.cjs/ar.d.ts"]
        Armenian["./armenian<br/>am.js/am.cjs/am.d.ts"]
        English["./english<br/>en.js/en.cjs/en.d.ts"]
        French["./french<br/>fr.js/fr.cjs/fr.d.ts"]
        German["./german<br/>de.js/de.cjs/de.d.ts"]
        Italian["./italian<br/>it.js/it.cjs/it.d.ts"]
        Japanese["./japanese<br/>ja.js/ja.cjs/ja.d.ts"]
        Mandarin["./mandarin<br/>zh.js/zh.cjs/zh.d.ts"]
        Spanish["./spanish<br/>es.js/es.cjs/es.d.ts"]
        Others["... 21 more languages"]
    end
    
    Package --> Arabic
    Package --> Armenian
    Package --> English
    Package --> French
    Package --> German
    Package --> Italian
    Package --> Japanese
    Package --> Mandarin
    Package --> Spanish
    Package --> Others
    
    BuildScript["scripts/build.js"]
    BuildScript -.builds.-> Arabic
    BuildScript -.builds.-> Armenian
    BuildScript -.builds.-> English
```

Each language module is compiled to three formats:
- **ESM** (`.js`): For modern import statements
- **CommonJS** (`.cjs`): For Node.js require()
- **TypeScript** (`.d.ts`): Type definitions

**Sources**: [packages/stopwords/package.json:9-164](), [packages/stopwords/package.json:177]()

## Combining with Stemming

Stopwords and stemming are complementary text analysis features that work together in the tokenization pipeline. When both are configured, stopwords are typically removed before stemming:

```mermaid
graph LR
    Token["Token: 'running'"]
    StopCheck["Stopword Check:<br/>is 'running' a stopword?"]
    StemOp["Stemming:<br/>'running' → 'run'"]
    Index["Index: 'run'"]
    
    Token --> StopCheck
    StopCheck -->|"not a stopword"| StemOp
    StemOp --> Index
    
    StopCheck -->|"is a stopword"| Discard["Discard Token"]
    
    StopwordArray["Stopword Array<br/>['the', 'is', 'at', ...]"]
    StopwordArray -.check against.-> StopCheck
    
    StemmerFunc["Stemmer Function<br/>porter() / snowball()"]
    StemmerFunc -.applies.-> StemOp
```

Example configuration combining both:

```javascript
import { create } from '@orama/orama'
import { stemmer } from '@orama/stemmers/english'
import { stopwords } from '@orama/stopwords/english'

const db = create({
  schema: {
    content: 'string'
  },
  components: {
    tokenizer: {
      stemming: true,
      stemmer,
      stopWords: stopwords
    }
  }
})
```

**Sources**: [packages/stemmers/README.md:38-52](), [packages/stopwords/README.md:35-47]()

## Multi-Language Considerations

When working with multilingual content, developers have several options:

**Option 1: Single Language Configuration**
Configure one primary language for the entire database:

```javascript
import { stopwords } from '@orama/stopwords/spanish'

const db = create({
  schema: { text: 'string' },
  components: {
    tokenizer: { stopWords: stopwords }
  }
})
```

**Option 2: Merged Stopword Lists**
Combine multiple languages for mixed-language documents:

```javascript
import { stopwords as englishStops } from '@orama/stopwords/english'
import { stopwords as spanishStops } from '@orama/stopwords/spanish'

const db = create({
  schema: { text: 'string' },
  components: {
    tokenizer: {
      stopWords: [...englishStops, ...spanishStops]
    }
  }
})
```

**Option 3: Custom Language Detection**
Implement dynamic stopword selection based on document language:

```javascript
const db = create({
  schema: { text: 'string', language: 'string' },
  components: {
    tokenizer: {
      stopWords: (token, context) => {
        // Custom logic based on document metadata
        // Return true to keep, false to filter
        return !isStopwordForLanguage(token, context.language)
      }
    }
  }
})
```

**Sources**: [packages/stopwords/package.json:9-164]()

## Build and Distribution

The `@orama/stopwords` package uses a custom build process to generate language-specific modules:

| Component | Location | Purpose |
|-----------|----------|---------|
| Build Script | `scripts/build.js` | Compiles language files to dist/ |
| Source Files | `src/*.ts` (implied) | Per-language stopword arrays |
| Output Directory | `dist/` | Compiled JS, CJS, and type definitions |
| Package Main | `./dist/en.cjs` | Default export (English) |
| Package Types | `./dist/en.d.ts` | Default TypeScript types |

The build script is executed via the `build` npm script and uses `@swc/core` for compilation.

**Sources**: [packages/stopwords/package.json:176-187]()

## Error Handling

The Orama core validates stopword configuration during database creation. The following error may occur:

**CUSTOM_STOP_WORDS_MUST_BE_FUNCTION_OR_ARRAY**
- **Trigger**: Stopwords configured as a non-string array value
- **Message**: "Custom stop words array must only contain strings."
- **Resolution**: Ensure the stopwords array contains only string values, or use a function that returns boolean

**Sources**: [packages/orama/src/errors.ts:11]()

## Package Metadata

| Property | Value |
|----------|-------|
| Package Name | `@orama/stopwords` |
| Type | `module` (ESM) |
| Main Export | `./dist/en.cjs` |
| Default Types | `./dist/en.d.ts` |
| License | Apache-2.0 |
| Node Version | >= 20.0.0 |
| Side Effects | `false` |

**Sources**: [packages/stopwords/package.json:1-8]()

## Relationship to Other Text Analysis Components

```mermaid
graph TB
    Core["@orama/orama<br/>Core Search Engine"]
    
    subgraph "Optional Language Packages"
        Stemmers["@orama/stemmers<br/>28 Languages"]
        Stopwords["@orama/stopwords<br/>30 Languages"]
        Tokenizers["@orama/tokenizers<br/>Japanese/Mandarin/Korean"]
    end
    
    TokenizerInterface["Tokenizer Component<br/>(ITokenizer)"]
    
    Core --> TokenizerInterface
    
    Stemmers -.optional import.-> TokenizerInterface
    Stopwords -.optional import.-> TokenizerInterface
    Tokenizers -.optional override.-> TokenizerInterface
    
    DefaultTokenizer["Default Tokenizer<br/>Whitespace splitting"]
    CustomTokenizer["Custom Tokenizer<br/>with stopwords & stemming"]
    
    TokenizerInterface --> DefaultTokenizer
    TokenizerInterface --> CustomTokenizer
    
    Stopwords --> CustomTokenizer
    Stemmers --> CustomTokenizer
```

The stopwords package is one of three optional language processing packages:
- **@orama/stopwords**: Filters common words (this document)
- **@orama/stemmers**: Reduces words to root forms (see [Stemming](#4.2))
- **@orama/tokenizers**: Provides specialized tokenization for CJK languages (see [CJK Language Support](#4.4))

**Sources**: [packages/stopwords/package.json:1-204](), [packages/stemmers/package.json:1-188]()

---

# Page: CJK Language Support

# CJK Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tokenizers/README.md](packages/tokenizers/README.md)
- [packages/tokenizers/package.json](packages/tokenizers/package.json)

</details>



## Purpose and Scope

This document describes the `@orama/tokenizers` package, which provides specialized tokenization support for CJK (Chinese, Japanese, Korean) languages in Orama. These languages do not use spaces to delimit word boundaries, requiring advanced linguistic processing beyond the default whitespace-based tokenizer.

For general information about Orama's tokenization system and the `Tokenizer` component interface, see [Tokenization](#4.1). For Western language support through stemming and stopword removal, see [Stemming](#4.2) and [Stop Words](#4.3).

**Sources**: [packages/tokenizers/README.md:1-8](), High-Level System Architecture Diagram 6

---

## Overview

CJK languages present unique challenges for full-text search systems because they are written in continuous scripts without explicit word boundaries. While English text can be tokenized by splitting on whitespace and punctuation, languages like Japanese, Mandarin Chinese, and Korean require sophisticated linguistic analysis to identify meaningful word units.

The `@orama/tokenizers` package addresses this by providing language-specific tokenizers that implement morphological analysis and word segmentation algorithms. This package is maintained as a separate optional dependency to avoid bloating the core Orama library with large linguistic processing dependencies.

**Supported Languages**:
- **Japanese** (experimental): Uses Kuromoji-based morphological analysis
- **Mandarin Chinese** (experimental): Uses Jieba-based word segmentation  
- **Korean**: Work in progress

**Sources**: [packages/tokenizers/README.md:1-9](), [packages/tokenizers/package.json:47-58]()

---

## Package Architecture

### Diagram: CJK Tokenizers Package Structure

```mermaid
graph TB
    subgraph "@orama/tokenizers Package"
        PkgRoot["@orama/tokenizers<br/>package.json"]
        
        JapaneseEntry["./japanese export<br/>src/japanese.ts"]
        MandarinEntry["./mandarin export<br/>src/mandarin.ts"]
        
        JapaneseAPI["createTokenizer()<br/>Japanese implementation"]
        MandarinAPI["createTokenizer()<br/>Mandarin implementation"]
        
        KuromojiBased["Kuromoji-based<br/>Morphological Analyzer"]
        JiebaBased["Jieba-based<br/>Word Segmenter"]
    end
    
    subgraph "@orama/orama Core"
        TokenizerInterface["Tokenizer Interface<br/>tokenize(text: string): string[]"]
        CreateDB["create() function<br/>components.tokenizer"]
    end
    
    subgraph "Build Outputs"
        ESM["dist/esm/<br/>japanese.js, mandarin.js"]
        CJS["dist/commonjs/<br/>japanese.js, mandarin.js"]
        Types["dist/esm/<br/>japanese.d.ts, mandarin.d.ts"]
    end
    
    PkgRoot --> JapaneseEntry
    PkgRoot --> MandarinEntry
    
    JapaneseEntry --> JapaneseAPI
    MandarinEntry --> MandarinAPI
    
    JapaneseAPI --> KuromojiBased
    MandarinAPI --> JiebaBased
    
    JapaneseAPI -.implements.-> TokenizerInterface
    MandarinAPI -.implements.-> TokenizerInterface
    
    CreateDB -.receives.-> JapaneseAPI
    CreateDB -.receives.-> MandarinAPI
    
    JapaneseEntry --> ESM
    JapaneseEntry --> CJS
    JapaneseEntry --> Types
    
    MandarinEntry --> ESM
    MandarinEntry --> CJS
    MandarinEntry --> Types
```

**Sources**: [packages/tokenizers/package.json:7-28](), [packages/tokenizers/package.json:69-78]()

---

### Export Structure

The package uses conditional exports to provide both ESM and CommonJS formats:

| Export Path | Description | Entry Point |
|-------------|-------------|-------------|
| `@orama/tokenizers/japanese` | Japanese tokenizer with Kuromoji | `src/japanese.ts` |
| `@orama/tokenizers/mandarin` | Mandarin Chinese tokenizer with Jieba | `src/mandarin.ts` |

Each export provides:
- **TypeScript types**: `.d.ts` type definitions
- **ESM format**: `dist/esm/*.js` for modern JavaScript modules
- **CommonJS format**: `dist/commonjs/*.js` for Node.js require()

**Sources**: [packages/tokenizers/package.json:7-27](), [packages/tokenizers/package.json:74-77]()

---

### Build Configuration

The package uses `tshy` for dual-format compilation:

| Configuration | Value |
|---------------|-------|
| **Dialects** | ESM, CommonJS |
| **Build Tool** | tshy |
| **Node Engine** | >= 20.0.0 |
| **Type Safety** | Full TypeScript support |

**Sources**: [packages/tokenizers/package.json:44-45](), [packages/tokenizers/package.json:66-78]()

---

## Japanese Tokenizer

### Linguistic Approach

The Japanese tokenizer performs **morphological analysis** to break continuous Japanese text into meaningful word units. Japanese writing combines three scripts (Hiragana, Katakana, Kanji) without spaces, requiring the tokenizer to:

1. Identify word boundaries based on grammatical structure
2. Recognize compound words
3. Handle inflected verb and adjective forms
4. Separate particles and auxiliary verbs

The implementation is based on **Kuromoji**, a morphological analyzer that uses dictionary-based word segmentation with machine learning-based disambiguation.

**Sources**: High-Level System Architecture Diagram 6, [packages/tokenizers/README.md:7]()

---

### Usage Pattern

```javascript
import { create } from '@orama/orama'
import { createTokenizer } from '@orama/tokenizers/japanese'

const db = await create({
  schema: {
    title: 'string',
    content: 'string'
  },
  components: {
    tokenizer: await createTokenizer()
  }
})
```

The `createTokenizer()` function is asynchronous because it must load linguistic dictionaries during initialization.

**Sources**: [packages/tokenizers/README.md:12-24]()

---

### Diagram: Japanese Tokenization Pipeline

```mermaid
graph LR
    subgraph "Input Text"
        RawJP["日本語の文章を検索<br/>(Japanese text to search)"]
    end
    
    subgraph "Japanese Tokenizer"
        CreateTok["createTokenizer()"]
        LoadDict["Load Kuromoji<br/>dictionaries"]
        Analyze["Morphological<br/>Analysis"]
        Extract["Extract word units"]
    end
    
    subgraph "Token Output"
        Tokens["['日本語', 'の', '文章', 'を', '検索']<br/>(Separate word units)"]
    end
    
    subgraph "Orama Index"
        RadixTree["RadixTree<br/>String Index"]
    end
    
    RawJP --> CreateTok
    CreateTok --> LoadDict
    LoadDict --> Analyze
    Analyze --> Extract
    Extract --> Tokens
    Tokens --> RadixTree
```

**Sources**: [packages/tokenizers/package.json:8-16](), High-Level System Architecture Diagram 6

---

## Mandarin Chinese Tokenizer

### Linguistic Approach

The Mandarin tokenizer performs **word segmentation** to identify word boundaries in continuous Chinese character streams. Mandarin Chinese is written without spaces, and the same sequence of characters can be segmented differently depending on context:

- Example: 研究生命 could be segmented as:
  - 研究 生命 (research life)
  - 研究生 命 (graduate student fate)

The implementation uses **Jieba**, a probabilistic word segmentation algorithm that combines:
1. Dictionary-based maximum matching
2. Hidden Markov Model for unknown word recognition
3. Dynamic programming for optimal segmentation path

**Sources**: High-Level System Architecture Diagram 6, [packages/tokenizers/README.md:6]()

---

### Usage Pattern

```javascript
import { create } from '@orama/orama'
import { createTokenizer } from '@orama/tokenizers/mandarin'

const db = await create({
  schema: {
    title: 'string',
    content: 'string'
  },
  components: {
    tokenizer: await createTokenizer()
  }
})
```

Like the Japanese tokenizer, `createTokenizer()` is asynchronous to accommodate dictionary loading.

**Sources**: [packages/tokenizers/README.md:12-24]()

---

### Diagram: Mandarin Tokenization Pipeline

```mermaid
graph LR
    subgraph "Input Text"
        RawCN["中文搜索引擎<br/>(Chinese search engine)"]
    end
    
    subgraph "Mandarin Tokenizer"
        CreateTok["createTokenizer()"]
        LoadDict["Load Jieba<br/>dictionaries"]
        Segment["Word<br/>Segmentation"]
        Extract["Extract words"]
    end
    
    subgraph "Token Output"
        Tokens["['中文', '搜索', '引擎']<br/>(Separate words)"]
    end
    
    subgraph "Orama Index"
        RadixTree["RadixTree<br/>String Index"]
    end
    
    RawCN --> CreateTok
    CreateTok --> LoadDict
    LoadDict --> Segment
    Segment --> Extract
    Extract --> Tokens
    Tokens --> RadixTree
```

**Sources**: [packages/tokenizers/package.json:18-26](), High-Level System Architecture Diagram 6

---

## Korean Language Support

Korean tokenizer support is currently **work in progress**. Korean presents similar challenges to Japanese and Mandarin:

- Written without spaces in some contexts (especially in compound words)
- Agglutinative morphology (words formed by joining morphemes)
- Requires morpheme boundary detection

The Korean tokenizer, when implemented, will likely follow a similar pattern to the Japanese and Mandarin tokenizers, providing a `createTokenizer()` function that can be imported from `@orama/tokenizers/korean`.

**Sources**: [packages/tokenizers/README.md:8]()

---

## Integration with Orama Core

### Diagram: CJK Tokenizer Integration Flow

```mermaid
graph TB
    subgraph "Application Code"
        ImportTok["import { createTokenizer }<br/>from '@orama/tokenizers/mandarin'"]
        ImportCore["import { create }<br/>from '@orama/orama'"]
        InitTok["await createTokenizer()"]
        CreateDB["await create({<br/>components: { tokenizer }})"]
    end
    
    subgraph "Tokenizer Initialization"
        AsyncLoad["Asynchronous<br/>dictionary loading"]
        TokenizerImpl["Tokenizer implementation<br/>implements tokenize()"]
    end
    
    subgraph "Core Database"
        ComponentStore["Internal components<br/>storage"]
        TokenizerInterface["Tokenizer interface<br/>used by indexing"]
    end
    
    subgraph "Index Operations"
        Insert["insert() operation"]
        Tokenize["Call tokenizer.tokenize()"]
        IndexTokens["Index individual tokens<br/>in RadixTree"]
    end
    
    subgraph "Search Operations"
        Search["search() operation"]
        TokenizeQuery["Call tokenizer.tokenize()<br/>on query text"]
        QueryIndex["Query RadixTree<br/>for tokens"]
    end
    
    ImportTok --> InitTok
    InitTok --> AsyncLoad
    AsyncLoad --> TokenizerImpl
    
    CreateDB --> ComponentStore
    TokenizerImpl --> ComponentStore
    ComponentStore --> TokenizerInterface
    
    Insert --> Tokenize
    Tokenize --> TokenizerInterface
    TokenizerInterface --> IndexTokens
    
    Search --> TokenizeQuery
    TokenizeQuery --> TokenizerInterface
    TokenizerInterface --> QueryIndex
```

**Sources**: [packages/tokenizers/README.md:10-24](), [packages/tokenizers/package.json:30-31]()

---

## Technical Specifications

### Package Metadata

| Property | Value |
|----------|-------|
| **Package Name** | `@orama/tokenizers` |
| **Version** | 3.1.18 |
| **Type** | ESM (module) |
| **Side Effects** | None (tree-shakeable) |
| **Dependencies** | `@orama/orama` (workspace) |
| **Dev Dependencies** | `tap`, `tshy`, `tsx` |

**Sources**: [packages/tokenizers/package.json:1-6](), [packages/tokenizers/package.json:30-84]()

---

### Testing Strategy

The package includes separate test files for each tokenizer:

| Test File | Command | Purpose |
|-----------|---------|---------|
| `tests/japanese.test.ts` | `tsx ./tests/japanese.test.ts` | Validate Japanese tokenization |
| `tests/mandarin.test.ts` | `tsx ./tests/mandarin.test.ts` | Validate Mandarin segmentation |

Tests are executed using `tsx` (TypeScript execution) during the build process.

**Sources**: [packages/tokenizers/package.json:45]()

---

### Repository Information

| Property | Value |
|----------|-------|
| **Repository** | https://github.com/oramasearch/orama |
| **Issues** | https://github.com/oramasearch/orama |
| **License** | Apache-2.0 |
| **Author** | Michele Riva (michele.riva@oramasearch.com) |

**Sources**: [packages/tokenizers/package.json:36-64]()

---

## Implementation Considerations

### When to Use CJK Tokenizers

Use CJK-specific tokenizers when:

1. **Primary content language**: The majority of indexed content is in Japanese, Mandarin, or Korean
2. **Mixed-language content**: Documents contain significant CJK text alongside other languages
3. **Accuracy requirements**: Search precision requires proper word boundary detection

Do not use CJK tokenizers for:

1. **Pure English/Western content**: The default tokenizer is more efficient
2. **Performance-critical applications**: CJK tokenizers have higher initialization and runtime costs due to dictionary loading
3. **Limited CJK content**: If CJK text is minimal, the overhead may not be justified

---

### Performance Characteristics

| Aspect | Behavior |
|--------|----------|
| **Initialization** | Asynchronous dictionary loading required |
| **Memory Usage** | Higher than default tokenizer (linguistic dictionaries) |
| **Tokenization Speed** | Slower than whitespace splitting (linguistic analysis) |
| **Accuracy** | Significantly better for CJK languages |

---

### Combining with Other Language Features

CJK tokenizers can be used alongside:

- **Stopword removal**: While not provided in `@orama/stopwords` for all CJK languages, custom stopword lists can be integrated
- **Custom normalization**: Additional text preprocessing can be applied before tokenization
- **Hybrid search**: Vector search can complement text search for CJK content

However, **stemming** (see [Stemming](#4.2)) is generally not applicable to CJK languages, as these languages do not use inflection in the same way as Indo-European languages.

**Sources**: High-Level System Architecture Diagram 6

---

## Summary

The `@orama/tokenizers` package provides essential linguistic processing for CJK languages through:

1. **Japanese tokenizer**: Kuromoji-based morphological analysis for word unit extraction
2. **Mandarin tokenizer**: Jieba-based word segmentation for Chinese text
3. **Modular architecture**: Optional import keeps core library lightweight
4. **Standard integration**: Implements the same `Tokenizer` interface as the default tokenizer
5. **Asynchronous initialization**: Accommodates dictionary loading requirements

These tokenizers enable accurate full-text search for languages that cannot be processed with simple whitespace-based tokenization, extending Orama's language support beyond Western languages.

**Sources**: [packages/tokenizers/README.md:1-25](), [packages/tokenizers/package.json:1-84](), High-Level System Architecture Diagram 6

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/groups.ts](packages/orama/src/components/groups.ts)
- [packages/orama/src/components/levenshtein.ts](packages/orama/src/components/levenshtein.ts)
- [packages/orama/src/trees/avl.ts](packages/orama/src/trees/avl.ts)
- [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts)
- [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts)
- [packages/orama/tests/array.test.ts](packages/orama/tests/array.test.ts)
- [packages/orama/tests/create.test.ts](packages/orama/tests/create.test.ts)
- [packages/orama/tests/dataset.test.ts](packages/orama/tests/dataset.test.ts)
- [packages/orama/tests/group.test.ts](packages/orama/tests/group.test.ts)
- [packages/orama/tests/insert.test.ts](packages/orama/tests/insert.test.ts)
- [packages/orama/tests/issue-866.test.ts](packages/orama/tests/issue-866.test.ts)
- [packages/orama/tests/levenshtein.test.ts](packages/orama/tests/levenshtein.test.ts)
- [packages/orama/tests/remove.test.ts](packages/orama/tests/remove.test.ts)
- [packages/orama/tests/search.test.ts](packages/orama/tests/search.test.ts)
- [packages/orama/tests/snapshots/events.json](packages/orama/tests/snapshots/events.json)
- [packages/orama/tests/tree.zip.test.ts](packages/orama/tests/tree.zip.test.ts)
- [packages/orama/tests/update.test.ts](packages/orama/tests/update.test.ts)
- [packages/plugin-astro/src/index.ts](packages/plugin-astro/src/index.ts)
- [scripts/version.mjs](scripts/version.mjs)

</details>



This page provides an overview of the key data structures used within the Orama search engine. These structures power Orama's capabilities for full-text search, vector search, and search result organization.

This document focuses on the internal data structures that handle indexing, searching, and sorting. For information about the Schema System that defines document structure, see [Schema System](#2.2).

## Overview of Core Data Structures

Orama uses specialized data structures optimized for different types of data and search operations.

```mermaid
graph TD
    subgraph "Document Processing"
        Doc["Document"] --> Insert["insert()"]
        Doc --> Update["update()"]
        Doc --> Remove["remove()"]
    end

    subgraph "Core Data Structures"
        RadixT["RadixTree<br>(Text Indexing)"]
        FlatT["FlatTree<br>(Enum Indexing)"]
        ZipT["ZipTree<br>(Numeric Indexing)"]
        Sort["Sorter<br>(Result Ordering)"]
    end

    Insert --> |"For text fields"| RadixT
    Insert --> |"For enum fields"| FlatT
    Insert --> |"For numeric fields"| ZipT
    Insert --> |"For sortable values"| Sort

    subgraph "Search Operations"
        TermS["Term Search"] --> RadixT
        FuzzyS["Fuzzy Search"] --> |"Uses Levenshtein"| RadixT
        EnumF["Enum Filtering"] --> FlatT
        NumF["Numeric Filtering"] --> ZipT
        SortOp["Sort Results"] --> Sort
    end
```

Sources: [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts), [packages/orama/src/trees/flat.ts](packages/orama/src/trees/flat.ts), [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts), [packages/orama/src/components/sorter.ts](packages/orama/src/components/sorter.ts)

## RadixTree for Text Indexing

The RadixTree is the most critical data structure in Orama, powering the full-text search capabilities. It efficiently stores and retrieves text tokens for fast lookups.

### Structure and Implementation

The RadixTree is implemented as a tree of `RadixNode` objects, with optimizations for space efficiency and fast lookups:

```mermaid
classDiagram
    class RadixTree {
        +constructor()
        +fromJSON(json)
        +toJSON()
    }
    
    class RadixNode {
        +string k
        +string s
        +Map~string, RadixNode~ c
        +Set~InternalDocumentID~ d
        +boolean e
        +string w
        +constructor(key, subWord, end)
        +updateParent(parent)
        +addDocument(docID)
        +removeDocument(docID)
        +findAllWords(output, term, exact, tolerance)
        +insert(word, docId)
        +find(params)
        +contains(term)
        +removeWord(term)
        +removeDocumentByWord(term, docID, exact)
        +toJSON()
        +fromJSON(json)
    }
    
    RadixTree --|> RadixNode : extends
```

Each `RadixNode` contains:
- `k`: The first character of the node's subword (key)
- `s`: The subword stored at this node
- `c`: A Map of child nodes, keyed by the first character of their subwords
- `d`: A Set of document IDs that contain this word
- `e`: A boolean indicating if this node represents the end of a word
- `w`: The complete word formed by traversing from root to this node

Sources: [packages/orama/src/trees/radix.ts:14-423](packages/orama/src/trees/radix.ts:14-423)

### Operation: Word Insertion

When inserting a word, the RadixTree:
1. Traverses the tree to find the appropriate insertion point
2. If a partial match exists, splits nodes as needed
3. Creates new nodes for the remaining characters
4. Associates the document ID with the word's terminal node

```mermaid
graph TD
    Start([Start: Insert "team"]) --> CheckRoot["Check if root has<br>child starting with 't'"]
    CheckRoot --> |"If exists"| TraverseChild["Traverse to child<br>Compare 'team' with node word"]
    CheckRoot --> |"If not<br>exists"| CreateNode["Create new node<br>with key='t', subword='team'"]
    
    TraverseChild --> |"Partial match<br>(e.g., node has 'test')"| SplitNode["Split node:<br>1. Create common prefix node 'te'<br>2. Create 'am' node<br>3. Adjust 'st' node"]
    TraverseChild --> |"Full match"| UpdateNode["Update existing node:<br>Mark as word end<br>Add document ID"]
    TraverseChild --> |"No match"| CreateNewBranch["Create new branch"]
    
    SplitNode --> FinishInsert["Associate document ID<br>with terminal node"]
    UpdateNode --> FinishInsert
    CreateNewBranch --> FinishInsert
    CreateNode --> FinishInsert
    
    FinishInsert --> End([End])
```

Sources: [packages/orama/src/trees/radix.ts:95-172](packages/orama/src/trees/radix.ts:95-172)

### Search Operations

The RadixTree supports several search operations:

1. **Exact Match**: Find words that exactly match the search term
2. **Prefix Match**: Find words that start with the search term
3. **Fuzzy Match**: Find words within a specified Levenshtein distance of the search term

For fuzzy matching, Orama implements the Levenshtein distance algorithm with bounded computation to efficiently find similar words.

Sources: [packages/orama/src/trees/radix.ts:240-303](packages/orama/src/trees/radix.ts:240-303), [packages/orama/src/components/levenshtein.ts:1-136](packages/orama/src/components/levenshtein.ts:1-136)

## FlatTree for Enum Indexing

The FlatTree data structure is a simple but efficient structure used for indexing and filtering enum values. It maps enum values directly to the document IDs that contain them.

### Structure and Implementation

```mermaid
classDiagram
    class FlatTree {
        +Map~ScalarSearchableValue, Set~InternalDocumentID~~ numberToDocumentId
        +constructor()
        +insert(key, value)
        +find(key)
        +remove(key)
        +removeDocument(id, key)
        +contains(key)
        +getSize()
        +filter(operation)
        +filterArr(operation)
        +fromJSON(json)
        +toJSON()
    }
```

The FlatTree uses a Map where:
- Keys are the scalar values (strings or numbers)
- Values are Sets of document IDs that contain that value

This simple structure enables efficient lookups and filtering operations.

Sources: [packages/orama/src/trees/flat.ts:1-145](packages/orama/src/trees/flat.ts:1-145)

### Supported Operations

The FlatTree supports different filtering operations based on whether it's indexing regular enum fields or array enum fields:

**For enum fields (`enum`)**:
- `eq`: Equal to a specific value
- `in`: Match any value in an array
- `nin`: Not match any value in an array

**For array enum fields (`enum[]`)**:
- `containsAll`: Document array contains all specified values
- `containsAny`: Document array contains at least one of the specified values

Sources: [packages/orama/src/trees/flat.ts:50-126](packages/orama/src/trees/flat.ts:50-126), [packages/orama/tests/enum.test.ts:15-575](packages/orama/tests/enum.test.ts:15-575)

## Sorter Implementation

The Sorter is responsible for efficiently ordering search results based on specified properties. It maintains pre-sorted lists of documents for each sortable property.

### Structure and Implementation

```mermaid
classDiagram
    class Sorter {
        +InternalDocumentIDStore sharedInternalDocumentStore
        +boolean isSorted
        +string language
        +boolean enabled
        +string[] sortableProperties
        +Record~string, SortType~ sortablePropertiesWithTypes
        +Record~string, PropertySort~ sorts
    }
    
    class PropertySort {
        +Map~InternalDocumentID, number~ docs
        +[InternalDocumentID, K][] orderedDocs
        +Map~InternalDocumentID, boolean~ orderedDocsToRemove
        +SortType type
    }
    
    class ISorter {
        +create()
        +insert()
        +remove()
        +save()
        +load()
        +sortBy()
        +getSortableProperties()
        +getSortablePropertiesWithTypes()
    }
    
    ISorter --> Sorter : operates on
    Sorter --> PropertySort : contains
```

Key components:
- `sortableProperties`: List of properties that can be sorted
- `sorts`: Record mapping property names to their sorting information
- `PropertySort`: Structure holding the ordered documents and their positions
- `orderedDocs`: Array of document IDs paired with their values for a specific property

Sources: [packages/orama/src/components/sorter.ts:22-383](packages/orama/src/components/sorter.ts:22-383)

### Sort Operation Flow

When sorting search results, the following process occurs:

```mermaid
flowchart TD
    Start([Start: sortBy()]) --> CheckEnabled["Check if sorting<br>is enabled"]
    CheckEnabled --> |"Disabled"| ThrowError["Throw SORT_DISABLED error"]
    CheckEnabled --> |"Enabled"| ValidateProperty["Validate property<br>is sortable"]
    
    ValidateProperty --> |"Invalid"| ThrowPropertyError["Throw UNABLE_TO_SORT_ON_UNKNOWN_FIELD error"]
    ValidateProperty --> |"Valid"| CleanupRemoved["Remove marked documents<br>from ordered list"]
    
    CleanupRemoved --> EnsureSorted["Ensure data is sorted<br>if isSorted=false"]
    EnsureSorted --> SortResults["Sort documents based<br>on their position in orderedDocs"]
    
    SortResults --> HandlesNonIndexed["Special handling for<br>non-indexed documents<br>(place at end)"]
    
    HandlesNonIndexed --> ApplyOrder["Apply ASC/DESC order"]
    
    ApplyOrder --> ReturnResult["Return sorted document array"]
    
    ThrowError --> End([End])
    ThrowPropertyError --> End
    ReturnResult --> End
```

Key sorting methods:
- String sorting: Uses `localeCompare()` with the appropriate locale
- Number sorting: Direct numerical comparison
- Boolean sorting: `true` values come before `false` values

Sources: [packages/orama/src/components/sorter.ts:166-195](packages/orama/src/components/sorter.ts:166-195), [packages/orama/src/components/sorter.ts:239-283](packages/orama/src/components/sorter.ts:239-283)

## Document-to-Index Mapping

Documents are mapped to their respective indexes based on field types. This diagram shows how different field types are routed to the appropriate data structures:

```mermaid
graph TD
    Doc["Document"] --> SchemaAnalysis["Schema Analysis"]
    
    SchemaAnalysis --> |"string fields"| TokenizeFields["Tokenize Text Fields"]
    SchemaAnalysis --> |"number fields"| ExtractNumbers["Extract Numeric Values"]
    SchemaAnalysis --> |"enum fields"| ExtractEnums["Extract Enum Values"]
    SchemaAnalysis --> |"boolean fields"| ExtractBooleans["Extract Boolean Values"]
    
    TokenizeFields --> |"tokens"| RadixTree["RadixTree"]
    ExtractNumbers --> ZipTree["ZipTree"]
    ExtractEnums --> FlatTree["FlatTree"]
    ExtractBooleans --> BooleanIdx["Boolean Index"]
    
    SchemaAnalysis --> |"sortable fields"| ExtractSortables["Extract Sortable Values"]
    ExtractSortables --> Sorter["Sorter Component"]
```

Sources: [packages/orama/src/components/sorter.ts:43-113](packages/orama/src/components/sorter.ts:43-113), [packages/orama/src/components/defaults.ts:37-113](packages/orama/src/components/defaults.ts:37-113)

## Levenshtein Distance for Fuzzy Search

For fuzzy search capabilities, Orama implements the Levenshtein distance algorithm with optimizations for bounded computation.

### Implementation and Optimization

The Levenshtein distance implementation in Orama includes:

1. Standard Levenshtein distance calculation
2. Bounded Levenshtein calculation that returns early if the distance exceeds a tolerance
3. Special handling for prefixes and term length differences
4. Optimizations to reduce computational overhead

```mermaid
flowchart TD
    Start([Start: syncBoundedLevenshtein]) --> CheckTolerance["Check if tolerance < 0"]
    CheckTolerance --> |"Yes"| ReturnNegative["Return {distance: -1, isBounded: false}"]
    
    CheckTolerance --> |"No"| CheckExactMatch["Check if words are identical"]
    CheckExactMatch --> |"Yes"| ReturnZero["Return {distance: 0, isBounded: true}"]
    
    CheckExactMatch --> |"No"| CheckEmpty["Check for empty strings"]
    CheckEmpty --> |"Either empty"| CheckEmptyTolerance["Check if length within tolerance"]
    
    CheckEmptyTolerance --> |"Yes"| ReturnLength["Return {distance: length, isBounded: true}"]
    CheckEmptyTolerance --> |"No"| ReturnNegative
    
    CheckEmpty --> |"Neither empty"| CheckPrefix["Check for prefix relationship"]
    CheckPrefix --> |"Is prefix"| CheckDiffTolerance["Check if difference within tolerance"]
    
    CheckDiffTolerance --> |"Yes"| ReturnDiff["Return {distance: diff, isBounded: true}"]
    CheckDiffTolerance --> |"No"| ReturnNegative
    
    CheckPrefix --> |"Not prefix"| ComputeDistance["Compute matrix-based<br>Levenshtein distance"]
    
    ComputeDistance --> ReturnResult["Return {distance, isBounded: distance >= 0}"]
    
    ReturnZero --> End([End])
    ReturnNegative --> End
    ReturnLength --> End
    ReturnDiff --> End
    ReturnResult --> End
```

Sources: [packages/orama/src/components/levenshtein.ts:10-73](packages/orama/src/components/levenshtein.ts:10-73), [packages/orama/tests/levenshtein.test.ts:7-261](packages/orama/tests/levenshtein.test.ts:7-261)

## Data Type Support and Structure Selection

The following table summarizes which data structure is used for each data type in Orama:

| Data Type | Primary Data Structure | Used For |
|-----------|------------------------|----------|
| `string` | RadixTree | Full-text search, exact match filtering |
| `number` | ZipTree | Range queries, numeric comparisons |
| `boolean` | Simple maps | Boolean filters |
| `enum` | FlatTree | Categorical filters with eq, in, nin operations |
| `enum[]` | FlatTree | Array containment queries with containsAll, containsAny |
| `vector[n]` | Vector indexes | Vector similarity search |

For sortable fields (which can be strings, numbers, or booleans), the Sorter component maintains ordered lists of documents.

Sources: [packages/orama/src/components/defaults.ts:37-161](packages/orama/src/components/defaults.ts:37-161), [packages/orama/src/components/sorter.ts:82-108](packages/orama/src/components/sorter.ts:82-108)

## Serialization Support

All data structures in Orama support serialization via `toJSON()` and `fromJSON()` methods, enabling persistence and restoration of search indexes.

```mermaid
flowchart TD
    subgraph "In-Memory Structures"
        RT["RadixTree"]
        FT["FlatTree"]
        ZT["ZipTree"]
        ST["Sorter"]
    end
    
    subgraph "Serialization"
        Save["save()"]
        Load["load()"]
    end
    
    subgraph "Serialized JSON"
        RadixJSON["RadixTree JSON"]
        FlatJSON["FlatTree JSON"]
        ZipJSON["ZipTree JSON"]
        SorterJSON["Sorter JSON"]
    end
    
    RT --> |"toJSON()"| RadixJSON
    FT --> |"toJSON()"| FlatJSON
    ZT --> |"toJSON()"| ZipJSON
    ST --> |"save()"| SorterJSON
    
    RadixJSON --> |"fromJSON()"| RT
    FlatJSON --> |"fromJSON()"| FT
    ZipJSON --> |"fromJSON()"| ZT
    SorterJSON --> |"load()"| ST
    
    Save --> RT
    Save --> FT
    Save --> ZT
    Save --> ST
    
    Load --> RT
    Load --> FT
    Load --> ZT
    Load --> ST
```

Sources: [packages/orama/src/trees/radix.ts:405-443](packages/orama/src/trees/radix.ts:405-443), [packages/orama/src/trees/flat.ts:128-144](packages/orama/src/trees/flat.ts:128-144), [packages/orama/src/trees/zip.ts:245-279](packages/orama/src/trees/zip.ts:245-279), [packages/orama/src/components/sorter.ts:301-371](packages/orama/src/components/sorter.ts:301-371)

## Performance Characteristics

The data structures in Orama are designed for performance, with the following characteristics:

- **RadixTree**: O(k) lookups where k is the length of the search term, with space efficiency from sharing common prefixes
- **FlatTree**: O(1) lookups for exact matches, with linear performance for set operations
- **ZipTree**: O(log n) operations for insertion, deletion and lookups, with randomized balancing
- **Sorter**: Initial sorting cost of O(n log n), but subsequent lookups are O(1) when accessing position information

The bounding of Levenshtein distance calculations also provides significant performance improvements for fuzzy search scenarios, avoiding unnecessary computations when terms differ significantly.

Sources: [packages/orama/src/trees/radix.ts:174-238](packages/orama/src/trees/radix.ts:174-238), [packages/orama/src/components/levenshtein.ts:81-96](packages/orama/src/components/levenshtein.ts:81-96)

---

# Page: Radix Tree

# Radix Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/levenshtein.ts](packages/orama/src/components/levenshtein.ts)
- [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts)
- [packages/orama/tests/dataset.test.ts](packages/orama/tests/dataset.test.ts)
- [packages/orama/tests/insert.test.ts](packages/orama/tests/insert.test.ts)
- [packages/orama/tests/issue-866.test.ts](packages/orama/tests/issue-866.test.ts)
- [packages/orama/tests/levenshtein.test.ts](packages/orama/tests/levenshtein.test.ts)
- [packages/orama/tests/search.test.ts](packages/orama/tests/search.test.ts)
- [packages/orama/tests/snapshots/events.json](packages/orama/tests/snapshots/events.json)
- [scripts/version.mjs](scripts/version.mjs)

</details>



## Overview

This document details the Radix Tree data structure implementation in Orama, which serves as the foundation for efficient text indexing and searching. The Radix Tree optimizes storage and lookup of text terms by compressing common prefixes, making it particularly well-suited for full-text search applications.

For information about other data structures used in Orama, see [Data Structures](#6).

Sources: [packages/orama/src/trees/radix.ts:1-444]()

## What is a Radix Tree?

A Radix Tree (also known as a Patricia Trie or a compressed prefix tree) is a space-optimized tree structure that stores strings. Unlike a standard trie where each node might represent a single character, a Radix Tree compresses paths that have only one child, creating nodes that can represent multiple characters.

Key benefits of using a Radix Tree for text search include:

- Reduced memory usage compared to regular tries
- Efficient prefix-based lookups
- Support for exact and fuzzy matching
- Fast insertion and retrieval operations

```mermaid
graph TD
    subgraph "Radix Tree Structure"
        Root["Root Node (Empty)"]
        C["Node 'c'"]
        Ca["Node 'at'"]
        Co["Node 'offee'"]
        Cat["Node (terminal)"]
        Cats["Node 's'"]
        Cof["Node (terminal)"]
        Coffee["Node 'maker'"]
        
        Root --> C
        C --> Ca
        C --> Co
        Ca --> Cat
        Cat --> Cats
        Co --> Cof
        Cof --> Coffee
    end
    
    classDef terminal fill:#f5f5f5,stroke:#333,stroke-width:1px;
    classDef nonterminal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Cat,Cof terminal;
    class Root,C,Ca,Co,Cats,Coffee nonterminal;
```

In this example, each node can store multiple characters, reducing the tree's depth. Terminal nodes (marked) indicate complete words.

Sources: [packages/orama/src/trees/radix.ts:14-423]()

## Implementation in Orama

Orama implements the Radix Tree through two main classes:

- `RadixNode`: Represents a node in the tree
- `RadixTree`: The main tree class extending `RadixNode`

### Class Structure

```mermaid
classDiagram
    RadixTree --|> RadixNode : extends
    
    class RadixNode {
        +string k
        +string s
        +Map<string, RadixNode> c
        +Set<InternalDocumentID> d
        +boolean e
        +string w
        +constructor(key, subWord, end)
        +updateParent(parent)
        +addDocument(docID)
        +removeDocument(docID)
        +find(params)
        +findAllWords(output, term, exact, tolerance)
        +contains(term)
        +insert(word, docId)
        +removeWord(term)
        +removeDocumentByWord(term, docID, exact)
        +toJSON()
        +static fromJSON(json)
    }
    
    class RadixTree {
        +constructor()
        +static fromJSON(json)
        +toJSON()
    }
```

### Key Properties of RadixNode

| Property | Type | Description |
|----------|------|-------------|
| `k` | string | The first character of the node (used as a key in the parent's map) |
| `s` | string | The substring stored in this node |
| `c` | Map<string, RadixNode> | Map of child nodes, keyed by their first character |
| `d` | Set<InternalDocumentID> | Set of document IDs associated with this node |
| `e` | boolean | End flag indicating if the node represents a complete word |
| `w` | string | Full word represented by this node (includes parent prefixes) |

Sources: [packages/orama/src/trees/radix.ts:14-444]()

## Core Operations

### Insertion Process

The insertion operation adds a term to the Radix Tree and associates it with an internal document ID. This process handles various scenarios including:

- Inserting into an empty tree
- Splitting existing nodes when partial matches occur
- Adding document IDs to existing nodes

```mermaid
flowchart TD
    Start["insert(word, docId)"] --> A{"Is path in tree?"}
    A -->|"Yes (Exact Match)"| B["Add docId to existing node"]
    A -->|"Partial Match"| C["Split node at common prefix"]
    A -->|"No"| D["Create new node"]
    
    C --> E["Update child relationships"]
    C --> F["Set document ID"]
    
    D --> G["Attach to parent"]
    D --> H["Set document ID"]
```

The key insight of the radix tree insertion is its ability to efficiently split nodes when needed:

1. First, it finds where to insert by traversing the tree
2. If it encounters a partial match with an existing node, it splits that node
3. It creates a common parent node for the matching prefix
4. It adjusts all child relationships accordingly

Sources: [packages/orama/src/trees/radix.ts:95-172]()

### Search Operations

The Radix Tree supports several search modes:

1. **Exact search**: Finds exact matches of a term
2. **Prefix search**: Finds all terms that start with a given prefix
3. **Fuzzy search**: Finds terms within a specified Levenshtein distance

Fuzzy search uses a tolerance parameter that determines the maximum allowed edit distance (number of character insertions, deletions, or substitutions).

For fuzzy search, the tree uses the `syncBoundedLevenshtein` function to calculate edit distances efficiently, with early termination when the distance exceeds the tolerance.

```mermaid
graph TD
    subgraph "Search Process"
        UserQuery["Search Query"]
        
        RadixSearch["RadixNode.find(params)"]
        ExactMode["Exact Mode"]
        FuzzyMode["Fuzzy Mode (Levenshtein)"]
        
        ResultCollection["Collect Results"]
        DocMatching["Match Document IDs"]
        
        UserQuery --> RadixSearch
        RadixSearch --> ExactMode
        RadixSearch --> FuzzyMode
        
        ExactMode --> ResultCollection
        FuzzyMode --> ResultCollection
        ResultCollection --> DocMatching
    end
```

The search implementation uses a stack-based traversal approach rather than recursion, which improves performance for large trees.

Sources: [packages/orama/src/trees/radix.ts:240-302](), [packages/orama/src/components/levenshtein.ts:1-135]()

### Fuzzy Search with Levenshtein Distance

Orama implements bounded Levenshtein distance calculation to support fuzzy matching. This allows finding words that are similar to the search term, within a specified tolerance.

The key features of the fuzzy search implementation:

- Early termination when the distance exceeds tolerance
- Optimization for prefix matches (zero distance for prefix matches)
- Support for insertions, deletions, and substitutions

```mermaid
flowchart TD
    Start["_findLevenshtein()"] --> A["Initialize stack with root node"]
    A --> B["Pop node from stack"]
    B --> C{"Is node terminal?"}
    C -->|"Yes"| D{"Calculate Levenshtein distance"}
    D -->|"≤ tolerance"| E["Add to results"]
    C -->|"No"| F{"More nodes in stack?"}
    D -->|"> tolerance"| F
    E --> F
    F -->|"Yes"| B
    F -->|"No"| End["Return results"]
    
    B --> G{"Explore child nodes"}
    G --> H["1. Match current character"]
    G --> I["2. Consider deletion"]
    G --> J["3. Consider insertion"]
    G --> K["4. Consider substitution"]
    
    H --> B
    I --> B
    J --> B
    K --> B
```

The fuzzy search algorithm is optimized to handle a variety of scenarios:

1. Exact matches (distance = 0)
2. Prefix matches (when the search term is a prefix of a word)
3. Similar words within the tolerance threshold

Sources: [packages/orama/src/trees/radix.ts:174-238](), [packages/orama/src/components/levenshtein.ts:10-73]()

## Deletion and Maintenance

The Radix Tree also supports efficient word and document deletion operations:

- `removeWord(term)`: Removes a word completely from the tree
- `removeDocumentByWord(term, docID, exact)`: Removes a specific document ID association from a word

These operations include cleanup logic to remove nodes that no longer lead to valid words, maintaining tree efficiency.

Sources: [packages/orama/src/trees/radix.ts:336-394]()

## Serialization Support

For persistence purposes, the Radix Tree implementation includes serialization and deserialization methods:

- `toJSON()`: Converts the tree to a JSON-serializable object
- `fromJSON()`: Recreates a tree from a serialized object

This enables saving and loading the search index, which is particularly useful for applications that need to persist the search state.

Sources: [packages/orama/src/trees/radix.ts:405-444]()

## Integration with Orama Search

The Radix Tree serves as a core component in Orama's full-text search functionality. During indexing, document terms are inserted into the tree, and during search, the tree is queried to find matching terms.

```mermaid
graph TD
    subgraph "Document Processing"
        Doc["Document"]
        Tokenizer["Tokenizer"]
        Stemmer["Stemmer"]
        Inserter["Insertion"]
        
        Doc --> Tokenizer
        Tokenizer --> Stemmer
        Stemmer --> Inserter
    end
    
    subgraph "Search Processing"
        Query["Search Query"]
        QTokenizer["Query Tokenization"]
        RadixLookup["Radix Tree Lookup"]
        DocRetrieval["Document Retrieval"]
        
        Query --> QTokenizer
        QTokenizer --> RadixLookup
        RadixLookup --> DocRetrieval
    end
    
    Inserter --> RadixIndex
    RadixLookup --> RadixIndex
    
    RadixIndex["Radix Tree Index"]
```

The Radix Tree is particularly effective for:

1. Prefix matching in autocomplete features
2. Exact word matching in full-text search
3. Fuzzy matching to handle typos and misspellings

Sources: [packages/orama/src/trees/radix.ts:1-444](), [packages/orama/tests/levenshtein.test.ts:1-262]()

## Performance Characteristics

The Radix Tree offers efficient operations with the following complexity characteristics:

| Operation | Average Case | Worst Case | Notes |
|-----------|--------------|------------|-------|
| Insertion | O(k) | O(k) | k = key length |
| Exact Lookup | O(k) | O(k) | Very fast for exact matches |
| Prefix Lookup | O(k + z) | O(k + z) | z = number of matching results |
| Fuzzy Lookup | O(n*m*t) | O(n*m*t) | n = tree size, m = term length, t = tolerance |
| Deletion | O(k) | O(k) | Includes cleanup of unused paths |

The implementation is optimized for fast lookups and space efficiency, making it well-suited for search applications where query performance is critical.

Sources: [packages/orama/src/trees/radix.ts:95-302]()

## Conclusion

The Radix Tree implementation in Orama provides an efficient foundation for text indexing and searching. By compressing common prefixes and supporting various matching strategies, it enables fast and memory-efficient text search operations.

The implementation balances complexity with performance, offering features like fuzzy matching while maintaining efficient insertion and lookup operations.

---

# Page: AVL Tree

# AVL Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/groups.ts](packages/orama/src/components/groups.ts)
- [packages/orama/src/trees/avl.ts](packages/orama/src/trees/avl.ts)
- [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts)
- [packages/orama/tests/array.test.ts](packages/orama/tests/array.test.ts)
- [packages/orama/tests/create.test.ts](packages/orama/tests/create.test.ts)
- [packages/orama/tests/group.test.ts](packages/orama/tests/group.test.ts)
- [packages/orama/tests/remove.test.ts](packages/orama/tests/remove.test.ts)
- [packages/orama/tests/tree.zip.test.ts](packages/orama/tests/tree.zip.test.ts)
- [packages/orama/tests/update.test.ts](packages/orama/tests/update.test.ts)
- [packages/plugin-astro/src/index.ts](packages/plugin-astro/src/index.ts)

</details>



## Purpose and Scope

This document describes the AVL Tree implementation in Orama, a self-balancing binary search tree used for indexing numeric properties. The AVL Tree enables efficient exact match and range queries (greater than, less than, between) on number-typed schema fields.

For information about other data structures in Orama's indexing system, see [Data Structures](#5). For string indexing, see [Radix Tree](#5.1). For alternative numeric indexing approaches, see [Other Data Structures](#5.4).

## Overview

The AVL Tree is implemented in [packages/orama/src/trees/avl.ts]() and consists of two primary classes:

- `AVLNode<K, V>`: Represents individual tree nodes
- `AVLTree<K, V>`: Manages the tree structure and operations

The implementation is generic, parameterized by key type `K` (typically `number`) and value type `V` (typically internal document IDs). Each node stores a `Set<V>` of values, allowing multiple documents to share the same numeric key value.

**Sources:** [packages/orama/src/trees/avl.ts:1-448]()

## Class Structure

### AVLNode

The `AVLNode` class represents a single node in the tree:

| Property | Type | Description |
|----------|------|-------------|
| `k` | `K` | Node key (the numeric value being indexed) |
| `v` | `Set<V>` | Set of document IDs with this key value |
| `l` | `Nullable<AVLNode<K, V>>` | Left child pointer |
| `r` | `Nullable<AVLNode<K, V>>` | Right child pointer |
| `h` | `number` | Node height (for balance factor calculation) |

```mermaid
classDiagram
    class AVLNode {
        +K k
        +Set~V~ v
        +AVLNode l
        +AVLNode r
        +number h
        +updateHeight() void
        +getBalanceFactor() number
        +rotateLeft() AVLNode
        +rotateRight() AVLNode
        +toJSON() object
        +fromJSON(json) AVLNode
    }
```

**Sources:** [packages/orama/src/trees/avl.ts:5-64]()

### AVLTree

The `AVLTree` class manages the overall tree structure:

| Property | Type | Description |
|----------|------|-------------|
| `root` | `Nullable<AVLNode<K, V>>` | Root node of the tree |
| `insertCount` | `number` | Counter for deferred rebalancing optimization |

```mermaid
classDiagram
    class AVLTree {
        +AVLNode root
        -number insertCount
        +insert(key, value, threshold) void
        +insertMultiple(key, values, threshold) void
        +remove(key) void
        +removeDocument(key, id) void
        +find(key) Set~V~
        +contains(key) boolean
        +rangeSearch(min, max) Set~V~
        +greaterThan(key, inclusive) Set~V~
        +lessThan(key, inclusive) Set~V~
        +getSize() number
        +isBalanced() boolean
        +rebalance() void
        +toJSON() object
        +fromJSON(json) AVLTree
    }
    
    AVLTree "1" o-- "0..1" AVLNode : root
    AVLNode "1" o-- "0..1" AVLNode : l
    AVLNode "1" o-- "0..1" AVLNode : r
```

**Sources:** [packages/orama/src/trees/avl.ts:66-447]()

## Node Operations

### Height Management

Each node maintains its height, which is the maximum distance to a leaf node. Heights are updated after insertions and deletions to maintain balance information:

```
height = max(height(left), height(right)) + 1
```

The balance factor is calculated as:

```
balance_factor = height(left) - height(right)
```

A balanced AVL tree maintains `|balance_factor| ≤ 1` at all nodes.

**Sources:** [packages/orama/src/trees/avl.ts:17-27]()

### Rotation Operations

The AVL Tree uses two primitive rotation operations to maintain balance:

```mermaid
graph TB
    subgraph "Left Rotation"
        A1["Node A"]
        B1["Node B (right child)"]
        C1["Subtree C (left of B)"]
        
        A1 --> C1
        A1 --> B1
        
        Arrow1[" ⟹ "]
        
        B2["Node B (new root)"]
        A2["Node A (left child)"]
        C2["Subtree C (right of A)"]
        
        B2 --> A2
        B2 --> Right2["..."]
        A2 --> Left2["..."]
        A2 --> C2
    end
    
    style Arrow1 fill:none,stroke:none
```

```mermaid
graph TB
    subgraph "Right Rotation"
        A1["Node A"]
        B1["Node B (left child)"]
        C1["Subtree C (right of B)"]
        
        A1 --> B1
        A1 --> C1
        
        Arrow1[" ⟹ "]
        
        B2["Node B (new root)"]
        A2["Node A (right child)"]
        C2["Subtree C (left of A)"]
        
        B2 --> Left2["..."]
        B2 --> A2
        A2 --> C2
        A2 --> Right2["..."]
    end
    
    style Arrow1 fill:none,stroke:none
```

**Sources:** [packages/orama/src/trees/avl.ts:29-45]()

## Insertion Algorithm

### Basic Insertion

The `insert()` method adds a key-value pair to the tree. If the key already exists, the value is added to the existing node's Set:

```mermaid
flowchart TD
    Start["insert(key, value)"] --> IsNull{"root == null?"}
    IsNull -->|Yes| CreateRoot["Create new root node"]
    IsNull -->|No| Traverse["Traverse to insertion point"]
    
    Traverse --> Compare{"key vs current.k"}
    Compare -->|"key < current.k"| GoLeft["Move to left child"]
    Compare -->|"key > current.k"| GoRight["Move to right child"]
    Compare -->|"key == current.k"| AddToSet["Add value to current.v Set"]
    
    GoLeft --> LeftNull{"left == null?"}
    LeftNull -->|Yes| InsertLeft["Insert new left node"]
    LeftNull -->|No| Compare
    
    GoRight --> RightNull{"right == null?"}
    RightNull -->|Yes| InsertRight["Insert new right node"]
    RightNull -->|No| Compare
    
    InsertLeft --> UpdatePath["Update heights along path"]
    InsertRight --> UpdatePath
    CreateRoot --> Done["Done"]
    AddToSet --> Done
    
    UpdatePath --> CheckRebalance{"insertCount % threshold == 0?"}
    CheckRebalance -->|Yes| Rebalance["Rebalance nodes along path"]
    CheckRebalance -->|No| Done
    Rebalance --> Done
```

**Sources:** [packages/orama/src/trees/avl.ts:76-184]()

### Rebalancing Logic

After insertion, the tree checks each node along the insertion path. If a node's balance factor exceeds ±1, one of four rebalancing cases is applied:

| Case | Condition | Action |
|------|-----------|--------|
| Left-Left | `balanceFactor > 1` and left child balanced | Right rotation on node |
| Left-Right | `balanceFactor > 1` and left child right-heavy | Left rotation on left child, then right rotation on node |
| Right-Right | `balanceFactor < -1` and right child balanced | Left rotation on node |
| Right-Left | `balanceFactor < -1` and right child left-heavy | Right rotation on right child, then left rotation on node |

**Sources:** [packages/orama/src/trees/avl.ts:186-214]()

## Deferred Rebalancing Optimization

The AVL Tree implements a deferred rebalancing optimization for batch insertions. Instead of rebalancing after every insert, the tree tracks an `insertCount` and only rebalances when `insertCount % rebalanceThreshold === 0`.

```mermaid
sequenceDiagram
    participant Client
    participant AVLTree
    participant Rebalance as "Rebalancing Logic"
    
    Client->>AVLTree: insertMultiple(key, [v1, v2, ..., v1000], threshold=1000)
    
    loop For each value
        AVLTree->>AVLTree: insert(key, vi, 1000)
        AVLTree->>AVLTree: insertCount++
        
        alt insertCount % 1000 == 0
            AVLTree->>Rebalance: rebalanceNode(path nodes)
            Rebalance-->>AVLTree: balanced nodes
        else
            Note over AVLTree: Skip rebalancing
        end
    end
    
    AVLTree-->>Client: done
```

Default behavior:
- `insert()` with default threshold (1000): Rebalances on every insert
- `insertMultiple()`: Sets threshold to document count, rebalancing only at the end

This significantly improves insertion performance during bulk operations while maintaining O(log n) search performance.

**Sources:** [packages/orama/src/trees/avl.ts:76-94]()

## Deletion Operations

### Full Node Removal

The `remove(key)` method deletes a node entirely:

```mermaid
flowchart TD
    Start["remove(key)"] --> Find["Find node by key"]
    Find --> Found{"Node found?"}
    Found -->|No| Return["Return"]
    Found -->|Yes| Children{"Node children?"}
    
    Children -->|"0 or 1 child"| Replace["Replace with child"]
    Children -->|"2 children"| Successor["Find inorder successor"]
    
    Successor --> Copy["Copy successor data to node"]
    Copy --> DeleteSuccessor["Delete successor node"]
    
    Replace --> UpdateHeights["Update heights along path"]
    DeleteSuccessor --> UpdateHeights
    
    UpdateHeights --> RebalancePath["Rebalance nodes in path"]
    RebalancePath --> Done["Done"]
```

### Selective Document Removal

The `removeDocument(key, id)` method removes a specific document ID from a node's value Set:

```mermaid
flowchart TD
    Start["removeDocument(key, id)"] --> Find["Find node by key"]
    Find --> Found{"Node found?"}
    Found -->|No| Return["Return"]
    Found -->|Yes| CheckSize{"node.v.size == 1?"}
    
    CheckSize -->|Yes| RemoveNode["remove(key)"]
    CheckSize -->|No| FilterSet["Remove id from Set"]
    
    RemoveNode --> Done["Done"]
    FilterSet --> Done
```

This is used when removing a specific document from the index while preserving other documents with the same numeric value.

**Sources:** [packages/orama/src/trees/avl.ts:262-278](), [packages/orama/src/trees/avl.ts:294-373]()

## Range Query Operations

The AVL Tree provides three range query methods optimized for numeric comparisons:

### Range Search

`rangeSearch(min, max)` returns all values where `min ≤ key ≤ max`. Uses in-order traversal and early termination:

```mermaid
flowchart TD
    Start["rangeSearch(min, max)"] --> InitStack["Initialize stack, current = root"]
    InitStack --> Loop{"current != null OR stack not empty?"}
    
    Loop -->|No| Return["Return result Set"]
    Loop -->|Yes| HasCurrent{"current != null?"}
    
    HasCurrent -->|Yes| PushLeft["Push current, go left"]
    PushLeft --> Loop
    
    HasCurrent -->|No| Pop["Pop from stack"]
    Pop --> CheckRange{"min ≤ key ≤ max?"}
    
    CheckRange -->|Yes| AddResults["Add node.v to result"]
    CheckRange -->|No| CheckMax{"key > max?"}
    
    CheckMax -->|Yes| Return
    CheckMax -->|No| GoRight["current = node.r"]
    
    AddResults --> GoRight
    GoRight --> Loop
```

**Sources:** [packages/orama/src/trees/avl.ts:375-398]()

### Greater Than

`greaterThan(key, inclusive)` returns values where `key > current.k` (or `≥` if inclusive). Traverses right subtree first for efficiency:

**Sources:** [packages/orama/src/trees/avl.ts:400-422]()

### Less Than

`lessThan(key, inclusive)` returns values where `key < current.k` (or `≤` if inclusive). Uses in-order traversal with early termination:

**Sources:** [packages/orama/src/trees/avl.ts:424-446]()

## Serialization

The AVL Tree supports JSON serialization for persistence:

```mermaid
flowchart LR
    subgraph "Serialization"
        Tree1["AVLTree instance"] --> toJSON["toJSON()"]
        toJSON --> JSON1["JSON object"]
    end
    
    subgraph "Deserialization"
        JSON2["JSON object"] --> fromJSON["fromJSON()"]
        fromJSON --> Tree2["AVLTree instance"]
    end
    
    JSON1 -.->|"save to disk"| JSON2
```

The serialized format includes:
- All node keys, values, and heights
- Tree structure (left/right pointers)
- Insert count

**Sources:** [packages/orama/src/trees/avl.ts:96-108](), [packages/orama/src/trees/avl.ts:47-63]()

## Integration with Orama Index Component

The AVL Tree is used by Orama's Index component to index numeric schema properties:

```mermaid
graph TB
    subgraph "Orama Core"
        Insert["insert() method"]
        Search["search() method"]
    end
    
    subgraph "Index Component"
        IIndex["IIndex interface"]
        IndexImpl["Index implementation"]
    end
    
    subgraph "Data Structures"
        AVLTree["AVLTree<number, InternalDocumentID>"]
        RadixTree["RadixTree (strings)"]
        FlatTree["FlatTree (enums)"]
        BKDTree["BKDTree (geopoints)"]
    end
    
    Insert --> IIndex
    Search --> IIndex
    
    IIndex --> IndexImpl
    
    IndexImpl -->|"number fields"| AVLTree
    IndexImpl -->|"string fields"| RadixTree
    IndexImpl -->|"enum fields"| FlatTree
    IndexImpl -->|"geopoint fields"| BKDTree
```

### Indexing Workflow

When a document is inserted:

```mermaid
sequenceDiagram
    participant Doc as "Document"
    participant Index as "Index Component"
    participant AVL as "AVLTree"
    
    Doc->>Index: insert({rating: 5, price: 100})
    
    Index->>Index: Extract numeric fields
    Note over Index: rating: 5<br/>price: 100
    
    Index->>AVL: trees['rating'].insert(5, docId)
    AVL->>AVL: Add docId to Set at key=5
    AVL-->>Index: done
    
    Index->>AVL: trees['price'].insert(100, docId)
    AVL->>AVL: Add docId to Set at key=100
    AVL-->>Index: done
    
    Index-->>Doc: document indexed
```

### Query Execution

When searching with numeric filters:

```mermaid
sequenceDiagram
    participant Search as "search()"
    participant Where as "WHERE clause handler"
    participant AVL as "AVLTree"
    
    Search->>Where: where: {price: {gte: 50, lte: 200}}
    
    Where->>AVL: rangeSearch(50, 200)
    AVL->>AVL: In-order traversal<br/>Collect matching docIds
    AVL-->>Where: Set[docId1, docId2, ...]
    
    Where->>Where: Combine with other filters
    Where-->>Search: filtered document IDs
```

**Sources:** [packages/orama/tests/remove.test.ts:252-272](), [packages/orama/tests/group.test.ts:1-338]()

## Performance Characteristics

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| Insert | O(log n) | With deferred rebalancing, batch inserts are faster |
| Delete | O(log n) | Includes rebalancing |
| Search (exact) | O(log n) | Binary search |
| Range search | O(log n + m) | m = number of results in range |
| Greater/Less than | O(log n + m) | With early termination |
| Get size | O(n) | Full tree traversal |
| Is balanced | O(n) | Checks all nodes |

Space complexity: O(n) where n is the number of unique keys.

**Sources:** [packages/orama/src/trees/avl.ts:1-448]()

## Usage Examples

### Indexing Numeric Properties

```typescript
// Schema with numeric fields
const db = create({
  schema: {
    name: 'string',
    rating: 'number',    // Indexed with AVLTree
    price: 'number',     // Indexed with AVLTree
    meta: {
      sales: 'number'    // Nested: also indexed with AVLTree
    }
  }
})
```

### Range Queries

```typescript
// Search with numeric range filters
const results = await search(db, {
  where: {
    price: { gte: 50, lte: 200 },
    rating: { gt: 4 }
  }
})
```

**Sources:** [packages/orama/tests/remove.test.ts:321-376](), [packages/orama/tests/array.test.ts:68-115]()

## Comparison with Alternative: ZipTree

Orama also provides `ZipTree` as an alternative randomized tree structure for numeric indexing (see [Other Data Structures](#5.4)). Key differences:

| Feature | AVLTree | ZipTree |
|---------|---------|---------|
| Balancing | Deterministic rotations | Randomized ranks |
| Height guarantee | Strict O(log n) | Probabilistic O(log n) |
| Rebalancing overhead | After every structural change | Probabilistic during insertion |
| Use case | Default numeric indexing | Alternative for specific workloads |

**Sources:** [packages/orama/src/trees/zip.ts:1-281]()

---

# Page: Flat Tree

# Flat Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/defaults.ts](packages/orama/src/components/defaults.ts)
- [packages/orama/src/components/facets.ts](packages/orama/src/components/facets.ts)
- [packages/orama/src/components/sorter.ts](packages/orama/src/components/sorter.ts)
- [packages/orama/src/trees/flat.ts](packages/orama/src/trees/flat.ts)
- [packages/orama/tests/enum.test.ts](packages/orama/tests/enum.test.ts)
- [packages/orama/tests/facets.test.ts](packages/orama/tests/facets.test.ts)
- [packages/orama/tests/sort.test.ts](packages/orama/tests/sort.test.ts)

</details>



## Purpose and Scope

The Flat Tree is a specialized data structure used in Orama's indexing system for storing and querying `enum` and `enum[]` schema types. It provides efficient set-based operations for categorical data using a Map-based architecture. For information about other tree structures (Radix Tree for strings, AVL Tree for numbers), see [Data Structures](#5).

**Sources**: [packages/orama/src/trees/flat.ts:1-146]()

---

## Overview

The `FlatTree` class implements a simple yet effective inverted index structure optimized for enum properties. Unlike tree-based structures that maintain ordering (AVL, Radix), FlatTree uses a flat Map to directly associate enum values with sets of document IDs, enabling constant-time lookups and efficient set operations.

### Architecture

```mermaid
graph TB
    subgraph "FlatTree Class"
        FT["FlatTree"]
        Map["numberToDocumentId: Map<br/>ScalarSearchableValue → Set<InternalDocumentID>"]
        
        FT --> Map
    end
    
    subgraph "Core Operations"
        Insert["insert(key, docId)"]
        Find["find(key) → docIds[]"]
        Remove["remove(key)"]
        RemoveDoc["removeDocument(docId, key)"]
        Contains["contains(key) → boolean"]
        GetSize["getSize() → number"]
    end
    
    subgraph "Query Operations"
        Filter["filter(operation)<br/>eq, in, nin"]
        FilterArr["filterArr(operation)<br/>containsAll, containsAny"]
    end
    
    subgraph "Serialization"
        ToJSON["toJSON() → Object"]
        FromJSON["fromJSON(json) → FlatTree"]
    end
    
    FT --> Insert
    FT --> Find
    FT --> Remove
    FT --> RemoveDoc
    FT --> Contains
    FT --> GetSize
    FT --> Filter
    FT --> FilterArr
    FT --> ToJSON
    FT --> FromJSON
    
    style FT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram**: FlatTree class structure and method categories

**Sources**: [packages/orama/src/trees/flat.ts:4-145]()

---

## Data Structure Internals

### Map-Based Storage

The core of FlatTree is a single Map that associates enum values with sets of document IDs:

```typescript
numberToDocumentId: Map<ScalarSearchableValue, Set<InternalDocumentID>>
```

| Component | Type | Purpose |
|-----------|------|---------|
| `ScalarSearchableValue` | `string \| number \| boolean` | Enum value (category identifier) |
| `Set<InternalDocumentID>` | Set of integers | Documents containing this enum value |
| `InternalDocumentID` | `number` | Internal numeric ID for efficient storage |

This structure enables:
- **O(1) lookups** by enum value
- **Efficient set operations** for filtering (union, intersection, difference)
- **Minimal memory overhead** compared to tree structures
- **Direct access** without traversal

**Sources**: [packages/orama/src/trees/flat.ts:5-9]()

### Memory Layout Example

```mermaid
graph LR
    subgraph "FlatTree.numberToDocumentId Map"
        K1["Key: 'red'"] --> S1["Set{1, 3, 7}"]
        K2["Key: 'blue'"] --> S2["Set{2, 3, 5}"]
        K3["Key: 'green'"] --> S3["Set{4, 6}"]
        K4["Key: 1"] --> S4["Set{8, 9}"]
    end
    
    subgraph "Document Mapping"
        D1["Doc ID: 1 → color: red"]
        D2["Doc ID: 2 → color: blue"]
        D3["Doc ID: 3 → color: red, blue"]
    end
```

**Diagram**: Internal storage representation showing enum values mapped to document ID sets

**Sources**: [packages/orama/src/trees/flat.ts:5-9](), [packages/orama/tests/enum.test.ts:16-33]()

---

## Core Operations

### Insert Operation

The `insert` method adds a document ID to the set associated with an enum value:

```mermaid
sequenceDiagram
    participant Client
    participant FlatTree
    participant Map
    participant Set
    
    Client->>FlatTree: insert(key, docId)
    FlatTree->>Map: has(key)?
    
    alt key exists
        Map->>FlatTree: true
        FlatTree->>Map: get(key)
        Map->>FlatTree: existingSet
        FlatTree->>Set: add(docId)
    else key does not exist
        Map->>FlatTree: false
        FlatTree->>Set: new Set([docId])
        FlatTree->>Map: set(key, newSet)
    end
```

**Diagram**: Insert operation flow showing conditional set creation

Implementation details:
- **Lines 11-17**: If the key exists, adds document ID to existing set; otherwise creates new set
- **Complexity**: O(1) average case (Map lookup + Set insertion)
- **Idempotent**: Multiple inserts of same (key, docId) pair have no effect (Set semantics)

**Sources**: [packages/orama/src/trees/flat.ts:11-17]()

### Find Operation

The `find` method retrieves all document IDs for a given enum value:

| Method Signature | Return Type | Behavior |
|-----------------|-------------|----------|
| `find(key: ScalarSearchableValue)` | `InternalDocumentID[] \| null` | Returns array of IDs or null if key not found |

Implementation at [packages/orama/src/trees/flat.ts:19-22]():
- Retrieves the Set for the given key
- Converts Set to Array for compatibility with search pipeline
- Returns `null` if key doesn't exist (no documents have this enum value)

**Sources**: [packages/orama/src/trees/flat.ts:19-22]()

### Remove Operations

FlatTree provides two removal methods:

```mermaid
graph TB
    subgraph "remove(key)"
        R1["Delete entire key<br/>from Map"]
        R2["Removes all documents<br/>with this enum value"]
    end
    
    subgraph "removeDocument(docId, key)"
        RD1["Delete docId from<br/>key's Set"]
        RD2["If Set empty,<br/>delete key"]
        RD3["Maintains other<br/>documents with key"]
    end
    
    Use1["Use Case: Enum value<br/>no longer valid"]
    Use2["Use Case: Single<br/>document removed"]
    
    Use1 --> R1
    Use2 --> RD1
    
    style Use1 fill:#fff,stroke:#333
    style Use2 fill:#fff,stroke:#333
```

**Diagram**: Two removal methods and their use cases

#### remove(key)
[packages/orama/src/trees/flat.ts:24-26]() - Removes the entire key from the Map, effectively removing all documents with that enum value. This is a destructive operation used when an enum value is no longer valid.

#### removeDocument(id, key)
[packages/orama/src/trees/flat.ts:28-36]() - Removes a specific document ID from a key's Set. Includes cleanup logic to delete the key entirely if its Set becomes empty, preventing memory leaks from abandoned keys.

**Sources**: [packages/orama/src/trees/flat.ts:24-36]()

---

## Enum Types Support

### Scalar Enums (`enum`)

Scalar enum properties store a single categorical value per document:

```mermaid
graph LR
    subgraph "Schema Definition"
        S["schema: {<br/>  categoryId: 'enum'<br/>}"]
    end
    
    subgraph "Document Examples"
        D1["{ categoryId: 1 }"]
        D2["{ categoryId: 2 }"]
        D3["{ categoryId: 'A' }"]
    end
    
    subgraph "FlatTree Storage"
        FT["Map:<br/>  1 → Set{doc1}<br/>  2 → Set{doc2}<br/>  'A' → Set{doc3}"]
    end
    
    S --> D1
    S --> D2
    S --> D3
    D1 --> FT
    D2 --> FT
    D3 --> FT
```

**Diagram**: Scalar enum storage pattern

**Supported Value Types**:
- `string` values (e.g., `'draft'`, `'published'`)
- `number` values (e.g., `1`, `2`, `3`)
- Mixed types allowed in same property across documents

**Validation**: [packages/orama/src/components/defaults.ts:57-59]() - Ensures values are string or number types.

**Sources**: [packages/orama/src/components/defaults.ts:57-59](), [packages/orama/tests/enum.test.ts:16-33]()

### Array Enums (`enum[]`)

Array enum properties store multiple categorical values per document:

```mermaid
graph LR
    subgraph "Schema Definition"
        S["schema: {<br/>  tags: 'enum[]'<br/>}"]
    end
    
    subgraph "Document Example"
        D["{ tags: ['red', 'blue'] }"]
    end
    
    subgraph "FlatTree Storage"
        FT["Map:<br/>  'red' → Set{doc1}<br/>  'blue' → Set{doc1}"]
    end
    
    S --> D
    D --> FT
    
    Note1["Document appears in<br/>multiple Sets"]
    FT --> Note1
```

**Diagram**: Array enum storage creates multiple mappings per document

**Key Characteristics**:
- Each array element creates a separate mapping in the FlatTree
- A single document can appear in multiple Sets (one per tag)
- Enables set-based operations like `containsAll` (intersection) and `containsAny` (union)

**Validation**: [packages/orama/src/components/defaults.ts:60-68]() - Ensures array elements are string or number types.

**Sources**: [packages/orama/src/components/defaults.ts:60-68](), [packages/orama/tests/enum.test.ts:301-426]()

---

## Query Operations

### Scalar Enum Operators

The `filter` method supports three comparison operators for scalar enums:

```mermaid
graph TB
    subgraph "EnumComparisonOperator"
        EQ["eq: value<br/>Exact match"]
        IN["in: [values]<br/>Match any of list"]
        NIN["nin: [values]<br/>Exclude list"]
    end
    
    subgraph "Implementation Strategy"
        EQ_IMPL["Direct Set retrieval<br/>O(1)"]
        IN_IMPL["Union of multiple Sets<br/>O(n × m)"]
        NIN_IMPL["All docs except excluded<br/>O(k × m)"]
    end
    
    EQ --> EQ_IMPL
    IN --> IN_IMPL
    NIN --> NIN_IMPL
```

**Diagram**: Scalar enum query operators and their complexity

#### Operator: `eq`
[packages/orama/src/trees/flat.ts:60-64]()
```
where: { categoryId: { eq: 1 } }
```
Returns documents where `categoryId` exactly equals `1`. Direct Map lookup, returns the Set as an array or empty array.

#### Operator: `in`
[packages/orama/src/trees/flat.ts:65-77]()
```
where: { categoryId: { in: [1, 2, 3] } }
```
Returns documents where `categoryId` is any of the specified values. Performs set union across all matching keys.

#### Operator: `nin`
[packages/orama/src/trees/flat.ts:78-89]()
```
where: { categoryId: { nin: [1, 2] } }
```
Returns documents where `categoryId` is NOT in the specified values. Iterates all keys and unions Sets for keys not in exclude list.

**Sources**: [packages/orama/src/trees/flat.ts:50-93](), [packages/orama/tests/enum.test.ts:43-147]()

### Array Enum Operators

The `filterArr` method supports set-based operators for array enums:

```mermaid
graph TB
    subgraph "EnumArrComparisonOperator"
        CA["containsAll: [values]<br/>Document must have ALL"]
        CAny["containsAny: [values]<br/>Document must have ANY"]
    end
    
    subgraph "Set Theory"
        INT["Intersection<br/>Set₁ ∩ Set₂ ∩ Set₃"]
        UN["Union<br/>Set₁ ∪ Set₂ ∪ Set₃"]
    end
    
    subgraph "Example"
        Doc1["Doc: tags=['red','blue']"]
        Q1["containsAll: ['red','blue'] ✓"]
        Q2["containsAll: ['red','green'] ✗"]
        Q3["containsAny: ['red','green'] ✓"]
    end
    
    CA --> INT
    CAny --> UN
    Doc1 --> Q1
    Doc1 --> Q2
    Doc1 --> Q3
```

**Diagram**: Array enum operators use set theory operations

#### Operator: `containsAll`
[packages/orama/src/trees/flat.ts:105-113]()
```
where: { tags: { containsAll: ['red', 'blue'] } }
```
Returns documents containing ALL specified values. Retrieves Sets for each value and computes their intersection using `filter` on sets.

#### Operator: `containsAny`
[packages/orama/src/trees/flat.ts:114-122]()
```
where: { tags: { containsAny: ['red', 'blue'] } }
```
Returns documents containing ANY of the specified values. Retrieves Sets for each value and computes their union.

**Important Note**: Standard operators (`eq`, `in`, `nin`) throw errors when used with `enum[]` types, as demonstrated in [packages/orama/tests/enum.test.ts:380-423](). This enforces correct operator usage for array properties.

**Sources**: [packages/orama/src/trees/flat.ts:95-126](), [packages/orama/tests/enum.test.ts:318-378]()

---

## Serialization

FlatTree implements full serialization support for persistence and index transfer:

### JSON Serialization Format

```mermaid
graph LR
    subgraph "Runtime FlatTree"
        RT["Map<value, Set<id>><br/><br/>1 → Set{10, 20}<br/>2 → Set{30}"]
    end
    
    subgraph "JSON Format"
        JSON["{ numberToDocumentId: [<br/>  [1, [10, 20]],<br/>  [2, [30]]<br/>]}"]
    end
    
    subgraph "Deserialized FlatTree"
        DS["Map<value, Set<id>><br/><br/>1 → Set{10, 20}<br/>2 → Set{30}"]
    end
    
    RT -->|toJSON| JSON
    JSON -->|fromJSON| DS
```

**Diagram**: Serialization converts Maps and Sets to nested arrays for JSON compatibility

### toJSON Method
[packages/orama/src/trees/flat.ts:140-144]()

Converts the internal Map structure to a JSON-serializable format:
- Map → Array of [key, value] pairs
- Set → Array of IDs
- Result: `{ numberToDocumentId: [[key, [id1, id2]], ...] }`

### fromJSON Static Method
[packages/orama/src/trees/flat.ts:128-138]()

Reconstructs a FlatTree from JSON:
- Validates JSON structure (throws error if `numberToDocumentId` missing)
- Creates new FlatTree instance
- Rebuilds Map with Set values from arrays
- Returns fully functional FlatTree

**Integration**: Used by the persistence system during `save()` and `load()` operations as shown in [packages/orama/tests/enum.test.ts:186-234]().

**Sources**: [packages/orama/src/trees/flat.ts:128-144](), [packages/orama/tests/enum.test.ts:186-234]()

---

## Integration with Index System

### Schema Type Handling

FlatTree is automatically selected by the indexing system for enum types:

```mermaid
graph TB
    Schema["Schema Definition"]
    TypeRouter["Type Router"]
    
    String["'string' → RadixTree"]
    Number["'number' → AVLTree"]
    Boolean["'boolean' → BoolNode"]
    Enum["'enum' → FlatTree"]
    EnumArr["'enum[]' → FlatTree"]
    Geo["'geopoint' → BKDTree"]
    Vector["'vector[n]' → VectorIndex"]
    
    Schema --> TypeRouter
    TypeRouter --> String
    TypeRouter --> Number
    TypeRouter --> Boolean
    TypeRouter --> Enum
    TypeRouter --> EnumArr
    TypeRouter --> Geo
    TypeRouter --> Vector
    
    style Enum fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EnumArr fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram**: Type-to-index mapping in Orama's indexing architecture

**Sources**: [packages/orama/src/components/defaults.ts:57-68]()

### Search Pipeline Integration

FlatTree operations are invoked during WHERE clause filtering:

| Search Phase | FlatTree Role |
|--------------|---------------|
| **Query Parsing** | Determines if property is enum type |
| **Filter Execution** | Calls `filter()` or `filterArr()` methods |
| **Result Set** | Returns `InternalDocumentID[]` for set operations |
| **Intersection** | Combined with other filters using set algebra |

Example search flow:
```
search({ where: { categoryId: { eq: 1 }, tags: { containsAll: ['red'] } } })
  → FlatTree.filter({ eq: 1 }) → [10, 20, 30]
  → FlatTree.filterArr({ containsAll: ['red'] }) → [20, 40]
  → Intersection → [20]
```

**Sources**: [packages/orama/tests/enum.test.ts:236-296]()

### Sorting and Faceting Constraints

**Sorting**: Enum properties are explicitly excluded from sorting operations:
- [packages/orama/src/components/sorter.ts:97-99]() - Enum and enum[] types skip sorter registration
- Rationale: Enums represent categories without inherent ordering

**Faceting**: Enum properties fully support facet aggregation:
- [packages/orama/src/components/facets.ts:86-105]() - Handles both scalar and array enums
- [packages/orama/tests/facets.test.ts:159-213]() - Demonstrates facet counts for enum types
- Facet aggregation counts document occurrences per enum value

**Sources**: [packages/orama/src/components/sorter.ts:97-99](), [packages/orama/src/components/facets.ts:86-105](), [packages/orama/tests/facets.test.ts:159-213]()

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| `insert(key, docId)` | O(1) average | Map lookup + Set insertion |
| `find(key)` | O(1) average | Direct Map access |
| `remove(key)` | O(1) average | Map deletion |
| `removeDocument(id, key)` | O(1) average | Set deletion + conditional cleanup |
| `filter({ eq })` | O(1) | Single Set retrieval |
| `filter({ in })` | O(n × m) | n = values, m = avg Set size |
| `filter({ nin })` | O(k × m) | k = total keys, m = avg Set size |
| `filterArr({ containsAll })` | O(n × m) | Set intersection |
| `filterArr({ containsAny })` | O(n × m) | Set union |
| `getSize()` | O(k) | k = number of keys |

**Memory Efficiency**:
- No tree overhead (pointers, balancing metadata)
- Sets automatically deduplicate document IDs
- Empty Sets are cleaned up in `removeDocument`
- Sparse enums (few documents per value) are memory-efficient

**Trade-offs**:
- No range queries (unlike AVLTree)
- No fuzzy matching (unlike RadixTree)
- Optimal for discrete categorical data with exact-match queries

**Sources**: [packages/orama/src/trees/flat.ts:1-146]()

---

# Page: Other Data Structures

# Other Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components.ts](packages/orama/src/components.ts)
- [packages/orama/src/components/algorithms.ts](packages/orama/src/components/algorithms.ts)
- [packages/orama/src/components/groups.ts](packages/orama/src/components/groups.ts)
- [packages/orama/src/components/index.ts](packages/orama/src/components/index.ts)
- [packages/orama/src/methods/search-fulltext.ts](packages/orama/src/methods/search-fulltext.ts)
- [packages/orama/src/methods/search.ts](packages/orama/src/methods/search.ts)
- [packages/orama/src/trees/avl.ts](packages/orama/src/trees/avl.ts)
- [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts)
- [packages/orama/src/types.ts](packages/orama/src/types.ts)
- [packages/orama/tests/array.test.ts](packages/orama/tests/array.test.ts)
- [packages/orama/tests/create.test.ts](packages/orama/tests/create.test.ts)
- [packages/orama/tests/group.test.ts](packages/orama/tests/group.test.ts)
- [packages/orama/tests/remove.test.ts](packages/orama/tests/remove.test.ts)
- [packages/orama/tests/threshold.test.ts](packages/orama/tests/threshold.test.ts)
- [packages/orama/tests/tree.zip.test.ts](packages/orama/tests/tree.zip.test.ts)
- [packages/orama/tests/update.test.ts](packages/orama/tests/update.test.ts)
- [packages/plugin-astro/src/index.ts](packages/plugin-astro/src/index.ts)

</details>



This page documents additional data structures used in Orama's indexing system beyond the core string, numeric, and enum indexes. These specialized structures handle boolean values, geospatial coordinates, and high-dimensional vector embeddings.

For string indexing, see [Radix Tree](#5.1). For numeric indexing, see [AVL Tree](#5.2). For enum indexing, see [Flat Tree](#5.3).

## Overview

Orama's indexing system uses several specialized data structures to handle different schema types efficiently:

| Data Structure | Schema Type | Use Case | File Path |
|---|---|---|---|
| `BoolNode` | `boolean`, `boolean[]` | Boolean property filtering | `src/trees/bool.ts` |
| `BKDTree` | `geopoint` | Geospatial radius/polygon search | `src/trees/bkd.ts` |
| `VectorIndex` | `vector[n]` | Vector similarity search (HNSW) | `src/trees/vector.js` |
| `ZipTree` | `number` | Alternative numeric index (experimental) | `src/trees/zip.ts` |

These structures are instantiated during index creation based on the schema definition and stored in the `Index` object's `indexes` or `vectorIndexes` properties.

**Sources:** [packages/orama/src/components/index.ts:52-65](), [packages/orama/src/components/index.ts:138-212]()

## Data Structure Selection

```mermaid
graph TB
    Schema["Schema Definition"]
    CreateIndex["create() function"]
    
    Boolean["'boolean' or 'boolean[]'"]
    Geopoint["'geopoint'"]
    Vector["'vector[n]'"]
    Number["'number' or 'number[]'"]
    
    BoolNode["BoolNode<br/>true/false Sets"]
    BKD["BKDTree<br/>K-D Tree"]
    HNSW["VectorIndex<br/>HNSW Graph"]
    AVL["AVLTree<br/>Self-balancing BST"]
    Zip["ZipTree<br/>Randomized Treap"]
    
    Schema --> CreateIndex
    CreateIndex --> Boolean
    CreateIndex --> Geopoint
    CreateIndex --> Vector
    CreateIndex --> Number
    
    Boolean --> BoolNode
    Geopoint --> BKD
    Vector --> HNSW
    Number --> AVL
    Number -.alternative.-> Zip
    
    BoolNode --> IndexesMap["indexes: Record<string, Tree>"]
    BKD --> IndexesMap
    AVL --> IndexesMap
    Zip --> IndexesMap
    HNSW --> VectorMap["vectorIndexes: Record<string, TTree<'Vector'>>"]
```

**Sources:** [packages/orama/src/components/index.ts:138-212]()

## BoolNode

`BoolNode` provides a simple indexing structure for boolean properties, maintaining two `Set` collections for `true` and `false` values.

### Structure

```typescript
class BoolNode<V> {
  true: Set<V>
  false: Set<V>
}
```

The node stores document IDs in separate sets based on their boolean value, enabling efficient lookups and filtering.

### Operations

| Operation | Method | Complexity | Description |
|---|---|---|---|
| Insert | `node[value ? 'true' : 'false'].add(id)` | O(1) | Add document to appropriate set |
| Remove | `node[value ? 'true' : 'false'].delete(id)` | O(1) | Remove document from set |
| Filter | `operation ? idx.true : idx.false` | O(1) | Return all matching IDs |

### Integration with Index System

```mermaid
graph LR
    Insert["insert()<br/>operation"]
    Remove["remove()<br/>operation"]
    Where["searchByWhereClause()"]
    
    BoolNode["BoolNode<br/>{true: Set, false: Set}"]
    
    TrueSet["true: Set<InternalDocumentID>"]
    FalseSet["false: Set<InternalDocumentID>"]
    
    Insert --> BoolNode
    Remove --> BoolNode
    Where --> BoolNode
    
    BoolNode --> TrueSet
    BoolNode --> FalseSet
    
    TrueSet --> Results["Filtered Document IDs"]
    FalseSet --> Results
```

**Boolean Array Support:** For `boolean[]` schema types, each boolean value in the array is indexed separately, allowing documents to appear in both sets if the array contains mixed values.

**Sources:** [packages/orama/src/components/index.ts:179-181](), [packages/orama/src/components/index.ts:227-229](), [packages/orama/src/components/index.ts:332-334](), [packages/orama/src/components/index.ts:657-662]()

## ZipTree

`ZipTree` is an alternative randomized data structure for numeric indexing, implementing a treap (tree + heap) with rank-based balancing. While `AVLTree` is the default for numeric properties, `ZipTree` offers simpler implementation with probabilistic balance guarantees.

### Architecture

```mermaid
graph TB
    ZipTree["ZipTree<br/>Root Node"]
    
    Node1["ZipNode<br/>k: key<br/>v: value<br/>n: rank"]
    Node2["ZipNode<br/>k: key<br/>v: value<br/>n: rank"]
    Node3["ZipNode<br/>k: key<br/>v: value<br/>n: rank"]
    
    Parent["p: parent"]
    Left["l: left child"]
    Right["r: right child"]
    
    ZipTree --> Node1
    Node1 --> Node2
    Node1 --> Node3
    
    Node1 -.links.-> Parent
    Node1 -.links.-> Left
    Node1 -.links.-> Right
```

### Node Structure

Each `ZipNode` contains:

- `k`: Numeric key (document property value)
- `v`: Value (document ID or array of IDs)
- `n`: Random rank (for heap property)
- `l`: Left child reference
- `r`: Right child reference  
- `p`: Parent reference

**Sources:** [packages/orama/src/trees/zip.ts:3-25]()

### Key Operations

#### Insert Operation

The insert process maintains both binary search tree ordering (by key) and heap ordering (by rank):

1. **Binary Search Insertion:** Insert new node at leaf position based on key comparison
2. **Bubble Up:** Move node up tree via rotations until heap property (parent.rank ≥ child.rank) is satisfied

```mermaid
graph TB
    Insert["insert(key, value)"]
    NewNode["Create ZipNode<br/>with random rank"]
    FindPos["Navigate to leaf<br/>position by key"]
    BubbleUp["bubbleUp()<br/>Restore heap property"]
    
    Rotate["rotateLeft() or<br/>rotateRight()"]
    CheckParent["parent.rank < node.rank?"]
    UpdateRoot["Update root<br/>if node.parent == null"]
    
    Insert --> NewNode
    NewNode --> FindPos
    FindPos --> BubbleUp
    BubbleUp --> CheckParent
    CheckParent -->|Yes| Rotate
    CheckParent -->|No| UpdateRoot
    Rotate --> CheckParent
```

**Sources:** [packages/orama/src/trees/zip.ts:39-72](), [packages/orama/src/trees/zip.ts:74-86]()

#### Remove Operation

Removal works by rotating the target node down to a leaf position, then detaching it:

1. While node has children, rotate the child with higher rank up
2. When node becomes a leaf, detach from parent

**Sources:** [packages/orama/src/trees/zip.ts:124-154]()

#### Random Rank Generation

The rank is generated using geometric distribution to ensure expected O(log n) height:

```typescript
randomRank(): number {
  const r = Math.random()
  return Math.floor(Math.log(1 - r) / Math.log(1 - 0.5))
}
```

This gives each node a 50% chance of rank 0, 25% chance of rank 1, 12.5% chance of rank 2, etc.

**Sources:** [packages/orama/src/trees/zip.ts:34-37]()

### Range Query Support

`ZipTree` supports the same range operations as `AVLTree`:

| Method | Description | Implementation |
|---|---|---|
| `find(key)` | Exact match lookup | Standard BST search |
| `rangeSearch(min, max)` | Values in range [min, max] | In-order traversal with bounds |
| `greaterThan(key)` | Values > key | In-order traversal with filtering |
| `lessThan(key)` | Values < key | In-order traversal with filtering |

**Sources:** [packages/orama/src/trees/zip.ts:156-206]()

### Usage Notes

`ZipTree` is **not** currently used by default in Orama's indexing system - `AVLTree` remains the default for numeric properties. However, it demonstrates an alternative approach using randomization rather than deterministic rebalancing. The simpler code structure (no balance factor tracking) may offer advantages in certain scenarios.

## BKDTree

`BKDTree` (Block K-D Tree) is a space-partitioning data structure used for indexing geospatial coordinates (`geopoint` schema type). It enables efficient radius and polygon-based searches.

### Schema Integration

```typescript
// Schema definition
{
  name: 'string',
  location: 'geopoint'  // Triggers BKDTree creation
}

// Insert document with geopoint
insert(db, {
  name: 'Coffee Shop',
  location: { lat: 40.7128, lon: -74.0060 }
})
```

### Supported Operations

#### Radius Search

Search for documents within a given distance from a center point:

```mermaid
graph LR
    Query["WHERE clause:<br/>radius operation"]
    
    Params["coordinates: Point<br/>value: distance<br/>unit: 'km'/'m'/'mi'<br/>inside: boolean<br/>highPrecision: boolean"]
    
    BKD["BKDTree.searchByRadius()"]
    
    Distance["Distance calculation:<br/>haversineDistance() or<br/>vincentyDistance()"]
    
    Results["Array of matching<br/>document IDs"]
    
    Query --> Params
    Params --> BKD
    BKD --> Distance
    Distance --> Results
```

**Distance Units:** The tree supports `cm`, `m`, `km`, `ft`, `yd`, `mi` via `convertDistanceToMeters()` utility.

**Precision Modes:**
- **Standard (haversine):** Faster, ~0.5% error for Earth distances
- **High precision (Vincenty):** Slower, <0.01% error, accounts for Earth's ellipsoid shape

**Sources:** [packages/orama/src/components/index.ts:676-684]()

#### Polygon Search

Find documents inside or outside a polygon boundary:

```typescript
where: {
  location: {
    polygon: {
      coordinates: [
        { lat: 40.7, lon: -74.0 },
        { lat: 40.8, lon: -74.0 },
        { lat: 40.8, lon: -73.9 }
      ],
      inside: true  // or false for exterior search
    }
  }
}
```

**Sources:** [packages/orama/src/components/index.ts:687-693]()

### Distance-Based Scoring

For geosearch-only queries (WHERE clause with only geopoint filter), `BKDTree` provides distance-based scoring where closer documents receive higher scores:

```typescript
score = maxDistance - distance + 1
```

This allows search results to be naturally sorted by proximity without additional sorting operations.

**Sources:** [packages/orama/src/components/index.ts:945-976](), [packages/orama/src/components/index.ts:1004-1040]()

## VectorIndex (HNSW)

`VectorIndex` implements Hierarchical Navigable Small World (HNSW) graphs for approximate nearest neighbor search in high-dimensional vector spaces. This powers Orama's vector similarity search capabilities.

### Vector Schema Type

```typescript
schema: {
  title: 'string',
  embedding: 'vector[384]'  // 384-dimensional vector
}
```

The number in brackets specifies the vector dimensionality, which must be consistent across all documents for a given property.

### HNSW Architecture Overview

```mermaid
graph TB
    Insert["insert() operation"]
    Search["Vector similarity search"]
    
    VectorIndex["VectorIndex<br/>HNSW Graph Structure"]
    
    Layers["Multi-layer graph:<br/>Layer 0 (base)<br/>Layer 1<br/>Layer 2<br/>..."]
    
    Nodes["Nodes:<br/>InternalDocumentID +<br/>Vector embedding"]
    
    Edges["Edges:<br/>K nearest neighbors<br/>per layer"]
    
    Insert --> VectorIndex
    Search --> VectorIndex
    
    VectorIndex --> Layers
    Layers --> Nodes
    Nodes --> Edges
    
    Edges --> Greedy["Greedy search<br/>across layers"]
```

### Storage Separation

Unlike other index types, vector indexes are stored separately:

```typescript
interface Index {
  indexes: Record<string, Tree>        // Non-vector indexes
  vectorIndexes: Record<string, TTree<'Vector', VectorIndex>>  // Vector indexes
}
```

This separation reflects the fundamentally different nature of vector search (approximate nearest neighbor) versus exact/range queries for other data types.

**Sources:** [packages/orama/src/components/index.ts:67-77](), [packages/orama/src/types.ts:930-931]()

### Operations

#### Insert Vector

```typescript
insertVector(
  index: AnyIndexStore,
  prop: string,
  value: number[] | Float32Array,
  id: DocumentID,
  internalDocumentId: InternalDocumentID
): void
```

Adds a new vector to the HNSW graph, connecting it to nearby vectors in the embedding space.

**Sources:** [packages/orama/src/components/index.ts:299-307]()

#### Vector Search

Vector search uses the `mode: 'vector'` search parameter and supports two input methods:

1. **Direct vector:** Provide pre-computed embedding
2. **Term-based:** With secure proxy plugin, convert text to vector automatically

```typescript
search(db, {
  mode: 'vector',
  vector: {
    value: [0.1, 0.2, ...],  // 384-dimensional array
    property: 'embedding'
  },
  similarity: 0.8  // Minimum similarity threshold (0-1)
})
```

### Similarity Metrics

The vector index supports multiple distance/similarity metrics:

- **Cosine similarity:** Measures angle between vectors (common for embeddings)
- **Euclidean distance:** L2 norm distance in vector space

These are configured during index creation and determine how "closeness" is calculated during search.

### Integration with Hybrid Search

`VectorIndex` works seamlessly with hybrid search mode, allowing combination of full-text and vector search results:

```typescript
search(db, {
  mode: 'hybrid',
  term: 'noise cancelling headphones',  // Full-text component
  vector: {
    value: embedding,                   // Vector component
    property: 'embedding'
  },
  hybridWeights: {
    text: 0.5,    // Weight for full-text scores
    vector: 0.5   // Weight for vector scores
  }
})
```

**Sources:** [packages/orama/src/types.ts:505-644]()

## Index Type Mapping Summary

```mermaid
graph LR
    subgraph "Schema Types"
        String["'string'"]
        Number["'number'"]
        Boolean["'boolean'"]
        Enum["'enum'"]
        Geo["'geopoint'"]
        Vector["'vector[n]'"]
    end
    
    subgraph "Data Structures"
        Radix["RadixTree"]
        AVL["AVLTree"]
        Bool["BoolNode"]
        Flat["FlatTree"]
        BKD["BKDTree"]
        HNSW["VectorIndex"]
    end
    
    subgraph "Storage"
        IndexMap["indexes: Record<string, Tree>"]
        VectorMap["vectorIndexes: Record<string, TTree>"]
    end
    
    String --> Radix
    Number --> AVL
    Boolean --> Bool
    Enum --> Flat
    Geo --> BKD
    Vector --> HNSW
    
    Radix --> IndexMap
    AVL --> IndexMap
    Bool --> IndexMap
    Flat --> IndexMap
    BKD --> IndexMap
    
    HNSW --> VectorMap
```

**Sources:** [packages/orama/src/components/index.ts:138-212](), [packages/orama/src/components/index.ts:781-858]()

---

# Page: Sorting System

# Sorting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/defaults.ts](packages/orama/src/components/defaults.ts)
- [packages/orama/src/components/facets.ts](packages/orama/src/components/facets.ts)
- [packages/orama/src/components/sorter.ts](packages/orama/src/components/sorter.ts)
- [packages/orama/src/trees/flat.ts](packages/orama/src/trees/flat.ts)
- [packages/orama/tests/enum.test.ts](packages/orama/tests/enum.test.ts)
- [packages/orama/tests/facets.test.ts](packages/orama/tests/facets.test.ts)
- [packages/orama/tests/sort.test.ts](packages/orama/tests/sort.test.ts)

</details>



## Overview

The Sorting System in Orama provides efficient result ordering based on document properties. The system is implemented through the `ISorter` component interface and the `Sorter` implementation, which maintain pre-sorted data structures for all sortable properties to enable O(log n) sorting during search operations.

Sorting is supported for scalar types (`string`, `number`, `boolean`) and respects locale-specific collation rules for strings. The system uses lazy evaluation for sorting and deletion operations to minimize overhead during document insertion and removal.

Sources: [packages/orama/src/components/sorter.ts:1-385]()
</thinking>

## ISorter Component Interface

The sorting functionality is exposed through the `ISorter` interface, which defines the contract for sortable components:

```typescript
interface ISorter<T> {
  create(orama, sharedInternalDocumentStore, schema, config?): T
  insert(sorter, prop, id, value): void
  remove(sorter, prop, id): void
  save(sorter): unknown
  load(sharedInternalDocumentStore, raw): T
  sortBy(sorter, docIds, by): [DocumentID, number][]
  getSortableProperties(sorter): string[]
  getSortablePropertiesWithTypes(sorter): Record<string, SortType>
}
```

The `createSorter()` factory function returns an implementation of this interface. The `Sorter` type represents the internal state maintained by the component.

Sources: [packages/orama/src/components/sorter.ts:373-384]()

## Component Architecture

The sorting system integrates with Orama's component-based architecture through the `ISorter` interface:

**Component Integration Diagram**

```mermaid
graph TB
    subgraph "Public API"
        CreateAPI["create()"]
        SearchAPI["search()"]
        InsertAPI["insert()"]
        RemoveAPI["remove()"]
    end
    
    subgraph "ISorter Implementation"
        CreateSorter["createSorter()"]
        SorterInstance["Sorter instance"]
        CreateFn["create()"]
        InsertFn["insert()"]
        RemoveFn["remove()"]
        SortByFn["sortBy()"]
        SaveFn["save()"]
        LoadFn["load()"]
    end
    
    subgraph "Internal State"
        PropertySorts["sorts: Record<string, PropertySort>"]
        SortableProps["sortableProperties: string[]"]
        SharedStore["sharedInternalDocumentStore"]
    end

    CreateAPI --> CreateFn
    CreateFn --> SorterInstance
    InsertAPI --> InsertFn
    InsertFn --> PropertySorts
    RemoveAPI --> RemoveFn
    RemoveFn --> PropertySorts
    SearchAPI --> SortByFn
    SortByFn --> PropertySorts
    SorterInstance --> PropertySorts
    SorterInstance --> SortableProps
    SorterInstance --> SharedStore
    CreateSorter --> CreateFn
    CreateSorter --> InsertFn
    CreateSorter --> RemoveFn
    CreateSorter --> SortByFn
    CreateSorter --> SaveFn
    CreateSorter --> LoadFn
```

Sources: [packages/orama/src/components/sorter.ts:33-41](), [packages/orama/src/components/sorter.ts:373-384]()

## PropertySort Data Structure

The `PropertySort` structure maintains the sorting state for a single property. Each sortable property in the schema has its own `PropertySort` instance:

**PropertySort Structure Diagram**

```mermaid
classDiagram
    class Sorter {
        +InternalDocumentIDStore sharedInternalDocumentStore
        +boolean isSorted
        +string language
        +boolean enabled
        +string[] sortableProperties
        +Record~string_SortType~ sortablePropertiesWithTypes
        +Record~string_PropertySort~ sorts
    }
    
    class PropertySort~K~ {
        +Map~InternalDocumentID_number~ docs
        +Array~InternalDocumentID_K~ orderedDocs
        +Map~InternalDocumentID_boolean~ orderedDocsToRemove
        +SortType type
    }
    
    class SerializablePropertySort~K~ {
        +Record~string_number~ docs
        +Array~InternalDocumentID_K~ orderedDocs
        +SortType type
    }
    
    Sorter "1" *-- "*" PropertySort: sorts
    PropertySort ..> SerializablePropertySort: serializes to
```

The `PropertySort<K>` structure contains three key data structures:

| Field | Type | Purpose |
|-------|------|---------|
| `docs` | `Map<InternalDocumentID, number>` | Maps document ID to its index in `orderedDocs` for O(1) position lookup |
| `orderedDocs` | `[InternalDocumentID, K][]` | Array of [docId, value] tuples that can be sorted |
| `orderedDocsToRemove` | `Map<InternalDocumentID, boolean>` | Marks documents for lazy deletion |
| `type` | `SortType` | The property type: `'string'`, `'number'`, or `'boolean'` |

Sources: [packages/orama/src/components/sorter.ts:22-31](), [packages/orama/src/components/sorter.ts:33-41]()

## Supported Data Types

Orama's sorting functionality supports the following data types:

| Data Type | Sort Implementation | Sort Order Behavior |
|-----------|---------------------|---------------------|
| string    | Uses `localeCompare` with language support | Alphabetical order (respects locale) |
| number    | Direct numerical comparison | Numerical order |
| boolean   | boolean conversion to numeric | `false` before `true` |

Notably, the following data types cannot be sorted:

- Arrays (`string[]`, `number[]`, `boolean[]`, `enum[]`)
- Enums (`enum`)
- Geopoints (`geopoint`)
- Vector data (`vector[n]`)

Sources: [packages/orama/src/components/sorter.ts:166-195](), [packages/orama/src/components/sorter.ts:82-109]()

## Sort Order Configuration

When performing a search with sorting, two sorting orders are supported:

| Order | Description | Default |
|-------|-------------|---------|
| `ASC` | Ascending order (smallest/first values first) | ✓ |
| `DESC` | Descending order (largest/last values first) |   |

```javascript
// Example usage:
search(db, {
  sortBy: {
    property: "year",
    order: "DESC"  // Optional, defaults to "ASC"
  }
})
```

Sources: [packages/orama/tests/sort.test.ts:47-61](), [packages/orama/tests/sort.test.ts:20-45]()

## How Sorting Works

The sorting mechanism in Orama follows a multi-step process:

```mermaid
flowchart TD
    subgraph "Initialization"
        Create["create()"] --> SchemaAnalysis["Analyze Schema"]
        SchemaAnalysis --> SortableProps["Identify Sortable Properties"]
        SortableProps --> InitStructures["Initialize Sort Structures"]
    end
    
    subgraph "Document Operations"
        Insert["insert()"] --> AddToSort["Add Document to Sort Structures"]
        Remove["remove()"] --> MarkForRemoval["Mark Document for Removal"]
    end
    
    subgraph "Search Operations"
        SearchReq["search() with sortBy"] --> EnsureRemoved["Remove Deleted Documents"]
        EnsureRemoved --> EnsureSorted["Sort Property if Needed"]
        EnsureSorted --> SortResults["Sort Result Documents"]
    end
```

Sources: [packages/orama/src/components/sorter.ts:152-205](), [packages/orama/src/components/sorter.ts:130-151](), [packages/orama/src/components/sorter.ts:239-283]()

### Initialization

When an Orama instance is created, the sorter component:

1. Analyzes the schema to identify sortable properties (scalar types)
2. Creates sort data structures for each sortable property
3. Configures locale settings for string sorting based on the language

Sources: [packages/orama/src/components/sorter.ts:43-113](), [packages/orama/src/components/sorter.ts:115-128]()

### Document Operations

When documents are inserted, updated, or removed:

1. **Insert**: For each sortable property, the document ID and property value are added to the sort data structures
2. **Update**: The document is removed and then re-inserted with new values
3. **Remove**: The document is marked for removal from the sort data structures (lazy removal)

The `isSorted` flag is set to `false` whenever documents are inserted or removed to indicate that sorting needs to be performed before the next search.

Sources: [packages/orama/src/components/sorter.ts:130-151](), [packages/orama/src/components/sorter.ts:224-237]()

### Sorting Process

The sorting process is triggered by `ensureIsSorted()` and `ensurePropertyIsSorted()`:

**Sorting Flow Diagram**

```mermaid
sequenceDiagram
    participant sortBy
    participant ensureIsSorted
    participant ensurePropertyIsSorted
    participant PropertySort
    participant stringSort/numberSort/booleanSort
    
    sortBy->>ensureIsSorted: Check if sorting needed
    ensureIsSorted->>ensurePropertyIsSorted: For each property
    ensurePropertyIsSorted->>PropertySort: Select sort predicate by type
    alt type === 'string'
        ensurePropertyIsSorted->>stringSort: Use localeCompare with language
    else type === 'number'
        ensurePropertyIsSorted->>numberSort: Use numeric subtraction
    else type === 'boolean'
        ensurePropertyIsSorted->>booleanSort: Use boolean conversion
    end
    PropertySort->>PropertySort: Sort orderedDocs array
    PropertySort->>PropertySort: Update docs Map with new positions
    ensurePropertyIsSorted-->>sortBy: Property sorted
```

The sorting predicates are defined as:

| Type | Function | Implementation |
|------|----------|----------------|
| `string` | `stringSort()` | `value[1].localeCompare(d[1], getLocale(language))` |
| `number` | `numberSort()` | `value[1] - d[1]` |
| `boolean` | `booleanSort()` | `d[1] ? -1 : 1` (false before true) |

After sorting, the `docs` Map is updated so each document ID maps to its new position in `orderedDocs`. This enables O(1) position lookup during the `sortBy()` operation.

Sources: [packages/orama/src/components/sorter.ts:166-206](), [packages/orama/src/components/sorter.ts:152-164]()

## Locale-Aware String Sorting

String sorting uses `localeCompare()` with locale-specific collation rules. The locale is determined by the `language` property stored in the `Sorter` instance, which is obtained from `orama.tokenizer.language` during initialization.

The `stringSort()` function implementation:

```typescript
function stringSort(
  language: string | undefined,
  value: [InternalDocumentID, SortValue],
  d: [InternalDocumentID, SortValue]
): number {
  return (value[1] as string).localeCompare(d[1] as string, getLocale(language))
}
```

The `getLocale()` function from the tokenizer component maps Orama language names to BCP 47 locale tags. For example, Norwegian text is sorted using Norwegian collation rules where 'æ', 'ø', and 'å' are placed after 'z'.

**Example**: With `language: 'norwegian'`, the string sequence `['å', 'a', 'ø', 'o', 'æ']` sorts to `['a', 'o', 'æ', 'ø', 'å']` following Norwegian alphabetical order.

Sources: [packages/orama/src/components/sorter.ts:166-172](), [packages/orama/src/components/sorter.ts:51](), [packages/orama/tests/sort.test.ts:215-244]()

## ensureOrderedDocsAreDeleted Implementation

The `ensureOrderedDocsAreDeleted()` and `ensureOrderedDocsAreDeletedByProperty()` functions implement lazy deletion for removed documents:

```typescript
function ensureOrderedDocsAreDeletedByProperty(sorter: Sorter, prop: string): void {
  const s = sorter.sorts[prop]
  
  if (!s.orderedDocsToRemove.size) return
  
  s.orderedDocs = s.orderedDocs.filter((doc) => !s.orderedDocsToRemove.has(doc[0]))
  s.orderedDocsToRemove.clear()
}
```

When a document is removed via `remove()`, it is marked in `orderedDocsToRemove` rather than immediately removed from `orderedDocs`. The actual filtering happens:

1. Before sorting (in `sortBy()`)
2. Before serialization (in `save()`)
3. During document updates (in `insert()` when updating)

This lazy deletion strategy avoids O(n) array operations during document removal, deferring the cost until it's necessary.

Sources: [packages/orama/src/components/sorter.ts:208-222](), [packages/orama/src/components/sorter.ts:224-237](), [packages/orama/src/components/sorter.ts:145-147]()

## Performance Characteristics

The sorting system's performance characteristics:

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| Insert document | O(1) | Appends to `orderedDocs`, updates `docs` Map |
| Remove document | O(1) | Marks in `orderedDocsToRemove` |
| Position lookup | O(1) | Direct Map access in `docs` |
| Sort property | O(n log n) | Only when `isSorted` is false |
| Lazy deletion | O(n) | Filters `orderedDocs` array |

**Optimization Strategies**:

1. **Lazy sorting**: The `isSorted` flag prevents redundant sorting. Sorting only occurs when `sortBy()` is called and `isSorted` is false.
2. **Lazy deletion**: Documents are marked for removal and filtered only when necessary, avoiding repeated O(n) operations.
3. **Indexed positions**: The `docs` Map enables O(1) position lookup during result sorting.
4. **Insertion-order independence**: The implementation ensures consistent sort order regardless of document insertion sequence.

Sources: [packages/orama/src/components/sorter.ts:152-164](), [packages/orama/src/components/sorter.ts:130-151](), [packages/orama/tests/sort.test.ts:556-616](), [packages/orama/tests/sort.test.ts:619-674]()

## Configuration Options

When creating an Orama instance, you can configure the sorting component with the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `enabled` | Whether sorting functionality is enabled | `true` |
| `unsortableProperties` | Array of property paths to exclude from sorting | `[]` |

Example configuration:

```javascript
const db = create({
  schema: { /* ... */ },
  sort: {
    enabled: true,
    unsortableProperties: ['meta.tags', 'description']
  }
})
```

If sorting is disabled, attempting to use `sortBy` in a search will throw an error with code `SORT_DISABLED`.

Sources: [packages/orama/src/components/sorter.ts:115-128](), [packages/orama/tests/sort.test.ts:515-554]()

## Custom Sorting Functions

In addition to property-based sorting, Orama also supports custom sorting functions:

```javascript
const results = await search(db, {
  sortBy: (a, b) => {
    // a and b are tuples: [id, score, document]
    return (a[2].property || '').localeCompare(b[2].property || '')
  }
})
```

Custom sorting functions receive document tuples `[id, score, document]` and should return a comparison number (-1, 0, or 1) as with standard JavaScript array sorting.

Sources: [packages/orama/tests/sort.test.ts:433-460]()

## sortBy Implementation

The `sortBy()` function implements the actual result ordering:

**sortBy Algorithm Diagram**

```mermaid
flowchart TD
    Start["sortBy(sorter, docIds, by)"] --> CheckEnabled["Check sorter.enabled"]
    CheckEnabled -->|disabled| ThrowError["Throw SORT_DISABLED error"]
    CheckEnabled -->|enabled| GetProperty["Extract property and order from by"]
    GetProperty --> ValidateProperty["Check if property in sorter.sorts"]
    ValidateProperty -->|not found| ThrowUnknown["Throw UNABLE_TO_SORT_ON_UNKNOWN_FIELD"]
    ValidateProperty -->|found| CleanUp["ensureOrderedDocsAreDeletedByProperty()"]
    CleanUp --> EnsureSorted["ensureIsSorted()"]
    EnsureSorted --> SortDocIds["Sort docIds array"]
    SortDocIds --> ComparePositions["Compare positions in docs Map"]
    ComparePositions --> HandleUnindexed["Unindexed docs go to end"]
    HandleUnindexed --> ApplyOrder["Apply ASC or DESC order"]
    ApplyOrder --> Return["Return sorted docIds"]
```

The sorting algorithm:

1. Validates that the property exists in `sorter.sorts`
2. Removes deleted documents from the property
3. Ensures the property is sorted
4. Sorts the input `docIds` array by comparing positions in `docs` Map
5. Documents not in the Map (unindexed) are placed at the end
6. Applies ascending or descending order based on `by.order`

**Position Comparison Logic**:
```typescript
const indexOfA = s.docs.get(getInternalDocumentId(sorter.sharedInternalDocumentStore, a[0]))
const indexOfB = s.docs.get(getInternalDocumentId(sorter.sharedInternalDocumentStore, b[0]))

if (!isAIndexed && !isBIndexed) return 0    // Both unindexed: equal
if (!isAIndexed) return 1                    // A unindexed: A > B
if (!isBIndexed) return -1                   // B unindexed: A < B

return isDesc ? indexOfB - indexOfA : indexOfA - indexOfB
```

Sources: [packages/orama/src/components/sorter.ts:239-283]()

## Serialization and Persistence

The sorter implements `save()` and `load()` methods for serialization:

**save() Process**:
1. Calls `ensureOrderedDocsAreDeleted()` to clean up deleted documents
2. Calls `ensureIsSorted()` to ensure consistent state
3. Converts each `PropertySort` to `SerializablePropertySort` by converting the `docs` Map to a plain object
4. Returns a serializable representation

**load() Process**:
1. Recreates `PropertySort` structures from serialized data
2. Converts serialized `docs` objects back to Map instances
3. Restores the `sharedInternalDocumentStore` reference

When sorting is disabled (`enabled: false`), the serialized format simply stores `{ enabled: false }` to minimize storage overhead.

Sources: [packages/orama/src/components/sorter.ts:301-370](), [packages/orama/tests/sort.test.ts:465-513](), [packages/orama/tests/sort.test.ts:515-554]()

## Integration with Search and Document Operations

The sorting system integrates with core Orama operations:

**Document Lifecycle Integration**

```mermaid
sequenceDiagram
    participant API as "Public API"
    participant Index as "Index Component"
    participant Sorter as "Sorter Component"
    participant PropertySort as "PropertySort Structures"
    
    rect rgb(240, 240, 240)
        note over API,PropertySort: Insert Operation
        API->>Index: insert(db, document)
        Index->>Sorter: insert(sorter, prop, id, value)
        Sorter->>PropertySort: Check orderedDocsToRemove
        alt Document being updated
            Sorter->>PropertySort: ensureOrderedDocsAreDeletedByProperty()
        end
        Sorter->>PropertySort: Push to orderedDocs
        Sorter->>PropertySort: Set position in docs Map
        Sorter->>Sorter: Set isSorted = false
    end
    
    rect rgb(240, 240, 240)
        note over API,PropertySort: Remove Operation
        API->>Index: remove(db, id)
        Index->>Sorter: remove(sorter, prop, id)
        Sorter->>PropertySort: Delete from docs Map
        Sorter->>PropertySort: Mark in orderedDocsToRemove
    end
    
    rect rgb(240, 240, 240)
        note over API,PropertySort: Search with Sorting
        API->>Index: search(db, {sortBy})
        Index->>Sorter: sortBy(sorter, docIds, by)
        Sorter->>PropertySort: ensureOrderedDocsAreDeletedByProperty()
        Sorter->>PropertySort: ensureIsSorted()
        PropertySort->>PropertySort: Sort orderedDocs if needed
        Sorter->>Sorter: Sort docIds by position
        Sorter-->>API: Return sorted results
    end
```

Sources: [packages/orama/src/components/sorter.ts:130-151](), [packages/orama/src/components/sorter.ts:224-237](), [packages/orama/src/components/sorter.ts:239-283]()

## Example Use Cases

The sorting functionality enables several common search result ordering patterns:

1. **Chronological ordering**: Sort by date/time fields (stored as numbers)
2. **Alphabetical listing**: Sort by title, name, or other string properties
3. **Numerical ranking**: Sort by price, rating, or other numerical values
4. **Boolean filtering priority**: Sort by availability, status, or other boolean properties
5. **Nested property sorting**: Sort by properties within nested objects

Each of these use cases can be applied in either ascending or descending order as needed.

Sources: [packages/orama/tests/sort.test.ts:1-690]()

---

# Page: Orama Cloud Integration

# Orama Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [packages/plugin-secure-proxy/package.json](packages/plugin-secure-proxy/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



Orama provides flexible deployment options that allow applications to use either self-hosted (OSS) search indexes or cloud-managed infrastructure. The integration layer enables seamless switching between these deployment modes with minimal code changes, while providing additional capabilities like RAG-powered conversational AI and secure client-side embedding generation.

For information about the core search engine functionality, see [Core Search Engine](#2).

## Deployment Architecture

The Orama ecosystem supports two primary deployment models that can be configured at build time or runtime. Both modes use the same core search engine but differ in where indexes are hosted and how queries are executed.

### Dual Deployment Model

```mermaid
graph TB
    subgraph "Application Build Time"
        PluginConfig["Plugin Configuration<br>(e.g., Docusaurus)"]
        CloudCheck{"cloud config<br>present?"}
    end
    
    subgraph "Cloud Deployment Path"
        CloudSync["CloudManager.index()"]
        CloudDeploy["index.deploy()"]
        CloudEndpoint["Cloud API Endpoint"]
    end
    
    subgraph "OSS Deployment Path"
        OSSCreate["create() + insertMultiple()"]
        OSSSave["save() + gzip"]
        OSSStatic["Static Index File<br>(orama-search-index-*.json.gz)"]
    end
    
    subgraph "Client Runtime"
        BrowserInit["Browser Initialization"]
        CloudClient["CollectionManager<br>or OramaClient"]
        OSSClient["create() + load()"]
        Search["search() execution"]
    end
    
    PluginConfig --> CloudCheck
    CloudCheck -->|"Yes"| CloudSync
    CloudCheck -->|"No"| OSSCreate
    
    CloudSync --> CloudDeploy
    CloudDeploy --> CloudEndpoint
    
    OSSCreate --> OSSSave
    OSSSave --> OSSStatic
    
    BrowserInit --> CloudClient
    BrowserInit --> OSSClient
    
    CloudClient --> CloudEndpoint
    OSSClient --> OSSStatic
    
    CloudClient --> Search
    OSSClient --> Search
```

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()
- [packages/plugin-docusaurus-v3/src/index.ts:174-189]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-125]()

### Framework Plugin Integration Architecture

Framework plugins like `@orama/plugin-docusaurus-v3` implement the dual-mode pattern by detecting configuration at build time and initializing the appropriate client at runtime.

```mermaid
graph TB
    subgraph "Build Time (Docusaurus)"
        AllContent["allContentLoaded hook"]
        FetchDocs["fetchOramaDocs()"]
        ValidateCloud["validateCloudConfiguration()"]
        CloudPath["syncOramaIndex()"]
        OSSPath["createOramaGzip()"]
        SetGlobal["actions.setGlobalData()"]
    end
    
    subgraph "Runtime (Browser)"
        UseOrama["useOrama() hook"]
        LoadCheck{"isCloudData()?"}
        InitCloud["new CollectionManager()"]
        InitOSS["fetch + ungzip + load()"]
        SearchBox["OramaSearchBox component"]
    end
    
    AllContent --> FetchDocs
    FetchDocs --> ValidateCloud
    ValidateCloud -->|"cloudConfig"| CloudPath
    ValidateCloud -->|"no cloudConfig"| OSSPath
    CloudPath --> SetGlobal
    OSSPath --> SetGlobal
    
    SetGlobal -.oramaMode.-> UseOrama
    UseOrama --> LoadCheck
    LoadCheck -->|"cloud"| InitCloud
    LoadCheck -->|"oss"| InitOSS
    InitCloud --> SearchBox
    InitOSS --> SearchBox
```

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:311-379]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-128]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:1-141]()

## Cloud vs OSS Deployment

The choice between cloud and OSS deployment depends on application requirements, infrastructure preferences, and feature needs.

### Configuration Comparison

| Aspect | OSS Mode | Cloud Mode |
|--------|----------|------------|
| **Index Storage** | Static file (gzipped JSON) | Hosted on Orama Cloud infrastructure |
| **Build-time Action** | `create()` + `save()` + gzip | `CloudManager.index().insert()` + `deploy()` |
| **Runtime Action** | `fetch()` + `ungzip()` + `load()` | Initialize `CollectionManager` or endpoint config |
| **Search Execution** | Local `search()` call | API request to cloud endpoint |
| **Answer Engine** | Not available | Available via `createAnswerSession()` |
| **Analytics** | Optional `pluginAnalytics()` | Built-in analytics |
| **Scalability** | Limited to client resources | Auto-scaling cloud infrastructure |
| **Offline Support** | Fully offline-capable | Requires network connectivity |

Sources:
- [packages/plugin-docusaurus-v3/src/types.ts:8-66]()
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()

### Cloud Mode Configuration

Cloud mode is configured by providing a `cloud` configuration object with either a legacy `indexId` or newer `collectionId`:

```typescript
// Legacy Orama Cloud configuration
const cloudConfig: CloudConfig = {
  apiKey: "your-api-key",
  indexId: "your-index-id",
  deploy: DeployType.DEFAULT // or DeployType.SNAPSHOT_ONLY
}

// OramaCore configuration
const cloudConfig: CloudConfig = {
  apiKey: "your-api-key",
  collectionId: "your-collection-id"
}
```

The presence of `collectionId` determines whether to use the newer OramaCore API or the legacy Orama Cloud API.

Sources:
- [packages/plugin-docusaurus-v3/src/types.ts:3-14]()
- [packages/plugin-docusaurus-v3/src/index.ts:123-158]()

### OSS Mode Build Process

In OSS mode, the build process creates a static search index file:

1. **Index Creation**: `createOramaInstance()` creates an Orama instance with the preset schema
2. **Data Insertion**: `insertMultiple()` populates the index with documents
3. **Serialization**: `save()` serializes the index to a JSON structure
4. **Compression**: `gzip()` compresses the JSON for efficient transfer
5. **Output**: File saved as `orama-search-index-current.json.gz`

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:174-189]()
- [packages/plugin-docusaurus-v3/src/utils.ts:53-64]()

### Cloud Mode Build Process

In cloud mode, the build process syncs data to Orama Cloud:

1. **Validation**: `validateCloudConfiguration()` ensures required fields are present
2. **API Initialization**: `CloudManager` or `CollectionManager` is initialized
3. **Index Reset**: `index.empty()` clears existing data (if deploying)
4. **Batch Insertion**: `insertChunkDocumentsIntoIndex()` uploads documents in batches of 50
5. **Deployment**: `index.deploy()` makes changes live (optional based on `deploy` config)

Sources:
- [packages/plugin-docusaurus-v3/src/index.ts:116-159]()
- [packages/plugin-docusaurus-v3/src/index.ts:161-172]()
- [packages/plugin-docusaurus-v3/src/index.ts:284-309]()

## Client Abstraction Layer

The `@orama/switch` package provides a unified query interface that works across multiple Orama backends: Orama Cloud, OramaCore, and local Orama JS instances.

### Switch Package Architecture

```mermaid
graph TB
    subgraph "Application Code"
        AppQuery["Unified search() call"]
    end
    
    subgraph "@orama/switch"
        Switch["OramaSwitch<br>Backend Detection"]
    end
    
    subgraph "Backend Implementations"
        CloudBackend["@oramacloud/client<br>Legacy Orama Cloud"]
        CoreBackend["@orama/core<br>OramaCore Collections"]
        JSBackend["@orama/orama<br>Local JS Instance"]
    end
    
    AppQuery --> Switch
    Switch --> CloudBackend
    Switch --> CoreBackend
    Switch --> JSBackend
```

The switch package detects the backend type at initialization and routes queries to the appropriate implementation, abstracting away differences in API signatures.

Sources:
- [pnpm-lock.yaml:715-735]()

## Secure Proxy Plugin

The `@orama/plugin-secure-proxy` package enables secure client-side AI integrations by proxying embedding generation and other AI operations through Orama Cloud infrastructure, preventing API key exposure in client applications.

### Secure Proxy Architecture

```mermaid
graph TB
    subgraph "Client Application"
        ClientCode["User Query"]
        SecureProxy["@orama/plugin-secure-proxy"]
    end
    
    subgraph "Orama Cloud Infrastructure"
        ProxyEndpoint["Secure Proxy Endpoint"]
        EmbedGen["Embedding Generation"]
        AIModels["AI Models<br>(OpenAI, etc.)"]
    end
    
    ClientCode --> SecureProxy
    SecureProxy -->|"Request without API keys"| ProxyEndpoint
    ProxyEndpoint --> EmbedGen
    EmbedGen --> AIModels
    AIModels -->|"Generated embeddings"| ProxyEndpoint
    ProxyEndpoint -->|"Embeddings"| SecureProxy
    SecureProxy --> ClientCode
```

This architecture keeps sensitive API keys server-side while allowing client applications to leverage AI capabilities for vector search without security risks.

Sources:
- [packages/plugin-secure-proxy/package.json:1-61]()
- [pnpm-lock.yaml:614-649]()

### Integration with @oramacloud/client

The secure proxy plugin depends on `@oramacloud/client` for communication with Orama Cloud services:

```typescript
// From plugin-secure-proxy/package.json
{
  "dependencies": {
    "@oramacloud/client": "^1.3.11"
  }
}
```

This dependency enables the plugin to use Orama Cloud's embedding generation services without exposing API keys in client-side code.

Sources:
- [packages/plugin-secure-proxy/package.json:58-60]()

## Answer Engine Integration

The Answer Engine provides RAG (Retrieval Augmented Generation) capabilities, allowing applications to create conversational AI experiences on top of search indexes. This feature is only available in cloud mode.

### AnswerSession Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "OramaClient<br>(@oramacloud/client)"
    participant Session as "AnswerSession"
    participant Cloud as "Orama Cloud<br>Answer Engine API"
    
    App->>Client: createAnswerSession(config)
    Client->>Session: new AnswerSession()
    
    App->>Session: ask("What is Orama?")
    Session->>Cloud: POST /answer
    Cloud->>Cloud: Retrieve relevant documents
    Cloud->>Cloud: Generate contextualized answer
    Cloud-->>Session: Streaming response
    Session-->>App: onMessageChange events
    Session-->>App: onSourceChange events
    Session-->>App: Final answer + sources
```

### Answer Session Configuration

The Answer Engine can be configured with various options to customize the conversational experience:

| Configuration | Purpose | Example |
|---------------|---------|---------|
| `userContext` | Provides context about the user | "The user is a developer learning Orama" |
| `inferenceType` | Sets the type of inference | "documentation", "general", etc. |
| `systemPrompt` | Custom system prompt for AI | "You are a helpful search assistant" |
| `events.onMessageChange` | Handles streaming message updates | `(messages) => updateUI(messages)` |
| `events.onSourceChange` | Handles source document updates | `(sources) => displaySources(sources)` |

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:1-141]()

### Chat Feature Availability

The chat/answer engine feature is conditionally enabled based on deployment mode:

```typescript
// From useOrama.ts
setSearchBoxConfig({
  basic: {
    ...searchBoxBasicConfig,
    facetProperty: 'category',
    disableChat: !isCloudData(oramaData) // Disabled in OSS mode
  },
  custom: oramaData.searchbox ?? {}
})
```

This ensures that the chat interface is only shown when connected to Orama Cloud, as the Answer Engine functionality requires cloud infrastructure.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:108-116]()

## Framework Integration: Docusaurus Example

The Docusaurus v3 plugin (`@orama/plugin-docusaurus-v3`) demonstrates a complete integration pattern that supports both deployment modes.

### Runtime Initialization Differences

```mermaid
graph TB
    subgraph "Cloud Initialization Path"
        CloudData["indexConfig from globalData"]
        CheckCollection{"collectionId<br>present?"}
        NewAPI["new CollectionManager({<br>collectionID, apiKey})"]
        LegacyAPI["endpoint + api_key config"]
        CloudSearch["OramaSearchBox with<br>collectionManager or endpoint"]
    end
    
    subgraph "OSS Initialization Path"
        FetchGzip["fetch(orama-search-index-current.json.gz)"]
        Ungzip["ungzip(buffer)"]
        Parse["JSON.parse()"]
        CreateDB["create({ schema, plugins })"]
        LoadDB["load(db, parsedData)"]
        OSSSearch["OramaSearchBox with<br>clientInstance"]
    end
    
    CheckCollection -->|"Yes"| NewAPI
    CheckCollection -->|"No"| LegacyAPI
    NewAPI --> CloudSearch
    LegacyAPI --> CloudSearch
    
    FetchGzip --> Ungzip
    Ungzip --> Parse
    Parse --> CreateDB
    CreateDB --> LoadDB
    LoadDB --> OSSSearch
```

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:30-55]()

### Version Filtering Implementation

The Docusaurus plugin implements version-aware search by adding version filters to queries. The filter format differs between cloud backends:

```typescript
// Format search params based on backend
function formatSearchParams(versionName: string, collectionManager: CollectionManager | undefined) {
  if (collectionManager) {
    // OramaCore format
    return {
      version: versionName
    }
  }
  
  // Legacy Orama Cloud format
  return {
    version: { eq: versionName }
  }
}
```

This abstraction allows the same component to work with both OramaCore's query DSL and the legacy Orama Cloud API.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:33-45]()
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:87-118]()

### Plugin Analytics Integration

The Docusaurus plugin conditionally includes the analytics plugin based on configuration:

```typescript
function getOramaPlugins(plugins: OramaPlugins | undefined): any[] {
  const pluginsArray = []
  
  if (plugins?.analytics) {
    pluginsArray.push(
      pluginAnalytics({
        apiKey: plugins.analytics.apiKey,
        indexId: plugins.analytics.indexId,
        enabled: plugins.analytics.enabled
      })
    )
  }
  
  return pluginsArray
}
```

This allows users to optionally track search analytics even in OSS mode by configuring the analytics plugin.

Sources:
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:14-28]()
- [packages/plugin-docusaurus-v3/src/types.ts:16-18]()

## Search Capabilities

### Full-text Search

Full-text search uses traditional keyword-based search techniques to find documents that match specific terms. It's optimized for exact and partial matching of keywords.

```javascript
const results = await client.search({
  term: "red shoes",
  mode: "fulltext",  // default mode
  properties: ["title", "description"],  // optional
  where: {
    price: {
      gt: 99.99,
    },
  },
  sortBy: {
    property: "rating",
    order: "desc"
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Vector Search

Vector search uses embedding vectors to find semantically similar documents, even if they don't share the same keywords. This enables more natural language understanding in search queries.

```javascript
const results = await client.search({
  term: "affordable footwear for hiking",
  mode: "vector",
  limit: 20,
  where: {
    category: "outdoor",
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/vector-search.mdx]()

### Hybrid Search

Hybrid search combines full-text and vector search to leverage the strengths of both approaches. It's particularly effective for queries that have both keyword specificity and semantic meaning.

```javascript
const results = await client.search({
  term: "lightweight waterproof trail shoes",
  mode: "hybrid",
  facets: {
    "brand": {
      limit: 5,
      order: "DESC",
    },
    "price": {
      ranges: [
        { from: 0, to: 50 },
        { from: 50, to: 100 },
        { from: 100, to: 200 },
      ],
    },
  },
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/hybrid-search.mdx]()

## Advanced Features

### Facets

Facets allow you to categorize search results and provide filtering options to users. Orama Cloud supports string, number, boolean, and enum facets.

```javascript
const results = await client.search({
  term: "running shoes",
  facets: {
    "category": {
      limit: 10,
      order: "DESC",
    },
    "price": {
      ranges: [
        { from: 0, to: 50 },
        { from: 50, to: 100 },
        { from: 100, to: 200 },
      ],
    },
    "inStock": {
      true: true,
      false: true,
    },
  },
});
```

The result would include facet counts like:

```json
{
  "facets": {
    "category": {
      "count": 3,
      "values": {
        "Running": 15,
        "Sports": 8,
        "Casual": 4
      }
    },
    "price": {
      "count": 3,
      "values": {
        "0-50": 7,
        "50-100": 12,
        "100-200": 8
      }
    },
    "inStock": {
      "count": 2,
      "values": {
        "true": 22,
        "false": 5
      }
    }
  }
}
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Filtering

Orama Cloud supports filtering on various property types including strings, numbers, booleans, and enums.

| Property Type | Operators | Example |
|---------------|-----------|---------|
| String | equals, in | `brand: "Nike"` or `brand: ["Nike", "Adidas"]` |
| Number | gt, gte, lt, lte, eq, between | `price: { gte: 50, lte: 200 }` |
| Boolean | equals | `inStock: true` |
| Enum | eq, in, nin | `genre: { in: ['drama', 'horror'] }` |
| Enum[] | containsAll, containsAny | `tags: { containsAny: ['sale', 'new'] }` |

Example query with filters:

```javascript
const results = await client.search({
  term: "shoes",
  where: {
    // String filter (exact match)
    brand: "Nike",
    
    // Number filters
    price: {
      gte: 50,
      lte: 200
    },
    
    // Boolean filter
    inStock: true,
    
    // Nested property filter
    "details.color": "red",
    
    // Array inclusion
    size: { in: [9, 10, 11] }
  }
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

### Geosearch

Geosearch allows you to filter results based on geographic coordinates using either a radius or polygon.

```javascript
// Radius search
const results = await client.search({
  term: "coffee shop",
  where: {
    location: {
      radius: {
        coordinates: {
          lat: 45.4648,
          lon: 9.18998
        },
        unit: 'km',
        value: 2,
      }
    }
  }
});

// Polygon search
const polygonResults = await client.search({
  term: "coffee shop",
  where: {
    location: {
      polygon: {
        coordinates: [
          { lat: 45.46472, lon: 9.1886 },
          { lat: 45.46352, lon: 9.19177 },
          { lat: 45.46278, lon: 9.19176 },
          { lat: 45.4628, lon: 9.18857 },
          { lat: 45.46472, lon: 9.1886 },
        ]
      }
    }
  }
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()

## Official SDKs

Orama Cloud provides official SDKs for multiple programming languages:

| Language | Package | Description |
| -------- | ------- | ----------- |
| JavaScript | @oramacloud/client | JavaScript SDK for Node.js and browser environments |
| Swift | OramaCloudClient | Swift SDK for iOS, iPadOS, and macOS |
| Kotlin | com.orama.client | Kotlin SDK for Android applications |
| PHP | OramaCloud\\Client | PHP SDK for web applications |
| Python | oramacloud | Python SDK (coming soon) |

Example of JavaScript SDK initialization:

```javascript
import { OramaClient } from "@oramacloud/client";

const client = new OramaClient({
  endpoint: "YOUR_ENDPOINT_URL",
  api_key: "YOUR_PUBLIC_API_KEY",
});
```

Sources:
- [packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx]()
- [packages/docs/src/content/docs/cloud/answer-engine/creating-an-answer-session.mdx]()
- [packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx]()

## Index Management

Orama Cloud provides an intuitive interface for creating and managing search indexes. The process generally involves:

1. Selecting a data source (Static files, Native integrations, Custom integrations, Web crawler)
2. Defining the searchable properties schema
3. Configuring embeddings generation for vector/hybrid search
4. Deploying the index globally

```mermaid
graph LR
    subgraph "Index Creation Process"
        DataSource["SelectDataSource"]
        Schema["DefineSchema"]
        Embeddings["ConfigureEmbeddings"]
        Deploy["DeployIndex"]
    end

    DataSource --> Schema
    Schema --> Embeddings
    Embeddings --> Deploy
```

When using the REST API data source, you can programmatically manage your indexes using the CloudManager:

```javascript
// Create or update data with a snapshot (replaces all data)
await myIndex.snapshot([
  { id: "1", name: "John Doe", age: 30 },
  { id: "2", name: "Jane Doe", age: 25 },
]);

// Make incremental changes
await myIndex.insert([{ id: "3", name: "Rick Sanchez", age: 80 }]);
await myIndex.update([{ id: "3", name: "Rick Doe", age: 75 }]);
await myIndex.delete(["2"]);

// Deploy changes to make them available
await myIndex.deploy();

// Check for pending operations
const hasPendingOps = await myIndex.hasPendingOperations();
```

Sources:
- [packages/docs/src/content/docs/cloud/working-with-indexes/create-a-new-index.mdx]()
- [packages/docs/src/content/docs/cloud/working-with-indexes/edit-an-index.mdx]()
- [packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx]()

---

# Page: Cloud vs OSS Deployment

# Cloud vs OSS Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



This document explains the dual deployment model for Orama search indexes in the `@orama/plugin-docusaurus-v3` plugin. This architecture allows the same plugin to operate in two fundamentally different modes: **Cloud Mode** (using Orama Cloud or OramaCore hosted infrastructure) and **OSS Mode** (using client-side, self-hosted indexes).

For information about how the plugin integrates with Docusaurus generally, see [Docusaurus Integration](#3.2). For information about the `@orama/switch` abstraction layer that unifies different backends, see [Client Abstraction Layer](#6.2).

---

## Deployment Modes Overview

The plugin supports two mutually exclusive deployment modes, determined by the presence of a `cloud` configuration object in the plugin options:

| Mode | Configuration | Index Storage | Search Execution | Build Output |
|------|--------------|---------------|------------------|--------------|
| **Cloud** | `cloud: { apiKey, indexId/collectionId }` | Orama Cloud / OramaCore API | Server-side (API requests) | Configuration metadata only |
| **OSS** | No `cloud` configuration | Gzipped JSON file in build output | Client-side (in-browser) | `orama-search-index-current.json.gz` |

**Sources:** [packages/plugin-docusaurus-v3/src/types.ts:9-14](), [packages/plugin-docusaurus-v3/src/index.ts:331-373]()

---

## Build-Time Architecture

### Configuration Detection

```mermaid
graph TD
    PluginInit["OramaPluginDocusaurus()<br/>packages/plugin-docusaurus-v3/src/index.ts:311"]
    
    AllContentLoaded["allContentLoaded()<br/>Line 331"]
    
    FetchDocs["fetchOramaDocs()<br/>Line 345<br/>Extracts docs, blogs, pages"]
    
    CloudCheck{"cloud config<br/>present?<br/>Line 347"}
    
    CloudPath["Cloud Mode"]
    OSSPath["OSS Mode"]
    
    ValidateCloud["validateCloudConfiguration()<br/>Line 348<br/>Check apiKey, indexId/collectionId"]
    
    SyncCloud["syncOramaIndex()<br/>Line 350<br/>Upload documents to cloud"]
    
    CreateLocal["createOramaInstance()<br/>Line 362<br/>Build local index"]
    
    CreateGzip["createOramaGzip()<br/>Line 364<br/>Serialize + gzip"]
    
    SetGlobalCloud["actions.setGlobalData()<br/>Line 355-360<br/>oramaMode: 'cloud'"]
    
    SetGlobalOSS["actions.setGlobalData()<br/>Line 366-372<br/>oramaMode: 'oss'"]
    
    PluginInit --> AllContentLoaded
    AllContentLoaded --> FetchDocs
    FetchDocs --> CloudCheck
    
    CloudCheck -->|Yes| CloudPath
    CloudCheck -->|No| OSSPath
    
    CloudPath --> ValidateCloud
    ValidateCloud --> SyncCloud
    SyncCloud --> SetGlobalCloud
    
    OSSPath --> CreateLocal
    CreateLocal --> CreateGzip
    CreateGzip --> SetGlobalOSS
```

**Diagram: Build-Time Mode Selection Flow**

The plugin detects the deployment mode in the `allContentLoaded()` lifecycle hook by checking for the presence of `options.cloud`. Both modes process the same source documents (docs, blogs, pages) but diverge in how they store the resulting index.

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:311-379]()

---

## Cloud Mode

### Build-Time Process

In Cloud Mode, the plugin uploads documents to either legacy Orama Cloud or the newer OramaCore service:

```mermaid
graph TB
    SyncIndex["syncOramaIndex()<br/>packages/plugin-docusaurus-v3/src/index.ts:116"]
    
    CheckCollectionId{"collectionId<br/>present?<br/>Line 125"}
    
    LegacyPath["Legacy Orama Cloud Path"]
    OramaCorePath["OramaCore Path<br/>Lines 154-158"]
    
    CreateCloudManager["new CloudManager({<br/>  api_key: apiKey,<br/>  baseURL<br/>})<br/>Lines 129-132"]
    
    GetIndex["cloudManager.index(indexId)<br/>Line 134"]
    
    FetchEndpoint["fetchEndpointConfig()<br/>Line 136<br/>GET /indexes/get-index"]
    
    DeployCheck{"deploy config?<br/>Line 138"}
    
    EmptyIndex["index.empty()<br/>Line 139<br/>Clear existing data"]
    
    ChunkInsert["insertChunkDocumentsIntoIndex()<br/>Line 140<br/>Upload in batches of 50"]
    
    DeployTypeCheck{"deploy type<br/>== 'default'?<br/>Line 142"}
    
    TriggerDeploy["index.deploy()<br/>Line 143<br/>Publish to production"]
    
    ReturnConfig["Return IndexConfig<br/>{ endpoint, api_key,<br/>collection_id }"]
    
    SyncIndex --> CheckCollectionId
    
    CheckCollectionId -->|No| LegacyPath
    CheckCollectionId -->|Yes| OramaCorePath
    
    LegacyPath --> CreateCloudManager
    CreateCloudManager --> GetIndex
    GetIndex --> FetchEndpoint
    FetchEndpoint --> DeployCheck
    
    DeployCheck -->|Yes| EmptyIndex
    DeployCheck -->|No| ReturnConfig
    
    EmptyIndex --> ChunkInsert
    ChunkInsert --> DeployTypeCheck
    
    DeployTypeCheck -->|Yes| TriggerDeploy
    DeployTypeCheck -->|No| ReturnConfig
    
    TriggerDeploy --> ReturnConfig
    OramaCorePath --> ReturnConfig
```

**Diagram: Cloud Mode Build-Time Upload Process**

The `syncOramaIndex()` function handles two distinct cloud backends:
- **Legacy Orama Cloud**: Uses `CloudManager` from `@oramacloud/client` to manage indexes via REST API
- **OramaCore**: Only stores configuration (collection ID and API key) without uploading documents

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:116-159](), [packages/plugin-docusaurus-v3/src/utils.ts:38-51]()

### Batch Upload Implementation

```mermaid
graph TD
    InsertChunk["insertChunkDocumentsIntoIndex()<br/>packages/plugin-docusaurus-v3/src/index.ts:161"]
    
    SliceChunk["chunk = docs.slice(offset, offset + limit)<br/>Line 162<br/>Default limit: 50"]
    
    CheckChunk{"chunk.length > 0?<br/>Line 164"}
    
    LogOperation["loggedOperation()<br/>Lines 165-169<br/>Log progress"]
    
    ApiInsert["oramaIndex.insert(chunk)<br/>Line 167<br/>Cloud API call"]
    
    RecursiveCall["insertChunkDocumentsIntoIndex()<br/>Line 170<br/>offset + limit"]
    
    Return["Return"]
    
    InsertChunk --> SliceChunk
    SliceChunk --> CheckChunk
    CheckChunk -->|Yes| LogOperation
    CheckChunk -->|No| Return
    LogOperation --> ApiInsert
    ApiInsert --> RecursiveCall
    RecursiveCall --> SliceChunk
```

**Diagram: Recursive Document Upload with Chunking**

The plugin uploads documents in batches of 50 to avoid overwhelming the API or hitting request size limits. Each batch is logged for debugging purposes.

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:161-172]()

### Cloud Configuration Validation

The `validateCloudConfiguration()` function enforces the following rules at build time:

| Validation | Required Field | Error Message |
|------------|---------------|---------------|
| Index/Collection ID | `indexId` OR `collectionId` | "Either indexId or collection are mandatory in cloud configuration." |
| API Key | `apiKey` | "Missing apiKey in cloud configuration." |
| Deploy Type | `deploy` (if present) | "Invalid deploy type in cloud configuration." |

Valid `deploy` values are defined in the `DeployType` enum:
- `DeployType.SNAPSHOT_ONLY = 'snapshot-only'` - Upload without triggering deployment
- `DeployType.DEFAULT = 'default'` - Upload and trigger deployment to production

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:284-309](), [packages/plugin-docusaurus-v3/src/types.ts:3-6]()

### Runtime Initialization

```mermaid
graph LR
    UseOrama["useOrama()<br/>packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61"]
    
    LoadEffect["useEffect()<br/>Line 74"]
    
    CheckMode{"isCloudData()<br/>Line 79<br/>oramaMode === 'cloud'"}
    
    ExtractConfig["Extract indexConfig<br/>Lines 80-81<br/>collection_id, api_key"]
    
    CheckCollectionId{"collectionId<br/>present?<br/>Line 85"}
    
    CreateCollectionMgr["new CollectionManager({<br/>  collectionID,<br/>  apiKey<br/>})<br/>Lines 87-90"]
    
    SetConfig["searchBoxBasicConfig = {<br/>  index: { endpoint, api_key },<br/>  collectionManager<br/>}<br/>Lines 93-99"]
    
    SetState["setSearchBoxConfig()<br/>Lines 108-115"]
    
    UseOrama --> LoadEffect
    LoadEffect --> CheckMode
    CheckMode -->|Cloud| ExtractConfig
    ExtractConfig --> CheckCollectionId
    CheckCollectionId -->|Yes| CreateCollectionMgr
    CheckCollectionId -->|No| SetConfig
    CreateCollectionMgr --> SetConfig
    SetConfig --> SetState
```

**Diagram: Client-Side Cloud Mode Initialization**

At runtime, the browser-side code reads the `IndexConfig` embedded in the HTML by Docusaurus's `actions.setGlobalData()`. If a `collection_id` is present, it instantiates a `CollectionManager` for OramaCore; otherwise, it uses the legacy endpoint configuration.

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116]()

---

## OSS Mode

### Build-Time Process

In OSS Mode, the plugin creates a self-contained, gzipped JSON index file:

```mermaid
graph TB
    CreateGzip["createOramaGzip()<br/>packages/plugin-docusaurus-v3/src/index.ts:174"]
    
    CreateInstance["createOramaInstance(oramaDocs)<br/>Line 362<br/>packages/plugin-docusaurus-v3/src/utils.ts:53"]
    
    SaveInstance["save(oramaInstance)<br/>Line 184<br/>@orama/orama serialization"]
    
    Stringify["JSON.stringify(serializedOrama)<br/>Line 184"]
    
    Gzip["gzip(serializedOrama)<br/>Line 185<br/>pako compression"]
    
    WritePath["indexPath(context.generatedFilesDir, version)<br/>Line 186<br/>orama-search-index-current.json.gz"]
    
    WriteFile["writeFileSync(path, gzippedOrama)<br/>Line 186"]
    
    PostBuildCopy["postBuild() hook<br/>Line 377<br/>cp to outDir"]
    
    CreateGzip --> CreateInstance
    CreateInstance --> SaveInstance
    SaveInstance --> Stringify
    Stringify --> Gzip
    Gzip --> WritePath
    WritePath --> WriteFile
    WriteFile --> PostBuildCopy
```

**Diagram: OSS Mode Index Serialization Pipeline**

The serialization process:
1. Creates an Orama instance with `DOCS_PRESET_SCHEMA`
2. Calls `save()` to export the internal data structures
3. JSON-stringifies the raw data
4. Compresses with gzip (pako library)
5. Writes to the generated files directory
6. Copies to the build output directory in `postBuild()` hook

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:174-189](), [packages/plugin-docusaurus-v3/src/index.ts:376-378](), [packages/plugin-docusaurus-v3/src/utils.ts:53-64]()

### Index Schema

Both modes use the same schema definition:

```typescript
// packages/plugin-docusaurus-v3/src/constants.ts
DOCS_PRESET_SCHEMA = {
  title: 'string',
  content: 'string',
  section: 'string',
  category: 'string',
  path: 'string',
  version: 'enum'  // Added for filtering by version
}
```

The `version` field is added as an enum type to enable efficient filtering by documentation version at search time.

**Sources:** [packages/plugin-docusaurus-v3/src/utils.ts:56](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:44]()

### Runtime Initialization

```mermaid
graph TD
    UseOrama["useOrama()<br/>packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61"]
    
    LoadEffect["useEffect()<br/>Line 74"]
    
    CheckMode{"isCloudData()?<br/>Line 79"}
    
    CheckDocs{"oramaData.oramaDocs<br/>exists?<br/>Line 100"}
    
    CreateRuntime["createOramaInstance()<br/>Line 101<br/>Build from embedded docs"]
    
    FetchGzip["getOramaLocalData()<br/>Line 104"]
    
    IndexURL["indexGzipURL<br/>Line 71<br/>orama-search-index-current.json.gz"]
    
    FetchFile["fetch(indexGzipURL)<br/>Line 32"]
    
    ArrayBuffer["arrayBuffer()<br/>Line 39"]
    
    Ungzip["ungzip(buffer)<br/>Line 40<br/>pako decompression"]
    
    ParseJSON["JSON.parse(deflatedString)<br/>Line 41"]
    
    CreateDB["create({ schema, plugins })<br/>Line 43-46"]
    
    LoadDB["load(db, parsedData)<br/>Line 48"]
    
    SetConfig["searchBoxBasicConfig = {<br/>  clientInstance: oramaInstance<br/>}<br/>Line 102"]
    
    UseOrama --> LoadEffect
    LoadEffect --> CheckMode
    CheckMode -->|OSS| CheckDocs
    CheckDocs -->|Yes| CreateRuntime
    CheckDocs -->|No| FetchGzip
    FetchGzip --> IndexURL
    IndexURL --> FetchFile
    FetchFile --> ArrayBuffer
    ArrayBuffer --> Ungzip
    Ungzip --> ParseJSON
    ParseJSON --> CreateDB
    CreateDB --> LoadDB
    LoadDB --> SetConfig
    CreateRuntime --> SetConfig
```

**Diagram: Client-Side OSS Mode Initialization**

The browser-side code has two paths for OSS mode:
1. **Embedded docs** (`oramaDocs` in global data): Rebuilds the index from scratch (used in development)
2. **Gzipped file**: Fetches, decompresses, and loads the pre-built index (production)

The `load()` function from `@orama/orama` reconstructs the internal tree structures (RadixTree, AVLTree, etc.) from the serialized data.

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:30-55]()

---

## Search UI Integration

### Unified Search Interface

The `OramaSearchWrapper` component abstracts over both deployment modes:

```mermaid
graph TD
    Wrapper["OramaSearchWrapper<br/>packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:120"]
    
    GetPluginData["usePluginData()<br/>Line 122<br/>Read oramaMode"]
    
    FindPluginId["Find matching pluginId<br/>Lines 125-127<br/>Based on pathname"]
    
    HasPluginId{"pluginId?<br/>Line 132"}
    
    WithDocs["OramaSearchWithDocs<br/>Line 133<br/>Version-aware filtering"]
    
    NoDocs["OramaSearchNoDocs<br/>Line 135<br/>Default version"]
    
    UseOramaHook["useOrama()<br/>Lines 49, 89<br/>Get searchBoxConfig"]
    
    SearchButton["OramaSearchButton<br/>Lines 59, 104<br/>@orama/react-components"]
    
    SearchBox["OramaSearchBox<br/>Lines 62, 107<br/>@orama/react-components"]
    
    FormatParams["formatSearchParams()<br/>Line 35<br/>Cloud: { version }<br/>OSS: { version: { eq } }"]
    
    Wrapper --> GetPluginData
    GetPluginData --> FindPluginId
    FindPluginId --> HasPluginId
    HasPluginId -->|Yes| WithDocs
    HasPluginId -->|No| NoDocs
    WithDocs --> UseOramaHook
    NoDocs --> UseOramaHook
    UseOramaHook --> SearchButton
    UseOramaHook --> SearchBox
    SearchBox --> FormatParams
```

**Diagram: Search UI Component Hierarchy**

The UI layer uses the same React components (`OramaSearchButton` and `OramaSearchBox` from `@orama/react-components`) for both modes. The key difference is:
- **Cloud**: Passes `oramaCoreClientInstance` (CollectionManager) and uses flat query syntax
- **OSS**: Passes `clientInstance` (local Orama instance) and uses where-clause syntax

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:120-140](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:35-45]()

### Query Format Differences

The `formatSearchParams()` function handles the different query APIs:

```typescript
// Cloud Mode (OramaCore)
searchParams = {
  version: versionName  // Flat parameter
}

// OSS Mode (Orama JS)
searchParams = {
  version: { eq: versionName }  // Where clause
}
```

This difference exists because OramaCore uses a simplified query API, while the local Orama JS library uses the full `where` clause syntax.

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:35-45]()

---

## Comparison Table

### Build-Time Characteristics

| Aspect | Cloud Mode | OSS Mode |
|--------|-----------|----------|
| **Build duration** | Longer (API uploads) | Faster (local serialization) |
| **Build output size** | ~KB (config only) | ~MB (full index) |
| **Network required** | Yes (API calls) | No |
| **Concurrent builds** | Risk of race conditions | Safe |
| **Deployment control** | `DeployType.SNAPSHOT_ONLY` or `DeployType.DEFAULT` | N/A |

### Runtime Characteristics

| Aspect | Cloud Mode | OSS Mode |
|--------|-----------|----------|
| **Initial load** | Fast (no large downloads) | Slower (download + decompress) |
| **Search latency** | Network-dependent | Instant (local) |
| **Offline support** | No | Yes (after initial load) |
| **Backend scaling** | Managed by Orama | Browser resources |
| **Analytics** | Built-in (server-side) | Requires plugin (client-side) |
| **Answer engine** | Available (`disableChat: false`) | Unavailable (`disableChat: true`) |

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:112]()

---

## Configuration Examples

### Cloud Mode Configuration

```typescript
// docusaurus.config.js
plugins: [
  [
    '@orama/plugin-docusaurus-v3',
    {
      cloud: {
        // Legacy Orama Cloud
        indexId: 'my-index-id',
        apiKey: process.env.ORAMA_API_KEY,
        deploy: 'default'  // Trigger deployment
        
        // OR OramaCore
        collectionId: 'my-collection-id',
        apiKey: process.env.ORAMA_API_KEY
      }
    }
  ]
]
```

**Sources:** [packages/plugin-docusaurus-v3/src/types.ts:9-14](), [packages/plugin-docusaurus-v3/src/index.ts:332]()

### OSS Mode Configuration

```typescript
// docusaurus.config.js
plugins: [
  [
    '@orama/plugin-docusaurus-v3',
    {
      // No 'cloud' field = OSS mode
      plugins: {
        analytics: {
          enabled: true,
          apiKey: process.env.ANALYTICS_KEY,
          indexId: 'analytics-id'
        }
      }
    }
  ]
]
```

**Sources:** [packages/plugin-docusaurus-v3/src/types.ts:16-25](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:14-28]()

---

## Migration Path

### Cloud to OSS

1. Remove the `cloud` configuration object
2. Rebuild the site to generate the gzipped index
3. Deploy with the new build artifacts

### OSS to Cloud

1. Create an Orama Cloud/OramaCore index
2. Add the `cloud` configuration with `apiKey` and `indexId`/`collectionId`
3. Set `deploy: 'default'` to automatically deploy during build
4. Rebuild and redeploy (output will no longer include the large gzip file)

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:331-373]()

---

## Troubleshooting

### Cloud Mode Issues

**Problem:** "Orama: Either indexId or collection are mandatory in cloud configuration."
- **Cause:** Missing both `indexId` and `collectionId` in cloud config
- **Solution:** Provide at least one identifier

**Problem:** Build hangs during document upload
- **Cause:** Network timeouts or large document set
- **Solution:** Check `insertChunkDocumentsIntoIndex()` batch size (default 50), consider reducing

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:289-291](), [packages/plugin-docusaurus-v3/src/index.ts:161-172]()

### OSS Mode Issues

**Problem:** "Cannot load search index" in browser console
- **Cause:** Missing or corrupted `orama-search-index-current.json.gz` file
- **Solution:** Check `postBuild()` hook copied the file from `generatedFilesDir` to `outDir`

**Problem:** High memory usage in browser
- **Cause:** Large index loaded into memory
- **Solution:** Consider migrating to Cloud Mode for large documentation sites

**Sources:** [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:30-55](), [packages/plugin-docusaurus-v3/src/index.ts:376-378]()

---

## Architecture Decision Record

### Why Support Both Modes?

The dual-mode architecture provides flexibility for different deployment scenarios:

1. **OSS Mode** suits:
   - Privacy-sensitive documentation
   - Offline-capable documentation
   - Cost-conscious projects
   - Development/testing environments

2. **Cloud Mode** suits:
   - Large-scale documentation (>10MB indexes)
   - Multi-language/multi-version sites
   - Sites requiring answer engine (RAG)
   - Teams wanting managed infrastructure

The shared codebase for content processing (`fetchOramaDocs`, `generateDocs`, `parseHTMLContent`) ensures consistency across both modes.

**Sources:** [packages/plugin-docusaurus-v3/src/index.ts:17-106](), [packages/plugin-docusaurus-v3/src/index.ts:331-373]()

---

# Page: Client Abstraction Layer

# Client Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/switch/package.json](packages/switch/package.json)

</details>



## Purpose and Scope

This document covers the `@orama/switch` package, which provides a unified query interface that abstracts over three different Orama backend implementations: **Orama Cloud**, **OramaCore**, and **Orama JS** (the local in-memory search engine). This abstraction allows applications to switch between deployment models without changing query code.

For information about the differences between cloud and local deployment models, see [Cloud vs OSS Deployment](#6.1). For details on the Orama Cloud API implementation, see [Cloud Search API](#6.5). For AI-powered answer generation, see [Answer Engine](#6.4).

**Sources:** [packages/switch/package.json:1-44]()

---

## Overview

The `@orama/switch` package serves as a client abstraction layer that normalizes search and answer session operations across multiple Orama backends. Instead of writing backend-specific code, applications can use a single interface that automatically routes requests to the appropriate underlying implementation based on configuration.

### Supported Backends

| Backend | Package | Use Case |
|---------|---------|----------|
| **Orama Cloud** | `@oramacloud/client` | Managed cloud search service with centralized indexes |
| **OramaCore** | `@orama/core` | Next-generation cloud platform with advanced features |
| **Orama JS** | `@orama/orama` | Local in-memory search engine for client-side or self-hosted deployments |

The package declares these backends as peer dependencies, meaning applications must install the specific backends they intend to use. This keeps the `@orama/switch` package lightweight and allows for selective dependency management.

**Sources:** [packages/switch/package.json:33-36]()

---

## Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        AppQueries["search() calls<br/>answer() calls"]
    end
    
    subgraph "@orama/switch Package"
        SwitchAPI["Switch API"]
        BackendDetection["Backend Detection Logic"]
        
        CloudAdapter["Cloud Adapter"]
        CoreAdapter["OramaCore Adapter"]
        JSAdapter["Orama JS Adapter"]
    end
    
    subgraph "Backend Implementations"
        CloudClient["@oramacloud/client<br/>CloudManager"]
        CoreClient["@orama/core<br/>CollectionManager"]
        JSEngine["@orama/orama<br/>create() + search()"]
    end
    
    App --> AppQueries
    AppQueries --> SwitchAPI
    
    SwitchAPI --> BackendDetection
    
    BackendDetection --> CloudAdapter
    BackendDetection --> CoreAdapter
    BackendDetection --> JSAdapter
    
    CloudAdapter --> CloudClient
    CoreAdapter --> CoreClient
    JSAdapter --> JSEngine
    
    CloudClient --> CloudAPI["Orama Cloud API"]
    CoreClient --> CoreAPI["OramaCore API"]
    JSEngine --> LocalIndex["In-Memory Index"]
```

**Diagram: Switch Package Architecture**

The architecture follows an adapter pattern where each backend has a corresponding adapter that translates the unified Switch API into backend-specific calls. The backend detection logic examines the configuration object to determine which adapter to use.

**Sources:** [packages/switch/package.json:1-44]()

---

## Backend Configuration

The `@orama/switch` package determines which backend to use based on the structure of the configuration object passed during initialization. Each backend type has a distinct configuration signature.

### Configuration Types

```mermaid
graph LR
    Config["Configuration Object"]
    
    Config --> CloudConfig["Cloud Configuration<br/>Contains: endpoint, api_key"]
    Config --> CoreConfig["OramaCore Configuration<br/>Contains: collection_id, account_id"]
    Config --> JSConfig["Orama JS Configuration<br/>Contains: db instance"]
    
    CloudConfig --> CloudDetect["Detected as:<br/>Orama Cloud Backend"]
    CoreConfig --> CoreDetect["Detected as:<br/>OramaCore Backend"]
    JSConfig --> JSDetect["Detected as:<br/>Orama JS Backend"]
```

**Diagram: Backend Detection Based on Configuration Structure**

### Configuration Properties

| Backend | Required Properties | Optional Properties |
|---------|-------------------|-------------------|
| **Orama Cloud** | `endpoint`, `api_key` | - |
| **OramaCore** | `collection_id`, `account_id` | `api_key` (if not public) |
| **Orama JS** | `db` (Orama instance) | - |

The detection logic examines these properties at runtime to route operations to the correct implementation. This approach allows compile-time flexibility—applications can determine the backend based on environment variables or runtime configuration.

**Sources:** [packages/switch/package.json:33-36]()

---

## Query Interface

The unified query interface provides consistent method signatures across all backends, abstracting away the implementation differences.

### Search Operations

All backends support the same search parameters:

- **term**: Text query for full-text search
- **where**: Filter conditions using property-based predicates
- **limit**: Maximum number of results
- **offset**: Pagination offset
- **properties**: Array of properties to return
- **boost**: Field-specific score multipliers
- **facets**: Faceting definitions for aggregation
- **groupBy**: Property grouping configuration

Regardless of whether the search executes locally (Orama JS), on Orama Cloud infrastructure, or via OramaCore, the application code remains identical.

**Sources:** [packages/switch/package.json:4]()

---

## Answer Session Support

The package includes support for answer sessions, which enable conversational AI experiences on top of search results. This functionality is particularly relevant for RAG (Retrieval-Augmented Generation) use cases.

### Answer Session Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Switch as "@orama/switch"
    participant Backend as "Backend<br/>(Cloud/Core/JS)"
    participant AI as "AI Model"
    
    App->>Switch: "initAnswerSession(config)"
    Switch->>Backend: "Create session"
    Backend-->>Switch: "session instance"
    Switch-->>App: "AnswerSession"
    
    App->>Switch: "session.ask(query)"
    Switch->>Backend: "Execute search"
    Backend-->>Switch: "search results"
    Switch->>AI: "Generate answer<br/>(via backend)"
    AI-->>Switch: "streaming response"
    Switch-->>App: "stream tokens"
    
    App->>Switch: "session.ask(followup)"
    Note over Switch,Backend: "Session maintains<br/>conversation context"
    Switch->>Backend: "Execute with context"
    Backend-->>App: "contextual answer"
```

**Diagram: Answer Session Interaction Flow**

The answer session abstraction allows the same conversational interface to work across different backends. For Orama JS deployments with the secure proxy plugin, answer generation can leverage cloud AI services while maintaining data security. For cloud deployments, the answer engine runs server-side.

Test files for answer sessions are located at [packages/switch/tests/answer-session.test.ts:21](), while search-specific tests are at [packages/switch/tests/search.test.ts:21]().

**Sources:** [packages/switch/package.json:21]()

---

## Integration Patterns

### Pattern 1: Environment-Based Backend Selection

Applications commonly select backends based on deployment environment:

```typescript
// Pseudocode - not actual implementation
const config = process.env.USE_CLOUD === 'true'
  ? { endpoint: '...', api_key: '...' }      // Cloud config
  : { db: localOramaInstance };              // JS config

const client = createSwitchClient(config);
```

This pattern allows development against local indexes and production deployment to Orama Cloud without code changes.

### Pattern 2: Multi-Backend Applications

Some applications may need to query multiple backends simultaneously (e.g., searching both a local cache and cloud index):

```typescript
// Pseudocode - not actual implementation
const localClient = createSwitchClient({ db: localDB });
const cloudClient = createSwitchClient({ endpoint: '...', api_key: '...' });

const [localResults, cloudResults] = await Promise.all([
  localClient.search(query),
  cloudClient.search(query)
]);
```

The abstraction makes this pattern straightforward by providing identical interfaces.

**Sources:** [packages/switch/package.json:1-44]()

---

## Dependencies and Build Configuration

### Peer Dependencies

The package requires three peer dependencies corresponding to the supported backends:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `@orama/orama` | `workspace:*` | Local search engine implementation |
| `@oramacloud/client` | `^2.1.1` | Orama Cloud API client |
| `@orama/core` | `^0.0.10` | OramaCore platform client |

The `workspace:*` constraint for `@orama/orama` indicates this is an internal monorepo package. Applications consuming `@orama/switch` from npm will see a specific version constraint instead.

**Sources:** [packages/switch/package.json:33-36]()

### Build System

The package uses `tsup` for bundling [packages/switch/package.json:20](), producing multiple output formats:

- **ESM** (ES Modules): `dist/index.js`
- **CommonJS**: `dist/index.cjs`
- **TypeScript Declarations**: `dist/index.d.ts`

The export map [packages/switch/package.json:7-14]() ensures compatibility across Node.js module systems and bundlers, with Node.js explicitly mapped to CommonJS for maximum compatibility.

**Sources:** [packages/switch/package.json:7-21]()

---

## Testing Strategy

The package includes two test suites:

1. **Answer Session Tests** [packages/switch/tests/answer-session.test.ts:21]()
   - Validates answer session creation and lifecycle
   - Tests conversational context management
   - Verifies streaming response handling

2. **Search Tests** [packages/switch/tests/search.test.ts:21]()
   - Validates search query execution across backends
   - Tests parameter normalization
   - Verifies result format consistency

Tests run using `tsx --test`, which provides native TypeScript execution without a separate compilation step. This speeds up the development feedback loop.

**Sources:** [packages/switch/package.json:21]()

---

## Use Cases

### Static Site Generator Integration

Framework plugins like `@orama/plugin-docusaurus-v3` use `@orama/switch` to support both cloud and self-hosted deployments from a single codebase. At build time, the plugin generates configuration based on user preferences, and at runtime, the Switch package handles routing to the appropriate backend.

### Multi-Tenant Applications

Applications serving multiple tenants can instantiate separate Switch clients with different backend configurations per tenant. Some tenants might use OramaCore with dedicated collections, while others use shared Orama Cloud indexes.

### Development Workflow Optimization

Developers can work with local Orama JS instances during development for instant feedback, then deploy to Orama Cloud for production without changing application code. This pattern reduces cloud API costs during development while maintaining production parity.

**Sources:** [packages/switch/package.json:1-44]()

---

## Package Metadata

The package is authored by Michele Riva and licensed under Apache-2.0 [packages/switch/package.json:28-38](). The current version is 3.1.18 [packages/switch/package.json:3](), indicating active development and maintenance.

Keywords include "orama" and "orama cloud" [packages/switch/package.json:23-25](), reflecting the package's focus on cloud integration alongside local search capabilities.

**Sources:** [packages/switch/package.json:23-38]()

---

# Page: Secure Proxy Plugin

# Secure Proxy Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-secure-proxy/package.json](packages/plugin-secure-proxy/package.json)

</details>



The Secure Proxy Plugin (`@orama/plugin-secure-proxy`) enables client-side applications to generate vector embeddings securely without exposing API keys or credentials. It acts as a proxy layer between the browser and embedding generation services, routing requests through Orama Cloud infrastructure to protect sensitive credentials while maintaining the benefits of client-side vector search.

For information about local embedding generation using TensorFlow.js, see [Embeddings Plugin](#3.6). For details on vector search functionality, see [Vector Search](#2.5). For general cloud integration concepts, see [Cloud vs OSS Deployment](#6.1).

## Purpose and Security Problem

### The Credential Exposure Problem

Client-side vector search requires embedding generation for both indexing documents and vectorizing search queries. However, embedding services (OpenAI, Cohere, Voyage AI, etc.) require API keys for authentication. Embedding these credentials directly in client-side JavaScript code creates critical security vulnerabilities:

```mermaid
graph TB
    subgraph "Insecure Architecture"
        Browser["Browser Application"]
        EmbedAPI["Embedding Service API<br/>(OpenAI, Cohere, etc.)"]
        
        Browser -->|"API Key in JavaScript<br/>EXPOSED TO PUBLIC"| EmbedAPI
        
        Attacker["Malicious Actor"]
        Attacker -.->|"Extract API key<br/>from bundle"| Browser
        Attacker -.->|"Abuse API key"| EmbedAPI
    end
    
    Note1["Problem: API keys visible in<br/>browser dev tools, source maps,<br/>network inspector"]
```

**Sources:** High-level architecture diagrams

### Secure Proxy Solution

The Secure Proxy Plugin solves this by routing all embedding requests through Orama Cloud, which securely stores and manages API credentials server-side:

```mermaid
graph TB
    subgraph "Secure Architecture with Plugin"
        BrowserApp["Browser Application<br/>with @orama/plugin-secure-proxy"]
        OramaCloud["Orama Cloud Proxy<br/>Secure credential storage"]
        EmbedService["Embedding Service<br/>(OpenAI, Cohere, Voyage AI)"]
        
        BrowserApp -->|"1. Request embeddings<br/>(no credentials)"| OramaCloud
        OramaCloud -->|"2. Add API key<br/>from secure storage"| EmbedService
        EmbedService -->|"3. Return embeddings"| OramaCloud
        OramaCloud -->|"4. Forward embeddings"| BrowserApp
    end
    
    Note2["API keys never leave<br/>Orama Cloud infrastructure"]
```

**Sources:** [packages/plugin-secure-proxy/package.json:4-9](), High-level architecture diagrams

## Architecture and Components

### Package Structure

The plugin is distributed as a standard Orama plugin with multi-format support:

| Format | Entry Point | Use Case |
|--------|------------|----------|
| ESM | `dist/index.js` | Modern bundlers (Vite, Webpack 5+) |
| CommonJS | `dist/index.cjs` | Node.js, legacy bundlers |
| Browser | `dist/index.global.js` | Direct `<script>` tag usage |
| TypeScript | `dist/index.d.ts` | Type definitions |

**Sources:** [packages/plugin-secure-proxy/package.json:12-20]()

### Core Dependency

The plugin depends on `@oramacloud/client` for communication with Orama Cloud infrastructure:

```mermaid
graph LR
    SecureProxy["@orama/plugin-secure-proxy"]
    OramaCloudClient["@oramacloud/client<br/>Cloud API communication"]
    OramaCloudAPI["Orama Cloud API<br/>Embedding proxy endpoints"]
    
    SecureProxy -->|"uses"| OramaCloudClient
    OramaCloudClient -->|"HTTP requests"| OramaCloudAPI
```

**Sources:** [packages/plugin-secure-proxy/package.json:58-60]()

## Integration with Plugin System

### Plugin Lifecycle Hooks

The Secure Proxy Plugin integrates with Orama's plugin architecture using lifecycle hooks to intercept document insertion and query execution:

```mermaid
graph TB
    subgraph "Plugin Lifecycle Integration"
        PluginInit["secureProxyPlugin()<br/>Plugin Initialization"]
        
        GetComponents["getComponents()<br/>Returns: null<br/>(no component override)"]
        
        BeforeInsert["beforeInsert Hook<br/>Generate embeddings for documents"]
        BeforeSearch["beforeSearch Hook<br/>Vectorize search query"]
        
        OramaCloudProxy["@oramacloud/client<br/>ProxyEmbedding API"]
        
        PluginInit --> GetComponents
        PluginInit --> BeforeInsert
        PluginInit --> BeforeSearch
        
        BeforeInsert --> OramaCloudProxy
        BeforeSearch --> OramaCloudProxy
    end
    
    subgraph "Core Operations"
        Insert["insert() / insertMultiple()"]
        Search["search() function"]
        
        Insert -.->|"triggers"| BeforeInsert
        Search -.->|"triggers"| BeforeSearch
    end
```

This architecture follows the standard plugin pattern where:
1. The plugin does not override any core components (`getComponents()` returns `null`)
2. Instead, it injects logic at critical lifecycle points to add embedding functionality
3. All embedding generation is proxied through Orama Cloud

**Sources:** [packages/plugin-secure-proxy/package.json:1-10](), High-level architecture diagrams (Diagram 4)

## Embedding Generation Flow

### Document Insertion Flow

When documents are inserted into an Orama instance with the Secure Proxy Plugin enabled, the `beforeInsert` hook automatically generates embeddings:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Orama as "Orama Instance"
    participant Plugin as "Secure Proxy Plugin"
    participant Cloud as "Orama Cloud Proxy"
    participant Embed as "Embedding Service"
    
    App->>Orama: insert(document)
    Orama->>Plugin: beforeInsert(document)
    
    alt Document has text fields configured for embeddings
        Plugin->>Cloud: POST /embeddings<br/>{ text: "..." }
        Cloud->>Embed: API request with secure key
        Embed-->>Cloud: embedding vectors
        Cloud-->>Plugin: embedding vectors
        Plugin->>Plugin: Add vector field to document
        Plugin-->>Orama: Modified document with embeddings
    end
    
    Orama->>Orama: Index document (with vectors)
    Orama-->>App: Document ID
```

**Sources:** High-level architecture diagrams (Diagram 3, Diagram 4)

### Search Query Vectorization

For vector or hybrid searches, the plugin vectorizes the query text:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Orama as "Orama Instance"
    participant Plugin as "Secure Proxy Plugin"
    participant Cloud as "Orama Cloud Proxy"
    participant Embed as "Embedding Service"
    
    App->>Orama: search({ term: "query", mode: "hybrid" })
    Orama->>Plugin: beforeSearch(params)
    
    Plugin->>Cloud: POST /embeddings<br/>{ text: "query" }
    Cloud->>Embed: API request with secure key
    Embed-->>Cloud: query vector
    Cloud-->>Plugin: query vector
    
    Plugin->>Plugin: Add vector to search params
    Plugin-->>Orama: Modified search params
    
    Orama->>Orama: Execute hybrid search
    Orama-->>App: Search results
```

**Sources:** High-level architecture diagrams (Diagram 3)

## Configuration and Usage

### Plugin Configuration

The plugin is configured during Orama instance creation with cloud credentials and embedding settings:

```typescript
import { create } from '@orama/orama'
import { pluginSecureProxy } from '@orama/plugin-secure-proxy'

const db = await create({
  schema: {
    title: 'string',
    content: 'string',
    embedding: 'vector[768]'
  },
  plugins: [
    pluginSecureProxy({
      apiKey: 'your-orama-cloud-api-key',
      indexId: 'your-index-id',
      embedding: {
        model: 'openai/text-embedding-3-small',
        dimensions: 768,
        fields: ['title', 'content']  // Fields to embed
      }
    })
  ]
})
```

**Key Configuration Options:**

| Option | Type | Description |
|--------|------|-------------|
| `apiKey` | `string` | Orama Cloud API key (safe to expose in client code) |
| `indexId` | `string` | Target index identifier |
| `embedding.model` | `string` | Embedding model identifier (e.g., `'openai/text-embedding-3-small'`) |
| `embedding.dimensions` | `number` | Vector dimensionality (must match schema) |
| `embedding.fields` | `string[]` | Document fields to generate embeddings from |

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 4)

### Supported Embedding Providers

Through Orama Cloud proxy, the plugin supports multiple embedding service providers:

| Provider | Model Examples | Typical Dimensions |
|----------|---------------|-------------------|
| OpenAI | `text-embedding-3-small`, `text-embedding-3-large` | 768, 1536, 3072 |
| Cohere | `embed-english-v3.0`, `embed-multilingual-v3.0` | 1024 |
| Voyage AI | `voyage-02`, `voyage-large-2` | 1024, 1536 |
| Custom | Any model configured in Orama Cloud | Variable |

The actual API keys for these services are stored in Orama Cloud configuration, not in client code.

**Sources:** [packages/plugin-secure-proxy/package.json:5-9]()

## Comparison with Embeddings Plugin

### Secure Proxy Plugin vs Local Embeddings Plugin

| Aspect | Secure Proxy Plugin | Embeddings Plugin |
|--------|-------------------|------------------|
| **Package** | `@orama/plugin-secure-proxy` | `@orama/plugin-embeddings` |
| **Execution** | Server-side (via Orama Cloud) | Client-side (browser) |
| **Dependencies** | `@oramacloud/client` | `@tensorflow/tfjs`, `@tensorflow-models/universal-sentence-encoder` |
| **Security** | API keys remain server-side | No credentials needed |
| **Model Options** | Multiple providers (OpenAI, Cohere, etc.) | Universal Sentence Encoder only |
| **Bundle Size** | ~50KB | ~1.5MB (TensorFlow.js) |
| **Performance** | Network latency | Instant (local computation) |
| **Cost** | Pay-per-use (embedding API calls) | Free (compute on client device) |
| **Use Case** | Production apps with sensitive keys | Offline apps, prototypes |

**Sources:** [packages/plugin-secure-proxy/package.json:1-60](), High-level architecture diagrams (Diagram 1)

## Integration with Framework Plugins

### Docusaurus v3 Integration

The Secure Proxy Plugin is commonly used in Docusaurus v3 sites for client-side search with vector capabilities:

```mermaid
graph TB
    subgraph "Docusaurus v3 Build Time"
        DocBuild["Docusaurus Build"]
        ContentExtract["Content Extraction<br/>docs, blog, pages"]
        IndexUpload["Upload to Orama Cloud<br/>(with embedding generation)"]
        
        DocBuild --> ContentExtract
        ContentExtract --> IndexUpload
    end
    
    subgraph "Docusaurus v3 Runtime"
        BrowserLoad["Browser Loads Site"]
        SearchUI["Search UI Component"]
        SecureProxy["@orama/plugin-secure-proxy"]
        
        BrowserLoad --> SearchUI
        SearchUI --> SecureProxy
        
        SecureProxy -->|"Query embeddings<br/>(secure)"| OramaCloud["Orama Cloud"]
    end
    
    IndexUpload -.->|"Index deployed"| OramaCloud
```

In this architecture:
1. Build time: Documents are processed and uploaded to Orama Cloud, where embeddings are generated server-side
2. Runtime: User queries are vectorized securely through the proxy plugin
3. The Docusaurus plugin automatically configures the Secure Proxy Plugin when cloud mode is enabled

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 5)

## Security Model

### Credential Flow

The security model ensures API keys never reach the client:

```mermaid
graph TB
    subgraph "Secure Credential Management"
        DevConfig["Developer<br/>Configures embedding service"]
        CloudDash["Orama Cloud Dashboard"]
        CloudDB["Secure Credential Store<br/>(encrypted at rest)"]
        
        DevConfig -->|"Store API keys"| CloudDash
        CloudDash --> CloudDB
    end
    
    subgraph "Runtime Request Flow"
        ClientApp["Client Application<br/>(has only Orama Cloud key)"]
        ProxyEndpoint["Orama Cloud Proxy"]
        EmbedAPI["Embedding Service<br/>(requires secret key)"]
        
        ClientApp -->|"1. Embedding request<br/>(public Orama key)"| ProxyEndpoint
        ProxyEndpoint -->|"2. Validate request"| CloudDB
        CloudDB -->|"3. Retrieve secret key"| ProxyEndpoint
        ProxyEndpoint -->|"4. Forward with secret key"| EmbedAPI
        EmbedAPI -->|"5. Return embeddings"| ProxyEndpoint
        ProxyEndpoint -->|"6. Return embeddings"| ClientApp
    end
```

**Security Properties:**

1. **Credential Isolation**: Embedding service API keys stored only in Orama Cloud
2. **Public API Keys**: Orama Cloud API keys can be safely embedded in client code (rate-limited, scoped to specific indexes)
3. **Request Validation**: All proxy requests validated against Orama Cloud authentication
4. **Audit Trail**: All embedding requests logged for monitoring and billing

**Sources:** [packages/plugin-secure-proxy/package.json:4-9](), High-level architecture diagrams

## Use Cases and Deployment Patterns

### Primary Use Cases

1. **Production Documentation Sites**: Docusaurus, VitePress sites with vector-enhanced search requiring secure embedding generation

2. **Client-Side Search Applications**: SPAs and JAMstack sites that need vector search without server infrastructure

3. **Hybrid Search Implementations**: Applications combining full-text and vector search where query vectorization must be secure

4. **Multi-Tenant Applications**: SaaS products where each tenant needs isolated embedding credentials

### Deployment Pattern

```mermaid
graph TB
    subgraph "Development"
        Dev["Developer"]
        Code["Application Code<br/>with plugin-secure-proxy"]
        
        Dev --> Code
    end
    
    subgraph "Orama Cloud Configuration"
        Dashboard["Orama Cloud Dashboard"]
        IndexConfig["Index Configuration<br/>- Embedding model<br/>- API credentials<br/>- Usage limits"]
        
        Dev --> Dashboard
        Dashboard --> IndexConfig
    end
    
    subgraph "Production Deployment"
        CDN["CDN / Static Hosting<br/>(Vercel, Netlify, etc.)"]
        Browser["User Browser"]
        
        Code -->|"Deploy"| CDN
        CDN -->|"Load app"| Browser
        
        Browser -->|"Embedding requests<br/>(proxied)"| OramaCloudProxy["Orama Cloud Proxy"]
        OramaCloudProxy -.->|"Managed credentials"| IndexConfig
    end
```

**Sources:** [packages/plugin-secure-proxy/package.json:1-60](), High-level architecture diagrams (Diagram 1, Diagram 5)

## Performance Considerations

### Latency Characteristics

Embedding generation through the secure proxy introduces network latency:

| Operation | Typical Latency | Notes |
|-----------|----------------|-------|
| Document insertion (single) | 100-300ms | One round trip for embedding |
| Document insertion (batch) | 200-500ms | Batched embedding requests |
| Query vectorization | 50-150ms | Cached on client for repeated queries |
| Full search (with vectorization) | 100-200ms | Includes query embedding + search |

### Optimization Strategies

1. **Batch Processing**: Use `insertMultiple()` to amortize embedding request overhead
2. **Query Caching**: Subsequent identical queries reuse embeddings
3. **Hybrid Mode Weights**: Adjust `hybridWeights` to balance speed vs accuracy
4. **Regional Endpoints**: Orama Cloud uses edge infrastructure to minimize latency

**Sources:** High-level architecture diagrams (Diagram 3)

## Package Metadata

**Package Name:** `@orama/plugin-secure-proxy`  
**Current Version:** `3.1.18`  
**License:** Apache-2.0  
**Dependencies:**
- `@oramacloud/client`: `^1.3.11`

**Development Dependencies:**
- `@orama/orama`: workspace package
- Standard TypeScript tooling

**Sources:** [packages/plugin-secure-proxy/package.json:1-60]()

---

# Page: Answer Engine

# Answer Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/orama/README.md](packages/orama/README.md)
- [packages/orama/src/errors.ts](packages/orama/src/errors.ts)
- [packages/plugin-analytics/README.md](packages/plugin-analytics/README.md)
- [packages/plugin-data-persistence/README.md](packages/plugin-data-persistence/README.md)
- [packages/plugin-data-persistence/src/errors.ts](packages/plugin-data-persistence/src/errors.ts)
- [packages/plugin-nextra/README.md](packages/plugin-nextra/README.md)
- [packages/plugin-parsedoc/README.md](packages/plugin-parsedoc/README.md)
- [packages/plugin-secure-proxy/README.md](packages/plugin-secure-proxy/README.md)
- [packages/plugin-secure-proxy/package.json](packages/plugin-secure-proxy/package.json)
- [packages/plugin-vitepress/README.md](packages/plugin-vitepress/README.md)
- [packages/stemmers/README.md](packages/stemmers/README.md)
- [packages/stopwords/README.md](packages/stopwords/README.md)

</details>



The Answer Engine provides Retrieval-Augmented Generation (RAG) capabilities for building ChatGPT, Perplexity, or SearchGPT-like conversational experiences on top of Orama search indexes. This feature combines Orama's search capabilities with Large Language Model (LLM) chat completions to generate contextual, source-grounded answers to user queries.

This page documents the `AnswerSession` class and its integration with the Secure Proxy Plugin. For information about the underlying secure proxy mechanism, see [Secure Proxy Plugin](#6.3). For general search capabilities that provide the retrieval context, see [Full-Text Search](#2.4), [Vector Search](#2.5), and [Hybrid Search](#2.6).

**Sources**: [README.md:15](), [README.md:221-264](), [packages/orama/README.md:14](), [packages/orama/README.md:218-261]()

## Purpose and Scope

The Answer Engine enables developers to:

1. Perform search queries against an Orama database to retrieve relevant documents
2. Send those documents as context to an LLM chat model
3. Generate natural language answers based on the retrieved context
4. Maintain conversational sessions with message history
5. Stream responses in real-time for improved user experience
6. Customize system prompts to control answer generation behavior

**Sources**: [README.md:221-264](), [packages/orama/README.md:218-261]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Application"
        UserQuery["User Query"]
        UI["UI Component"]
    end
    
    subgraph "Orama Database"
        OramaDB["Orama Instance<br/>(create() result)"]
        SearchEngine["Search Engine<br/>(search() function)"]
        Documents["Indexed Documents"]
    end
    
    subgraph "Answer Session"
        AnswerSession["AnswerSession Class"]
        SystemPrompt["systemPrompt Configuration"]
        MessageHistory["Message History"]
        EventHandlers["Event Handlers<br/>(onStateChange)"]
    end
    
    subgraph "Plugin System"
        SecureProxyPlugin["pluginSecureProxy"]
        ChatModelConfig["Chat Model Config<br/>(openai/gpt-4o-mini)"]
    end
    
    subgraph "External Services"
        OramaCloud["Orama Cloud Proxy"]
        OpenAI["OpenAI API<br/>(Chat Completions)"]
    end
    
    UserQuery --> AnswerSession
    AnswerSession --> SearchEngine
    SearchEngine --> Documents
    Documents --> AnswerSession
    
    AnswerSession --> SecureProxyPlugin
    SecureProxyPlugin --> OramaCloud
    OramaCloud --> OpenAI
    
    OpenAI --> OramaCloud
    OramaCloud --> SecureProxyPlugin
    SecureProxyPlugin --> AnswerSession
    AnswerSession --> EventHandlers
    EventHandlers --> UI
    
    OramaDB -.contains.-> SearchEngine
    OramaDB -.configured with.-> SecureProxyPlugin
    AnswerSession -.operates on.-> OramaDB
    SystemPrompt -.configures.-> AnswerSession
    ChatModelConfig -.configures.-> SecureProxyPlugin
    
    style AnswerSession fill:#FFD700,stroke:#333,stroke-width:3px
    style SecureProxyPlugin fill:#87CEEB,stroke:#333,stroke-width:2px
    style OramaCloud fill:#98FB98,stroke:#333,stroke-width:2px
```

The Answer Engine operates through a layered architecture where the `AnswerSession` class orchestrates retrieval from the Orama database and generation from the LLM. The `pluginSecureProxy` acts as the bridge to external AI services, routing requests through Orama Cloud for secure API key management.

**Sources**: [README.md:221-264](), [packages/plugin-secure-proxy/package.json:1-61](), [packages/plugin-secure-proxy/README.md:1-71]()

## Prerequisites and Dependencies

The Answer Engine requires:

| Dependency | Purpose | Configuration Location |
|------------|---------|----------------------|
| `@orama/plugin-secure-proxy` | Secure API access to LLM providers | Plugin array in `create()` |
| Orama Cloud API Key | Authentication for proxy service | `pluginSecureProxy({ apiKey })` |
| Chat Model Configuration | Specifies which LLM to use | `pluginSecureProxy({ models: { chat } })` |

The `pluginSecureProxy` must be configured with a chat model before creating an `AnswerSession`. Available chat models include:

- `openai/gpt-4o`
- `openai/gpt-4o-mini`
- `openai/gpt-4-turbo`
- `openai/gpt-4`
- `openai/gpt-3.5-turbo`

**Sources**: [packages/plugin-secure-proxy/README.md:54-62](), [packages/orama/src/errors.ts:44-46]()

## AnswerSession Class

### Basic Usage Pattern

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant AS as "AnswerSession Instance"
    participant DB as "Orama Database"
    participant SP as "pluginSecureProxy"
    participant OC as "Orama Cloud"
    participant LLM as "OpenAI API"
    
    App->>DB: create() with pluginSecureProxy
    App->>AS: new AnswerSession(db, config)
    App->>AS: session.ask({ term: "query" })
    AS->>DB: search(db, { term, mode })
    DB-->>AS: { hits: [...] }
    AS->>SP: Generate chat completion
    SP->>OC: Forward request with API key
    OC->>LLM: Chat completion request
    LLM-->>OC: Streaming response
    OC-->>SP: Streaming response
    SP-->>AS: Streaming chunks
    AS->>App: onStateChange events
    AS-->>App: Final response
```

The `AnswerSession` class manages a complete RAG workflow. It performs search to retrieve relevant documents, constructs a prompt with the retrieved context, and streams the LLM response back to the application.

**Sources**: [README.md:245-262](), [packages/orama/README.md:245-259]()

### Constructor and Configuration

The `AnswerSession` constructor accepts two parameters:

1. **Database Instance**: An Orama database created with `create()` that must include `pluginSecureProxy`
2. **Configuration Object**: Contains session-specific settings

```typescript
// Example from documentation
const session = new AnswerSession(db, {
  systemPrompt: 'You will get a name as context, please provide a greeting message',
  events: {
    onStateChange: console.log,
  }
})
```

Configuration properties:

| Property | Type | Purpose |
|----------|------|---------|
| `systemPrompt` | `string` | Instructions for the LLM on how to process context and generate answers |
| `events.onStateChange` | `function` | Callback invoked on every state change (message chunks, sources, status) |

**Sources**: [README.md:248-255](), [packages/orama/README.md:245-252]()

## Query Execution Flow

```mermaid
graph TD
    AskMethod["session.ask({ term })"]
    ValidatePlugin["Validate Secure Proxy Plugin<br/>Check for chat model"]
    PerformSearch["Execute search(db, params)"]
    ExtractDocs["Extract hit documents<br/>as context"]
    BuildPrompt["Construct LLM prompt<br/>with systemPrompt + context"]
    CallLLM["Call chat model via<br/>pluginSecureProxy"]
    StreamChunks["Process streaming chunks"]
    UpdateHistory["Update message history"]
    EmitEvents["Emit onStateChange events"]
    ReturnResponse["Return final response"]
    
    ErrorNoPlugin["Throw PLUGIN_SECURE_PROXY_NOT_FOUND"]
    ErrorNoModel["Throw PLUGIN_SECURE_PROXY_MISSING_CHAT_MODEL"]
    
    AskMethod --> ValidatePlugin
    ValidatePlugin -->|Plugin missing| ErrorNoPlugin
    ValidatePlugin -->|Chat model missing| ErrorNoModel
    ValidatePlugin -->|Valid| PerformSearch
    PerformSearch --> ExtractDocs
    ExtractDocs --> BuildPrompt
    BuildPrompt --> CallLLM
    CallLLM --> StreamChunks
    StreamChunks --> EmitEvents
    StreamChunks --> UpdateHistory
    UpdateHistory --> ReturnResponse
    EmitEvents -.reactive updates.-> UI["UI Component"]
    
    style AskMethod fill:#FFD700,stroke:#333,stroke-width:3px
    style ValidatePlugin fill:#FFB6C1,stroke:#333,stroke-width:2px
    style StreamChunks fill:#87CEEB,stroke:#333,stroke-width:2px
```

The `ask()` method orchestrates the complete RAG pipeline. It first validates that the required plugins are configured, then performs a search to retrieve context, and finally generates a response by calling the configured chat model through the secure proxy.

**Sources**: [README.md:257-262](), [packages/orama/src/errors.ts:44-46]()

### ask() Method Signature

The `ask()` method accepts a search query object that supports the same parameters as the standard `search()` function:

| Parameter | Type | Description |
|-----------|------|-------------|
| `term` | `string` | Search query text (required for text-based retrieval) |
| `mode` | `'fulltext' \| 'vector' \| 'hybrid'` | Search mode to use for retrieval |
| `vector` | `object` | Vector configuration for vector/hybrid search |
| `properties` | `string[]` | Properties to search in |
| `limit` | `number` | Maximum number of documents to retrieve as context |

The method returns a promise that resolves to the generated answer string.

**Sources**: [README.md:257-259](), [packages/orama/README.md:254-256]()

## Event System and State Management

### onStateChange Event Handler

The `onStateChange` callback provides real-time updates during answer generation. This enables reactive UI updates as the LLM streams its response:

```typescript
events: {
  onStateChange: (state) => {
    // State updates include:
    // - New message chunks (for streaming display)
    // - Source documents used as context
    // - Session status changes
    // - Error states
  }
}
```

Typical state change events:

1. **Search Completed**: Fired when relevant documents are retrieved
2. **Sources Identified**: List of documents used as context
3. **Streaming Chunk**: Each token/chunk from the LLM
4. **Generation Complete**: Final message assembled
5. **Error**: If any step fails

**Sources**: [README.md:251-254](), [packages/orama/README.md:248-251]()

## Message History and Session Management

The `AnswerSession` maintains conversation history across multiple `ask()` calls. This enables:

1. Multi-turn conversations where the LLM has context from previous exchanges
2. Follow-up questions that reference earlier parts of the conversation
3. Context retention without re-searching for every query

### Regeneration Constraints

The error code `ANSWER_SESSION_LAST_MESSAGE_IS_NOT_ASSISTANT` indicates that only assistant messages can be regenerated. This prevents attempting to regenerate user messages or system messages.

**Sources**: [packages/orama/src/errors.ts:46-47]()

## Error Handling

```mermaid
graph TB
    CreateSession["new AnswerSession(db, config)"]
    CheckPlugin["Verify pluginSecureProxy<br/>in db.plugins"]
    CheckModel["Verify chat model<br/>in plugin config"]
    AskQuery["session.ask({ term })"]
    
    ErrorNoPlugin["Error:<br/>PLUGIN_SECURE_PROXY_NOT_FOUND"]
    ErrorNoModel["Error:<br/>PLUGIN_SECURE_PROXY_MISSING_CHAT_MODEL"]
    ErrorRegenerateUser["Error:<br/>ANSWER_SESSION_LAST_MESSAGE_IS_NOT_ASSISTANT"]
    
    CreateSession --> CheckPlugin
    CheckPlugin -->|Missing| ErrorNoPlugin
    CheckPlugin -->|Present| CheckModel
    CheckModel -->|Missing| ErrorNoModel
    CheckModel -->|Present| AskQuery
    AskQuery -.regenerate on user message.-> ErrorRegenerateUser
    
    style ErrorNoPlugin fill:#FFB6C1,stroke:#333,stroke-width:2px
    style ErrorNoModel fill:#FFB6C1,stroke:#333,stroke-width:2px
    style ErrorRegenerateUser fill:#FFB6C1,stroke:#333,stroke-width:2px
```

The Answer Engine validates configuration at both session creation and query execution:

| Error Code | When Thrown | Resolution |
|------------|-------------|------------|
| `PLUGIN_SECURE_PROXY_NOT_FOUND` | `pluginSecureProxy` not installed in Orama instance | Add plugin to `plugins` array in `create()` |
| `PLUGIN_SECURE_PROXY_MISSING_CHAT_MODEL` | No chat model specified in plugin config | Set `models.chat` in `pluginSecureProxy()` config |
| `ANSWER_SESSION_LAST_MESSAGE_IS_NOT_ASSISTANT` | Attempting to regenerate non-assistant message | Only regenerate after assistant responses |

Error messages include documentation links and resolution steps.

**Sources**: [packages/orama/src/errors.ts:44-47]()

## Integration with Search Modes

The Answer Engine leverages Orama's multi-modal search capabilities:

### Full-Text RAG
Retrieves context using BM25-scored keyword search. Suitable for precise factual queries where specific terms matter.

### Vector RAG
Retrieves semantically similar content using embedding-based search. Ideal for conceptual queries or when exact keyword matches aren't available.

### Hybrid RAG
Combines full-text and vector retrieval for balanced results. This mode requires:
- Text embeddings configured via `pluginSecureProxy` or `pluginEmbeddings`
- Both `term` and `vector` parameters in the search

The search mode can be specified in the `ask()` call, allowing different retrieval strategies within the same session.

**Sources**: [README.md:221-264](), [packages/orama/README.md:218-261]()

## Secure API Communication

```mermaid
graph LR
    ClientApp["Client Application<br/>(Browser/Node.js)"]
    AnswerSession["AnswerSession"]
    PluginProxy["pluginSecureProxy"]
    CloudProxy["Orama Cloud Proxy<br/>(cloud.orama.com)"]
    OpenAI["OpenAI API"]
    
    ClientApp -->|"ask({ term })"| AnswerSession
    AnswerSession -->|Chat request| PluginProxy
    PluginProxy -->|"Authenticated request<br/>(with API key)"| CloudProxy
    CloudProxy -->|"Forward with OpenAI key"| OpenAI
    OpenAI -->|"Streaming response"| CloudProxy
    CloudProxy -->|"Proxied stream"| PluginProxy
    PluginProxy -->|"onStateChange events"| AnswerSession
    AnswerSession -->|"Response chunks"| ClientApp
    
    Note1["API keys never exposed<br/>to client side"]
    Note2["All requests authenticated<br/>through Orama Cloud"]
    
    style CloudProxy fill:#98FB98,stroke:#333,stroke-width:2px
    style PluginProxy fill:#87CEEB,stroke:#333,stroke-width:2px
    style AnswerSession fill:#FFD700,stroke:#333,stroke-width:3px
```

The Secure Proxy Plugin architecture ensures that sensitive API keys (e.g., OpenAI keys) never reach the client-side code. All LLM requests are routed through Orama Cloud, which manages authentication and forwards requests to the appropriate provider.

**Sources**: [packages/plugin-secure-proxy/README.md:1-71](), [README.md:219-220](), [packages/orama/README.md:216-217]()

## Usage Examples

### Basic Greeting Example

The simplest Answer Engine setup uses indexed data to provide context for greeting generation:

```typescript
// Configuration from documentation
const secureProxy = await pluginSecureProxy({
  apiKey: 'my-api-key',
  defaultProperty: 'embeddings',
  models: {
    chat: 'openai/gpt-4o-mini'
  }
})

const db = create({
  schema: {
    name: 'string'
  },
  plugins: [secureProxy]
})

insert(db, { name: 'John Doe' })
insert(db, { name: 'Jane Doe' })

const session = new AnswerSession(db, {
  systemPrompt: 'You will get a name as context, please provide a greeting message',
  events: {
    onStateChange: console.log,
  }
})

const response = await session.ask({
  term: 'john'
})
// Result: "Hello, John Doe! How are you doing?"
```

**Sources**: [README.md:225-262](), [packages/orama/README.md:222-259]()

### System Prompt Customization

The `systemPrompt` parameter controls how the LLM interprets and uses the retrieved context. Examples of different prompt strategies:

| Use Case | System Prompt Example |
|----------|----------------------|
| **Factual Q&A** | "You are a precise assistant. Answer questions using only the provided context. If the context doesn't contain the answer, say so." |
| **Conversational** | "You are a friendly assistant. Use the context to provide helpful, conversational responses." |
| **Technical Documentation** | "You are a technical documentation assistant. Provide detailed, accurate answers with code examples when relevant." |
| **Creative Synthesis** | "You are a creative assistant. Use the context as inspiration to generate engaging, informative responses." |

**Sources**: [README.md:250](), [packages/orama/README.md:247]()

## Performance Considerations

### Context Document Limits

The number of documents retrieved as context affects:

1. **LLM Token Usage**: More context = higher costs and slower responses
2. **Relevance**: Too much context may dilute signal with noise
3. **Response Quality**: Too little context may miss important information

Optimal limits typically range from 5-20 documents depending on document size and model context window.

### Streaming Benefits

Streaming responses provide:
- **Perceived Performance**: Users see output immediately
- **Progressive Rendering**: UI can display chunks as they arrive
- **Early Cancellation**: Requests can be aborted mid-stream
- **Better UX**: Feels more interactive than waiting for complete response

The `onStateChange` callback enables implementing streaming UI patterns.

**Sources**: [README.md:251-254](), [packages/orama/README.md:248-251]()

## Relationship to Other Components

The Answer Engine builds upon and integrates with:

| Component | Relationship | Reference |
|-----------|--------------|-----------|
| **Search Engine** | Provides document retrieval for context | [Full-Text Search](#2.4), [Vector Search](#2.5), [Hybrid Search](#2.6) |
| **Plugin System** | Extends Orama with LLM capabilities | [Plugin Architecture](#3.1) |
| **Secure Proxy Plugin** | Handles secure LLM API communication | [Secure Proxy Plugin](#6.3) |
| **Embeddings Plugin** | Optional: generates embeddings for vector RAG | [Embeddings Plugin](#3.6) |
| **Schema System** | Defines searchable properties used as context | [Schema System](#2.2) |

**Sources**: [README.md:221-264](), [packages/orama/README.md:218-261]()

---

# Page: Cloud Search API

# Cloud Search API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugin-docusaurus-v3/.npmrc](packages/plugin-docusaurus-v3/.npmrc)
- [packages/plugin-docusaurus-v3/src/index.ts](packages/plugin-docusaurus-v3/src/index.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx](packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts)
- [packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts](packages/plugin-docusaurus-v3/src/theme/SearchBar/utils.ts)
- [packages/plugin-docusaurus-v3/src/types.ts](packages/plugin-docusaurus-v3/src/types.ts)
- [packages/plugin-docusaurus-v3/src/utils.ts](packages/plugin-docusaurus-v3/src/utils.ts)
- [packages/plugin-docusaurus-v3/tsconfig.json](packages/plugin-docusaurus-v3/tsconfig.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [sandboxes/plugin-docusaurus-v3-sandbox/package.json](sandboxes/plugin-docusaurus-v3-sandbox/package.json)

</details>



This page documents the two primary approaches for managing and deploying Orama Cloud indexes: **CloudManager** (legacy Orama Cloud) and **CollectionManager** (OramaCore). These classes handle index synchronization at build time and search operations at runtime. The page also covers deployment strategies and how these components integrate within the plugin architecture.

## Overview

Orama provides two distinct cloud architectures:

| Component | Cloud Service | Package | Use Case |
|-----------|--------------|---------|----------|
| `CloudManager` | Legacy Orama Cloud | `@oramacloud/client` | Existing indexes with `indexId` |
| `CollectionManager` | OramaCore | `@orama/core` | New indexes with `collectionId` |

Both approaches serve the same purpose but use different underlying infrastructure. Plugins like `@orama/plugin-docusaurus-v3` automatically detect which approach to use based on the configuration.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:9](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:6-8](), [packages/plugin-docusaurus-v3/src/types.ts:9-14]()

## Dual Cloud Architecture

**Diagram: Two Cloud Management Approaches**

```mermaid
graph TB
    subgraph BuildTime["Build Time (Server-Side)"]
        Config["CloudConfig"]
        Detection["Detection Logic"]
        LegacyPath["Legacy Path"]
        CorePath["OramaCore Path"]
    end
    
    subgraph LegacyCloud["Legacy Orama Cloud"]
        CloudManager["CloudManager<br/>(from @oramacloud/client)"]
        IndexMethod["index(indexId)"]
        EmptyMethod["index.empty()"]
        InsertMethod["index.insert()"]
        DeployMethod["index.deploy()"]
    end
    
    subgraph OramaCore["OramaCore"]
        CollectionAPI["Collections API<br/>collections.orama.com"]
        CollectionEndpoint["Collection Endpoint"]
    end
    
    subgraph Runtime["Runtime (Client-Side)"]
        RuntimeDetection["Runtime Detection"]
        LegacySearch["Legacy Search<br/>index.endpoint + api_key"]
        CoreSearch["CollectionManager<br/>collectionID + apiKey"]
    end
    
    Config --> Detection
    Detection -->|"has indexId only"| LegacyPath
    Detection -->|"has collectionId"| CorePath
    
    LegacyPath --> CloudManager
    CloudManager --> IndexMethod
    IndexMethod --> EmptyMethod
    IndexMethod --> InsertMethod
    IndexMethod --> DeployMethod
    
    CorePath --> CollectionAPI
    
    RuntimeDetection -->|"indexId only"| LegacySearch
    RuntimeDetection -->|"collectionId"| CoreSearch
    
    CoreSearch --> CollectionEndpoint
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:116-159](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:79-99]()
</old_str>

<old_str>
## CollectionManager (OramaCore)

The `CollectionManager` class from `@orama/core` provides access to the newer OramaCore infrastructure. Unlike legacy cloud, OramaCore does not require explicit index synchronization during builds—collections are managed through separate APIs.

### Configuration

OramaCore indexes use a `collectionId` instead of `indexId`:

```typescript
// CloudConfig with collectionId
{
  collectionId: string  // Collection identifier
  apiKey: string       // API key for authentication
  indexId: string      // Not used with collectionId
  deploy?: DeployType  // Ignored for OramaCore
}
```

Sources: [packages/plugin-docusaurus-v3/src/types.ts:9-14]()

### Build-Time Behavior

When a `collectionId` is present, the build process skips CloudManager operations entirely:

**Diagram: OramaCore Build-Time Flow**

```mermaid
sequenceDiagram
    participant Plugin as "Docusaurus Plugin"
    participant SyncFn as "syncOramaIndex()"
    participant Detection as "collectionId Detection"
    
    Plugin->>SyncFn: "cloudConfig (collectionId present)"
    SyncFn->>Detection: "Check for collectionId"
    
    Note over Detection: "OramaCore path detected<br/>No build-time sync needed"
    
    Detection->>SyncFn: "Return IndexConfig"
    Note over SyncFn: "IndexConfig = {<br/>  api_key,<br/>  endpoint: 'collections.orama.com',<br/>  collection_id<br/>}"
    
    SyncFn->>Plugin: "IndexConfig"
```

The simplified return path:

```typescript
// From syncOramaIndex function
if (collectionId) {
  return {
    api_key: apiKey,
    endpoint: 'https://collections.orama.com',
    collection_id: collectionId
  }
}
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:125-158]()

### Runtime Initialization

At runtime, the presence of `collectionId` triggers `CollectionManager` initialization:

**Diagram: CollectionManager Runtime Setup**

```mermaid
graph TD
    UseOrama["useOrama() Hook"]
    CloudData["isCloudData() Check"]
    CollectionCheck["collectionId Present?"]
    
    InitCM["new CollectionManager({<br/>collectionID,<br/>apiKey<br/>})"]
    
    SetConfig["Set searchBoxBasicConfig"]
    ConfigWithCM["Config with<br/>collectionManager"]
    ConfigWithEndpoint["Config with<br/>index.endpoint + api_key"]
    
    UseOrama --> CloudData
    CloudData -->|"cloud mode"| CollectionCheck
    
    CollectionCheck -->|"yes (OramaCore)"| InitCM
    CollectionCheck -->|"no (legacy)"| ConfigWithEndpoint
    
    InitCM --> ConfigWithCM
    ConfigWithCM --> SetConfig
    ConfigWithEndpoint --> SetConfig
```

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116]()

### CollectionManager Instantiation

```typescript
// From useOrama.ts
import { CollectionManager } from '@orama/core'

if (collectionId) {
  collectionManager = new CollectionManager({
    collectionID: collectionId,
    apiKey
  })
}

searchBoxBasicConfig = {
  index: {
    endpoint: oramaData.indexConfig.endpoint,
    api_key: oramaData.indexConfig.api_key
  },
  collectionManager: collectionManager
}
```

The `collectionManager` instance is passed to the `OramaSearchBox` component via the `oramaCoreClientInstance` prop.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:85-99](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:25-30]()
</old_str>
<new_str>
## CloudManager (Legacy Orama Cloud)

The `CloudManager` class manages indexes on the legacy Orama Cloud infrastructure. It provides methods for index manipulation and deployment.

### Configuration

Legacy cloud indexes require an `indexId` and `apiKey` in the cloud configuration:

```typescript
// CloudConfig type
{
  indexId: string      // Required for legacy cloud
  apiKey: string       // API key for authentication
  deploy?: DeployType  // Optional deployment strategy
  collectionId: string // Empty for legacy cloud
}
```

Sources: [packages/plugin-docusaurus-v3/src/types.ts:9-14]()

### Build-Time Index Synchronization

**Diagram: CloudManager Index Sync Flow**

```mermaid
sequenceDiagram
    participant Plugin as "Docusaurus Plugin"
    participant SyncFn as "syncOramaIndex()"
    participant CM as "CloudManager"
    participant Index as "index(indexId)"
    participant API as "Orama Cloud API"
    
    Plugin->>SyncFn: "cloudConfig (indexId present)"
    Note over SyncFn: "Legacy path detected"
    
    SyncFn->>CM: "new CloudManager({api_key, baseURL})"
    CM->>Index: "cloudManager.index(indexId)"
    
    alt Deploy enabled
        Index->>API: "await index.empty()"
        Note over API: "Clear existing data"
        
        loop For each chunk (50 docs)
            Index->>API: "await index.insert(chunk)"
        end
        
        alt DeployType.DEFAULT
            Index->>API: "await index.deploy()"
            Note over API: "Deploy to production"
        end
    end
    
    SyncFn->>Plugin: "IndexConfig (endpoint, api_key)"
```

The key functions involved:

- **`syncOramaIndex()`**: Coordinates the sync process [packages/plugin-docusaurus-v3/src/index.ts:116-159]()
- **`insertChunkDocumentsIntoIndex()`**: Inserts documents in batches of 50 [packages/plugin-docusaurus-v3/src/index.ts:161-172]()
- **`loggedOperation()`**: Wraps operations with logging [packages/plugin-docusaurus-v3/src/utils.ts:20-36]()
- **`fetchEndpointConfig()`**: Retrieves index endpoint configuration [packages/plugin-docusaurus-v3/src/utils.ts:38-51]()

Sources: [packages/plugin-docusaurus-v3/src/index.ts:116-159](), [packages/plugin-docusaurus-v3/src/index.ts:161-172](), [packages/plugin-docusaurus-v3/src/utils.ts:20-51]()

### CloudManager Index Methods

The `CloudManager.index()` method returns an index object with the following operations:

| Method | Purpose | When Called |
|--------|---------|-------------|
| `empty()` | Clears all documents from the index | Before inserting new data during deployment |
| `insert(docs[])` | Inserts documents into the index | During build-time sync, in chunks |
| `deploy()` | Deploys the index to production | After all data inserted (if `DeployType.DEFAULT`) |

Sources: [packages/plugin-docusaurus-v3/src/index.ts:134-145]()

### Runtime Search Configuration

At runtime, the client uses the fetched endpoint configuration:

```typescript
// IndexConfig structure
{
  endpoint: string      // API endpoint URL
  api_key: string      // Public API key for search
  collection_id: ''    // Empty for legacy cloud
}
```

The runtime initialization uses this configuration to set up search parameters for the `OramaSearchBox` component.

Sources: [packages/plugin-docusaurus-v3/src/types.ts:27-31](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:79-99]()

## Client Integration Flow

The following diagram illustrates how client applications interact with the Cloud Search API and the flow of search operations:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant SDK as "Orama SDK"
    participant API as "Cloud Search API"
    participant Search as "Search Engine"
    participant Dist as "Distributed Index"

    Client->>SDK: Initialize client with<br/>endpoint and API key
    Note over SDK: OramaClient configuration
    Client->>SDK: search({ term, mode, ... })
    SDK->>API: HTTP Request with<br/>Search Parameters
    API->>Search: Process search parameters
    Search->>Dist: Query distributed indexes
    Note over Search,Dist: Executes across 300+ global<br/>points of presence
    Dist-->>Search: Raw search results
    Search-->>API: Processed results
    API-->>SDK: JSON Response
    SDK-->>Client: Typed search results
```

Sources: packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx

## Deployment Strategies

The `DeployType` enum controls how index updates are deployed to production:

| DeployType | Value | Behavior |
|------------|-------|----------|
| `DEFAULT` | `"default"` | Deploys index to production after data insertion |
| `SNAPSHOT_ONLY` | `"snapshot-only"` | Creates snapshot without deploying |

Sources: [packages/plugin-docusaurus-v3/src/types.ts:3-6]()

### Deployment Flow Comparison

**Diagram: Deployment Strategy Impact**

```mermaid
graph LR
    subgraph NoDeployConfig["deploy: undefined"]
        ND1["CloudManager.index()"]
        ND2["NO index.empty()"]
        ND3["NO index.insert()"]
        ND4["NO index.deploy()"]
        ND1 --> ND2 --> ND3 --> ND4
    end
    
    subgraph SnapshotOnly["deploy: 'snapshot-only'"]
        SO1["CloudManager.index()"]
        SO2["index.empty()"]
        SO3["index.insert(docs)"]
        SO4["SKIP index.deploy()"]
        SO1 --> SO2 --> SO3 --> SO4
    end
    
    subgraph DefaultDeploy["deploy: 'default'"]
        DD1["CloudManager.index()"]
        DD2["index.empty()"]
        DD3["index.insert(docs)"]
        DD4["index.deploy()"]
        DD1 --> DD2 --> DD3 --> DD4
    end
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:138-145]()

### Deployment Logic

```typescript
// From syncOramaIndex function
if (deploy) {
  await loggedOperation(
    'Orama: Reset index data',
    async () => await index.empty(),
    'Orama: Index data reset'
  )
  
  await insertChunkDocumentsIntoIndex(index, oramaDocs)
  
  if (cloudConfig.deploy === DeployType.DEFAULT) {
    await loggedOperation(
      'Orama: Start deployment',
      async () => await index.deploy(),
      'Orama: Deployment started.'
    )
  }
}
```

This logic only applies to legacy CloudManager indexes. OramaCore collections ignore the `deploy` parameter.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:138-145]()

### Validation

The plugin validates cloud configuration before proceeding:

```typescript
function validateCloudConfiguration(cloudConfig: CloudConfig) {
  let isValid = true
  
  const { indexId, apiKey, deploy, collectionId } = cloudConfig
  
  if (!indexId && !collectionId) {
    console.error('Orama: Either indexId or collection are mandatory')
    isValid = false
  }
  
  if (!apiKey) {
    console.error('Orama: Missing apiKey in cloud configuration.')
    isValid = false
  }
  
  if (deploy && !Object.values(DeployType).includes(deploy)) {
    console.error('Orama: Invalid deploy type in cloud configuration.')
    isValid = false
  }
  
  if (!isValid) {
    throw new Error('Orama: Invalid cloud configuration.')
  }
}
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:284-309]()

## Integration with Plugin Architecture

Both cloud approaches integrate seamlessly with the Orama plugin system through the Docusaurus plugin lifecycle.

### Plugin Data Flow

**Diagram: Build-Time to Runtime Data Flow**

```mermaid
sequenceDiagram
    participant Build as "allContentLoaded Hook"
    participant Fetch as "fetchOramaDocs()"
    participant Sync as "syncOramaIndex()"
    participant Global as "actions.setGlobalData()"
    participant Runtime as "useOrama() Hook"
    participant Component as "OramaSearchBox"
    
    Build->>Fetch: "Extract docs from Docusaurus"
    Fetch-->>Build: "OramaDoc[]"
    
    alt Cloud Config Present
        Build->>Sync: "cloudConfig + oramaDocs"
        
        alt Legacy Cloud
            Sync->>Sync: "CloudManager operations"
        else OramaCore
            Sync->>Sync: "Return collection config"
        end
        
        Sync-->>Build: "IndexConfig"
        Build->>Global: "setGlobalData({<br/>  oramaMode: 'cloud',<br/>  indexConfig<br/>})"
    else OSS Mode
        Build->>Global: "setGlobalData({<br/>  oramaMode: 'oss',<br/>  oramaDocs<br/>})"
    end
    
    Runtime->>Global: "usePluginData()"
    Global-->>Runtime: "OramaData"
    
    alt Cloud Mode with collectionId
        Runtime->>Runtime: "new CollectionManager()"
    else Cloud Mode without collectionId
        Runtime->>Runtime: "Use endpoint + api_key"
    else OSS Mode
        Runtime->>Runtime: "Load local index"
    end
    
    Runtime->>Component: "searchBoxConfig"
```

Sources: [packages/plugin-docusaurus-v3/src/index.ts:331-374](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:61-128]()

### Global Data Structure

The plugin stores different data based on the mode:

```typescript
// Cloud mode data
type OramaCloudData = {
  oramaMode: 'cloud'
  indexConfig: IndexConfig  // Contains endpoint, api_key, collection_id
  docsInstances?: string[]
  searchbox?: Record<string, any>
  searchButton?: Record<string, any>
}

// OSS mode data  
type OramaOSSData = {
  oramaMode: 'oss'
  oramaDocs?: OramaDoc[]
  availableVersions?: string[]
  docsInstances?: string[]
  searchbox?: Record<string, any>
  searchButton?: Record<string, any>
}
```

Sources: [packages/plugin-docusaurus-v3/src/types.ts:48-66]()

### Runtime Detection Pattern

The `useOrama()` hook uses type guards to determine configuration:

```typescript
function isCloudData(data: OramaData): data is OramaCloudData {
  return data.oramaMode === 'cloud'
}

// Later in useOrama
if (isCloudData(oramaData)) {
  const collectionId = oramaData.indexConfig.collection_id
  const apiKey = oramaData.indexConfig.api_key
  
  let collectionManager
  
  if (collectionId) {
    // OramaCore path
    collectionManager = new CollectionManager({
      collectionID: collectionId,
      apiKey
    })
  }
  
  // Legacy cloud or OramaCore configuration
  searchBoxBasicConfig = {
    index: {
      endpoint: oramaData.indexConfig.endpoint,
      api_key: oramaData.indexConfig.api_key
    },
    collectionManager: collectionManager
  }
}
```

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:57-99]()

## Search Parameter Handling

The cloud integration handles version filtering differently depending on whether `CollectionManager` is present:

### Version Filtering Pattern

```typescript
// From formatSearchParams function
function formatSearchParams(
  versionName: string,
  collectionManager: CollectionManager | undefined
) {
  if (collectionManager) {
    // OramaCore uses flat property syntax
    return {
      version: versionName
    }
  }
  
  // Legacy cloud uses where clause syntax
  return {
    version: { eq: versionName }
  }
}
```

This difference reflects the different query APIs between OramaCore and legacy cloud.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:35-45]()

## Component Integration

The search UI components receive different configurations based on the cloud type:

**Diagram: OramaSearchBox Configuration**

```mermaid
graph TD
    SearchBox["OramaSearchBox Component"]
    
    HasCM{"collectionManager<br/>present?"}
    
    WithCM["Props with<br/>oramaCoreClientInstance"]
    WithEndpoint["Props with<br/>index.endpoint + api_key"]
    
    CMConfig["OramaCore Configuration:<br/>- oramaCoreClientInstance<br/>- searchParams.where.version"]
    
    LegacyConfig["Legacy Configuration:<br/>- index.endpoint<br/>- index.api_key<br/>- searchParams.where.version.eq"]
    
    SearchBox --> HasCM
    
    HasCM -->|"yes"| WithCM
    HasCM -->|"no"| WithEndpoint
    
    WithCM --> CMConfig
    WithEndpoint --> LegacyConfig
```

The component code spreads different props based on whether `collectionManager` exists:

```typescript
<OramaSearchBox
  {...(collectionManager ? {} : searchBoxConfig.basic)}
  {...searchBoxConfig.custom}
  oramaCoreClientInstance={collectionManager}
  colorScheme={colorMode}
  searchParams={{
    where: formatSearchParams(currentVersion, collectionManager)
  }}
/>
```

When `collectionManager` is present, `searchBoxConfig.basic` (which contains the `index` object) is omitted, and only `oramaCoreClientInstance` is passed.

Sources: [packages/plugin-docusaurus-v3/src/theme/SearchBar/index.tsx:107-116]()

## Summary

The Orama Cloud integration supports two distinct architectures:

1. **Legacy CloudManager**: Requires explicit build-time synchronization using `index.empty()`, `index.insert()`, and `index.deploy()` methods. Configured with `indexId` and uses the legacy Orama Cloud infrastructure.

2. **OramaCore CollectionManager**: Uses the newer Collections API with no build-time sync required. Configured with `collectionId` and initialized at runtime using the `CollectionManager` class from `@orama/core`.

Both approaches provide the same search capabilities but use different underlying APIs and deployment workflows. The plugin architecture automatically detects and handles both cases through configuration-based routing.

Sources: [packages/plugin-docusaurus-v3/src/index.ts:116-159](), [packages/plugin-docusaurus-v3/src/theme/SearchBar/useOrama.ts:74-116]()

## Response Structure

The Cloud Search API returns a standardized response format containing:

| Field | Description |
|-------|-------------|
| `count` | Total number of matching results |
| `elapsed` | Time taken to execute the search |
| `hits` | Array of matching documents with scores |
| `facets` | Facet information (when requested) |

Example response:

```javascript
{
  "count": 15,
  "elapsed": { "formatted": "78ms", "raw": 78000000 },
  "hits": [
    { 
      "document": { "title": "Red Leather Shoes", ... },
      "score": 0.89
    },
    // More results...
  ],
  "facets": {
    // Facet data when requested
  }
}
```

Sources: packages/docs/src/content/docs/cloud/performing-search/full-text-search.mdx

## Data Source Connections

The Cloud Search API works with indexes created from various data sources:

```mermaid
graph TD
    subgraph "Data Sources"
        Static["Static Files<br>(JSON/CSV)"]
        Native["Native Integrations<br>(Shopify, Strapi, etc.)"]
        Custom["Custom Integrations<br>(REST APIs, Remote JSON)"]
        Crawler["Web Crawler"]
    end
    
    subgraph "Cloud Platform"
        IndexMgmt["Index Management"]
        CloudIndex["Cloud Indexes"]
        SearchAPI["Cloud Search API"]
    end
    
    Static --> IndexMgmt
    Native --> IndexMgmt
    Custom --> IndexMgmt
    Crawler --> IndexMgmt
    
    IndexMgmt --> CloudIndex
    CloudIndex --> SearchAPI
    
    subgraph "Client Applications"
        SDK["SDK Integration"]
        ClientApp["Client Application"]
    end
    
    SearchAPI --> SDK
    SDK --> ClientApp

    classDef primary stroke-width:2px;
    class SearchAPI,CloudIndex primary;
```

Sources: packages/docs/src/content/docs/cloud/data-sources/introduction-to-data-sources.mdx, packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx

## Performance and Scalability

The Cloud Search API is designed for global distribution and high performance:

- Indexes are distributed to 300+ global points of presence
- Located in 100+ countries for minimal latency
- Automatic scaling to handle search volume
- Optimized for both small and large indexes

Sources: packages/docs/src/content/docs/cloud/performing-search/vector-search.mdx:10-11, packages/docs/src/content/docs/cloud/performing-search/hybrid-search.mdx:10-11

## Related Cloud Components

The Cloud Search API is part of a larger ecosystem of Orama Cloud services:

- **Answer Engine**: Provides conversational AI capabilities using RAG techniques, building on top of the search capabilities (see [Answer Engine](#4.1))
- **Client Abstraction**: The `Switch` class that provides a unified interface for both cloud and local Orama instances (see [Client Abstraction](#4.3))
- **Index Management**: APIs for managing index data, including insertion, updates, and deployments

Sources: packages/docs/src/content/docs/cloud/answer-engine/creating-an-answer-session.mdx, packages/docs/src/content/docs/cloud/data-sources/custom-integrations/rest-apis.mdx

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This Developer Guide serves as a comprehensive resource for developers who want to work with, extend, or contribute to the Orama search engine. It covers essential information about setting up your development environment, understanding the codebase structure, and following best practices when contributing to the project. For specific details about the Orama documentation system itself, see [Documentation System](#7.1).

## Development Environment Setup

### Prerequisites

To work with the Orama codebase, you'll need the following installed on your system:

- Node.js (version 16 or higher)
- pnpm (preferred package manager)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/oramasearch/orama.git
   cd orama
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Build all packages:
   ```bash
   pnpm build
   ```

Sources: `.gitignore:1-18`

## Repository Structure

Orama is organized as a monorepo using pnpm workspaces. Understanding this structure is essential for effective development.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Root Directory"]
        Packages["packages/*"]
        Tests["tests"]
        Docs["docs"]
        Scripts["scripts"]
    end

    subgraph "Package Categories"
        Core["@orama/orama<br>Core Engine"]
        Plugins["Plugin Packages<br>@orama/plugin-*"]
        Stemmers["@orama/stemmers"]
        Stopwords["@orama/stopwords"]
        Cloud["@oramacloud/*<br>Cloud Packages"]
        UI["UI Components<br>@orama/react-components"]
    end

    Root --> Packages
    Root --> Tests
    Root --> Docs
    Root --> Scripts

    Packages --> Core
    Packages --> Plugins
    Packages --> Stemmers
    Packages --> Stopwords
    Packages --> Cloud
    Packages --> UI
```

Sources: `.gitignore:1-18`

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `packages/orama` | Core search engine implementation |
| `packages/plugin-*` | Various plugins extending Orama's functionality |
| `packages/stemmers` | Language-specific stemmers for text processing |
| `packages/stopwords` | Stop word collections for different languages |
| `docs` | Documentation website source |
| `tests` | Test suites for core functionality and integration tests |
| `scripts` | Utility scripts for building, testing, and other operations |

## Development Workflow

### Building the Project

Orama uses Turbo for efficient builds and task running. Common build commands include:

```bash
# Build all packages
pnpm build

# Build a specific package
pnpm --filter @orama/orama build

# Development mode with watching
pnpm dev
```

Sources: `.gitignore:13`

### Testing

The codebase employs comprehensive testing to ensure quality:

```bash
# Run all tests
pnpm test

# Run tests for a specific package
pnpm --filter @orama/orama test

# Run tests with coverage
pnpm test:coverage
```

Test coverage reports can be found in the `coverage/` directory after running the coverage command.

Sources: `.gitignore:3`

## Code Quality Tools

### ESLint for Code Linting

Orama uses ESLint to enforce code quality and consistency. The linting configuration ignores specific file types and directories as shown in the `.eslintignore` file.

```bash
# Run linting across all packages
pnpm lint

# Fix automatically fixable issues
pnpm lint:fix
```

Sources: `.eslintignore:1-23`

### Continuous Integration

Orama employs GitHub Actions for continuous integration, running tests and linting on pull requests to ensure code quality before merging.

## Contributing to Orama

### Contribution Process

The recommended workflow for contributions is:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## Architecture Overview for Developers

Understanding Orama's architecture is crucial for effective development. The following diagram illustrates the main components of the system from a developer's perspective:

```mermaid
flowchart TD
    subgraph "Developer Interaction Points"
        SchemaAPI["create()<br>Schema Definition"]
        DocOps["insert()<br>update()<br>remove()"]
        SearchAPI["search()<br>searchByVector()<br>hybridSearch()"]
        PluginAPI["registerPlugin()<br>beforeInsert()<br>afterSearch()"]
    end

    subgraph "Core Implementation"
        IndexSystem["Index System"]
        DocumentStore["DocumentStore"]
        Tokenizer["TokenizerManager"]
        Sorter["SorterManager"]
        PluginManager["PluginManager"]
    end

    subgraph "Data Structures"
        RadixTree["RadixTree"]
        AVLTree["AVLTree"]
        VectorIndex["VectorIndex"]
        FlatTree["FlatTree"]
    end

    SchemaAPI --> IndexSystem
    DocOps --> DocumentStore
    DocOps --> IndexSystem
    SearchAPI --> IndexSystem
    SearchAPI --> DocumentStore
    SearchAPI --> Sorter
    PluginAPI --> PluginManager

    IndexSystem --> RadixTree
    IndexSystem --> AVLTree
    IndexSystem --> VectorIndex
    IndexSystem --> FlatTree
    
    PluginManager -.-> SchemaAPI
    PluginManager -.-> DocOps
    PluginManager -.-> SearchAPI
```

Sources: Architecture diagrams from prompt

### Plugin Development Workflow

When developing plugins for Orama, it's important to understand the plugin lifecycle and hook system:

```mermaid
sequenceDiagram
    participant Developer
    participant PluginManager
    participant OramaInstance
    participant CoreComponents

    Developer->>PluginManager: registerPlugin(myPlugin)
    PluginManager->>OramaInstance: Attach plugin hooks
    
    Note over OramaInstance,CoreComponents: During document operations
    OramaInstance->>PluginManager: beforeInsert(doc)
    PluginManager->>Developer: plugin.beforeInsert(doc)
    Developer-->>PluginManager: Modified document
    PluginManager-->>OramaInstance: Return modified document
    OramaInstance->>CoreComponents: Process document
    OramaInstance->>PluginManager: afterInsert(doc, id)
    PluginManager->>Developer: plugin.afterInsert(doc, id)
    
    Note over OramaInstance,CoreComponents: During search operations
    OramaInstance->>PluginManager: beforeSearch(params)
    PluginManager->>Developer: plugin.beforeSearch(params)
    Developer-->>PluginManager: Modified search params
    PluginManager-->>OramaInstance: Return modified params
    OramaInstance->>CoreComponents: Execute search
    OramaInstance->>PluginManager: afterSearch(results)
    PluginManager->>Developer: plugin.afterSearch(results)
    Developer-->>PluginManager: Modified results
    PluginManager-->>OramaInstance: Return modified results
```

Sources: Architecture diagrams from prompt

## Performance Considerations

### Benchmarking

Orama provides benchmarking tools to test performance:

```bash
pnpm benchmark
```

The benchmark results are stored in the `benchmark/` directory.

Sources: `.gitignore:18`

### Memory Usage Optimization

When working with large datasets, consider the following optimization techniques:

1. Use appropriate schema types for your data
2. Configure tokenization and stemming options for your specific use case
3. For large indexes, use the data persistence plugin to save and load indexes efficiently

## Debugging Tips

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| High memory consumption | Review schema structure, consider chunking large documents |
| Slow indexing | Use batch inserts instead of individual inserts |
| Unexpected search results | Check tokenizer and stemmer configuration |
| Plugin not working | Verify hook registration and plugin ordering |

### Development Tools

For debugging, you can use:

- Node.js inspector
- Chrome DevTools for Node.js
- The `.dev` directory (which is gitignored) for temporary development files

Sources: `.gitignore:11`

## Documentation Development

When adding new features, it's important to update the documentation accordingly. The Orama documentation is built using Docusaurus, and the source files are located in the `docs` directory.

To run the documentation site locally:

```bash
cd docs
pnpm start
```

Sources: `.gitignore:1`, `.gitignore:9`

## Distribution and Packaging

Orama packages are distributed through npm. When preparing a package for distribution:

1. Ensure all tests pass
2. Update the package version according to semantic versioning
3. Build the package with `pnpm build`
4. The compiled output will be available in the `dist/` or `lib/` directories

Sources: `.gitignore:4-5`

## Conclusion

This Developer Guide provides the essential information you need to contribute to or extend Orama effectively. As the project evolves, refer to the official documentation and this guide for the most up-to-date information.

For further details on specific components of the system, refer to the other wiki pages, especially the [Core Search Engine](#2) and [Plugin System](#3) pages.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)

</details>



This document describes the build tooling and compilation strategies used across the Orama monorepo. The build system is responsible for transforming TypeScript source code into multiple output formats (ESM, CommonJS, Browser, Deno) across all packages in the monorepo.

For information about testing infrastructure, see [Testing Strategy](#7.2). For documentation building, see [Documentation System](#7.3).

## Purpose and Scope

The Orama build system manages:
- Monorepo orchestration using Turbo
- TypeScript compilation to multiple module formats
- Package-specific build configurations
- Development workflows with watch mode
- Code quality tooling (linting, formatting)

## Monorepo Orchestration

The repository uses **pnpm workspaces** combined with **Turbo** for efficient monorepo management.

### Workspace Configuration

The root [package.json:5-8]() defines workspace packages:

```json
"workspaces": [
  "packages/*",
  "sandboxes/*"
]
```

This structure allows all packages under `packages/` and experimental code in `sandboxes/` to share dependencies and benefit from coordinated builds.

### Turbo Build Pipeline

Turbo is used for task orchestration across the monorepo. The root [package.json:10]() defines:

```json
"scripts": {
  "build": "turbo build"
}
```

When `pnpm build` is executed at the root, Turbo:
1. Analyzes the dependency graph between packages
2. Determines the optimal build order
3. Executes builds in parallel where possible
4. Caches build outputs for unchanged packages

**Sources:** [package.json:1-83]()

---

## Build Tool Matrix

Different packages in the monorepo use different build tools based on their specific requirements:

```mermaid
graph TB
    subgraph "Core Package"
        Orama["@orama/orama"]
        OramaTool["tshy"]
    end
    
    subgraph "Framework Plugins"
        Docusaurus["@orama/plugin-docusaurus"]
        DocusaurusTool["tsc"]
        Astro["@orama/plugin-astro"]
        AstroTool["swc"]
        Nextra["@orama/plugin-nextra"]
        NextraTool["swc"]
    end
    
    subgraph "Feature Plugins"
        MatchHighlight["@orama/plugin-match-highlight"]
        MatchHighlightTool["tsup"]
        DataPersistence["@orama/plugin-data-persistence"]
        DataPersistenceTool["swc"]
        Parsedoc["@orama/plugin-parsedoc"]
        ParsedocTool["swc"]
    end
    
    subgraph "Language Packages"
        Stemmers["@orama/stemmers"]
        StemmersTool["custom build script"]
        Stopwords["@orama/stopwords"]
        StopwordsTool["custom build script"]
    end
    
    Orama --> OramaTool
    Docusaurus --> DocusaurusTool
    Astro --> AstroTool
    Nextra --> NextraTool
    MatchHighlight --> MatchHighlightTool
    DataPersistence --> DataPersistenceTool
    Parsedoc --> ParsedocTool
    Stemmers --> StemmersTool
    Stopwords --> StopwordsTool
```

**Sources:** [packages/orama/package.json:99](), [packages/plugin-docusaurus/package.json:22](), [packages/plugin-astro/package.json:37](), [packages/plugin-nextra/package.json:26](), [packages/plugin-match-highlight/package.json:36](), [packages/plugin-data-persistence/package.json:28](), [packages/plugin-parsedoc/package.json:32](), [packages/stemmers/package.json:162](), [packages/stopwords/package.json:177]()

---

## Core Package Build System

The `@orama/orama` package uses **tshy** as its primary build tool, which enables sophisticated multi-format output.

### tshy Configuration

The [packages/orama/package.json:167-179]() defines the tshy configuration:

```json
"tshy": {
  "exports": {
    "./package.json": "./package.json",
    ".": "./src/index.ts",
    "./internals": "./src/internals.ts",
    "./components": "./src/components.ts",
    "./trees": "./src/trees.ts"
  },
  "esmDialects": [
    "deno",
    "browser"
  ]
}
```

tshy automatically generates:
- **ESM**: Standard ES modules for Node.js
- **CommonJS**: For legacy Node.js environments
- **Deno**: ES modules with Deno-specific type definitions
- **Browser**: ES modules optimized for browser environments

### Multi-Format Export Map

The package exports [packages/orama/package.json:8-82]() use conditional exports to route to the correct build:

| Condition | Output Path | Use Case |
|-----------|-------------|----------|
| `deno` | `./dist/deno/` | Deno runtime |
| `browser` | `./dist/browser/` | Browser environments |
| `import` | `./dist/esm/` | Node.js ESM |
| `require` | `./dist/commonjs/` | Node.js CommonJS |

Each condition provides both the compiled JavaScript (`.js` or `.cjs`) and TypeScript definitions (`.d.ts`).

### Development Build

For development, the core package uses SWC with watch mode [packages/orama/package.json:96-97]():

```json
"predev": "rm -rf dist && mkdir dist",
"dev": "swc -s -w --extensions .ts,.cts -d dist src"
```

SWC is a fast TypeScript-to-JavaScript compiler written in Rust, providing near-instantaneous compilation for rapid iteration.

**Sources:** [packages/orama/package.json:1-181]()

---

## Plugin Build Strategies

### SWC-Based Builds

Most plugins use **SWC** for compilation. Example from [packages/plugin-astro/package.json:36-38]():

```json
"dev": "swc --delete-dir-on-start -s -w --extensions .ts -d dist src",
"build": "swc --delete-dir-on-start --extensions .ts -d dist src",
"postbuild": "tsc -p . --emitDeclarationOnly"
```

This strategy:
1. Uses SWC for fast JavaScript compilation
2. Runs TypeScript compiler in declaration-only mode for type definitions
3. Results in `.js` files from SWC and `.d.ts` files from tsc

### TypeScript Compiler

Some plugins use tsc directly [packages/plugin-docusaurus/package.json:22-23]():

```json
"build": "rm -rf dist && tsc",
"postbuild": "sh scripts/postbuild.sh"
```

This is simpler but slower, suitable for packages with less complex build requirements.

### tsup

The match-highlight plugin uses **tsup** [packages/plugin-match-highlight/package.json:36](), a zero-config TypeScript bundler:

```json
"build": "tsup --config tsup.lib.js"
```

tsup bundles the library into multiple formats from a single configuration file, suitable for small plugins with minimal dependencies.

### Custom Build Scripts

Language packages (`@orama/stemmers`, `@orama/stopwords`) use Node.js scripts [packages/stemmers/package.json:162]():

```json
"build": "node scripts/build.js"
```

These scripts handle specialized transformations for the 28+ language stemmers and stopwords.

**Sources:** [packages/plugin-astro/package.json:36-38](), [packages/plugin-docusaurus/package.json:22-23](), [packages/plugin-match-highlight/package.json:36](), [packages/stemmers/package.json:162]()

---

## Build Output Formats

```mermaid
graph LR
    subgraph "Source"
        TS["TypeScript Source<br/>src/**/*.ts"]
    end
    
    subgraph "Build Tools"
        TSHY["tshy"]
        SWC["swc"]
        TSC["tsc"]
        TSUP["tsup"]
    end
    
    subgraph "Output Formats"
        ESM["ESM<br/>dist/esm/"]
        CJS["CommonJS<br/>dist/commonjs/"]
        DENO["Deno<br/>dist/deno/"]
        BROWSER["Browser<br/>dist/browser/"]
    end
    
    subgraph "Type Definitions"
        DTS["TypeScript Definitions<br/>.d.ts files"]
    end
    
    TS --> TSHY
    TS --> SWC
    TS --> TSC
    TS --> TSUP
    
    TSHY --> ESM
    TSHY --> CJS
    TSHY --> DENO
    TSHY --> BROWSER
    TSHY --> DTS
    
    SWC --> ESM
    TSC --> DTS
    
    TSUP --> ESM
    TSUP --> CJS
    TSUP --> DTS
```

### Module Format Details

**ESM (ES Modules)**
- Modern JavaScript module format
- Used by Node.js, Deno, and modern browsers
- File extension: `.js` with `"type": "module"` in package.json
- Import syntax: `import { create } from '@orama/orama'`

**CommonJS**
- Legacy Node.js module format
- Required for older Node.js versions and some build tools
- File extension: `.cjs`
- Import syntax: `const { create } = require('@orama/orama')`

**Deno**
- ES Modules optimized for Deno runtime
- Removes Node.js-specific polyfills
- Uses Deno-compatible type definitions

**Browser**
- ES Modules optimized for browsers
- Removes Node.js-specific APIs
- May include additional polyfills

**Sources:** [packages/orama/package.json:8-82]()

---

## Development Workflow

```mermaid
graph TB
    Start["Developer modifies source"]
    
    subgraph "Development Mode"
        Watch["File watcher detects change"]
        Compile["SWC compiles TypeScript"]
        Output["Updated dist/ files"]
    end
    
    subgraph "Build Validation"
        Lint["biome format/lint"]
        Test["tap test suite"]
        TypeCheck["tsc --noEmit"]
    end
    
    subgraph "Production Build"
        Clean["Clean dist directory"]
        Build["Run build tool<br/>tshy/swc/tsc/tsup"]
        Types["Generate .d.ts files"]
        Package["Package ready for publish"]
    end
    
    Start --> Watch
    Watch --> Compile
    Compile --> Output
    Output --> Start
    
    Output -.validate.-> Lint
    Lint --> Test
    Test --> TypeCheck
    
    TypeCheck -.production.-> Clean
    Clean --> Build
    Build --> Types
    Types --> Package
```

### Watch Mode

During development, packages can be run in watch mode. Example from [packages/orama/package.json:96-97]():

```json
"predev": "rm -rf dist && mkdir dist",
"dev": "swc -s -w --extensions .ts,.cts -d dist src"
```

The `-w` flag enables file watching, automatically recompiling on changes.

### Production Build

Production builds run through validation steps [packages/orama/package.json:98-99]():

```json
"prebuild": "npm run lint",
"build": "tshy"
```

The `prebuild` script ensures code quality before compilation.

**Sources:** [packages/orama/package.json:96-99]()

---

## Code Quality Tools

### Biome (Formatting and Linting)

The monorepo uses **Biome** (previously Rome) as a unified formatter and linter [package.json:11-12]():

```json
"format": "biome format --write ./packages",
"format:hook": "biome format --write --no-errors-on-unmatched ./packages"
```

Biome configuration is defined in a separate biome configuration file (not shown in provided sources) and handles:
- Code formatting (replacing Prettier)
- Linting (replacing ESLint for most rules)
- Import sorting

### Pre-commit Hooks

Husky is configured for git hooks [package.json:16]():

```json
"prepare": "husky install .husky"
```

Lint-staged runs formatting on changed files [package.json:54-57]():

```json
"lint-staged": {
  "*": [
    "pnpm format:hook"
  ]
}
```

This ensures all committed code is properly formatted.

**Sources:** [package.json:11-12](), [package.json:16](), [package.json:54-57]()

---

## Testing Integration

The build system integrates with the testing infrastructure through specific scripts [packages/orama/package.json:101-105]():

```json
"test": "c8 -c tests/config/c8-local.json tap tests/*.test.ts",
"test:ci": "c8 -c tests/config/c8-ci.json tap --no-color tests/*.test.ts",
"test:smoke": "tap tests/smoke/*.test.ts",
"test:types": "tsc --emitDeclarationOnly; tsd --files tests/type/",
"ci": "npm run build && npm run test:ci && npm run test:types"
```

| Command | Purpose |
|---------|---------|
| `test` | Run tests locally with coverage |
| `test:ci` | Run tests in CI with strict coverage |
| `test:smoke` | Run quick smoke tests |
| `test:types` | Validate TypeScript types |
| `ci` | Full CI pipeline: build + test + type check |

For detailed testing documentation, see [Testing Strategy](#7.2).

**Sources:** [packages/orama/package.json:101-105]()

---

## Package Publishing

### Version Management

All packages in the monorepo share the same version number [package.json:3]():

```json
"version": "3.1.18"
```

This synchronized versioning simplifies dependency management between packages.

### Release Script

Publishing is handled by a custom release script [package.json:17]():

```json
"publish-packages": "node scripts/release.mjs"
```

This script likely handles:
- Building all packages
- Updating version numbers
- Publishing to npm registry
- Creating git tags

### Package Manager

The monorepo uses pnpm with a specific version [package.json:82]():

```json
"packageManager": "pnpm@10.9.0+sha512.0486e394640d3c1fb3c9d43d49cf92879ff74f8516959c235308f5a8f62e2e19528a65cdc2a3058f587cde71eba3d5b56327c8c33a97e4c4051ca48a10ca2d5f"
```

The SHA hash ensures consistent installation across environments.

**Sources:** [package.json:3](), [package.json:17](), [package.json:82]()

---

## Build Tool Details

### tshy

tshy is a TypeScript-to-everything compiler that generates multiple module formats from a single source.

**Key Features:**
- Single source, multiple outputs
- Automatic conditional exports generation
- Support for ESM dialects (Deno, Browser)
- Type-safe package exports

**Configuration:** [packages/orama/package.json:167-179]()

### SWC

SWC (Speedy Web Compiler) is a Rust-based TypeScript compiler.

**Key Features:**
- Extremely fast compilation (10-100x faster than tsc)
- Configurable via `.swcrc` or command-line flags
- Watch mode for development
- Source map generation

**Usage:** [packages/plugin-astro/package.json:36-38]()

### tsup

tsup is a zero-config bundler powered by esbuild.

**Key Features:**
- Fast bundling
- Multiple format output from single config
- Code splitting support
- Minification

**Usage:** [packages/plugin-match-highlight/package.json:36]()

**Sources:** [packages/orama/package.json:167-179](), [packages/plugin-astro/package.json:36-38](), [packages/plugin-match-highlight/package.json:36]()

---

## Environment Requirements

### Node.js Version

All packages require Node.js 20 or higher [package.json:79-81]():

```json
"engines": {
  "node": ">= 20.0.0"
}
```

This requirement is enforced across the entire monorepo.

### TypeScript Version

The monorepo uses TypeScript 5.0 [package.json:37]():

```json
"typescript": "^5.0.0"
```

This version is specified as a dev dependency at the root and inherited by all packages.

**Sources:** [package.json:79-81](), [package.json:37]()

---

## Build Performance Optimizations

### Turbo Caching

Turbo caches build outputs based on:
- Source file contents
- Package dependencies
- Build script configuration
- Environment variables

When rebuilding, if inputs haven't changed, Turbo restores cached outputs instead of recompiling.

### Parallel Execution

Turbo analyzes the dependency graph and builds packages in parallel when they don't depend on each other:

```
┌─────────────────────┐
│  @orama/stemmers    │──┐
│  @orama/stopwords   │  │
└─────────────────────┘  │
                         ├─→ @orama/orama ──→ Plugins (parallel)
┌─────────────────────┐  │
│  @orama/tokenizers  │──┘
└─────────────────────┘
```

This reduces total build time significantly in large monorepos.

### Incremental Compilation

SWC's watch mode performs incremental compilation, only recompiling changed files rather than the entire project.

**Sources:** [package.json:10]()

---

## Common Build Issues and Solutions

### Type Definition Mismatches

**Problem:** Different build tools generate `.d.ts` files differently.

**Solution:** Use `tsc --emitDeclarationOnly` in a postbuild step to ensure consistent type definitions [packages/plugin-astro/package.json:38]():

```json
"postbuild": "tsc -p . --emitDeclarationOnly"
```

### Conditional Export Resolution

**Problem:** Package consumers see different exports based on their environment.

**Solution:** Test package in multiple environments (Node.js ESM, Node.js CommonJS, Deno, Browser) before publishing. The core package's extensive export map [packages/orama/package.json:8-82]() demonstrates proper configuration.

### Watch Mode File Changes

**Problem:** Watch mode doesn't detect changes in imported packages.

**Solution:** Use pnpm's workspace protocol (`workspace:*`) for internal dependencies, which creates symlinks that propagate changes automatically.

**Sources:** [packages/plugin-astro/package.json:38](), [packages/orama/package.json:8-82]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/levenshtein.ts](packages/orama/src/components/levenshtein.ts)
- [packages/orama/src/components/sync-blocking-checker.ts](packages/orama/src/components/sync-blocking-checker.ts)
- [packages/orama/src/methods/insert.ts](packages/orama/src/methods/insert.ts)
- [packages/orama/src/methods/remove.ts](packages/orama/src/methods/remove.ts)
- [packages/orama/src/methods/update.ts](packages/orama/src/methods/update.ts)
- [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts)
- [packages/orama/src/utils.ts](packages/orama/src/utils.ts)
- [packages/orama/tests/dataset.test.ts](packages/orama/tests/dataset.test.ts)
- [packages/orama/tests/insert.test.ts](packages/orama/tests/insert.test.ts)
- [packages/orama/tests/issue-866.test.ts](packages/orama/tests/issue-866.test.ts)
- [packages/orama/tests/levenshtein.test.ts](packages/orama/tests/levenshtein.test.ts)
- [packages/orama/tests/main.test.ts](packages/orama/tests/main.test.ts)
- [packages/orama/tests/search.test.ts](packages/orama/tests/search.test.ts)
- [packages/orama/tests/snapshots/events.json](packages/orama/tests/snapshots/events.json)
- [scripts/version.mjs](scripts/version.mjs)

</details>



This page documents the testing approach used in the Orama monorepo, including test frameworks, organization patterns, coverage measurement, and type testing. For information about building the codebase, see [Build System](#7.1).

---

## Test Framework and Organization

Orama uses the **tap** test framework across all packages. Test files are co-located with their source code in `tests/` directories within each package, following a `*.test.ts` naming convention.

### Directory Structure

```
packages/
├── orama/
│   ├── src/
│   └── tests/
│       ├── search.test.ts
│       ├── insert.test.ts
│       ├── dataset.test.ts
│       ├── levenshtein.test.ts
│       ├── datasets/
│       │   └── events.json
│       └── snapshots/
│           └── events.json
├── plugin-qps/
│   ├── src/
│   └── tests/
└── [other packages...]
```

Tests are organized hierarchically within each package, with related functionality grouped into subdirectories when necessary (e.g., `datasets/` for test data, `snapshots/` for regression test baselines).

**Sources**: [packages/orama/tests/search.test.ts:1-10](), [packages/orama/tests/insert.test.ts:1-10](), [packages/orama/tests/dataset.test.ts:1-10]()

---

## Test Framework: Tap

### Basic Test Structure

All tests use the `tap` framework imported as `t`, with nested test hierarchies:

```typescript
import t from 'tap'
import { create, insert, search } from '../src/index.js'

t.test('search method', async (t) => {
  t.test('with term', async (t) => {
    t.test('should return all documents on empty string', async (t) => {
      const result = await search(db, { term: '' })
      t.ok(result.elapsed)
      t.equal(result.count, 4)
      t.end()
    })
  })
})
```

Each test uses `t.test(description, handler)` for grouping and assertions like:
- `t.ok()` - truthiness
- `t.equal()` - equality
- `t.strictSame()` - deep equality
- `t.throws()` - exception verification
- `t.match()` - partial matching
- `t.end()` - explicit test completion (optional with async)

**Sources**: [packages/orama/tests/search.test.ts:5-31](), [packages/orama/tests/insert.test.ts:11-28]()

---

## Test Patterns and Categories

### Diagram: Test Type Distribution

```mermaid
graph TB
    Tests["Test Suite"]
    
    Tests --> Unit["Unit Tests"]
    Tests --> Integration["Integration Tests"]
    Tests --> Regression["Regression Tests"]
    Tests --> Snapshot["Snapshot Tests"]
    
    Unit --> RadixTree["RadixTree operations<br/>[radix.ts]"]
    Unit --> Levenshtein["Levenshtein distance<br/>[levenshtein.test.ts]"]
    Unit --> Utils["Utility functions<br/>[utils.ts]"]
    
    Integration --> SearchFlow["search() pipeline<br/>[search.test.ts]"]
    Integration --> InsertFlow["insert() + index<br/>[insert.test.ts]"]
    Integration --> CRUD["CRUD operations<br/>[remove/update tests]"]
    
    Regression --> Issues["Issue-specific tests<br/>[issue-866.test.ts]"]
    Regression --> EdgeCases["Edge case coverage<br/>[tolerance, exact match]"]
    
    Snapshot --> DatasetTests["Large dataset validation<br/>[dataset.test.ts]"]
    Snapshot --> Pagination["Pagination consistency<br/>[snapshots/events.json]"]
```

**Sources**: [packages/orama/tests/search.test.ts:1-740](), [packages/orama/tests/levenshtein.test.ts:1-277](), [packages/orama/tests/issue-866.test.ts:1-108](), [packages/orama/tests/dataset.test.ts:1-241]()

---

## Unit Test Patterns

### Algorithm Testing

Orama extensively tests core algorithms with boundary conditions and edge cases:

**Levenshtein Distance Testing** ([levenshtein.test.ts:7-80]()):
- Exact matches (distance = 0)
- Within tolerance bounds
- At tolerance limits
- Beyond tolerance
- Empty string handling
- Prefix/suffix matching

**Tree Structure Testing** ([radix.ts:1-444]()):
- Node insertion and traversal
- Word removal and cleanup
- Document association
- Prefix matching
- Fuzzy search with tolerance

**Sources**: [packages/orama/tests/levenshtein.test.ts:7-186](), [packages/orama/src/trees/radix.ts:95-172]()

---

## Integration Test Patterns

### CRUD Operation Testing

Tests verify the complete document lifecycle with various data types and configurations:

```mermaid
graph LR
    subgraph "Test Flow"
        Create["create()<br/>with schema"]
        Insert["insert()<br/>document"]
        Verify["search()<br/>verification"]
        Update["update()<br/>document"]
        Remove["remove()<br/>document"]
    end
    
    Create --> Insert
    Insert --> Verify
    Verify --> Update
    Update --> Verify
    Verify --> Remove
    Remove --> Verify
    
    subgraph "Assertions"
        SchemaValid["Schema validation"]
        IndexState["Index consistency"]
        SearchResults["Search correctness"]
        DocCount["Document count"]
    end
    
    Insert --> SchemaValid
    Insert --> IndexState
    Verify --> SearchResults
    Remove --> DocCount
```

**Example Test Pattern** ([insert.test.ts:12-28]()):
```typescript
t.test('should correctly insert and retrieve data', async (t) => {
  const db = await create({
    schema: { example: 'string' } as const
  })
  
  const id = await insert(db, { example: 'The quick, brown, fox' })
  const result = await search(db, { term: 'quick', properties: ['example'] })
  
  t.ok(id)
  t.equal(result.count, 1)
  t.equal(result.hits[0].document.example, 'The quick, brown, fox')
})
```

**Sources**: [packages/orama/tests/insert.test.ts:12-28](), [packages/orama/tests/search.test.ts:5-180]()

---

## Search Feature Testing

### Comprehensive Search Scenarios

The test suite covers all search modes and parameter combinations:

| Feature | Test Coverage | File Location |
|---------|---------------|---------------|
| **Term Search** | Empty strings, partial matches, multiple terms | [search.test.ts:6-180]() |
| **Exact Matching** | Case sensitivity, prefix exclusion | [search.test.ts:182-217](), [issue-866.test.ts]() |
| **Fuzzy Search** | Tolerance levels 0-5, Levenshtein bounds | [search.test.ts:219-344]() |
| **Pagination** | Limit/offset, edge cases, out of bounds | [search.test.ts:347-386]() |
| **Nested Properties** | Multi-level objects, dot notation | [search.test.ts:477-596]() |
| **Geosearch** | Radius queries, polygon queries | [search.test.ts:652-701]() |
| **Custom Tokenizers** | Language-specific, custom logic | [search.test.ts:703-738]() |

**Sources**: [packages/orama/tests/search.test.ts:6-740]()

---

## Regression Testing

### Issue-Specific Test Cases

Orama maintains regression tests for resolved bugs, ensuring fixes persist across refactors:

**Test Naming Convention**: Tests for specific issues use `fix-[issue-number]` or `issue-[issue-number]` naming:

```typescript
// packages/orama/tests/search.test.ts:742-768
t.test('fix-544', async (t) => {
  const db = create({
    schema: { name: 'string' } as const,
    components: { tokenizer: { stemming: true, stopWords: englishStopwords }}
  })
  
  await insert(db, { name: 'Christopher' })
  
  // Verify tolerance levels don't break prefix matching
  t.equal((await search(db, { term: 'Chris', tolerance: 0 })).count, 1)
  t.equal((await search(db, { term: 'Chris', tolerance: 1 })).count, 1)
  t.equal((await search(db, { term: 'Chris', tolerance: 2 })).count, 1)
})
```

**Sources**: [packages/orama/tests/search.test.ts:742-768](), [packages/orama/tests/levenshtein.test.ts:189-277](), [packages/orama/tests/issue-866.test.ts:1-108]()

---

## Dataset and Snapshot Testing

### Large-Scale Data Validation

The `dataset.test.ts` file tests Orama's performance and correctness with realistic data volumes:

```mermaid
graph TB
    subgraph "Test Data Pipeline"
        Dataset["events.json<br/>25,000+ historical events"]
        Load["insertMultiple()<br/>batch loading"]
        Index["Index population<br/>nested schema"]
    end
    
    subgraph "Validation"
        Search["Complex search queries"]
        Pagination["Paginated results"]
        Snapshot["Snapshot comparison"]
    end
    
    Dataset --> Load
    Load --> Index
    Index --> Search
    Search --> Pagination
    Pagination --> Snapshot
    
    subgraph "Snapshot Generation"
        EnvVar["GENERATE_SNAPSHOTS<br/>environment variable"]
        Generate["writeFile()<br/>snapshots/events.json"]
    end
    
    Snapshot -.regenerate.-> EnvVar
    EnvVar --> Generate
```

**Snapshot Test Pattern** ([dataset.test.ts:130-209]()):
```typescript
const s1 = removeVariadicData(
  await search(db, {
    term: 'war',
    exact: true,
    properties: ['description'],
    limit: 10,
    offset: 0
  })
)

if (process.env.GENERATE_SNAPSHOTS) {
  await writeFile('snapshots/events.json', JSON.stringify({ s1 }, null, 2))
  t.ok(s1)
} else {
  t.strictSame(s1, snapshots['page-1'])
}
```

**Sources**: [packages/orama/tests/dataset.test.ts:1-241](), [packages/orama/tests/snapshots/events.json:1-407]()

---

## Test Utilities and Helpers

### Reusable Test Fixtures

Tests use helper functions for common setup patterns:

**Database Creation Helper** ([search.test.ts:825-883]()):
```typescript
function createSimpleDB() {
  let i = 0
  const db = create({
    schema: {
      name: 'string',
      rating: 'number',
      price: 'number',
      meta: { sales: 'number' }
    } as const,
    components: {
      tokenizer: { stopWords: englishStopwords },
      getDocumentIndexId(): string { return `__${++i}` }
    }
  })
  
  // Pre-populate with test data
  insert(db, { name: 'super coffee maker', rating: 5, price: 900, meta: { sales: 100 }})
  insert(db, { name: 'washing machine', rating: 5, price: 900, meta: { sales: 100 }})
  // ...
  
  return [db, id1, id2, id3, id4] as const
}
```

**Variadic Data Removal** ([dataset.test.ts:26-36]()):
```typescript
// Remove IDs and timing data for snapshot comparison
function removeVariadicData(res: Results<AnyDocument>): Omit<Results<AnyDocument>, 'elapsed'> {
  const hits = res.hits.map((h) => {
    h.id = ''
    return h
  })
  return { count: res.count, hits }
}
```

**Sources**: [packages/orama/tests/search.test.ts:825-883](), [packages/orama/tests/dataset.test.ts:26-36]()

---

## Type Testing with TSD

While not visible in the provided files, the Orama codebase uses **tsd** for TypeScript type definition testing. This ensures that:
- Type exports are correct and complete
- Generic type parameters resolve properly (e.g., `TypedDocument<T>`)
- Schema type inference works as expected
- Plugin type definitions are compatible

Type tests typically reside in `*.test-d.ts` files and verify compile-time type correctness without executing code.

**Sources**: Table of contents reference to tsd in page 7.2 description

---

## Coverage Measurement

### C8 Coverage Tool

Orama uses **c8** (V8's native code coverage tool) to measure test coverage. Coverage reports include:

- **Statement coverage**: Percentage of code statements executed
- **Branch coverage**: Percentage of conditional branches taken
- **Function coverage**: Percentage of functions called
- **Line coverage**: Percentage of lines executed

Coverage thresholds are enforced to maintain code quality, with certain sections marked for exclusion:

```typescript
/* c8 ignore next 3 */
if (!a.length) {
  return b.length
}
```

**Sources**: [packages/orama/src/components/levenshtein.ts:99-107](), table of contents reference to c8 in page 7.2 description

---

## Test Execution Patterns

### Diagram: Test Execution Flow

```mermaid
graph TB
    subgraph "Sync Tests"
        SyncCreate["create() sync"]
        SyncInsert["insert() sync<br/>[insert.ts:90-136]"]
        SyncSearch["search() sync"]
    end
    
    subgraph "Async Tests"
        AsyncCreate["create() async"]
        AsyncInsert["insert() async<br/>[insert.ts:42-88]"]
        AsyncSearch["search() async"]
    end
    
    subgraph "Detection Logic"
        AsyncCheck["isAsyncFunction()<br/>[utils.ts:350-356]"]
        PluginCheck["Plugin hooks async?"]
        ComponentCheck["Component methods async?"]
    end
    
    AsyncCheck --> SyncCreate
    AsyncCheck --> AsyncCreate
    
    PluginCheck --> AsyncCheck
    ComponentCheck --> AsyncCheck
    
    SyncInsert --> SyncSearch
    AsyncInsert --> AsyncSearch
    
    subgraph "Assertions"
        SyncAssert["Immediate results<br/>no await needed"]
        AsyncAssert["Promise results<br/>await required"]
    end
    
    SyncSearch --> SyncAssert
    AsyncSearch --> AsyncAssert
```

Tests must handle both synchronous and asynchronous execution paths, as Orama methods dynamically determine execution mode based on plugin configuration:

```typescript
// From insert.test.ts - both patterns supported
const id = insert(db, doc)                    // Sync
const id = await insert(db, doc)              // Async

// Detection logic (from insert.ts:25-34)
const asyncNeeded =
  isAsyncFunction(orama.beforeInsert) ||
  isAsyncFunction(orama.afterInsert) ||
  isAsyncFunction(orama.index.insert)
```

**Sources**: [packages/orama/src/methods/insert.ts:13-37](), [packages/orama/src/utils.ts:350-356]()

---

## Multi-Language Testing

### Language Support Validation

Tests verify tokenization, stemming, and stopword handling across 30+ languages:

```typescript
// packages/orama/tests/main.test.ts:132-155
t.test('should search numbers in supported languages', async (t) => {
  for (const language of SUPPORTED_LANGUAGES) {
    const db = await create({
      schema: { number: 'string' } as const,
      components: { tokenizer: { language, stemming: false }}
    })
    
    await insert(db, { number: '123' })
    const searchResult = await search(db, { term: '123' })
    
    t.same(searchResult.count, 1, `Language: ${language}`)
  }
})
```

Language-specific tests cover:
- Accented character normalization (Italian, Dutch, Slovenian)
- Cyrillic script handling (Bulgarian)
- Stemming accuracy (English, German, Portuguese)
- Stopword filtering effectiveness

**Sources**: [packages/orama/tests/main.test.ts:132-281]()

---

## Test Assertion Patterns

### Common Assertion Strategies

| Pattern | Usage | Example |
|---------|-------|---------|
| **Count Verification** | Check result quantity | `t.equal(result.count, 2)` |
| **Document Matching** | Verify document content | `t.equal(result.hits[0].document.name, 'foo')` |
| **ID Collection** | Compare result IDs | `t.strictSame(new Set(ids), new Set([id1, id2]))` |
| **Score Validation** | Verify ranking | `t.ok(result.hits[0].score > 0)` |
| **Error Testing** | Exception handling | `t.throws(() => fn(), { code: 'ERROR_CODE' })` |
| **Timing Checks** | Performance bounds | `t.ok(result.elapsed.raw < 100)` |
| **Deep Equality** | Object comparison | `t.strictSame(doc1, doc2)` |

**Sources**: [packages/orama/tests/search.test.ts:14-63](), [packages/orama/tests/insert.test.ts:24-60]()

---

## Edge Case Coverage

### Boundary Condition Testing

Tests systematically verify behavior at boundaries:

**Empty and Null Cases**:
- Empty search terms ([search.test.ts:9-31]())
- Missing schema properties ([insert.test.ts:166-194]())
- Zero-length strings
- Undefined document fields

**Limit Cases**:
- Maximum array sizes (`MAX_ARGUMENT_FOR_STACK = 65535` in [utils.ts:19]())
- Tolerance bounds (0 to max string length)
- Pagination offsets beyond result count
- AVL tree rebalancing thresholds ([insert.test.ts:507-563]())

**Conflict Cases**:
- Duplicate document IDs ([insert.test.ts:128-149]())
- Schema type mismatches ([insert.test.ts:253-316]())
- Non-existent index searches ([search.test.ts:144-157]())

**Sources**: [packages/orama/tests/search.test.ts:9-177](), [packages/orama/tests/insert.test.ts:128-316](), [packages/orama/src/utils.ts:19]()

---

## Batch Operation Testing

### insertMultiple and removeMultiple

Tests verify batch operations handle large datasets efficiently:

**Batch Size Configuration** ([insert.test.ts:453-480]()):
```typescript
t.test('should support batch insert of documents', async (t) => {
  const db = create({
    schema: {
      date: 'string',
      description: 'string',
      // ...
    } as const
  })
  
  const docs = dataset.result.events.slice(0, 2000)
  insertMultiple(db, docs)  // Default batch size: 1000
  
  t.equal(Object.keys(db.data.docs.docs).length, 2000)
})
```

**AVL Rebalancing** ([insert.test.ts:507-563]()):
Tests ensure AVL trees rebalance correctly during bulk insertions to maintain O(log n) performance.

**Sources**: [packages/orama/tests/insert.test.ts:453-563](), [packages/orama/src/methods/insert.ts:269-392]()

---

## Geospatial Testing

### Geopoint Search Validation

Tests verify BKD tree indexing and geospatial queries:

**Radius Queries** ([search.test.ts:666-680]()):
```typescript
const r1 = await search(db, {
  term: 'Duomo',
  where: {
    location: {
      radius: {
        coordinates: { lat: 9.1852139, lon: 45.4642677 },
        value: 1,
        unit: 'km'
      }
    }
  }
})

t.equal(r1.count, 3)
```

**Polygon Queries** ([search.test.ts:682-700]()):
Verifies point-in-polygon calculations for geographic boundary searches.

**Sources**: [packages/orama/tests/search.test.ts:652-701](), [packages/orama/tests/insert.test.ts:318-338]()

---

## Test Organization Best Practices

### Hierarchical Test Structure

```mermaid
graph TD
    TopLevel["t.test('feature', ...)"]
    
    TopLevel --> Category1["t.test('with parameter', ...)"]
    TopLevel --> Category2["t.test('with edge case', ...)"]
    
    Category1 --> Scenario1["t.test('should behave correctly', ...)"]
    Category1 --> Scenario2["t.test('should handle error', ...)"]
    
    Category2 --> Scenario3["t.test('should validate boundary', ...)"]
    
    Scenario1 --> Setup["Setup: create(), insert()"]
    Scenario1 --> Execute["Execute: search(), update()"]
    Scenario1 --> Assert["Assert: t.equal(), t.ok()"]
    Scenario1 --> Cleanup["Cleanup: t.end() (optional)"]
```

**Naming Conventions**:
- Use descriptive test names starting with "should"
- Group related tests under common parent test blocks
- Include parameter values in test names when testing variations
- Reference issue numbers for regression tests

**Sources**: [packages/orama/tests/search.test.ts:5-180](), [packages/orama/tests/insert.test.ts:11-316]()

---

## Performance and Timeout Testing

### Long-Running Test Handling

While most tests complete quickly, dataset tests with large document collections use:
- Batch processing to avoid blocking
- Optional timeout parameters for rate limiting
- Skip flags for slow tests (`t.skip()`)

**Example** ([insert.test.ts:483-505]()):
```typescript
// Skipped by default due to unreliable timing
t.skip('should support `timeout` parameter', async (t) => {
  const batchSize = 10
  const before = Date.now()
  insertMultiple(db, docs, batchSize, undefined, false, 200)
  const after = Date.now()
  
  const expectedTime = (batchNumber - 1) * 20
  t.equal(after - before > expectedTime, true)
})
```

**Sources**: [packages/orama/tests/insert.test.ts:483-505](), [packages/orama/src/methods/insert.ts:269-392]()

---

## Summary

The Orama testing strategy emphasizes:

1. **Comprehensive Coverage**: Unit, integration, regression, and snapshot tests
2. **Framework Consistency**: `tap` across all packages with uniform patterns
3. **Real-World Validation**: Large dataset testing with historical events data
4. **Edge Case Focus**: Boundary conditions, error handling, type mismatches
5. **Issue Tracking**: Regression tests for all resolved bugs
6. **Multi-Language Support**: Validation across 30+ language configurations
7. **Performance Awareness**: Batch operations, tree rebalancing, geospatial indexing

The test suite serves as both validation and documentation, with test names describing expected behavior and test bodies demonstrating correct API usage.

**Sources**: [packages/orama/tests/search.test.ts:1-884](), [packages/orama/tests/insert.test.ts:1-600](), [packages/orama/tests/dataset.test.ts:1-241](), [packages/orama/tests/levenshtein.test.ts:1-277]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/orama/package.json](packages/orama/package.json)
- [packages/plugin-astro/package.json](packages/plugin-astro/package.json)
- [packages/plugin-data-persistence/package.json](packages/plugin-data-persistence/package.json)
- [packages/plugin-docusaurus/package.json](packages/plugin-docusaurus/package.json)
- [packages/plugin-match-highlight/package.json](packages/plugin-match-highlight/package.json)
- [packages/plugin-nextra/package.json](packages/plugin-nextra/package.json)
- [packages/plugin-parsedoc/package.json](packages/plugin-parsedoc/package.json)
- [packages/stemmers/package.json](packages/stemmers/package.json)
- [packages/stopwords/package.json](packages/stopwords/package.json)
- [packages/tokenizers/README.md](packages/tokenizers/README.md)

</details>



## Purpose and Scope

This page documents the documentation infrastructure within the Orama monorepo, including package-level documentation organization, framework integration guides, and the relationship between documentation systems and the various Orama packages. For information about testing documentation, see [Testing Strategy](#7.2). For details about building documentation frameworks, see [Build System](#7.1).

## Overview

The Orama monorepo maintains documentation at multiple levels:
- **Package-level documentation**: Individual README files and inline code documentation
- **Framework integration guides**: Documentation embedded within framework plugins
- **External documentation site**: Referenced but hosted separately
- **Type definitions**: TypeScript declarations serving as API documentation

The documentation system serves two primary audiences:
1. **End users**: Consuming Orama in their applications via framework plugins
2. **Contributors**: Developing and extending the Orama ecosystem

Sources: [package.json:1-83](), [packages/tokenizers/README.md:1-28]()

## Monorepo Documentation Structure

```mermaid
graph TB
    subgraph "Orama Monorepo"
        Root["Root package.json<br/>Monorepo metadata"]
        
        subgraph "Core Package"
            CorePkg["@orama/orama/package.json"]
            CoreTypes["dist/commonjs/index.d.ts<br/>dist/esm/index.d.ts<br/>dist/deno/index.d.ts"]
            CoreExports["Package exports:<br/>index, internals,<br/>components, trees"]
        end
        
        subgraph "Plugin Packages"
            DocusaurusPkg["@orama/plugin-docusaurus"]
            AstroPkg["@orama/plugin-astro"]
            NextraPkg["@orama/plugin-nextra"]
            ParsedocPkg["@orama/plugin-parsedoc"]
            HighlightPkg["@orama/plugin-match-highlight"]
            PersistencePkg["@orama/plugin-data-persistence"]
        end
        
        subgraph "Language Packages"
            StemmersPkg["@orama/stemmers"]
            StopwordsPkg["@orama/stopwords"]
            TokenizersPkg["@orama/tokenizers"]
            TokenizersREADME["README.md<br/>Usage examples"]
        end
        
        Root --> CorePkg
        Root --> DocusaurusPkg
        Root --> AstroPkg
        Root --> NextraPkg
        Root --> ParsedocPkg
        Root --> StemmersPkg
        Root --> StopwordsPkg
        Root --> TokenizersPkg
        
        CorePkg --> CoreTypes
        CorePkg --> CoreExports
        
        TokenizersPkg --> TokenizersREADME
    end
    
    subgraph "External References"
        DocsWebsite["https://docs.orama.com"]
        CloudDocs["https://docs.orama.com/cloud/..."]
        GitHubRepo["https://github.com/oramasearch/orama"]
    end
    
    DocusaurusPkg -.links to.-> CloudDocs
    CorePkg -.repository.-> GitHubRepo
```

**Documentation Organization Hierarchy**

| Level | Location | Purpose | Format |
|-------|----------|---------|--------|
| Monorepo | Root README | Project overview | Markdown |
| Package | packages/*/package.json | Metadata, keywords, description | JSON |
| Package | packages/*/README.md | Usage guides, examples | Markdown |
| API | packages/*/dist/*.d.ts | Type definitions, interfaces | TypeScript |
| Integration | plugin-docusaurus homepage | Cloud integration docs | URL reference |
| Repository | bugs, repository fields | Issue tracking, source code | URL references |

Sources: [package.json:1-83](), [packages/orama/package.json:1-181](), [packages/plugin-docusaurus/package.json:1-64](), [packages/tokenizers/README.md:1-28]()

## Package Documentation Standards

### Package Metadata

Each package in the monorepo maintains documentation through standardized `package.json` fields:

**Core Documentation Fields**
```
name: "@orama/[package-name]"
description: Brief one-line description
keywords: Array of searchable terms
repository.url: GitHub repository link
bugs.url: Issue tracker link
homepage: External documentation URL (when applicable)
```

**Multi-Format Type Exports**

The core package provides multiple export formats with corresponding type definitions:

```mermaid
graph LR
    subgraph "Package Exports Strategy"
        MainExport["Main Export '.'""]
        InternalsExport["Internals Export './internals'"]
        ComponentsExport["Components Export './components'"]
        TreesExport["Trees Export './trees'"]
        
        subgraph "Environment-Specific Builds"
            DenoTypes["dist/deno/*.d.ts"]
            BrowserTypes["dist/browser/*.d.ts"]
            ESMTypes["dist/esm/*.d.ts"]
            CommonJSTypes["dist/commonjs/*.d.ts"]
        end
        
        MainExport --> DenoTypes
        MainExport --> BrowserTypes
        MainExport --> ESMTypes
        MainExport --> CommonJSTypes
        
        InternalsExport --> DenoTypes
        InternalsExport --> BrowserTypes
        InternalsExport --> ESMTypes
        InternalsExport --> CommonJSTypes
        
        ComponentsExport --> DenoTypes
        ComponentsExport --> BrowserTypes
        ComponentsExport --> ESMTypes
        ComponentsExport --> CommonJSTypes
        
        TreesExport --> DenoTypes
        TreesExport --> BrowserTypes
        TreesExport --> ESMTypes
        TreesExport --> CommonJSTypes
    end
```

Each export format includes corresponding `.d.ts` files for TypeScript type information, serving as inline API documentation.

Sources: [packages/orama/package.json:8-82]()

### Language Package Documentation Structure

The stemmers, stopwords, and tokenizers packages follow a language-specific export pattern:

**Language-Specific Exports Pattern**
```
./arabic → dist/ar.d.ts, dist/ar.js, dist/ar.cjs
./armenian → dist/am.d.ts, dist/am.js, dist/am.cjs
./english → dist/en.d.ts, dist/en.js, dist/en.cjs
[... 25+ more languages]
```

This structure provides:
1. **Self-documenting imports**: Language name in import path
2. **Type safety**: `.d.ts` files for each language
3. **Format flexibility**: ESM and CommonJS support

Example from tokenizers documentation:

```javascript
// Self-documenting import pattern
import { createTokenizer } from '@orama/tokenizers/mandarin'

const db = await create({
  components: {
    tokenizer: await createTokenizer()
  }
})
```

Sources: [packages/stemmers/package.json:9-150](), [packages/stopwords/package.json:9-165](), [packages/tokenizers/README.md:10-25]()

## Framework Plugin Documentation

Framework integration plugins maintain documentation that bridges Orama functionality with specific documentation frameworks:

### Docusaurus Plugin Documentation References

```mermaid
graph TB
    subgraph "Docusaurus Plugin Package"
        PkgJSON["package.json"]
        Homepage["homepage field"]
        Dependencies["dependencies section"]
        
        subgraph "Documented Dependencies"
            Highlight["@orama/highlight<br/>Result highlighting"]
            OramaCore["@orama/orama<br/>Core functionality"]
            ReactComponents["@orama/react-components<br/>UI components"]
            Analytics["@orama/plugin-analytics<br/>Telemetry"]
            Parsedoc["@orama/plugin-parsedoc<br/>Content parsing"]
            Switch["@orama/switch<br/>Multi-backend"]
            CloudClient["@oramacloud/client<br/>Cloud integration"]
        end
        
        CloudDocsURL["https://docs.orama.com/cloud/<br/>data-sources/native-integrations/docusaurus"]
        
        PkgJSON --> Homepage
        Homepage --> CloudDocsURL
        
        PkgJSON --> Dependencies
        Dependencies --> Highlight
        Dependencies --> OramaCore
        Dependencies --> ReactComponents
        Dependencies --> Analytics
        Dependencies --> Parsedoc
        Dependencies --> Switch
        Dependencies --> CloudClient
    end
```

The Docusaurus plugin package demonstrates documentation organization through:
1. **External documentation**: `homepage` field points to comprehensive cloud integration docs
2. **Dependency documentation**: Each dependency provides its own package documentation
3. **Peer dependencies**: Documents framework compatibility requirements

Sources: [packages/plugin-docusaurus/package.json:1-64]()

### Plugin Dependency Documentation Graph

| Plugin Package | Key Dependencies | Documentation Purpose |
|----------------|------------------|----------------------|
| plugin-docusaurus | parsedoc, highlight, analytics, react-components | Full-stack docs site integration |
| plugin-nextra | match-highlight, orama core | Next.js/Nextra search |
| plugin-astro | orama core, html-to-text | Astro site integration |
| plugin-parsedoc | unified, rehype, remark | HTML/Markdown parsing pipeline |
| plugin-match-highlight | orama core | Search result highlighting |
| plugin-data-persistence | msgpack, dpack, seqproto | Serialization formats |

Each plugin's `package.json` serves as a dependency map that guides users to related documentation packages.

Sources: [packages/plugin-docusaurus/package.json:31-45](), [packages/plugin-nextra/package.json:29-36](), [packages/plugin-astro/package.json:43-46](), [packages/plugin-parsedoc/package.json:36-50]()

## Build System Integration

### Documentation Build Artifacts

The build system generates multiple documentation artifacts:

```mermaid
graph TB
    subgraph "Source Files"
        TSSource["src/**/*.ts<br/>TypeScript source"]
    end
    
    subgraph "Build Tools"
        TSHY["tshy<br/>Multi-format builder"]
        SWC["@swc/cli<br/>Fast transpilation"]
        TSC["tsc<br/>Type declaration generator"]
    end
    
    subgraph "Documentation Artifacts"
        subgraph "Type Definitions"
            CommonJSTypes["dist/commonjs/*.d.ts"]
            ESMTypes["dist/esm/*.d.ts"]
            DenoTypes["dist/deno/*.d.ts"]
            BrowserTypes["dist/browser/*.d.ts"]
        end
        
        subgraph "Runnable Code"
            CommonJS["dist/commonjs/*.js"]
            ESM["dist/esm/*.js"]
            DenoJS["dist/deno/*.js"]
            BrowserJS["dist/browser/*.js"]
        end
    end
    
    TSSource --> TSHY
    TSSource --> SWC
    TSSource --> TSC
    
    TSHY --> CommonJSTypes
    TSHY --> ESMTypes
    TSHY --> DenoTypes
    TSHY --> BrowserTypes
    
    SWC --> CommonJS
    SWC --> ESM
    
    TSC --> CommonJSTypes
    TSC --> ESMTypes
```

**Build Script Analysis**

Core package build commands:
- `prebuild`: Runs linting before build
- `build`: Executes `tshy` for multi-format compilation
- `test:types`: Generates declarations and validates with `tsd`

Other packages use different build strategies:
- **plugin-parsedoc**: SWC for JS, TSC for declarations separately
- **plugin-astro**: SWC for compilation, TSC in postbuild for types
- **stemmers/stopwords**: Custom Node.js build scripts

Sources: [packages/orama/package.json:94-106](), [packages/plugin-parsedoc/package.json:30-34](), [packages/plugin-astro/package.json:36-39]()

## Testing Documentation

### Type Testing as Documentation

The core package uses `tsd` for type testing, which serves dual purposes:
1. **Validation**: Ensures types match expectations
2. **Documentation**: Type test files demonstrate API usage

```
test:types command: tsc --emitDeclarationOnly; tsd --files tests/type/
```

This generates type declarations and validates them against test files in `tests/type/`, providing executable examples of API usage.

Sources: [packages/orama/package.json:104-105]()

### Test Configuration Documentation

Test configuration is documented through:
- **c8 configuration**: Code coverage settings in `tests/config/c8-local.json` and `tests/config/c8-ci.json`
- **tap configuration**: Test runner settings in `tests/config/tap.yml`
- **tap field**: Package-level test configuration references

Example from core package:
```json
"tap": {
  "extends": "tests/config/tap.yml"
}
```

Sources: [packages/orama/package.json:101-166](), [packages/plugin-match-highlight/package.json:58-60]()

## Contributing to Documentation

### Package Publication Workflow

```mermaid
graph LR
    subgraph "Development Workflow"
        Commit["Code Changes"]
        Lint["Linting<br/>turbo lint"]
        Format["Formatting<br/>biome format"]
        Test["Testing<br/>turbo test"]
        Build["Building<br/>turbo build"]
    end
    
    subgraph "Publication Workflow"
        PrepareHook["prepare hook<br/>husky install"]
        LintStaged["lint-staged<br/>Auto-format"]
        Commitizen["commitizen<br/>Conventional commits"]
        Release["publish-packages<br/>scripts/release.mjs"]
    end
    
    subgraph "Package Requirements"
        PackageFiles["files field<br/>Specifies dist/"]
        PublishConfig["publishConfig<br/>access: public"]
        Exports["exports field<br/>Entry points"]
    end
    
    Commit --> Lint
    Lint --> Format
    Format --> Test
    Test --> Build
    
    Commit --> PrepareHook
    PrepareHook --> LintStaged
    LintStaged --> Commitizen
    Commitizen --> Release
    
    Build --> PackageFiles
    Build --> PublishConfig
    Build --> Exports
```

**Pre-commit Documentation Checks**

The monorepo enforces documentation quality through Git hooks:

```json
"lint-staged": {
  "*": ["pnpm format:hook"]
}
```

This ensures all files, including markdown documentation, are properly formatted before commit.

Sources: [package.json:54-58](), [package.json:14-17]()

### Package Documentation Requirements

**Minimum Documentation Standards**

Every published package must include:

1. **package.json metadata**:
   - `name`: Scoped package name (`@orama/[package]`)
   - `description`: One-line summary
   - `keywords`: Searchable terms
   - `repository`: GitHub link
   - `bugs`: Issue tracker link
   - `license`: Apache-2.0

2. **files field**: Specifies published artifacts
   ```json
   "files": ["dist"]
   ```

3. **exports field**: Documents public API surface
   ```json
   "exports": {
     ".": { "types": "...", "import": "...", "require": "..." }
   }
   ```

4. **publishConfig**: Public access configuration
   ```json
   "publishConfig": { "access": "public" }
   ```

Sources: [packages/orama/package.json:84-136](), [packages/plugin-match-highlight/package.json:32-69]()

## Documentation Tooling

### Formatting and Linting

The monorepo uses BiomeJS for documentation formatting:

```
format: biome format --write ./packages
format:hook: biome format --write --no-errors-on-unmatched ./packages
```

This ensures consistent markdown and code formatting across all package documentation.

### Monorepo Orchestration

Turbo is used for parallel documentation builds:

```
build: turbo build
lint: turbo lint  
test: turbo test
```

Turbo caches build outputs, including generated type definitions, speeding up documentation generation during development.

Sources: [package.json:10-14]()

## External Documentation Sites

### Cloud Documentation Integration

Several packages reference external documentation hosted at `docs.orama.com`:

| Package | Homepage URL | Documentation Type |
|---------|-------------|-------------------|
| plugin-docusaurus | /cloud/data-sources/native-integrations/docusaurus | Integration guide |
| plugin-nextra | github.com/oramasearch/orama#readme | Repository README |
| plugin-astro | (none specified) | Package README only |

The Docusaurus plugin specifically integrates with Orama Cloud and directs users to cloud-specific documentation, while other plugins rely on repository-level documentation.

Sources: [packages/plugin-docusaurus/package.json:13-17](), [packages/plugin-nextra/package.json:14-16]()

## Documentation Access Patterns

### Developer Documentation Discovery

```mermaid
graph TD
    Developer["Developer"]
    
    subgraph "Entry Points"
        NPMRegistry["npm registry<br/>package search"]
        GitHubRepo["GitHub repository<br/>README.md"]
        DocsWebsite["docs.orama.com"]
    end
    
    subgraph "Package-Level Docs"
        PackageJSON["package.json<br/>metadata & links"]
        PackageREADME["README.md<br/>usage examples"]
        TypeDefs["*.d.ts files<br/>API reference"]
    end
    
    subgraph "IDE Integration"
        IntelliSense["IntelliSense<br/>Type hints"]
        GoToDefinition["Go to Definition<br/>Type navigation"]
    end
    
    Developer --> NPMRegistry
    Developer --> GitHubRepo
    Developer --> DocsWebsite
    
    NPMRegistry --> PackageJSON
    GitHubRepo --> PackageREADME
    DocsWebsite --> PackageJSON
    
    PackageJSON --> TypeDefs
    PackageREADME --> TypeDefs
    
    TypeDefs --> IntelliSense
    TypeDefs --> GoToDefinition
```

Documentation is discoverable through multiple channels:
1. **npm registry**: Package metadata and keywords
2. **GitHub repository**: Central README with links
3. **Cloud documentation**: Framework-specific integration guides
4. **IDE integration**: TypeScript definitions provide inline documentation

Sources: [packages/orama/package.json:87-93](), [packages/plugin-docusaurus/package.json:10-17]()

## Language-Specific Documentation

### CJK Language Documentation Example

The tokenizers package provides the most detailed package-level documentation for language-specific features:

**README Structure**
```markdown
# Orama Tokenizers
- Package overview
- Available tokenizers list (Chinese, Japanese, Korean)
- Usage example with code
- License reference
```

This pattern could be extended to stemmers and stopwords packages, which currently lack README files but follow similar language-specific export patterns.

Sources: [packages/tokenizers/README.md:1-28]()

### Language Export Documentation Pattern

All language packages use consistent naming conventions:

**Stemmer Language Codes**
```
/arabic → ar, /armenian → am, /danish → dk, /dutch → nl
/english → en, /finnish → fi, /french → fr, /german → de
[28 languages total]
```

**Stopword Language Codes**
```
/arabic → ar, /armenian → am, /danish → dk, /dutch → nl
/english → en, /finnish → fi, /french → fr, /german → de
/japanese → ja, /mandarin → zh, /slovenian → ru
[30 languages total]
```

The language codes serve as self-documenting import paths, eliminating the need for additional lookup tables.

Sources: [packages/stemmers/package.json:10-150](), [packages/stopwords/package.json:10-165]()