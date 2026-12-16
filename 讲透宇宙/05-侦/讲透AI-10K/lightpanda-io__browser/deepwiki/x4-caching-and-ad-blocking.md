<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page Caching and Ad Blocking · fetched 2026-11-19 -->

# Caching and Ad Blocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Regex.zig](src/Regex.zig)
- [src/network/adblock/AdBlocker.zig](src/network/adblock/AdBlocker.zig)
- [src/network/adblock/Engine.zig](src/network/adblock/Engine.zig)
- [src/network/adblock/HostnameTrie.zig](src/network/adblock/HostnameTrie.zig)
- [src/network/adblock/NetworkFilter.zig](src/network/adblock/NetworkFilter.zig)
- [src/network/adblock/Parser.zig](src/network/adblock/Parser.zig)
- [src/network/adblock/domain.zig](src/network/adblock/domain.zig)
- [src/network/adblock/pattern.zig](src/network/adblock/pattern.zig)
- [src/network/cache/Cache.zig](src/network/cache/Cache.zig)
- [src/network/cache/SqliteCache.zig](src/network/cache/SqliteCache.zig)
- [src/script/skill.zig](src/script/skill.zig)
- [src/storage/sqlite/Sqlite.zig](src/storage/sqlite/Sqlite.zig)

</details>



This page details the implementation of HTTP caching and ad blocking within the Lightpanda browser. It covers the HTTP cache, its SQLite-backed storage, the ClockCache eviction policy, and the ad blocking engine, including filter parsing, hostname trie matching, and regular expression evaluation.

## HTTP Caching

Lightpanda implements an HTTP cache largely conforming to RFC9111 [src/network/cache/Cache.zig:31-31](). The cache stores network resources to reduce latency and bandwidth usage for subsequent requests.

### Cache Architecture

The primary cache interface is provided by the `Cache` struct [src/network/cache/Cache.zig:32-37](). It supports different underlying storage kinds, currently defaulting to a SQLite-backed implementation.

```mermaid
graph TD
    A[Cache] --> B{kind: union};
    B --> C[noop: void];
    B --> D[sqlite: SqliteCache];

    subgraph Cache Operations
        A -- "init(allocator, config)" --> D;
        A -- "deinit()" --> D;
        A -- "get(arena, req)" --> D;
        A -- "put(req, body)" --> D;
        A -- "evict(url)" --> D;
        A -- "renew(arena, req)" --> D;
        A -- "clear()" --> D;
        A -- "maintenance(now)" --> D;
    end
```
**Diagram: Cache Architecture and Operations**

Sources:
* [src/network/cache/Cache.zig:32-37]()
* [src/network/cache/Cache.zig:39-116]()

### SQLite Cache Implementation

The `SqliteCache` struct [src/network/cache/SqliteCache.zig:37-41]() provides a persistent cache store using SQLite. It manages a connection pool (`Pool`) and applies database migrations to maintain schema integrity.

#### Database Schema

The `SqliteCache` uses two tables: `cache` and `header`.
- `cache`: Stores metadata about cached responses, including URL, status, age, `max-age`, `must-revalidate`, content type, ETag, `Last-Modified`, and the response body.
- `header`: Stores response headers and `Vary` headers associated with a cached URL.

```sql
CREATE TABLE cache (
    url               TEXT NOT NULL PRIMARY KEY,
    status            INTEGER NOT NULL,
    stored_at         INTEGER NOT NULL,
    age_at_store      INTEGER NOT NULL,
    max_age           INTEGER NOT NULL,
    must_revalidate   INTEGER NOT NULL,
    content_type      TEXT NOT NULL,
    etag              TEXT,
    last_modified     TEXT,
    body              BLOB NOT NULL
) STRICT;

CREATE TABLE header (
    url               TEXT NOT NULL,
    name              TEXT NOT NULL,
    value             BLOB NOT NULL,
    vary              INTEGER NOT NULL,
    FOREIGN KEY (url) REFERENCES cache(url) ON DELETE CASCADE
) STRICT;
```
Sources:
* [src/network/cache/SqliteCache.zig:43-73]()

#### Cache Initialization and Maintenance

The `SqliteCache.init` function [src/network/cache/SqliteCache.zig:98-141]() sets up the SQLite database, creates necessary directories, runs migrations, and configures pragmas like `journal_mode=wal` and `foreign_keys=on`.

The `maintenance` function [src/network/cache/SqliteCache.zig:148-176]() is responsible for:
1. **Purging expired entries**: Deletes entries where `etag` and `last_modified` are null and the calculated expiry time (`stored_at + max_age - age_at_store`) is less than or equal to the current time.
2. **Enforcing entry limit**: If `entry_limit` is set, it evicts the oldest entries (based on `stored_at`) to stay within the configured limit.

