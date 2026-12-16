<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 2 Query Engine · fetched 2026-11-19 -->

# Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [test/main.test.js](test/main.test.js)

</details>



The Query Engine is the core component of Browserslist that transforms human-readable browser queries like `last 2 versions` or `> 1% in US` into specific browser versions. It parses query strings, resolves them against browser data, and applies logical operators to produce a final list of target browsers.

For information about the available query syntax, see [Query Syntax](#2.1). For details on how browsers are selected based on different criteria, see [Browser Selection](#2.2).

## Overview

The Query Engine processes queries through several stages:

1. Query preparation and normalization
2. Parsing queries into an abstract syntax tree (AST)
3. Resolving each query node against browser data
4. Combining results using logical operators (and, or, not)
5. Sorting and deduplicating the final browser list

```mermaid
flowchart TD
    A["User Query"] --> B["browserslist()"]
    B --> C["prepareQueries()"]
    C --> D["parseQueries()"]
    D --> E["parseWithoutCache()"]
    E --> F["Query AST"]
    F --> G["resolve()"]
    G --> H["QUERIES[node.type].select()"]
    H --> I["Apply Combiners (and/or/not)"]
    I --> J["Sort & Deduplicate"]
    J --> K["Final Browser List"]

    L["Browser Data"] --> H
    M["Usage Statistics"] --> H
```

Sources: [index.js:400-449](), [index.js:376-387](), [index.js:451-459](), [index.js:321-364]()

## Query Parsing

The parsing phase converts a string or array of query strings into a structured Abstract Syntax Tree (AST) representing the query operations.

### Parsing Process

```mermaid
flowchart LR
    A["Query String/Array"] --> B["prepareQueries()"]
    B --> C["parseQueries()"]
    C --> D["parseWithoutCache()"]
    D --> E{Parse}
    E --> F["Match against QUERIES regexps"]
    F --> G["Extract query parameters"]
    G --> H["Create query node with type and parameters"]
    H --> I["Query AST"]
```

The parser identifies:
- Query type (e.g., `last_versions`, `popularity`, `browser_version`)
- Query parameters (e.g., number of versions, browser name)
- Logical operators (and, or, not)

Each query node in the AST contains:
- `type`: The type of query
- Parameters specific to that query type
- `not`: Boolean indicating if results should be excluded
- `compose`: How to combine with previous results ('or' or 'and')

Sources: [index.js:451-459](), [index.js:400-449]()

## Query Resolution

The resolution phase processes each query node in the AST to produce a list of matching browsers.

### Query Types and Handlers

The `QUERIES` object maps query types to handler functions that implement the matching logic:

```mermaid
classDiagram
    class QUERIES {
        +last_versions
        +last_major_versions
        +last_electron_versions
        +last_node_versions
        +last_browser_versions
        +browser_version
        +browser_range
        +browser_ray
        +popularity
        +popularity_in_place
        +supports
        +cover
        +dead
        +defaults
        +extends
        +browserslist_config
    }

    class QueryHandler {
        +regexp: RegExp
        +matches: string[]
        +select(context, node): string[]
        +needsPath?: boolean
    }

    QUERIES --> QueryHandler : Contains
```

Each query handler:
1. Has a regular expression to match query strings
2. Defines parameters to extract from matches
3. Provides a `select` function that returns matching browsers

Sources: [index.js:618-1201]()

### Resolution Process

For each query node in the AST:
1. The appropriate query handler is selected based on the node's `type`
2. The handler's `select` function is called with the current context and node
3. The result is a list of browser versions that match the query criteria
4. This result is combined with previous results according to the logical operators

Sources: [index.js:321-364]()

## Logical Operators

Browserslist supports three logical operators to combine query results:

```mermaid
flowchart TD
    A["Query A Results"] --> D{Combine}
    B["Query B Results"] --> D

    D -->|"OR (,)" E["Union: A + B"]
    D -->|"AND" F["Intersection: A ∩ B"]  
    D -->|"NOT" G["Exclude: A - B"]

    H["Combined Results"] --> I["Next Query"]
```

- **OR** (`,` or `or`): Union of the results (default)
- **AND** (`and`): Intersection of the results
- **NOT** (`not`): Exclude the results from the current selection

The `resolve` function processes these operators by reducing the AST nodes:
- For `OR`, it concatenates the results
- For `AND`, it filters to keep only browsers present in both results
- For `NOT`, it filters to remove browsers present in the second result

Sources: [index.js:321-364]()

## Browser Matching Examples

Here's how different query types map to code execution:

| Query Type | Example | Code Path |
|------------|---------|-----------|
| Usage-based | `> 1% in US` | `popularity_in_place` handler → Filter by usage stats |
| Version-based | `last 2 chrome versions` | `last_browser_versions` handler → Select from released versions |
| Feature support | `supports es6-module` | `supports` handler → Check caniuse data |
| Date-based | `since 2018` | `since_y` handler → Filter by release date |
| Status | `not dead` | `dead` handler → Exclude unmaintained browsers |

Sources: [index.js:618-1201]()

## Caching Mechanism

The Query Engine implements caching to improve performance when processing the same queries repeatedly:

```mermaid
flowchart LR
    A["Query String"] --> B{"In parseCache?"}
    B -->|"Yes"| C["Return cached AST"]
    B -->|"No"| D["parseWithoutCache()"]
    D --> E["Store in parseCache"]
    E --> F["Return new AST"]

    G["browserslist() with context"] --> H{"In cache?"}
    H -->|"Yes"| I["Return cached browser list"]
    H -->|"No"| J["Process query"]
    J --> K["Store in cache"]
    K --> L["Return new browser list"]
```

- Parsed queries are cached in `parseCache` to avoid repeated parsing
- Final browser lists are cached in `cache` based on the query string and context
- Caching can be disabled by setting the `BROWSERSLIST_DISABLE_CACHE` environment variable

Sources: [index.js:397-398](), [index.js:428-430](), [index.js:445-448](), [index.js:452-458]()

## Browser Selection and Sorting

After resolution, the browser list undergoes final processing:

1. Browsers are deduplicated with `uniq()` [index.js:67-73]()
2. Browsers are sorted by name, and within each name by version (newest first) [index.js:431-444]()
3. Any browser with version `0` is replaced with the actual first version [index.js:332-339]()

Sources: [index.js:431-444](), [index.js:67-73](), [index.js:332-339]()

## Integration with Data Sources

The Query Engine relies on several data sources:

```mermaid
flowchart TD
    A["Query Engine"] --> B["caniuse-lite"]
    A --> C["node-releases"]
    A --> D["electron-to-chromium"]
    
    B --> E["Browser versions data"]
    B --> F["Usage statistics"]
    B --> G["Feature support data"]
    
    C --> H["Node.js versions"]
    D --> I["Electron to Chrome mappings"]
```

- `caniuse-lite`: Provides browser versions, market share data, and feature support information
- `node-releases`: Provides Node.js version information
- `electron-to-chromium`: Maps Electron versions to Chrome versions

The data is loaded and processed when the module is initialized, creating the necessary data structures for query resolution.

Sources: [index.js:1-5](), [index.js:1203-1233](), [index.js:469-474]()

## Error Handling

The Query Engine throws custom `BrowserslistError` instances when:

- A query has unknown syntax [index.js:282-289]()
- A browser doesn't exist [index.js:276-280]()
- A browser version doesn't exist [index.js:1142-1146]()
- The first query starts with `not` [index.js:323-330]()

Sources: [index.js:276-289](), [index.js:323-330](), [index.js:1142-1146]()

---

