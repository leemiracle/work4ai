<!-- source: DeepWiki mcp.deepwiki.com · repo vectordotdev/vector · page 9 Enrichment Tables and Configuration Reference · fetched 2026-11-19 -->

# Enrichment Tables and Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/vector-core/src/config/global_options.rs](lib/vector-core/src/config/global_options.rs)
- [src/enrichment_tables/file.rs](src/enrichment_tables/file.rs)
- [src/enrichment_tables/geoip.rs](src/enrichment_tables/geoip.rs)
- [src/enrichment_tables/memory/bloom_table.rs](src/enrichment_tables/memory/bloom_table.rs)
- [src/enrichment_tables/memory/config.rs](src/enrichment_tables/memory/config.rs)
- [src/enrichment_tables/memory/cuckoo_table.rs](src/enrichment_tables/memory/cuckoo_table.rs)
- [src/enrichment_tables/memory/internal_events.rs](src/enrichment_tables/memory/internal_events.rs)
- [src/enrichment_tables/memory/mod.rs](src/enrichment_tables/memory/mod.rs)
- [src/enrichment_tables/memory/source.rs](src/enrichment_tables/memory/source.rs)
- [src/enrichment_tables/memory/table.rs](src/enrichment_tables/memory/table.rs)
- [src/enrichment_tables/mmdb.rs](src/enrichment_tables/mmdb.rs)
- [src/enrichment_tables/mod.rs](src/enrichment_tables/mod.rs)
- [website/content/en/docs/reference/configuration/_index.md](website/content/en/docs/reference/configuration/_index.md)
- [website/cue/reference/configuration.cue](website/cue/reference/configuration.cue)
- [website/cue/reference/generated/configuration.cue](website/cue/reference/generated/configuration.cue)
- [website/cue/reference/remap/functions.cue](website/cue/reference/remap/functions.cue)

</details>



This section introduces Vector’s enrichment tables, global configuration, and the CUE-based documentation schema system. It connects the runtime concepts to their configuration and documentation representations; detailed behavior is covered in the child pages.

Sources: [src/enrichment_tables/mod.rs:23-35](), [lib/vector-core/src/config/global_options.rs:60-93](), [website/cue/reference/configuration.cue:1-16]()

## Enrichment Tables

Enrichment tables provide data that can be queried while processing events. Vector’s configuration supports file-based CSV tables, MaxMind GeoIP and MMDB databases, and—in builds with the relevant feature—in-memory tables. Each table implementation conforms to the shared `Table` interface; the `EnrichmentTables` enum represents the supported configuration variants. [src/enrichment_tables/mod.rs:6-21](), [src/enrichment_tables/mod.rs:23-68]()

| Table type | High-level role | Configuration and implementation |
|---|---|---|
| `file` | Reads CSV data; configuration can specify column types for coercion. | `FileConfig`, `FileSettings` [src/enrichment_tables/file.rs:50-74]() |
| `geoip` | Reads supported MaxMind GeoIP2 and GeoLite2 databases. | `GeoipConfig`, `Geoip` [src/enrichment_tables/geoip.rs:50-76](), [src/enrichment_tables/geoip.rs:114-120]() |
| `mmdb` | Reads MaxMind-format databases beyond the GeoIP-specific table’s supported products. | `MmdbConfig`, `Mmdb` [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/mmdb.rs:49-55]() |
| `memory` | Provides dynamically populated in-memory data, with options such as TTL, size limits, and probabilistic filters. | `MemoryConfig`, `Memory` [src/enrichment_tables/memory/config.rs:31-84](), [src/enrichment_tables/memory/table.rs:118-128]() |

