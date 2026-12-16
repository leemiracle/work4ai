<!-- source: DeepWiki mcp.deepwiki.com · repo typesense/typesense · page 6 System Components · fetched 2026-11-19 -->

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/analytics_manager.h](include/analytics_manager.h)
- [include/string_utils.h](include/string_utils.h)
- [src/analytics_manager.cpp](src/analytics_manager.cpp)
- [src/string_utils.cpp](src/string_utils.cpp)
- [test/analytics_manager_test.cpp](test/analytics_manager_test.cpp)
- [test/string_utils_test.cpp](test/string_utils_test.cpp)

</details>





This document covers the supporting system components in Typesense that provide analytics functionality, text processing utilities, and system maintenance. These components serve the core search engine by handling event tracking, data analysis, string manipulation, and resource monitoring.

For information about core search functionality, see [Search and Query Features](#4). For storage-related components, see [Data Structures and Storage](#5).

## Analytics Manager System

The `AnalyticsManager` is a singleton class that provides comprehensive analytics capabilities for tracking search behavior, document interactions, and query patterns. It manages analytics rules, processes events, and handles data persistence across distributed nodes. It interacts with `DocAnalytics` and `SearchAnalytics` to process different types of events and persists them to a dedicated analytics store.

For details, see [Analytics and Event Management](#6.1).

### Analytics Manager Architecture

```mermaid
graph TB
    subgraph "External Events"
        ClientEvents["Client Events<br/>(via HTTP API)"]
        InternalEvents["Internal Events<br/>(search_internal_event_t)"]
    end
    
    subgraph "AnalyticsManager"
        AM["AnalyticsManager::get_instance()"]
        RulesMap["rules_map<br/>(std::unordered_map)"]
        EventCache["external_events_cache<br/>(LRU::Cache)"]
        RateLimit["analytics_minute_rate_limit"]
    end
    
    subgraph "Analytics Processors"
        DA["DocAnalytics::get_instance()"]
        SA["SearchAnalytics::get_instance()"]
    end
    
    subgraph "Storage Layer"
        MainStore["Store (Main DB)"]
        AnalyticsStore["Store (Analytics DB)"]
    end
    
    subgraph "Replication"
        Raft["ReplicationState (Raft Server)"]
    end
    
    ClientEvents --> AM
    InternalEvents --> AM
    AM --> RulesMap
    AM --> EventCache
    AM --> DA
    AM --> SA
    
    DA --> MainStore
    SA --> MainStore
    AM --> AnalyticsStore
    AM --> Raft
    AM -- "persist_db_events()" --> Raft
    AM -- "persist_analytics_db_events()" --> Raft
```

Sources: [include/analytics_manager.h:24-55](), [src/analytics_manager.cpp:11-109](), [src/analytics_manager.cpp:111-160]()

## String Processing Utilities

The `StringUtils` class provides a comprehensive set of string manipulation and validation functions essential for search operations, query parsing, and data processing. It utilizes ICU for Unicode normalization.

For details, see [String Processing and Utilities](#6.2).

### String Utilities Organization

```mermaid
graph TB
    subgraph "StringUtils Class"
        SU["StringUtils"]
        NFKD["icu::Normalizer2"]
    end
    
    subgraph "Parsing Functions"
        Split["split()"]
        ParseQS["parse_query_string()"]
        SplitBT["split_list_with_backticks()"]
        SplitFacet["split_facet()"]
    end
    
    subgraph "Validation Functions"
        IntVal["is_integer()"]
        FloatVal["is_float()"]
        UInt32Val["is_uint32_t()"]
        UInt64Val["is_uint64_t()"]
        Int64Val["is_int64_t()"]
        PositiveIntVal["is_positive_integer()"]
    end
    
    subgraph "Encoding & Crypto"
        URL["url_decode()"]
        B64["base64_encode()"]
        Hash["hash_sha256()"]
        HMAC["hmac()"]
        Str2Hex["str2hex()"]
    end

    subgraph "Manipulation"
        Trim["trim()"]
        Join["join()"]
        ReplaceAll["replace_all()"]
        EraseChar["erase_char()"]
        UnicodeNFKD["unicode_nfkd()"]
    end
    
    SU --> Split
    SU --> ParseQS
    SU --> SplitBT
    SU --> SplitFacet
    SU --> IntVal
    SU --> FloatVal
    SU --> UInt32Val
    SU --> UInt64Val
    SU --> Int64Val
    SU --> PositiveIntVal
    SU --> URL
    SU --> B64
    SU --> Hash
    SU --> HMAC
    SU --> Str2Hex
    SU --> Trim
    SU --> Join
    SU --> ReplaceAll
    SU --> EraseChar
    SU --> UnicodeNFKD
    NFKD --> SU
```

Sources: [include/string_utils.h:19-388](), [src/string_utils.cpp:1-210]()

## System Utilities and Housekeeping

Beyond analytics and strings, Typesense includes components for system health monitoring and background maintenance.

### HouseKeeper and Resource Monitoring

The `HouseKeeper` manages background tasks such as database compaction, auth key expiration, and monitoring in-flight queries. It works with `cached_resource_stat_t` to ensure the system does not exceed resource limits.

| Component | Responsibility | Key Methods |
|-----------|----------------|-------------|
| `HouseKeeper` | Background maintenance and query logging | `run()`, `log_bad_queries()`, `add_req()` |
| `cached_resource_stat_t` | Monitoring disk and memory usage | `has_enough_resources()`, `get_resource_status()` |
| `SystemMetrics` | Fetching OS-level metrics | `get_proc_memory_active_bytes()`, `get_memory_used_bytes()` |

```mermaid
graph LR
    subgraph "Maintenance Loop"
        HK["HouseKeeper::run()"]
        Compaction["Store::compact_all()"]
        AuthHK["AuthManager::do_housekeeping()"]
    end
    
    subgraph "Resource Guard"
        CRS["cached_resource_stat_t"]
        Metrics["SystemMetrics"]
    end
    
    HK --> Compaction
    HK --> AuthHK
    HK --> CRS
    CRS --> Metrics
    HK -- "logs bad queries if" --> CRS
```

Sources: [src/housekeeper.cpp:6-56](), [src/cached_resource_stat.cpp:7-28](), [include/housekeeper.h:7-69]()

### Performance and Threading Considerations

Both analytics and string processing components are designed for high-throughput operations:

- **AnalyticsManager** uses shared mutexes (`std::shared_mutex`) for concurrent read access and exclusive write access during event processing [include/analytics_manager.h:26-27]().
- **Rate limiting** prevents analytics event flooding using an LRU cache with configurable limits [src/analytics_manager.cpp:176-196]().
- **Housekeeping** runs on a dedicated thread, performing resource-intensive tasks like compaction based on configurable intervals [src/housekeeper.cpp:36-44]().
- **Unicode processing** is thread-safe using ICU normalizer instances initialized during `StringUtils` construction [src/string_utils.cpp:13-16]().

Sources: [src/analytics_manager.cpp:59-109](), [src/housekeeper.cpp:16-55](), [include/string_utils.h:22-24]()

---

