<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 4 Distribution Pipeline · fetched 2026-11-19 -->

# Distribution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/uv-client/Cargo.toml](crates/uv-client/Cargo.toml)
- [crates/uv-client/src/base_client.rs](crates/uv-client/src/base_client.rs)
- [crates/uv-client/src/cached_client.rs](crates/uv-client/src/cached_client.rs)
- [crates/uv-client/src/error.rs](crates/uv-client/src/error.rs)
- [crates/uv-client/src/flat_index.rs](crates/uv-client/src/flat_index.rs)
- [crates/uv-client/src/lib.rs](crates/uv-client/src/lib.rs)
- [crates/uv-client/src/registry_client.rs](crates/uv-client/src/registry_client.rs)
- [crates/uv-distribution/src/distribution_database.rs](crates/uv-distribution/src/distribution_database.rs)
- [crates/uv-distribution/src/error.rs](crates/uv-distribution/src/error.rs)
- [crates/uv-distribution/src/source/mod.rs](crates/uv-distribution/src/source/mod.rs)
- [crates/uv-publish/src/lib.rs](crates/uv-publish/src/lib.rs)
- [crates/uv/tests/it/network.rs](crates/uv/tests/it/network.rs)
- [crates/uv/tests/it/publish.rs](crates/uv/tests/it/publish.rs)
- [crates/uv/tests/tool/tool_upgrade.rs](crates/uv/tests/tool/tool_upgrade.rs)

</details>



## Purpose and Scope

The Distribution Pipeline in `uv` manages the lifecycle of acquiring Python packages from diverse sources and preparing them for installation. This encompasses fetching package metadata from registries, downloading pre-built wheels, building source distributions (sdists), and extracting necessary metadata. The pipeline supports multiple distribution types—wheels from indexes or direct URLs, source distributions from registries, Git repositories, and local paths or directories (including editables).

This page provides a high-level overview of these processes, connecting the client's role in fetching with building and metadata extraction. Detailed technical coverage is available in child pages. For dependency resolution, see [Dependency Resolution](#3). For package installation details, see [Installation System](#5). For index configuration, see [Settings and Configuration](#2.2).

Sources: [crates/uv-distribution/src/distribution_database.rs:63-87](), [crates/uv-distribution/src/source/mod.rs:1-171]()

---

## Distribution Types

The pipeline accommodates various distribution types as defined in `uv-distribution-types`. The `DistributionDatabase` component handles translating these references into usable wheels or metadata [crates/uv-distribution/src/distribution_database.rs:56-65]().

| Distribution Type | Description | Example | Cache Location |
|:------------------|:------------|:--------|:---------------|
| `BuiltDist::Registry` | Wheels from package indexes | `example-1.0.0-py3-none-any.whl` | `CacheBucket::Wheels` with index path |
| `BuiltDist::DirectUrl` | Wheels from direct URLs | `https://example.com/pkg.whl` | `CacheBucket::Wheels` with URL hash |
| `BuiltDist::Path` | Local wheel files | `file:///local/path/pkg.whl` | `CacheBucket::Wheels` with URL hash |
| `SourceDist::Registry` | Source distributions from indexes| `example-1.0.0.tar.gz` | `CacheBucket::SourceDistributions` |
| `SourceDist::Git` | Git repositories | `git+https://...@main` | `CacheBucket::Git` |
| `SourceDist::Directory` | Local source directories (editable) | `/local/project/path` | Not cached (editable sources) |

Sources: [crates/uv-distribution/src/distribution_database.rs:1-65](), [crates/uv-distribution/src/source/mod.rs:105-136]()

---

## Architecture Overview

The central orchestrator of the distribution pipeline is the `DistributionDatabase` [crates/uv-distribution/src/distribution_database.rs:68-76](). It bridges between abstract distribution types resolved by the dependency resolver and concrete local artifacts (wheels or extracted metadata). This struct manages concurrency for downloads via an `Arc<Semaphore>` [crates/uv-distribution/src/distribution_database.rs:80-97](), directs source distribution builds, and interfaces with the registry client for fetching.

Title: Distribution Pipeline Core Architecture

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    Req["PackageRequest"]
    DistType["DistributionTypes"]
  end

  subgraph "CodeEntitySpace"
    DistDB["DistributionDatabase<Context>"]
    RegClient["RegistryClient"]
    SourceBuilder["SourceDistributionBuilder<'a, Context>"]
    Cache["Cache"]
  end

  Req -->|"resolves to"| DistType
  DistType -->|"Dist"| DistDB
  DistDB -->|"get_wheel()"| RegClient
  DistDB -->|"build_wheel()"| SourceBuilder
  RegClient -->|"reads/writes"| Cache
  SourceBuilder -->|"caches build"| Cache