The table implementations are intended for lookup use in event-processing configurations. Indexing can optimize exact-match searches; range searches fall back to scanning, so table type and query conditions are related design choices. For implementation, lookup behavior, and the VRL integration details, see [Enrichment Tables](#9.1). [src/enrichment_tables/mod.rs:23-35]()

### Enrichment Table System Architecture

This diagram connects the configuration names used by operators to the Rust types that represent and implement them. The runtime lookup path is represented at the shared `Table` interface; this page’s provided code excerpts do not identify a registry implementation.

**Configuration Names and Table Implementations**

```mermaid
flowchart LR
    User["Configuration: enrichment_tables"] --> Variants["EnrichmentTables"]
    Variants --> File["FileConfig"]
    Variants --> Geoip["GeoipConfig"]
    Variants --> Mmdb["MmdbConfig"]
    Variants --> Memory["MemoryConfig"]
    File --> FileImpl["file::FileConfig"]
    Geoip --> GeoipImpl["Geoip"]
    Mmdb --> MmdbImpl["Mmdb"]
    Memory --> MemoryImpl["Memory"]
    FileImpl --> Table["Table"]
    GeoipImpl --> Table
    MmdbImpl --> Table
    MemoryImpl --> Table
```

Sources: [src/enrichment_tables/mod.rs:6-21](), [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:100-120](), [src/enrichment_tables/mmdb.rs:35-55](), [src/enrichment_tables/memory/config.rs:31-35](), [src/enrichment_tables/memory/table.rs:118-128]()

## Global Configuration and TLS

Global options establish defaults or behavior that applies across a Vector instance. The `GlobalOptions` type includes settings such as `data_dir`, wildcard matching, the default log schema, telemetry, timezone, proxy configuration, acknowledgements, and internal-metric expiration. Some component settings can override global defaults—for example, the memory table has its own optional log namespace setting. [lib/vector-core/src/config/global_options.rs:60-116](), [lib/vector-core/src/config/global_options.rs:118-154](), [src/enrichment_tables/memory/config.rs:64-67]()

The configuration reference also covers API options and advanced configuration topics such as global options and template syntax. TLS configuration and related networking topics are part of the companion reference. For details and examples, see [Global Configuration and TLS](#9.2). [website/content/en/docs/reference/configuration/_index.md:231-242](), [website/cue/reference/generated/configuration.cue:5-27]()

Sources: [lib/vector-core/src/config/global_options.rs:60-154](), [src/enrichment_tables/memory/config.rs:64-67](), [website/content/en/docs/reference/configuration/_index.md:231-242](), [website/cue/reference/generated/configuration.cue:5-27]()

## Documentation and Schema System

Vector’s configuration documentation is backed by a CUE schema layer. `website/cue/reference/configuration.cue` composes generated configuration metadata with schema-level definitions, including enrichment-table output descriptions and a manual `expire_metrics` definition. The generated configuration data includes field types, defaults, descriptions, and requirements. [website/cue/reference/configuration.cue:3-16](), [website/cue/reference/configuration.cue:17-68](), [website/cue/reference/generated/configuration.cue:3-27]()

Rust configuration types use `configurable_component` metadata, and enrichment table configuration types implement `EnrichmentTableConfig` to build runtime tables. Separately, the CUE schema for VRL functions specifies categories and function metadata such as arguments, return types, examples, and deprecation status. This links code-level configuration and function definitions to their documented representations. For broader configuration, TLS, and template details, see [Global Configuration and TLS](#9.2); for enrichment implementation details, see [Enrichment Tables](#9.1). [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:100-112](), [website/cue/reference/remap/functions.cue:14-30](), [website/cue/reference/remap/functions.cue:32-61]()

**Natural Language to Code Entity Space: Configuration Metadata**

```mermaid
flowchart LR
    Docs["Configuration reference"] --> CueConfig["website/cue/reference/configuration.cue"]
    CueConfig --> Generated["website/cue/reference/generated/configuration.cue"]
    Generated --> FileMetadata["FileConfig metadata"]
    FileMetadata --> FileType["src/enrichment_tables/file.rs"]
    Generated --> GlobalFields["global configuration fields"]
    GlobalFields --> GlobalType["GlobalOptions"]
    GlobalType --> GlobalFile["lib/vector-core/src/config/global_options.rs"]
```

Sources: [website/content/en/docs/reference/configuration/_index.md:9-10](), [website/cue/reference/configuration.cue:3-16](), [website/cue/reference/configuration.cue:17-68](), [website/cue/reference/generated/configuration.cue:3-27](), [src/enrichment_tables/file.rs:65-74](), [lib/vector-core/src/config/global_options.rs:60-93]()

**Natural Language to Code Entity Space: Enrichment and VRL Documentation**

```mermaid
flowchart LR
    EnrichmentDocs["Enrichment table reference"] --> EnrichmentEnum["EnrichmentTables"]
    EnrichmentEnum --> FileConfig["FileConfig"]
    EnrichmentEnum --> GeoipConfig["GeoipConfig"]
    EnrichmentEnum --> MmdbConfig["MmdbConfig"]
    EnrichmentEnum --> MemoryConfig["MemoryConfig"]
    VrlFunctionDocs["VRL function reference"] --> FunctionSchema["website/cue/reference/remap/functions.cue"]
    FunctionSchema --> FunctionMetadata["remap.#Function"]
    FunctionMetadata --> Categories["function_categories"]
```

Sources: [src/enrichment_tables/mod.rs:38-68](), [src/enrichment_tables/file.rs:65-74](), [src/enrichment_tables/geoip.rs:50-76](), [src/enrichment_tables/mmdb.rs:16-24](), [src/enrichment_tables/memory/config.rs:31-35](), [website/cue/reference/remap/functions.cue:14-30](), [website/cue/reference/remap/functions.cue:32-61]()

---