#### Cache Operations

- `get(arena, req)`: Retrieves a cached response for a given `CacheGetRequest`. It checks for freshness, `Vary` header matches, and conditional request validators (ETag, `Last-Modified`). If the entry is stale but revalidatable, it returns a `.stale` result. [src/network/cache/SqliteCache.zig:178-500]()
- `put(req, body)`: Stores a new response in the cache. It handles `Cache-Control` directives like `no-store` and `no-cache`. [src/network/cache/SqliteCache.zig:502-800]()
- `renew(arena, req)`: Updates an existing cache entry after a successful revalidation (e.g., 304 Not Modified). [src/network/cache/SqliteCache.zig:802-960]()
- `evict(url)`: Removes a specific entry from the cache. [src/network/cache/SqliteCache.zig:962-975]()
- `clear()`: Deletes all entries from the cache. [src/network/cache/SqliteCache.zig:977-990]()

Sources:
* [src/network/cache/SqliteCache.zig:98-141]()
* [src/network/cache/SqliteCache.zig:148-176]()
* [src/network/cache/SqliteCache.zig:178-500]()
* [src/network/cache/SqliteCache.zig:502-800]()
* [src/network/cache/SqliteCache.zig:802-960]()
* [src/network/cache/SqliteCache.zig:962-975]()
* [src/network/cache/SqliteCache.zig:977-990]()

### Cache Control Directives

The `Cache` module includes logic to parse HTTP `Cache-Control` headers. The `ResponseDirectives` struct [src/network/cache/Cache.zig:136-175]() parses directives such as `no-store`, `no-cache`, `private`, `public`, `max-age`, and `s-maxage`. The `parseDeltaSeconds` function [src/network/cache/Cache.zig:123-129]() handles parsing time values, capping them at `max_delta_seconds` to prevent overflow.

Sources:
* [src/network/cache/Cache.zig:136-175]()
* [src/network/cache/Cache.zig:123-129]()

## Ad Blocking

Lightpanda integrates an ad blocking engine to filter unwanted network requests based on filter lists.

### AdBlocker Overview

The `AdBlocker` struct [src/network/adblock/AdBlocker.zig:37-70]() is the central component of the ad blocking system. It manages filter lists, compiles regular expressions, and organizes filters into specialized engines for efficient matching.

```mermaid
graph TD
    A[AdBlocker] --> B[allocator];
    A --> C[arena: ArenaAllocator];
    A --> D[filters: ArrayList<NetworkFilter>];
    A --> E[regexes: ArrayList<*const Regex>];
    A --> F[regex_context: *const Regex.Context];
    A --> G[trie: HostnameTrie];
    A --> H[blocking: Engine];
    A --> I[blocking_important: Engine];
    A --> J[exceptions: Engine];

    subgraph AdBlocker Lifecycle
        K[Config] -- "fromConfig(allocator, config, regex_context)" --> A;
        A -- "loadList(path, buf)" --> L[Parser];
        L -- "parse(reader)" --> D;
        A -- "build()" --> H;
        A -- "deinit()" --> M[Cleanup];
    end

    subgraph Request Processing
        N[HttpClient.Transfer] -- "shouldBlock(transfer)" --> O[Engine.Request];
        O --> H;
        O --> I;
        O --> J;
        H -- "matches(request)" --> P{Blocked?};
        I -- "matches(request)" --> P;
        J -- "matches(request)" --> P;
    end
```
**Diagram: AdBlocker Architecture and Data Flow**

Sources:
* [src/network/adblock/AdBlocker.zig:37-70]()
* [src/network/adblock/AdBlocker.zig:130-161]()
* [src/network/adblock/AdBlocker.zig:163-171]()
* [src/network/adblock/AdBlocker.zig:173-180]()

### Filter Parsing

Filter lists (e.g., EasyList) are parsed line by line by the `Parser` struct [src/network/adblock/Parser.zig:28-38](). It identifies different line classes (empty, comment, network rule, unsupported) and attempts to parse network rules into `NetworkFilter` objects.

The `NetworkFilter.parse` function [src/network/adblock/NetworkFilter.zig:1090-1122]() extracts various components from a filter line:
- **Pattern**: The core string or regex to match against URLs.
- **Anchors**: `||` (hostname anchor), `|` (left anchor), `^` (separator), `$` (right anchor).
- **Options**: Directives like `$domain`, `$script`, `$third-party`, `$important`, `$badfilter`, etc. These are parsed into `ResourceTypes`, `domain.List`, and boolean flags.

Unsupported options or patterns lead to the filter being skipped or dropped. Cosmetic filters (e.g., `##.ad`) are identified but not processed by the network blocker.

Sources:
* [src/network/adblock/Parser.zig:28-38]()
* [src/network/adblock/NetworkFilter.zig:1090-1122]()