```

This diagram bridges natural language concepts to concrete Rust types, illustrating how package requests enter `DistributionDatabase`, which coordinates between `RegistryClient` and `SourceDistributionBuilder` to yield wheels or metadata.

Sources: [crates/uv-distribution/src/distribution_database.rs:66-98]()

---

## Registry Client and Package Fetching

The `RegistryClient` provides a high-level interface for querying package indexes. It supports PyPI Simple API in several formats (HTML, JSON, MessagePack), plus local and remote "flat" indexes (e.g., `--find-links`) via the `FlatIndexClient` [crates/uv-client/src/flat_index.rs:122-137]().

Title: Registry Client Architecture and Middleware Stack

```mermaid
graph LR
  subgraph "CodeEntitySpace"
    Client["RegistryClient"]
    FlatIdx["FlatIndexClient<'a>"]
    BaseBld["BaseClientBuilder<'a>"]
    CachedCli["CachedClient"]
    Auth["AuthMiddleware"]
    Retry["UvRetryMiddleware"]
    Offline["OfflineMiddleware"]
  end

  Client -->|"uses"| CachedCli
  CachedCli -->|"wraps"| Offline
  Offline -->|"retries"| Retry
  Retry -->|"authenticates"| Auth
  BaseBld -->|"builds"| Client
  FlatIdx -->|"queries index"| CachedCli
```

- The **`RegistryClient`** wraps a `CachedClient` that manages HTTP caching and deserialization [crates/uv-client/src/registry_client.rs:1-50]().
- Underlying is a `BaseClient` built via `BaseClientBuilder` with middleware for authentication, retries, and offline support [crates/uv-client/src/base_client.rs:100-188]().
- The client supports index location prioritization, index strategies, and auto-selection logic [crates/uv-client/src/registry_client.rs:54-100]().

For a deep dive into endpoints, TLS, retries, and Simple API parsing, see [Registry Client and Package Fetching](#4.1).

Sources: [crates/uv-client/src/registry_client.rs:53-188](), [crates/uv-client/src/base_client.rs:100-188](), [crates/uv-client/src/flat_index.rs:122-137]()

---

## Source Distribution Building

When no suitable pre-built wheel is available, or building is explicitly requested, `uv` builds packages from source distributions using the `SourceDistributionBuilder` [crates/uv-distribution/src/distribution_database.rs:68-76](). Key aspects:

- Supports PEP 517 build system integration with isolation mode to ensure clean build environments.
- Manages multiple source types (directory, git, URL) and fetches or materializes sources on disk [crates/uv-distribution/src/source/mod.rs:101-137]().
- Implements concurrency control and serialization around build operations to avoid conflicts.
- Interfaces with the generalized build context traits to run build backends [crates/uv-distribution/src/distribution_database.rs:68-76]().
- Provides a `StaticMetadataDatabase` [crates/uv-distribution/src/source/mod.rs:62-71]() to access distribution metadata without requiring a build interpreter when possible.

For comprehensive details on build isolation, unpacking, and build backends, see [Source Distribution Building](#4.2) and [Build Backend](#13).

Sources: [crates/uv-distribution/src/distribution_database.rs:68-76](), [crates/uv-distribution/src/source/mod.rs:62-171]()

---

## Wheel Handling and Metadata

Efficient handling of wheels and their metadata is critical to `uv`’s performance:

- **Metadata Extraction**: `uv` extracts wheel metadata (`METADATA` file) without full downloads when possible.
- It leverages:
  - **PEP 658 endpoints**: Metadata files served alongside wheels in PyPI indices.
  - **HTTP Range Requests**: To fetch only the ZIP central directory and metadata file remotely [crates/uv-client/src/registry_client.rs:60-76]().
  - **Full wheel download**: As fallback when partial reads are unsupported.
- Validates that extracted metadata matches expected distribution names and versions [crates/uv-distribution/src/error.rs:85-107]().

For deep dives into wheel naming, platform tag matching, and prioritization, see [Wheel Handling and Metadata](#4.3).

Sources: [crates/uv-distribution/src/error.rs:85-107](), [crates/uv-client/src/registry_client.rs:60-76]()

---

## Caching System

Caching underpins the pipeline’s efficiency. Key points include:

- Organized into discrete buckets such as `Wheels`, `SourceDistributions`, `Git`, and `FlatIndex`.
- Cache entries are managed via `CacheEntry` and related cache abstractions [crates/uv-cache/src/lib.rs:1-30]().
- Uses revision tracking (`Revision`) to ensure caches are fresh, especially for mutable sources like Git or direct URLs [crates/uv-distribution/src/source/mod.rs:54-61]().
- The cache layers integrate closely with HTTP clients and the download/build lifecycle, supporting concurrency via semaphores [crates/uv-distribution/src/distribution_database.rs:80-97]().

For details on content-addressed storage, cache freshness keys, and CLI management commands, see [Caching System](#4.4).

Sources: [crates/uv-distribution/src/distribution_database.rs:80-97](), [crates/uv-cache/src/lib.rs:1-30]()

---

# Summary

The Distribution Pipeline is the core `uv` subsystem responsible for retrieving, building, and preparing Python packages for installation. It combines a sophisticated registry client supporting multiple index formats with a powerful source distribution builder and efficient caching and metadata extraction mechanisms. These components work in concert to ensure fast, reliable handling of numerous Python packaging scenarios.

Sources: [crates/uv-distribution/src/distribution_database.rs:63-87]()

---

# See Also

- [Registry Client and Package Fetching](#4.1)
- [Source Distribution Building](#4.2)
- [Wheel Handling and Metadata](#4.3)
- [Caching System](#4.4)

---