### Filter Storage and Indexing

Parsed `NetworkFilter` objects are stored in an `ArrayList` within `AdBlocker` [src/network/adblock/AdBlocker.zig:49-49](). After parsing all lists, the `AdBlocker.build` method [src/network/adblock/AdBlocker.zig:400-400]() organizes these filters into three `Engine` instances:
- `blocking`: For standard blocking rules.
- `blocking_important`: For rules with the `$important` option, which override exceptions.
- `exceptions`: For `@@` rules that allow requests.

Each `Engine` [src/network/adblock/Engine.zig:46-54]() indexes filters for fast lookup:
- **Buckets**: Filters are categorized by "tokens" extracted from their patterns. A token is a rare alphanumeric sequence expected to be present in matching URLs. This significantly reduces the number of filters to check per request.
- **Fallback**: Filters that don't have reliable tokens are placed in a fallback list, which is checked for every request.

Sources:
* [src/network/adblock/AdBlocker.zig:49-49]()
* [src/network/adblock/AdBlocker.zig:400-400]()
* [src/network/adblock/Engine.zig:46-54]()

### Hostname Trie

The `HostnameTrie` [src/network/adblock/HostnameTrie.zig:58-63]() is a specialized character-level radix trie used for efficient hostname matching, particularly for `||`-anchored filters and pure-hostname rules. It stores hostnames in reverse order (suffix-first) to quickly match subdomains.

```mermaid
graph TD
    A[HostnameTrie] --> B[cells: ArrayList<Cell>];
    A --> C[chars: ArrayList<u8>];

    subgraph Cell Structure
        D[Cell] --> D1[down: u32 (sibling)];
        D --> D2[right: u32 (child)];
        D --> D3[v: V (segment descriptor)];
    end

    subgraph V Structure
        E[V] --> E1[len: u7 (segment length)];
        E --> E2[boundary: bool (hostname ends here)];
        E --> E3[offset: u24 (start in chars)];
    end

    subgraph Operations
        A -- "createTrie(allocator)" --> F[root: u32];
        A -- "add(allocator, root, hostname)" --> G[Trie Population];
        A -- "matches(root, hostname)" --> H[Match Result];
    end
```
**Diagram: HostnameTrie Structure**

Sources:
* [src/network/adblock/HostnameTrie.zig:58-63]()
* [src/network/adblock/HostnameTrie.zig:70-75]()
* [src/network/adblock/HostnameTrie.zig:78-85]()

### Regular Expression Matching

Filters can specify patterns as regular expressions (e.g., `/regex/`). These are compiled using the `Regex` struct [src/Regex.zig:32-35](), which wraps the PCRE2 library. The `Regex.Context` [src/Regex.zig:66-102]() manages PCRE2's memory allocation and compilation options.

When a filter is a regex, the `Engine` uses the compiled `Regex` to match against the raw (case-preserved) URL of the request [src/network/adblock/pattern.zig:94-94]().

Sources:
* [src/Regex.zig:32-35]()
* [src/Regex.zig:66-102]()
* [src/network/adblock/pattern.zig:94-94]()

### Request Matching Process

When a network request is made, the `AdBlocker.shouldBlock` function [src/network/adblock/AdBlocker.zig:600-600]() is called. It constructs an `Engine.Request` object [src/network/adblock/Engine.zig:68-128]() containing the URL, source hostname, resource type, and third-party status.

The request is then passed through the three engines:
1. **`blocking` engine**: Checks for standard blocking rules.
2. **`exceptions` engine**: If a blocking rule matches, this engine checks if any exception rules (`@@`) apply to the request.
3. **`blocking_important` engine**: If an exception rule matches, this engine checks for `$important` blocking rules, which can override exceptions.

The `Engine.matches` function [src/network/adblock/Engine.zig:600-600]() performs the actual filter evaluation:
- It extracts tokens from the request URL and retrieves candidate filters from the corresponding buckets.
- It iterates through these filters and the fallback filters.
- For each filter, it checks:
    - **Resource type**: Does the filter apply to the request's resource type (e.g., script, image)?
    - **Domain constraints**: Does the `$domain` option match the request's source hostname?
    - **First/Third-party**: Does the `$first-party` or `$third-party` option match?
    - **Pattern matching**: Finally, the filter's pattern is matched against the URL using `pattern.matches` [src/network/adblock/pattern.zig:89-146](), which handles plain strings, wildcards, and regexes, respecting anchors.

Sources:
* [src/network/adblock/AdBlocker.zig:600-600]()
* [src/network/adblock/Engine.zig:68-128]()
* [src/network/adblock/Engine.zig:600-600]()
* [src/network/adblock/pattern.zig:89-146]()

---

