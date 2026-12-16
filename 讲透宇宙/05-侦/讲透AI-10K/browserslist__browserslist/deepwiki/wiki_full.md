# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [index.js](index.js)
- [package.json](package.json)

</details>



Browserslist is a JavaScript library that provides a shared configuration layer for targeting specific browsers across various frontend tools. It allows developers to specify which browsers they want to support in a single location, ensuring consistent browser targeting across an entire toolchain.

For a deeper dive into its architecture, see [Architecture](#1.1).

## Purpose and Scope

Browserslist solves a critical problem in frontend development: ensuring that tools like Autoprefixer, Babel, ESLint, Stylelint and others operate with a consistent understanding of which browsers need to be supported. Instead of configuring browser targets separately in each tool, developers can define them once with Browserslist, and all integrated tools will respect this configuration.

The core functionality of Browserslist is to:

1. Parse browser queries using a specialized query language
2. Resolve those queries into specific browser versions
3. Provide an API that other tools can use to retrieve the list of target browsers
4. Calculate market coverage statistics for the selected browsers
5. Support different environments (development/production) with different browser targets

Sources: [package.json:2-9](), [README.md:1-16]()

## Key Components

Browserslist consists of the following main components:

```mermaid
flowchart TD
    A["Frontend Tools"] -->|"Use"| B["browserslist() Function"]
    B -->|"Returns"| C["Browser List"]
    
    D["Configuration Sources"] -->|"Configure"| B
    E["Browser Data"] -->|"Inform"| B
    F["CLI Interface"] -->|"Uses"| B
    
    subgraph "Configuration Sources"
        D1[".browserslistrc"]
        D2["package.json browserslist"]
        D3["BROWSERSLIST env var"]
        D4["Shared configs"]
    end
    
    subgraph "Browser Data Sources"
        E1["caniuse-lite"]
        E2["node-releases"]
        E3["electron-to-chromium"]
    end
    
    subgraph "API Functions"
        G1["coverage()"]
        G2["parse()"]
        G3["findConfig()"]
    end
    
    B ----> G1
    B ----> G2
    B ----> G3
```

Sources: [index.js:400-449](), [package.json:34-38](), [README.md:66-79]()

## Query Language

Browserslist features a powerful query language that allows developers to select browsers based on various criteria:

| Query Type | Example | Description |
|------------|---------|-------------|
| Usage Statistics | `> 1%` | Browsers used by more than 1% of global users |
| Browser Versions | `last 2 versions` | The last 2 versions of each browser |
| Browser Status | `not dead` | Exclude browsers without updates in 24 months |
| Node.js Versions | `node 18` | Specific Node.js versions |
| Feature Support | `supports es6-module` | Browsers supporting specific features |
| Date-based | `since 2022` | All versions released since 2022 |
| Coverage | `cover 99.5%` | Most popular browsers that cover 99.5% of users |

Queries can be combined using logical operators:
- `,` or `or`: Union of queries (browsers matching either query)
- `and`: Intersection of queries (browsers matching both queries)
- `not`: Exclusion (browsers not matching the query)

Sources: [README.md:181-197](), [README.md:222-288](), [index.js:618-1201]()

## Query Processing Flow

The following diagram shows how Browserslist processes queries:

```mermaid
flowchart TB
    A["Query Input"] --> B["browserslist()"]
    
    B --> C{"Config Source?"}
    C -->|"Explicit Query"| D["Parse Query"]
    C -->|"Environment Variable"| E["Load from BROWSERSLIST"]
    C -->|"Config File"| F["Load from .browserslistrc/package.json"]
    C -->|"No Config"| G["Use Default Query"]
    
    D & E & F & G --> H["parseQueries()"]
    H --> I["Convert to AST"]
    
    I --> J["resolve()"]
    
    K["Browser Data"] --> J
    L["Usage Statistics"] --> J
    
    J --> M["Filter/Select Browsers"]
    M --> N["Return Sorted Browser List"]
    
    subgraph "Query Types"
        O["Usage (> 1%)"]
        P["Versions (last 2 versions)"]
        Q["Features (supports flexbox)"]
        R["Status (not dead)"]
    end
    
    I --> O & P & Q & R
    O & P & Q & R --> J
```

Sources: [index.js:366-364](), [index.js:400-449](), [index.js:451-459]()

## Configuration System

Browserslist uses a cascading configuration system, looking for configuration in the following order:

1. `.browserslistrc` file in current or parent directories
2. `browserslist` key in `package.json` in current or parent directories
3. `browserslist` config file in current or parent directories
4. `BROWSERSLIST` environment variable
5. Default query: `> 0.5%, last 2 versions, Firefox ESR, not dead`

Configuration files can specify different targets for different environments:

```
[production]
> 1%
not dead

[development]
last 1 chrome version
last 1 firefox version
```

Browserslist also supports shared configurations via npm packages, using the `extends` keyword:

```
extends browserslist-config-mycompany
```

Sources: [README.md:183-192](), [README.md:362-396](), [README.md:487-525](), [index.js:376-387]()

## API Reference

The main API function is `browserslist()`, which takes queries and options and returns a list of browsers:

```javascript
const browserslist = require('browserslist');

// Get browsers for the project
const browsers = browserslist();
// => ['chrome 80', 'firefox 74', 'safari 13', ...]

// With explicit query
const browsers = browserslist('> 1%, not dead');
// => ['chrome 80', 'firefox 74', 'safari 13', ...]

// With options
const browsers = browserslist('> 1%', { 
  env: 'production',
  stats: customStats,
  path: projectPath
});
```

Additional API functions include:
- `browserslist.coverage()`: Calculate market coverage for selected browsers
- `browserslist.parse()`: Parse queries into an AST for analysis
- `browserslist.findConfig()`: Find the nearest config file

Sources: [index.js:461-466](), [index.js:515-557](), [README.md:567-580]()

## Browser Data Sources

Browserslist uses several data sources to determine browser versions and capabilities:

1. **caniuse-lite**: A lightweight subset of Can I Use data, providing browser usage statistics and feature support
2. **node-releases**: Information about Node.js releases and their support status
3. **electron-to-chromium**: Mapping between Electron versions and the Chromium versions they use

The browser data is loaded when Browserslist initializes and is used by the query engine to resolve browser queries.

Sources: [package.json:34-38](), [index.js:1-4](), [index.js:1205-1233]()

## CLI Tool

Browserslist provides a command-line interface for debugging and non-JavaScript usage:

```bash
# Show browsers selected by project's config
npx browserslist

# Test a specific query
npx browserslist "last 2 versions, not dead"

# Show market coverage
npx browserslist --coverage "last 2 versions"
```

This allows developers to quickly check which browsers will be targeted by their configuration.

Sources: [README.md:91-97](), [README.md:303-324](), [package.json:43-45]()

## Integration with Frontend Tools

Browserslist serves as a foundation for many popular frontend tools:

```mermaid
flowchart LR
    A["Browserslist"] --> B["Autoprefixer"]
    A --> C["Babel"]
    A --> D["postcss-preset-env"]
    A --> E["eslint-plugin-compat"]
    A --> F["stylelint-no-unsupported-browser-features"]
    A --> G["postcss-normalize"]
    A --> H["Other Tools..."]
    
    subgraph "Tool Integrations"
        B --> B1["Add vendor prefixes for targeted browsers"]
        C --> C1["Transpile JS for targeted browsers"]
        D --> D1["Polyfill CSS features for targeted browsers"]
        E --> E1["Lint JS for compatibility with targeted browsers"]
        F --> F1["Lint CSS for compatibility with targeted browsers"]
    end
```

These tools read the project's Browserslist configuration and adjust their behavior accordingly, ensuring consistent browser support across the entire toolchain.

Sources: [README.md:6-16](), [README.md:566-580]()

## Caching and Performance

Browserslist implements caching to improve performance:

1. Configuration caching: Browserslist caches the configuration files it reads
2. Query parsing caching: Parsed queries are cached for reuse
3. File existence caching: Knowledge about file existence is cached

The cache can be cleared with `browserslist.clearCaches()` or disabled entirely by setting the `BROWSERSLIST_DISABLE_CACHE` environment variable.

Sources: [index.js:397-399](), [index.js:452-459](), [README.md:733-747]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [browser.js](browser.js)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [test/feature.test.js](test/feature.test.js)

</details>



This document describes the high-level architecture of Browserslist, explaining its main components, their responsibilities, and how they interact. For information about browser data sources, see [Browser Data Sources](#1.2). For details on how queries work, see [Query Engine](#2).

## Overview

Browserslist is designed as a shared configuration layer for multiple frontend tools (like Autoprefixer, Babel, ESLint, etc.) to help target specific browser versions consistently. Its architecture prioritizes flexibility, modularity, and performance.

```mermaid
flowchart TD
    A["Frontend Tools"] -->|"Use"| B["browserslist() Function"]
    B -->|"Invokes"| C["Query Engine"]
    B -->|"Loads from"| D["Configuration System"]
    C -->|"Consults"| E["Browser Data"]
    
    subgraph "Core Architecture"
        B
        C
        D
        E
        F["Cache System"]
    end
    
    B -->|"Uses"| F
    C -->|"Uses"| F
    
    G["CLI Interface"] -->|"Uses"| B
    H["API Functions"] -->|"Built on"| B
```

Sources: [index.js:400-449](), [README.md:566-570]()

## Core Components

The Browserslist architecture consists of six main components:

1. **Core Function (`browserslist()`)**: The main entry point for querying browser versions
2. **Query Engine**: Parses and processes different types of query expressions
3. **Configuration System**: Loads and processes configuration from various sources
4. **Browser Data**: Integrates with data sources like caniuse-lite
5. **Cache System**: Optimizes performance with caching mechanisms
6. **API Functions**: Provides additional utility functions

### Core Function (browserslist)

The `browserslist()` function in [index.js:400-449]() serves as the primary entry point and coordinator for the entire system.

```mermaid
flowchart TD
    A["browserslist(queries, opts)"] -->|"1. Process options"| B["prepareOpts()"]
    A -->|"2. Load queries"| C["prepareQueries()"]
    A -->|"3. Check cache"| D["Cache key lookup"]
    A -->|"4. Parse queries"| E["parseQueries()"]
    A -->|"5. Resolve browsers"| F["resolve()"]
    A -->|"6. Deduplicate & sort"| G["uniq() and sort"]
    G -->|"Return"| H["Browser List"]
```

Sources: [index.js:400-449](), [index.js:366-395]()

The function follows this process flow:
1. Prepare options (sets defaults, resolves paths)
2. Load queries from configuration if none provided
3. Check the cache for already processed queries
4. Parse queries into an abstract syntax tree (AST)
5. Resolve the AST into specific browser versions
6. Deduplicate and sort the resulting browser list

This design allows for a clean separation between query parsing, browser resolution, and configuration management.

Sources: [index.js:400-449]()

## Query Processing Pipeline

The query engine is responsible for parsing and processing different types of queries to select specific browser versions.

```mermaid
flowchart LR
    A["Query String/Array"] -->|"Parse"| B["parseQueries()"]
    B -->|"Produce AST"| C["Query AST"]
    C -->|"Process"| D["resolve()"]
    
    subgraph "Query Types in QUERIES object"
        E["Version queries\n(last 2 versions)"]
        F["Usage queries\n(> 1%)"]
        G["Feature queries\n(supports flexbox)"]
        H["Status queries\n(not dead)"]
    end
    
    D -->|"Handles"| E & F & G & H
    
    I["Browser Data\n(caniuse-lite)"] -->|"Consulted by"| E & F & G & H
    
    D -->|"Combines with\nlogical operators"| J["Final browser list"]
```

Sources: [index.js:321-364](), [index.js:451-459](), [index.js:618-1201]()

The query processing involves several steps:
1. `parseQueries()` converts query strings into an AST
2. `resolve()` processes the AST recursively, handling each query type
3. Each query type has a corresponding selector in the `QUERIES` object
4. Logical operators (and, or, not) combine the results of individual queries
5. The final result is a list of specific browser versions

The system supports over 30 different query types, each with its own logic for browser selection.

Sources: [index.js:618-1201](), [test/feature.test.js:37-161]()

## Configuration Cascade

Browserslist implements a hierarchical configuration system that checks multiple sources in a specific order.

```mermaid
flowchart TD
    A["browserslist() function"] -->|"Load config"| B["browserslist.loadConfig()"]
    
    subgraph "Configuration Sources (Priority Order)"
        C[".browserslistrc"]
        D["package.json browserslist field"]
        E["browserslist file"]
        F["BROWSERSLIST env var"]
        G["Default queries"]
    end
    
    B -->|"1. Check"| C
    B -->|"2. Check"| D
    B -->|"3. Check"| E
    B -->|"4. Check"| F
    B -->|"5. Fallback"| G
    
    H["env.findConfig()"] <--| "Searches for configs"| B
    I["env.parseConfig()"] <--| "Parses config files"| B
    
    J["Environment selection\n(production/development)"] -->|"Influences"| B
```

Sources: [index.js:376-387](), [README.md:183-192]()

Key aspects of the configuration system:
1. Files are searched in the current directory and its ancestors
2. Configuration can specify different settings for different environments
3. Configurations can extend other configurations through the `extends` keyword
4. Environment variables can override file-based configuration
5. If no configuration is found, defaults are used

This flexible system accommodates various project structures and team preferences.

Sources: [README.md:362-402](), [README.md:487-525]()

## Data Sources Integration

Browserslist integrates with multiple data sources to provide accurate information about browsers.

```mermaid
flowchart TD
    A["browserslist data"] <--| "Initialize"| B["Self-executing function\n(index.js:1205-1233)"]
    
    subgraph "External Data Sources"
        C["caniuse-lite\n(Browser data)"]
        D["node-releases\n(Node.js versions)"]
        E["electron-to-chromium\n(Electron mapping)"]
    end
    
    C -->|"Browser versions\nand usage statistics"| B
    D -->|"Node.js releases\nand EOL dates"| B
    E -->|"Electron to Chrome\nversion mapping"| B
    
    B -->|"Populates"| F["browserslist.data"]
    B -->|"Populates"| G["browserslist.usage"]
    B -->|"Populates"| H["browserslist.nodeVersions"]
    B -->|"Populates"| I["browserslist.versionAliases"]
```

Sources: [index.js:1-8](), [index.js:1205-1233]()

The data integration provides:
1. Browser version information from caniuse-lite
2. Market usage statistics for popularity-based queries
3. Node.js version information for Node.js targeting
4. Electron to Chrome version mapping for Electron support
5. Version aliases to handle version range notation

This data is essential for resolving queries into specific browser versions.

Sources: [index.js:469-474](), [index.js:1205-1233]()

## Cache System

To optimize performance, Browserslist implements caching for configurations and parsed queries.

```mermaid
flowchart TD
    A["browserslist() function"] -->|"Uses"| B["cache object\n(for resolved browsers)"]
    C["parseQueries() function"] -->|"Uses"| D["parseCache object\n(for parsed queries)"]
    
    E["browserslist.clearCaches()"] -->|"Clears"| B & D
    
    F["BROWSERSLIST_DISABLE_CACHE\nenv var"] -->|"Can disable"| G["Cache usage checks\n(lines 445-447, 455-457)"]
    
    G -->|"Controls"| B & D
```

Sources: [index.js:397-398](), [index.js:445-448](), [index.js:452-458]()

The cache system:
1. Stores resolved browser lists for specific query/context combinations
2. Caches parsed query ASTs to avoid repeated parsing
3. Can be disabled via the `BROWSERSLIST_DISABLE_CACHE` environment variable
4. Can be manually cleared with the `browserslist.clearCaches()` function

This caching significantly improves performance when the same queries are used multiple times.

Sources: [index.js:733-748](), [README.md:733-748]()

## API Surface

Browserslist exports several functions that provide its core functionality and utilities.

```mermaid
flowchart TD
    A["browserslist Module"] -->|"Main function"| B["browserslist()\nMain query function"]
    A -->|"Utilities"| C["browserslist.parse()\nParse queries"]
    A -->|"Utilities"| D["browserslist.coverage()\nCalculate coverage"]
    A -->|"Utilities"| E["browserslist.loadConfig()\nLoad configuration"]
    A -->|"Utilities"| F["browserslist.clearCaches()\nClear caches"]
    
    subgraph "Configuration Helpers"
        E
        G["browserslist.findConfig()"]
        H["browserslist.parseConfig()"]
        I["browserslist.readConfig()"]
    end
    
    A -->|"Configuration helpers"| G & H & I
```

Sources: [index.js:461-466](), [index.js:515-557](), [index.js:508-513]()

The API provides:
1. The main `browserslist()` function for querying browser versions
2. `parse()` for analyzing queries without resolving them
3. `coverage()` for calculating market coverage of selected browsers
4. Configuration helpers for finding and parsing config files
5. Cache management functions

This comprehensive API allows tools to integrate with Browserslist in various ways.

Sources: [index.d.ts:12-224](), [README.md:567-629]()

## Query Composition

Browserslist's query language supports logical operators to compose complex queries.

```mermaid
flowchart TD
    A["Query String"] -->|"Parse"| B["parseQueries()"]
    B -->|"Create"| C["Query AST with\nlogical relationships"]
    C -->|"Process"| D["resolve()"]
    
    subgraph "Logical Operations"
        E["OR combination\n(comma or 'or')"]
        F["AND combination\n('and' keyword)"]
        G["NOT negation\n('not' keyword)"]
    end
    
    D -->|"Applies"| E & F & G
    
    H["Individual query results"] -->|"Combined using"| E & F & G
    E & F & G -->|"Produce"| I["Final browser list"]
```

Sources: [index.js:321-364](), [README.md:196-217]()

Query composition features:
1. OR combinations using commas or the `or` keyword
2. AND combinations using the `and` keyword
3. Negation using the `not` keyword
4. Precedence rules for complex query combinations

This powerful query composition system allows for precise targeting of browser versions.

Sources: [README.md:196-217]()

## Integration with Frontend Tools

Browserslist is designed to be integrated with various frontend tools to provide consistent browser targeting.

```mermaid
flowchart TD
    A["Frontend Tools"] -->|"Import"| B["browserslist module"]
    
    subgraph "Integrating Tools"
        C["Autoprefixer"]
        D["Babel"]
        E["PostCSS plugins"]
        F["ESLint plugins"]
        G["Other tools"]
    end
    
    C & D & E & F & G -->|"Use"| B
    
    H["Shared Configuration\n(.browserslistrc or package.json)"] -->|"Configures"| B
    
    B -->|"Returns"| I["Targeted browser list"]
    I -->|"Used by"| C & D & E & F & G
```

Sources: [README.md:5-16](), [README.md:566-579]()

Key integration aspects:
1. Tools import the browserslist module
2. They pass queries or rely on configuration files
3. Browserslist returns the list of targeted browsers
4. Tools use this list to tailor their behavior
5. Configuration is shared across all tools

This shared configuration approach ensures consistent browser targeting throughout the toolchain.

Sources: [README.md:5-16]()

## Summary

Browserslist's architecture is built around a modular, extensible design that separates concerns between:
- Query processing
- Configuration management
- Data integration
- Caching for performance

This architecture allows Browserslist to serve as a common layer for browser targeting across multiple frontend tools, ensuring consistency while providing powerful query capabilities.

The system's flexibility comes from its support for various configuration sources, diverse query types, and logical query composition, all built on top of current browser data from reliable sources.

---

# Page: Browser Data Sources

# Browser Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.js](browser.js)
- [index.d.ts](index.d.ts)
- [test/feature.test.js](test/feature.test.js)
- [test/fixtures/explorers](test/fixtures/explorers)
- [test/fixtures/stats.json](test/fixtures/stats.json)
- [test/fixtures/symlink](test/fixtures/symlink)

</details>



This document describes the data sources that browserslist uses to provide accurate browser information when processing queries. It explains how browserslist obtains, structures, and utilizes browser version data, usage statistics, and feature support information to power its selection capabilities.

For information on how to query this data, see [Query Syntax](#2.1). For information on how browser selection works, see [Browser Selection](#2.2).

## Overview

Browserslist relies on external data sources to provide accurate and up-to-date browser information. These data sources form the foundation for all browser selection operations.

```mermaid
flowchart TD
    A["browserslist() function"] --> B["Browser Data"]
    
    subgraph "External Data Sources"
        C["caniuse-lite"] --> |"Browser versions,\nfeature support,\nmarket share"| B
        D["node-releases"] --> |"Node.js\nversions"| B
        E["electron-to-chromium"] --> |"Electron to\nChromium mapping"| B
    end
    
    B --> F["Version Selection"]
    B --> G["Feature Detection"]
    B --> H["Coverage Calculation"]
```

Sources: [index.d.ts:100-123]()

## Data Structure

The browserslist data is organized into several key structures that store different aspects of browser information.

```mermaid
classDiagram
    class "browserslist.data" {
        +browser: BrowserData
    }
    
    class "BrowserData" {
        +name: string
        +versions: string[]
        +released: string[]
        +releaseDate: object
    }
    
    class "browserslist.usage" {
        +global: Usage
        +custom: Usage
        +[country]: Usage
    }
    
    class "Usage" {
        +[version]: number
    }
    
    class "browserslist.cache" {
        +[feature]: FeatureSupport
    }
    
    class "FeatureSupport" {
        +[browser]: BrowserSupport
    }
    
    class "BrowserSupport" {
        +[version]: "y"|"n"|"a"
    }
    
    "browserslist.data" --> "BrowserData"
    "browserslist.usage" --> "Usage"
    "browserslist.cache" --> "FeatureSupport"
    "FeatureSupport" --> "BrowserSupport"
```

Sources: [index.d.ts:100-131](), [test/feature.test.js:10-29]()

## Primary Data Sources

### caniuse-lite

The primary data source for browserslist is `caniuse-lite`, a compressed version of the Can I Use database that provides:

1. Browser versions and release dates
2. Feature support information
3. Global and regional usage statistics

This database enables browserslist to determine which browsers support specific features and their market share in different regions.

```mermaid
flowchart LR
    A["caniuse-lite"] --> B["Browser Versions"]
    A --> C["Feature Support"]
    A --> D["Usage Statistics"]
    
    B --> E["Chrome 88, Firefox 85, etc."]
    C --> F["CSS Grid: Chrome 57+\nFlex: IE 11+"]
    D --> G["Chrome: 65% Global\nSafari: 18% in US"]
```

Sources: [index.d.ts:100-111](), [test/feature.test.js:37-47]()

### node-releases

For Node.js version information, browserslist uses the `node-releases` package, which provides:

1. A list of released Node.js versions
2. Release dates for each version
3. Maintenance status (active, maintenance, etc.)

```mermaid
flowchart LR
    A["node-releases"] --> B["browserslist.nodeVersions"]
    B --> C["node 16.0.0\nnode 14.17.0\nnode 12.22.1..."]
```

Sources: [index.d.ts:113]()

### electron-to-chromium

For Electron browser information, browserslist uses the `electron-to-chromium` package, which provides a mapping between Electron versions and their underlying Chromium versions.

## Data Structures in Detail

### Browser Information

The core browser information is stored in the `browserslist.data` object:

```js
browserslist.data = {
  chrome: {
    name: 'chrome',
    versions: ['79', '80', '81', '82'],
    released: ['79', '80', '81'],
    releaseDate: {}
  },
  firefox: {
    // Similar structure
  }
  // Other browsers...
}
```

This structure provides:
- Full list of versions (`versions`) including unreleased/beta versions
- List of stable released versions (`released`)
- Release dates for version-based queries

Sources: [index.d.ts:100-111](), [test/feature.test.js:10-29]()

### Usage Statistics

Usage statistics are stored in the `browserslist.usage` object, with global and regional data:

```js
browserslist.usage = {
  global: {
    'chrome 80': 5.74,
    'chrome 79': 2.34,
    // Other browser versions...
  },
  US: {
    'chrome 80': 6.19,
    // Country-specific usage data
  }
  // Other countries or custom statistics
}
```

This structure allows browserslist to support queries like `> 1% in US` or `> 0.5% global`.

Sources: [index.d.ts:119-123](), [test/fixtures/stats.json:1-17]()

### Feature Support Data

Feature support information is cached in the `browserslist.cache` object:

```js
browserslist.cache = {
  'css-grid': {
    chrome: {
      '57': 'y',
      '56': 'n'
      // Other versions...
    },
    firefox: {
      // Browser-specific support...
    }
    // Other browsers...
  }
  // Other features...
}
```

Support values are represented as:
- `'y'`: Full support
- `'n'`: No support
- `'a'`: Partial support

This enables queries like `supports css-grid` or `fully supports css-grid`.

Sources: [index.d.ts:125-131](), [test/feature.test.js:50-113]()

## Data Usage in Browser Selection

When processing a query, browserslist accesses the appropriate data structure based on the query type:

| Query Type | Example | Data Source | 
|------------|---------|-------------|
| Version | `last 2 chrome versions` | `browserslist.data.chrome` |
| Usage | `> 1% in US` | `browserslist.usage.US` |
| Feature | `supports flexbox` | `browserslist.cache.flexbox` |
| Node.js | `maintained node versions` | `browserslist.nodeVersions` |

```mermaid
flowchart TD
    A["Query Parser"] --> B{"Query Type"}
    
    B -->|"Version query"| C["Browser Version Data\n(browserslist.data)"]
    B -->|"Usage query"| D["Usage Statistics\n(browserslist.usage)"]
    B -->|"Feature query"| E["Feature Support Cache\n(browserslist.cache)"]
    B -->|"Node.js query"| F["Node.js Versions\n(browserslist.nodeVersions)"]
    
    C & D & E & F --> G["Browser Selection Result"]
```

Sources: [test/feature.test.js:37-161]()

## Feature Support Handling

For feature queries (`supports X`), browserslist loads the feature information from caniuse-lite into the cache and uses it to determine which browsers support the specified feature.

The feature query system supports three modes:
1. `supports X` - Includes browsers with full or partial support
2. `fully supports X` - Only includes browsers with full support
3. `partially supports X` - Includes browsers with full or partial support (same as #1)

```mermaid
flowchart LR
    A["supports flexbox"] --> B["Load feature data"]
    B --> C{"Support Level?"}
    
    C -->|"y (full)"| D["Include browser"]
    C -->|"a (partial)"| E{"Query type?"}
    C -->|"n (none)"| F["Exclude browser"]
    
    E -->|"supports or\npartially supports"| D
    E -->|"fully supports"| F
```

Sources: [test/feature.test.js:50-99]()

## Mobile to Desktop Mapping

When the `mobileToDesktop` option is enabled, browserslist can map mobile browser versions to their desktop equivalents when feature data is missing for specific mobile versions.

This is particularly useful for Android Chrome (`and_chr`), which only has limited version data in caniuse-lite. When a version is missing, browserslist will check the corresponding Chrome desktop version.

Sources: [test/feature.test.js:115-161](), [index.d.ts:56-59]()

## Browser Data Aliasing

Browserslist includes alias systems to normalize browser names and handle special version notation:

1. `browserslist.aliases` - Maps browser name aliases to canonical names (e.g., `fx` to `firefox`)
2. `browserslist.versionAliases` - Handles joined versions like `ios_saf 7.0-7.1`
3. `browserslist.desktopNames` - Maps mobile browsers to desktop equivalents

Sources: [index.d.ts:76-98]()

## Data Caching and Updates

The browser data is cached during browserslist operation to improve performance. The `browserslist.clearCaches()` method can be used to clear these caches when needed.

Since browserslist relies on external data sources, it's important to keep these dependencies updated to ensure accurate browser information. The caniuse-lite package should be regularly updated to get the latest browser data.

Sources: [index.d.ts:180](), [test/feature.test.js:32-35]()

---

# Page: Query Engine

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

# Page: Query Syntax

# Query Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [test/browser.test.js](test/browser.test.js)
- [test/defaults.test.js](test/defaults.test.js)
- [test/direct.test.js](test/direct.test.js)
- [test/electron.test.js](test/electron.test.js)
- [test/esr.test.js](test/esr.test.js)
- [test/last.test.js](test/last.test.js)
- [test/major.test.js](test/major.test.js)
- [test/node.test.js](test/node.test.js)
- [test/range.test.js](test/range.test.js)

</details>



This page documents the syntax and structure of queries used by Browserslist to select target browsers. Browserslist's query system allows developers to specify browser targets using human-readable statements instead of maintaining lists of specific browser versions. For information on how the system processes these queries to select actual browsers, see [Browser Selection](#2.2).

## Query Flow Architecture

The following diagram shows how browserslist processes queries from string format to actual browser selections:

**Query Processing Pipeline**

```mermaid
flowchart TD
    A["Query String (e.g. '> 1%, not dead')"] --> B["parseQueries()"]
    B --> C["Parse into Query AST"]
    C --> D["resolve()"]
    D --> E["Return Browser List"]
    
    F["Browser Data\n(caniuse-lite)"] --> D
    G["Usage Statistics"] --> D
    H["Node.js Versions"] --> D
    I["Electron Versions"] --> D

    classDef process fill:#f5f5f5,stroke:#333
    class B,C,D process
```

Sources: [index.js:400-449](), [index.js:451-459]()

## Query Composition

Browserslist allows combining multiple queries using logical operators. This allows for precise browser targeting by combining different selection criteria.

**Query Combiners**

```mermaid
flowchart LR
    A["Query A"] --> B["OR / Comma (,)"]
    C["Query B"] --> B
    B --> D["Union (A ∪ B)"]
    
    E["Query C"] --> F["AND"]
    G["Query D"] --> F
    F --> H["Intersection (C ∩ D)"]
    
    I["Query E"] --> J["NOT"]
    J --> K["Complement (¬E)"]
    
    classDef node fill:#f5f5f5,stroke:#333
    class A,B,C,D,E,F,G,H,I,J,K node
```

There are three different ways to combine queries:

| Combiner type | Example | Result |
|---------------|---------|--------|
| `or`/`,` (union) | `> 1% or last 2 versions` or `> 1%, last 2 versions` | Browsers matching either condition |
| `and` (intersection) | `> 1% and last 2 versions` | Only browsers matching both conditions |
| `not` (complement) | `> 1% and not ie 11` or `> 1%, not ie 11` | Browsers matching first condition but not the second |

Note that `not` can only be used after another query, and never as the first part of a query.

Sources: [README.md:196-216](), [index.js:321-362]()

## Types of Queries

Browserslist supports various types of queries to select browsers based on different criteria. Here's a comprehensive breakdown:

### Direct Browser Selection

The most straightforward queries directly select specific browsers and versions.

```
ie 10                   # Specific version
ie 8-10                 # Version range
chrome >= 80            # Version comparison
```

Sources: [test/direct.test.js:7-25](), [test/range.test.js:30-46]()

### Version-based Queries

These queries select browsers based on version information:

```
last 2 versions         # Last n versions of all browsers
last 3 chrome versions  # Last n versions of a specific browser
last 2 major versions   # Last n major versions of all browsers
last 1 firefox major version  # Last n major versions of a specific browser
unreleased versions     # Alpha/beta versions
```

Sources: [README.md:239-285](), [test/last.test.js:66-118](), [test/major.test.js:54-102]()

### Usage Statistics Queries

These queries select browsers based on global or regional usage data:

```
> 1%                    # Browsers with >1% global usage
> 5% in US              # Browsers with >5% usage in US
> 5% in my stats        # Browsers with >5% usage in custom stats
cover 99.5%             # Most popular browsers with combined coverage of 99.5%
cover 95% in US         # Coverage for a specific region
```

Sources: [README.md:227-238](), [index.js:767-905](), [index.js:906-915]()

### Feature Support Queries

These queries select browsers based on feature support from Can I Use data:

```
supports es6-module     # Browsers with full or partial support
fully supports flexbox  # Only browsers with full support
```

Sources: [README.md:268-277](), [index.js:916-948]()

### Node.js and Electron Queries

These queries select Node.js and Electron versions:

```
node 10                 # Specific Node.js version
node >= 12              # Node.js comparison
last 2 node versions    # Last n Node.js versions
maintained node versions # Versions still maintained by Node.js Foundation
current node            # Currently running Node.js version

electron 1.1            # Specific Electron version
electron >= 1.0         # Electron comparison
```

Sources: [test/node.test.js:9-201](), [test/electron.test.js:7-67]()

### Date-based Queries

These queries select browsers based on release dates:

```
since 2015              # All versions released since year 2015
since 2019-10           # All versions released since October 2019
last 2 years            # All versions released in the last 2 years
```

Sources: [README.md:281-283](), [index.js:745-766]()

### Special Keywords

These are special keywords that provide convenient browser selections:

```
defaults                # Browserslist's default browsers (> 0.5%, last 2 versions, Firefox ESR, not dead)
dead                    # Browsers without official support or updates for 24 months
browserslist config     # Browsers defined in the existing Browserslist config
```

Sources: [README.md:225-246](), [test/defaults.test.js:8-23]()

## Query AST Structure

When you provide a query to Browserslist, it's parsed into an Abstract Syntax Tree (AST) for processing. This is handled by the `parseQueries()` function which calls `parseWithoutCache()` from the parse module.

**Query Parsing and AST Structure**

```mermaid
flowchart TD
    A["Query String"] --> B["parseQueries()"]
    B --> C["parseWithoutCache()"]
    C --> D["Query AST"]
    D --> E["Node 1: {type, query, ...}"]
    D --> F["Node 2: {type, query, ...}"]
    D --> G["Node N: {type, query, ...}"]
    
    E --> H["resolve()"]
    F --> H
    G --> H
    H --> I["Browser List"]
    
    classDef node fill:#f5f5f5,stroke:#333
    class A,B,C,D,E,F,G,H,I node
```

Each node in the AST includes:
- `type`: The query type (e.g., `last_versions`, `browser_range`)
- `query`: The original query string
- `compose`: How to combine with previous result (`or` or `and`)
- `not`: Boolean flag for negation
- Additional parsed parameters specific to the query type

Sources: [index.js:321-362](), [index.js:451-459](), [index.js:618-1102]()

## Query Matching System

Browserslist defines a large set of query matchers in the `QUERIES` object. Each entry has:

1. A `regexp` pattern to match against query strings
2. A list of named capture groups in `matches`
3. A `select` function that returns matching browsers

**Query Matching Structure**

```mermaid
flowchart LR
    A["Query String"] --> B["Match against regexps"]
    B --> C{"Match found?"}
    C -->|"Yes"| D["Extract parameters"]
    D --> E["Call select() function"]
    E --> F["Return browser list"]
    C -->|"No"| G["Unknown query error"]
    
    classDef node fill:#f5f5f5,stroke:#333
    class A,B,C,D,E,F,G node
```

Here's a simplified example of how a query definition looks in the codebase:

```javascript
last_versions: {
  matches: ['versions'],
  regexp: /^last\s+(\d+)\s+versions?$/i,
  select: function (context, node) {
    // Logic to select the last N versions of each browser
  }
}
```

Sources: [index.js:618-1102]()

## Query Implementation Example

To understand how queries are processed, let's look at a concrete example. When you use a query like `last 2 versions`:

1. The string is matched against patterns in the `QUERIES` object
2. It matches the `last_versions` pattern, extracting `2` as the `versions` parameter
3. The `select` function is called, which:
   - Iterates through all browsers in the database
   - For each browser, selects the last 2 versions from its `released` array
   - Maps these versions to strings like `chrome 100`
   - Returns the combined list

Sources: [index.js:633-646](), [test/last.test.js:66-106]()

## Grammar Definition

Browserslist has a formal grammar specification in W3C EBNF format that defines the query syntax. This grammar is used as reference for implementations and describes the allowed structure of queries.

Key grammar rules include:
- Query combinations (using `and`, `or`, `not`)
- Browser selections (direct and with comparison operators)
- Version queries (last, unreleased, etc.)
- Usage statistics queries (with percentage thresholds)
- Feature support queries

The full grammar specification can be found in the `grammar.w3c-ebnf` file in the repository.

Sources: [README.md:298-302]()

## Debugging Queries

To debug and see which browsers are selected by your queries, you can use the CLI:

```bash
npx browserslist "last 2 versions, > 1%, not dead"
```

This will output the complete list of selected browsers based on your query.

Sources: [README.md:303-324]()

## Browser Name Identifiers

The following table maps browser names to their identifiers used in browserslist queries:

| Browser Name | Desktop | Android | iOS | Other Mobile |
|--------------|---------|---------|-----|--------------|
| Android (WebView) | | `android` | | |
| Chrome | `chrome` | `and_chr` | → `ios_saf` | |
| Edge | `edge` | → `and_chr` | → `ios_saf` | |
| Firefox | `firefox`/`ff` | `and_ff` | → `ios_saf` | |
| Internet Explorer | `ie` | | | `ie_mob` |
| Safari | `safari` | | `ios_saf` | |
| Opera | `opera` | `op_mob` | → `ios_saf` | |
| Opera Mini | | `op_mini` | | |

→ indicates that the browser uses the same engine as the target in the arrow.

Sources: [README.md:328-356]()

## Best Practices for Writing Queries

1. Start with the `defaults` query for a reasonable baseline configuration
2. For more control, consider using `> 0.2%, last 2 versions, not dead`
3. Avoid selecting browsers directly unless you're targeting specific environments
4. Don't remove browsers just because you're unfamiliar with them (e.g., Opera Mini has over 100 million users)

Sources: [README.md:154-178]()

---

# Page: Browser Selection

# Browser Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser.js](browser.js)
- [index.d.ts](index.d.ts)
- [test/browser.test.js](test/browser.test.js)
- [test/defaults.test.js](test/defaults.test.js)
- [test/direct.test.js](test/direct.test.js)
- [test/electron.test.js](test/electron.test.js)
- [test/esr.test.js](test/esr.test.js)
- [test/feature.test.js](test/feature.test.js)
- [test/last.test.js](test/last.test.js)
- [test/major.test.js](test/major.test.js)
- [test/node.test.js](test/node.test.js)
- [test/range.test.js](test/range.test.js)

</details>



This document explains how Browserslist selects browsers based on different criteria like specific versions, version ranges, market share, and feature support. This is a core part of the Browserslist query engine, which translates human-readable queries into specific browser versions.

For information about the query syntax itself, see [Query Syntax](#2.1).

## Selection Process Overview

When Browserslist processes a query, it translates human-readable selectors into specific browser/version combinations using a structured selection process:

```mermaid
flowchart TD
    A["Query String (e.g., 'ie 10, last 2 versions')"] --> B["browserslist() Function"]
    B --> C["Parse Query"]
    C --> D["For Each Query Part"]
    D --> E["Determine Selection Type"]
    
    E --> F["Direct Selection\n(e.g., 'ie 10')"]
    E --> G["Version Range\n(e.g., 'ie 8-10')"]
    E --> H["Last Versions\n(e.g., 'last 2 versions')"]
    E --> I["Feature Support\n(e.g., 'supports flexbox')"]
    E --> J["Node.js Versions\n(e.g., 'node 10')"]
    E --> K["Other Selection Types"]
    
    F & G & H & I & J & K --> L["Select Matching Browser Versions"]
    L --> M["Filter and Deduplicate Results"]
    M --> N["Return Browser List"]
    
    O["Browser Data\nSources"] --> L
```

Sources: [index.d.ts:11-15]()

## Browser Data Structure

Browserslist's selection process relies on browser data stored in the `browserslist.data` object, which contains information about browser versions and release dates:

```mermaid
flowchart LR
    A["browserslist.data"] --> B["browserName (e.g., 'chrome')"]
    B --> C["name: String"]
    B --> D["released: String[]"]
    B --> E["versions: String[]"]
    B --> F["releaseDate: Object"]
```

Sources: [index.d.ts:100-111]()

## Selection Mechanisms

### Direct Browser Selection

The simplest form of selection is specifying a browser and version directly (e.g., `ie 10`). Browserslist resolves browser names using aliases and checks if the specified version exists.

```mermaid
flowchart TD
    A["Direct Browser Query\n(e.g., 'ie 10')"] --> B["Parse Browser Name"]
    B --> C["Resolve Browser Aliases"]
    C --> D["Check If Version Exists"]
    D -->|"Version Exists"| E["Return Browser-Version Pair"]
    D -->|"Version Doesn't Exist"| F["Error or Ignore\n(based on options)"]
```

Browserslist supports case-insensitive aliases, so the following queries are equivalent:
```
ie 10
Explorer 10
IE 10
```

If an unknown version is specified, Browserslist will throw an error unless the `ignoreUnknownVersions` option is enabled.

Sources: [test/direct.test.js:7-33]()

### Version Ranges

Version ranges (e.g., `ie 8-10`) select all versions between a start and end version, inclusive:

```
browserslist('ie 8-10')  // Returns ['ie 10', 'ie 9', 'ie 8']
```

Versions are sorted from newest to oldest, and only available versions are included.

Sources: [test/range.test.js:30-46]()

### Last Versions

The `last n versions` query selects the most recent n versions of each browser:

```
browserslist('last 2 versions')  // Selects the last 2 versions of each browser
browserslist('last 2 chrome versions')  // Selects the last 2 versions of Chrome
```

This selection mechanism is case-insensitive and supports pluralization:

```
browserslist('last 1 version')  // Same as 'last 1 versions'
browserslist('Last 01 Version')  // Same as 'last 1 version'
```

Sources: [test/last.test.js:66-118]()

### Last Major Versions

The `last n major versions` query selects the most recent n major versions of each browser:

```
browserslist('last 2 major versions')  // Selects the last 2 major versions of each browser
browserslist('last 2 chrome major versions')  // Selects the last 2 major versions of Chrome
```

This is particularly useful for browsers that have many minor version releases.

Sources: [test/major.test.js:54-95]()

### Feature-based Selection

Feature-based queries (e.g., `supports flexbox`) select browsers that support specific features:

```mermaid
flowchart TD
    A["Feature Query\n(e.g., 'supports flexbox')"] --> B["Load Feature Data"]
    B --> C["Determine Support Level\n(y = full, a = partial, n = none)"]
    C -->|"Query for Full Support"| D["Select Browsers with 'y' Support"]
    C -->|"Query for Partial Support"| E["Select Browsers with 'y' or 'a' Support"]
    D & E --> F["Return Matched Browsers"]
```

You can also specify the level of support:
- `supports feature`: Selects browsers with full or partial support
- `fully supports feature`: Selects only browsers with full support
- `partially supports feature`: Selects browsers with full or partial support (same as `supports feature`)

Sources: [test/feature.test.js:37-161]()

### Node.js Version Selection

Node.js versions can be selected with various syntaxes:

```
browserslist('node 10')  // Selects Node.js 10.x.x (latest patch)
browserslist('node 10.5')  // Selects Node.js 10.5.x (latest patch)
browserslist('node 10.5.0')  // Selects exact Node.js version
```

Special Node.js queries include:
- `maintained node versions`: Currently maintained Node.js releases
- `current node`: The currently running Node.js version
- `node >= 10`: All Node.js versions 10.0.0 and later
- `node < 10`: All Node.js versions before 10.0.0
- `node 4-6`: All Node.js versions between 4.0.0 and 6.x.x

Sources: [test/node.test.js:9-326]()

### Firefox ESR

The `Firefox ESR` query selects the current Firefox Extended Support Release version:

```
browserslist('Firefox ESR')  // Selects the current Firefox ESR version
```

This query is case-insensitive and supports aliases like `ff esr` and `fx esr`.

Sources: [test/esr.test.js:7-21]()

### Electron Version Mapping

Electron versions are mapped to their equivalent Chrome versions:

```
browserslist('electron 1.1')  // Returns ['chrome 50']
browserslist('electron 4.0.4')  // Returns ['chrome 69']
```

You can also use ranges and comparison operators:

```
browserslist('electron 0.36-1.2')  // Returns multiple Chrome versions
```

Sources: [test/electron.test.js:7-68]()

## Special Handling and Options

### Mobile to Desktop Aliasing

When the `mobileToDesktop` option is enabled, Browserslist will alias mobile browsers to their desktop counterparts when data for a specific mobile version is not available:

```javascript
// With mobileToDesktop option
browserslist('chromeandroid 53', { mobileToDesktop: true })  // Returns ['and_chr 53']

// Without mobileToDesktop option (default)
browserslist('chromeandroid 53')  // Throws an error: Unknown version 53 of chromeandroid
```

This option is particularly useful for handling missing mobile browser versions in the caniuse database.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `mobileToDesktop` | Boolean | `false` | Alias mobile browsers to desktop when version not found |
| `ignoreUnknownVersions` | Boolean | `false` | Don't throw on unknown browser versions |

Sources: [test/direct.test.js:55-77](), [index.d.ts:25-59]()

### Browser Version Aliases

Some browser versions in the caniuse database have combined version numbers, such as `ios_saf 7.0-7.1`. Browserslist handles these with version aliases:

```javascript
browserslist('ios 7.0')  // Returns ['ios_saf 7.0-7.1']
browserslist('ios 7.1')  // Returns ['ios_saf 7.0-7.1']
```

This allows for more convenient query syntax while accurately mapping to the caniuse data structure.

Sources: [test/direct.test.js:36-44](), [index.d.ts:82-89]()

## Error Handling

When Browserslist encounters invalid queries, it handles errors in different ways depending on the configuration:

1. **Unknown Browser**: Throws an error with message "Unknown browser [name]"
2. **Unknown Version**: Throws an error with message "Unknown version [version] of [browser]"
3. **With ignoreUnknownVersions Option**: Silently skips unknown versions instead of throwing

```javascript
// Error handling examples
browserslist('unknown 10')  // Throws: Unknown browser unknown
browserslist('ie 100')  // Throws: Unknown version 100 of ie
browserslist('ie 100', { ignoreUnknownVersions: true })  // Returns [] (empty array)
```

Sources: [test/direct.test.js:17-34]()

## Result Format

The result of browser selection is always an array of strings in the format `[browser] [version]`, where:
- `[browser]` is the browser identifier (e.g., `chrome`, `ie`, `and_chr`)
- `[version]` is the version number (e.g., `10`, `79`, `7.0-7.1`)

Example result:
```javascript
[
  'chrome 80',
  'chrome 79',
  'firefox 72',
  'firefox 71',
  'ie 11'
]
```

Sources: [index.d.ts:11-15]()

---

# Page: Coverage Calculation

# Coverage Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/and.test.js](test/and.test.js)
- [test/country.test.js](test/country.test.js)
- [test/cover.test.js](test/cover.test.js)
- [test/coverage.test.js](test/coverage.test.js)
- [test/global.test.js](test/global.test.js)
- [test/shareable-stats.test.js](test/shareable-stats.test.js)

</details>



This page documents how Browserslist calculates and uses browser market coverage data. Coverage calculation allows you to determine what percentage of the browser market your selected browsers represent, as well as to select browsers that reach a specific coverage threshold.

For information on how to select browsers based on other criteria such as versions or feature support, see [Browser Selection](#2.2).

## What is Browser Coverage?

Coverage refers to the percentage of the browser market that a set of browsers represents. Browserslist can both:

1. Calculate the coverage for a specific set of browsers
2. Select browsers to achieve a minimum coverage threshold

Coverage data comes from global or regional usage statistics, primarily sourced from Can I Use, but can also be provided through custom statistics.

Sources: [test/coverage.test.js:41-42](), [test/coverage.test.js:78-80]()

## The Coverage API

The primary method for calculating coverage is the `browserslist.coverage()` function. This function accepts a list of browsers and returns the percentage of the browser market they cover.

```mermaid
flowchart TD
    A["browserslist.coverage(browsers, region)"] --> B{"Region specified?"}
    B -->|"Yes"| C["Get usage data for region"]
    B -->|"No"| D["Use global usage data"]
    C --> E["Calculate total usage percentage"]
    D --> E
    E --> F["Return coverage percentage"]
```

**Diagram: Coverage Calculation Function Flow**

Sources: [test/coverage.test.js:41-46](), [test/coverage.test.js:53-59]()

### Basic Usage

```javascript
// Get global coverage for IE 8 and 9
const coverage = browserslist.coverage(['ie 8', 'ie 9']);
// Returns a percentage, e.g., 15.1

// Get coverage in a specific country
const ukCoverage = browserslist.coverage(['ie 9'], 'UK');
// Returns a percentage for UK only, e.g., 4.4
```

The function returns a number representing the percentage (from 0 to 100) of users covered by the specified browsers.

Sources: [test/coverage.test.js:41-46](), [test/coverage.test.js:53-59]()

### Parameters

`browserslist.coverage()` accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| browsers | Array | List of browsers in the format `browsername version` |
| region | String (optional) | Region or country code (e.g., 'US', 'UK', 'RU') |

Sources: [test/coverage.test.js:41-59]()

### Regional Coverage

You can specify a country or region code as the second parameter to get coverage data specific to that region:

```javascript
// Get coverage for IE 9 in the United States
const usCoverage = browserslist.coverage(['ie 9'], 'US');

// Region codes are case-insensitive
const ukCoverage = browserslist.coverage(['ie 9'], 'uk');
```

Browserslist supports both country codes (like 'US', 'UK', 'RU') and continent codes (like 'alt-AS' for Asia).

Sources: [test/coverage.test.js:53-59](), [test/coverage.test.js:78-84]()

## Coverage Queries

In addition to calculating coverage percentages, Browserslist allows you to select browsers based on coverage thresholds using the `cover` query syntax.

```mermaid
flowchart TD
    A["browserslist('cover X% in Y')"] --> B["Parse query"]
    B --> C{"Is region specified?"}
    C -->|"Yes"| D["Get usage data for region"]
    C -->|"No"| E["Use global usage data"]
    D --> F["Sort browsers by popularity"]
    E --> F
    F --> G["Add browsers until\nX% coverage reached"]
    G --> H["Return selected browsers"]
```

**Diagram: Coverage Query Resolution Process**

Sources: [test/cover.test.js:34-70]()

### Basic Coverage Queries

The basic syntax for a coverage query is:

```
cover X%
```

This selects the most popular browsers that together cover at least X% of global usage:

```javascript
// Select browsers that cover at least 90% of global users
browserslist('cover 90%');
```

Sources: [test/cover.test.js:41-48]()

### Regional Coverage Queries

You can also specify a region for coverage-based selection:

```
cover X% in REGION
```

For example:

```javascript
// Select browsers that cover at least 90% of users in the US
browserslist('cover 90% in US');

// Select browsers that cover at least 90% of users in Asia
browserslist('cover 90% in alt-AS');
```

Sources: [test/cover.test.js:50-61]()

### How Coverage Queries Work

When processing a coverage query, Browserslist:

1. Sorts browsers by popularity (most popular first)
2. Adds browsers one by one until the specified coverage threshold is reached
3. Returns the resulting list of browsers

This ensures that you get the most popular browsers for your target market.

Sources: [test/cover.test.js:62-75]()

## Custom Usage Statistics

By default, Browserslist uses global usage statistics from Can I Use. However, you can provide your own custom statistics in several ways.

```mermaid
flowchart TD
    A["Custom Statistics Sources"] --> B["Environmental Variable\nBROWSERSLIST_STATS"]
    A --> C["Directly Provided\nStats Object"]
    A --> D["Shareable Statistics\nbrowserslist-config-*"]
    
    B --> E["JSON File Path"]
    C --> F["JavaScript Object"]
    D --> G["NPM Package"]
    
    E & F & G --> H["browserslist.coverage()\nor cover query"]
```

**Diagram: Custom Statistics Sources**

Sources: [test/coverage.test.js:61-69](), [test/shareable-stats.test.js:34-48]()

### Using Environment Variables

You can set the `BROWSERSLIST_STATS` environment variable to the path of a JSON file containing usage statistics:

```javascript
// Set the environment variable
process.env.BROWSERSLIST_STATS = './path/to/stats.json';

// Now use 'my stats' in your queries or coverage calculations
browserslist.coverage(['ie 8'], 'my stats');
browserslist('> 1% in my stats');
browserslist('cover 90% in my stats');
```

Sources: [test/coverage.test.js:61-69](), [test/cover.test.js:34-36]()

### Direct Usage Data

You can directly provide a usage data object:

```javascript
const customStats = {
  ie: {
    8: 3,
    9: 10
  }
};

// Use custom stats directly
browserslist.coverage(['ie 9'], customStats);
```

The usage data object should map browser names to versions and their usage percentages.

Sources: [test/coverage.test.js:94-97]()

### Shareable Statistics

You can create and use shareable statistics packages:

1. Create an npm package with name `browserslist-config-*`
2. Include a `browserslist-stats.json` file in the package

Then use it in your queries:

```javascript
// Use statistics from the 'browserslist-config-mycompany' package
browserslist('> 5% in browserslist-config-mycompany stats');
browserslist('cover 90% in browserslist-config-mycompany stats');
```

Sources: [test/shareable-stats.test.js:34-48](), [test/shareable-stats.test.js:89-96]()

## Usage Statistics Format

The usage statistics format can be either:

1. A direct mapping of browser versions to usage percentages:

```json
{
  "ie": {
    "8": 3,
    "9": 10
  },
  "chrome": {
    "80": 25,
    "81": 30
  }
}
```

2. Or in the `dataByBrowser` format:

```json
{
  "dataByBrowser": {
    "ie": {
      "8": 3,
      "9": 10
    },
    "chrome": {
      "80": 25,
      "81": 30
    }
  }
}
```

Sources: [test/coverage.test.js:94-97](), [test/shareable-stats.test.js:34-39]()

## Security Considerations

When using shareable statistics packages:

- Package names must have the `browserslist-config-` prefix
- File paths cannot contain `.` or `node_modules`
- Scoped packages (e.g., `@company/browserslist-config`) are supported

These restrictions help prevent path traversal attacks.

Sources: [test/shareable-stats.test.js:114-134]()

## Internal Implementation

Internally, the coverage calculation works by:

1. Getting usage data for the specified region (or global usage)
2. Summing up the usage percentages for each specified browser
3. Returning the total

For `cover` queries, Browserslist:

1. Sorts browsers by popularity (highest first)
2. Adds browsers to the selection one by one
3. Stops when the cumulative usage percentage meets or exceeds the threshold
4. Returns the resulting browser list

Sources: [test/coverage.test.js:41-46](), [test/cover.test.js:62-75]()

## Special Cases and Edge Handling

Browserslist handles several special cases in coverage calculation:

1. Returns 0 for empty browser lists or browsers with no usage data
2. Automatically fixes inconsistent version numbers (e.g., version 0)
3. Supports 'all' versions of a browser (e.g., 'ie all')
4. Ignores null usage values (unreleased browser versions)

Sources: [test/coverage.test.js:45-51](), [test/coverage.test.js:86-92](), [test/shareable-stats.test.js:50-57]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node.js](node.js)
- [test/cache.test.js](test/cache.test.js)
- [test/config.test.js](test/config.test.js)
- [test/release.test.js](test/release.test.js)

</details>



The Browserslist Configuration System is the mechanism that determines which target browsers are selected for front-end tools. This document explains how Browserslist locates, parses, and processes configuration files, environment variables, and other sources that define your target browsers. For information about the query syntax itself, see [Query Engine](#2).

## Overview

Browserslist's configuration system follows a cascading hierarchy to determine which browsers to target. It looks for configuration from multiple sources in a specific order of precedence:

1. Direct query arguments to the `browserslist()` function
2. `BROWSERSLIST` environment variable
3. Configuration files (`.browserslistrc`, `browserslist`, or `browserslist` field in `package.json`)
4. Default queries (`> 0.5%, last 2 versions, Firefox ESR, not dead`)

```mermaid
flowchart TD
    A["Configuration Resolution"] -->|"1. First Try"| B["Direct Query Arguments"]
    A -->|"2. Then Try"| C["BROWSERSLIST Environment Variable"]
    A -->|"3. Then Try"| D["Configuration Files"]
    A -->|"4. Finally Use"| E["Default Queries"]
    
    D -->|"Search In"| F[".browserslistrc"]
    D -->|"Search In"| G["browserslist file"]
    D -->|"Search In"| H["package.json browserslist field"]
    
    I["findConfig()"] -->|"Searches Up Directory Tree"| D
    J["loadConfig()"] -->|"Loads From"| A
```

Sources: [node.js:281-292](), [node.js:376-419]()

## Configuration Files

Browserslist supports three types of configuration files. These files must be properly formatted and can exist at any level in the directory structure.

| File Type | Format | Example |
|-----------|--------|---------|
| `.browserslistrc` | INI-like with sections | `> 1%\nlast 2 versions` |
| `browserslist` | INI-like with sections | `> 1%\nlast 2 versions` |
| `package.json` | JSON with `browserslist` field | `{ "browserslist": ["> 1%", "last 2 versions"] }` |

The system will search for these files by traversing up the directory tree until it finds one. If multiple configuration files exist in the same directory, Browserslist will throw an error to avoid ambiguity.

```mermaid
flowchart TD
    A["findConfigFile()"] -->|"Start From"| B["Current Path"]
    B -->|"Look For"| C[".browserslistrc"]
    B -->|"Look For"| D["browserslist file"]
    B -->|"Look For"| E["package.json"]
    
    F["No Config Found"] -->|"Move Up"| G["Parent Directory"]
    G --> B
    
    C -->|"Found"| H["Return Config File Path"]
    D -->|"Found"| H
    E -->|"Found + Has browserslist field"| H
    
    I["Error Cases"] -->|"Multiple configs in same dir"| J["Throw Error"]
    I -->|"Typo: browserlist vs browserslist"| J
```

Sources: [node.js:376-414](), [test/config.test.js:84-107]()

## Configuration Format and Parsing

Configuration files can be formatted in several ways:

### String Format
A single query string or array of query strings:

```
> 1%
last 2 versions
```

### Environment-Specific Format
Sections in square brackets define environments:

```
> 1%
last 2 versions

[production]
> 0.5%
not dead

[development]
last 1 chrome version
last 1 firefox version
```

The parser handles comments (lines starting with `#`), multiple environments, and trims whitespace:

```mermaid
flowchart TD
    A["parseConfig()"] -->|"Process"| B["Raw Config String"]
    B -->|"1. Remove"| C["Comments (#)"]
    C -->|"2. Split Into"| D["Lines"]
    D -->|"3. Identify"| E["Sections [env]"]
    E -->|"4. Group"| F["Queries By Section"]
    
    F -->|"Default Section"| G["defaults: []"]
    F -->|"Named Sections"| H["production: [], development: [], etc."]
    
    I["Error Cases"] -->|"Duplicate sections"| J["Throw Error"]
```

Sources: [node.js:333-366](), [test/config.test.js:36-75]()

## Environment Selection

Browserslist can use different queries for different environments (e.g., development vs. production). The active environment is determined by:

1. The `env` option in the function call
2. The `BROWSERSLIST_ENV` environment variable
3. The `NODE_ENV` environment variable
4. Defaults to "production" if none specified

```mermaid
flowchart TD
    A["pickEnv()"] -->|"Check Sources"| B["env option in function call"]
    A -->|"Check Sources"| C["BROWSERSLIST_ENV variable"]
    A -->|"Check Sources"| D["NODE_ENV variable"]
    A -->|"Default"| E["production"]
    
    F["Configuration Object"] -->|"Select Section"| G["config[environment]"]
    G -->|"If Not Found"| H["config.defaults"]
    
    I["throwOnMissing: true"] -->|"Environment Not Found"| J["Throw Error"]
```

Sources: [node.js:100-123]()

## Configuration Loading and Resolution Path

The configuration loading system follows these steps to find and load the appropriate configuration:

```mermaid
flowchart TD
    A["loadConfig()"] -->|"Check For"| B["BROWSERSLIST Environment Variable"]
    A -->|"Check For"| C["Explicit config option"]
    A -->|"Check For"| D["config file in path"]
    
    B -->|"Found"| E["Return from Env Var"]
    C -->|"Found"| F["Read and Parse File"]
    D -->|"Search Up Tree"| G["findConfig()"]
    
    G -->|"Find File"| H["findConfigFile()"]
    H -->|"Found"| I["parsePackageOrReadConfig()"]
    
    I -->|"If package.json"| J["parsePackage()"]
    I -->|"If .browserslistrc/browserslist"| K["readConfig()"]
    
    J -->|"Return"| L["Parsed Configuration"]
    K -->|"Return"| L
```

Sources: [node.js:281-292](), [node.js:415-420](), [node.js:125-149]()

## Extending Configurations

Browserslist supports extending configurations from npm packages to enable sharing configurations across projects:

```mermaid
flowchart TD
    A["loadQueries()"] -->|"Check Package Name"| B["Security Validation"]
    B -->|"If dangerousExtend Not Enabled"| C["Check Package Name Format"]
    
    C -->|"Must Start With"| D["browserslist-config-"]
    C -->|"Or Match"| E["@scope/browserslist-config-*"]
    
    A -->|"Load From"| F["require(name)"]
    F -->|"Check Format"| G["Array or Object"]
    
    G -->|"If Object"| H["pickEnv()"]
    G -->|"If Array"| I["Return Queries"]
    
    J["Error Cases"] -->|"Invalid Format"| K["Throw Error"]
    J -->|"Security Concerns"| K
```

Sources: [node.js:20-37](), [node.js:227-246]()

## Configuration Caching

For performance, Browserslist caches:
1. Parsed configuration objects
2. Configuration file paths
3. Results of directory tree searches

This caching can be disabled by setting the `BROWSERSLIST_DISABLE_CACHE` environment variable.

```mermaid
flowchart TD
    A["Cache System"] -->|"Stores"| B["configPathCache"]
    A -->|"Stores"| C["parseConfigCache"]
    A -->|"Stores"| D["statCache"]
    
    E["findConfig()"] -->|"Uses"| B
    F["parsePackageOrReadConfig()"] -->|"Uses"| C
    G["getStat()"] -->|"Uses"| D
    
    H["clearCaches()"] -->|"Reset"| A
    
    I["BROWSERSLIST_DISABLE_CACHE=1"] -->|"Bypass"| A
```

Sources: [node.js:15-18](), [node.js:422-428](), [test/cache.test.js:26-50]()

## Special Environment Variables

Several environment variables affect how the configuration system behaves:

| Environment Variable | Purpose |
|----------------------|---------|
| `BROWSERSLIST` | Direct specification of queries |
| `BROWSERSLIST_CONFIG` | Path to custom config file |
| `BROWSERSLIST_ENV` | Specify environment to use |
| `BROWSERSLIST_ROOT_PATH` | Limit directory traversal to this path |
| `BROWSERSLIST_DISABLE_CACHE` | Disable configuration caching |
| `BROWSERSLIST_DANGEROUS_EXTEND` | Allow unsafe config extensions |
| `BROWSERSLIST_IGNORE_OLD_DATA` | Suppress warnings about outdated data |

Sources: [node.js:79-85](), [node.js:282-284](), [node.js:71-75](), [test/release.test.js:132-139]()

## Configuration System Flow

The following diagram illustrates the complete flow of the configuration system, from query request to resolved browser list:

```mermaid
flowchart TD
    A["browserslist() Function"] -->|"Resolve Config"| B["loadConfig()"]
    
    B -->|"Try"| C["Direct Queries"]
    B -->|"Try"| D["BROWSERSLIST Environment Variable"]
    B -->|"Try"| E["findConfig()"]
    B -->|"Default"| F["Default Queries"]
    
    E -->|"Search Up"| G["findConfigFile()"]
    G -->|"Found"| H["parsePackageOrReadConfig()"]
    
    H -->|"Parse"| I["parseConfig() or parsePackage()"]
    I -->|"Process"| J["pickEnv()"]
    
    J -->|"Select Environment"| K["environment's queries"]
    K -->|"or"| L["default queries"]
    
    M["Query Parser & Browser Selection"] -->|"Process"| N["Final Browser List"]
```

Sources: [node.js:281-292](), [node.js:415-420](), [node.js:100-123]()

## Common Configuration Issues

The configuration system includes several safeguards to prevent common issues:

1. Multiple configuration files in the same directory
2. Typos in the configuration field name
3. Invalid configuration formats
4. Missing environments when `throwOnMissing` is true
5. Insecure configuration extensions

When these issues are detected, Browserslist throws descriptive errors to help users correct their configurations.

Sources: [node.js:20-37](), [node.js:114-120](), [node.js:88-98]()

## Outdated Data Warning System

As part of the configuration system, Browserslist checks the age of its browser data and warns users if it's older than 6 months. This ensures that users are working with up-to-date browser information.

```mermaid
flowchart TD
    A["oldDataWarning()"] -->|"Check"| B["Browser Data Age"]
    B -->|"If > 6 months"| C["Display Warning"]
    C -->|"Suggest"| D["npx update-browserslist-db@latest"]
    
    E["BROWSERSLIST_IGNORE_OLD_DATA=1"] -->|"Bypass"| A
    
    F["dataTimeChecked Flag"] -->|"Ensures Warning Shown Only Once"| A
```

Sources: [node.js:431-450](), [test/release.test.js:104-148]()

---

# Page: Configuration Sources

# Configuration Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [node.js](node.js)
- [test/cache.test.js](test/cache.test.js)
- [test/config.test.js](test/config.test.js)
- [test/main.test.js](test/main.test.js)
- [test/release.test.js](test/release.test.js)

</details>



This document describes the various ways to configure Browserslist, how configuration sources are prioritized, and how they're located in your project. Browserslist offers several different methods to specify which browsers your project targets, making it adaptable to different workflow requirements.

For information about how to write queries that define target browsers, see [Query Syntax](#2.1). For details on environment-specific configuration, see [Environments](#3.2).

## Configuration Priority

Browserslist follows a specific hierarchy when determining which configuration to use. It checks for configuration sources in the following order:

```mermaid
flowchart TD
    A["browserslist() Function"] -->|"1. Check"| B["Explicit Queries"]
    A -->|"2. Check"| C["BROWSERSLIST Environment Variable"]
    A -->|"3. Check"| D["Explicit Config File"]
    A -->|"4. Check"| E["Project Config Files"]
    A -->|"5. Use"| F["Default Queries"]
    
    D -->|"From"| D1["--config option or BROWSERSLIST_CONFIG env var"]
    
    E -->|"Search in"| E1[".browserslistrc"]
    E -->|"Search in"| E2["browserslist file"]
    E -->|"Search in"| E3["package.json"]
    
    E1 -->|"Goes up"| G["Directory Tree"]
    E2 -->|"Goes up"| G
    E3 -->|"Goes up"| G
```

Sources:
[node.js:165-291](). The `loadConfig` function demonstrates this priority hierarchy.
[node.js:416-420](). The `findConfig` function searches for configuration files.

## Configuration Sources in Detail

### Direct Queries

The simplest way to use Browserslist is by directly providing queries:

```javascript
// Direct query as a string
browserslist('last 2 versions, not dead')

// Direct query as an array
browserslist(['last 2 versions', 'not dead'])
```

Sources:
[test/main.test.js:27-33]()

### Environment Variable

You can set the `BROWSERSLIST` environment variable to specify browsers:

```bash
BROWSERSLIST="last 2 versions, not dead" npm run build
```

Sources:
[node.js:282-284](). The `loadConfig` function checks for the `BROWSERSLIST` environment variable.
[test/main.test.js:53-56]()

### Configuration Files

Browserslist supports three types of configuration files:

1. `.browserslistrc` - A dedicated configuration file
2. `browserslist` - A dedicated configuration file without an extension
3. `package.json` - Using the `"browserslist"` field in your project's package.json

The system will search for these files starting from the current directory and moving up the directory tree until it finds one.

```mermaid
flowchart TD
    A["findConfig()"] --> B["findConfigFile()"]
    B --> C["eachParent()"]
    
    C -->|"For each parent directory"| D{"Check for config files"}
    
    D -->|"Check"| E[".browserslistrc"]
    D -->|"Check"| F["browserslist"]
    D -->|"Check"| G["package.json with browserslist field"]
    
    D -->|"Error if multiple exist"| H["Error: directory contains multiple config files"]
    
    E & F & G -->|"First found"| I["Return config file path"]
    
    I --> J["parseConfig() or parsePackage()"]
    J --> K["Return parsed configuration"]
```

Sources:
[node.js:376-413](). The `findConfigFile` function searches for configuration files.
[node.js:415-420](). The `findConfig` function reads and parses configuration.
[test/config.test.js:85-107]()

### Explicit Config Path

You can explicitly specify a configuration file path:

```javascript
// Via API
browserslist(null, { config: './path/to/browserslist-config' })

// Via environment variable
process.env.BROWSERSLIST_CONFIG = './path/to/browserslist-config'
```

Sources:
[node.js:284-286](). The `loadConfig` function can use an explicit config path.
[test/main.test.js:62-80]()

## Configuration File Formats

### .browserslistrc and browserslist Files

These files use a simple text format with one query per line:

```
# Comments start with a hash
last 2 versions
> 1%
not dead
```

You can also specify environment-specific configurations using sections:

```
# Default environment
last 2 versions

[production]
> 1%
not ie 11

[development]
last 1 chrome version
last 1 firefox version
```

Sources:
[node.js:333-365](). The `parseConfig` function parses the file format.
[test/config.test.js:36-75]()

### package.json

In `package.json`, you can add a `browserslist` field:

```json
{
  "name": "my-project",
  "browserslist": [
    "last 2 versions",
    "> 1%",
    "not dead"
  ]
}
```

For environment-specific configurations:

```json
{
  "name": "my-project",
  "browserslist": {
    "production": [
      "> 1%",
      "not ie 11"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version"
    ]
  }
}
```

Sources:
[node.js:125-149](). The `parsePackage` function handles package.json configuration.
[test/config.test.js:102-103]()

## Environment Selection

Browserslist supports different browser targets for different environments. By default, it uses `production` environment, but this can be overridden:

```mermaid
flowchart LR
    A["pickEnv() Function"] -->|"1. Check"| B["opts.env Parameter"]
    A -->|"2. Check"| C["BROWSERSLIST_ENV Environment Variable"]
    A -->|"3. Check"| D["NODE_ENV Environment Variable"]
    A -->|"4. Default"| E["'production'"]
    
    F["Environment-specific Config"] --> G["{ production: [...], development: [...] }"]
    
    A -->|"Select section"| F
    A -->|"Return"| H["Selected Queries"]
```

Sources:
[node.js:100-123](). The `pickEnv` function selects the environment.
[test/main.test.js:218-264]()

## Shared Configurations

Browserslist supports extending configurations from npm packages:

```
extends browserslist-config-mycompany
```

These shared configurations must:
- Have names that start with `browserslist-config-` or be scoped packages like `@org/browserslist-config`
- Not include dots in the name (for security)
- Not include `node_modules` in the path

Sources:
[node.js:20-37](). The `checkExtend` function enforces security rules.
[node.js:227-246](). The `loadQueries` function loads shared configurations.

## Configuration Caching

For performance reasons, Browserslist caches configuration file paths and parsed configurations:

```mermaid
flowchart TD
    A["Configuration System"] --> B["configPathCache"]
    A --> C["parseConfigCache"]
    
    B -->|"Cache paths to config files"| D["Quick lookup on subsequent calls"]
    C -->|"Cache parsed configurations"| E["Avoid re-parsing files"]
    
    F["clearCaches()"] -->|"Clears"| B & C
    
    G["BROWSERSLIST_DISABLE_CACHE env var"] -->|"When set"| H["Bypass caching"]
```

Sources:
[node.js:16-18](). Cache variables are defined.
[node.js:152-162](). Caching implementation for parsed configurations.
[node.js:46-77](). The `eachParent` function implements path caching.
[node.js:422-428](). The `clearCaches` function.
[test/cache.test.js:26-50]()

## Error Handling

Browserslist handles several error conditions in configuration:

1. Multiple configuration files in the same directory
2. Invalid configuration format
3. Security constraints for shared configurations

Sources:
[node.js:20-37](). Security checks for shared configurations.
[node.js:88-98](). Format validation in the `check` function.
[node.js:393-413](). Checks for multiple configuration files.
[test/config.test.js:114-133]()

## Configuration Resolution Algorithm

The complete algorithm for resolving Browserslist configuration follows these steps:

1. Check for direct queries passed to the function
2. Check for `BROWSERSLIST` environment variable
3. Check for explicit config path in options or `BROWSERSLIST_CONFIG` environment variable
4. Search for configuration files in the current directory and up the directory tree
5. If no configuration is found, use default queries

The system also respects the `BROWSERSLIST_ROOT_PATH` environment variable, which limits how far up the directory tree to search for configuration files.

Sources:
[node.js:79-86](). The `pathInRoot` function limits directory traversal.
[node.js:280-292](). The `loadConfig` function implements the resolution algorithm.
[test/config.test.js:139-149]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [test/main.test.js](test/main.test.js)

</details>



This page documents Browserslist's environment system, which allows you to define different browser targets for different environments like development, production, or testing. For information about configuration sources in general, see [Configuration Sources](#3.1).

## Purpose and Benefits

Browserslist environments address a common frontend development need: using different browser targets in different contexts. For example, in development, you might want to target only the latest browsers to speed up builds, while in production you'll want to support a wider range of browsers to maximize user reach.

```mermaid
flowchart TD
    A["Development Environment"] --> B["Narrow Browser Support"]
    B --> C["• Latest browsers only
• Faster builds
• Less polyfills"]
    
    D["Production Environment"] --> E["Broader Browser Support"]
    E --> F["• Legacy browsers included
• More polyfills
• Maximum user reach"]
```

Sources: [README.md:487-493]()

## Environment Selection Flow

Browserslist selects the environment to use based on a cascading priority of sources:

```mermaid
flowchart TD
    A["Environment Selection"] --> B{"BROWSERSLIST_ENV defined?"}
    B -->|"Yes"| C["Use BROWSERSLIST_ENV value"]
    B -->|"No"| D{"NODE_ENV defined?"}
    D -->|"Yes"| E["Use NODE_ENV value"]
    D -->|"No"| F["Use 'production' as default"]
    
    C --> G["Find matching environment config"]
    E --> G
    F --> G
    
    G --> H{"Config for environment exists?"}
    H -->|"Yes"| I["Use environment-specific queries"]
    H -->|"No"| J{"throwOnMissing option set?"}
    J -->|"Yes"| K["Throw error"]
    J -->|"No"| L["Use default queries"]
```

Sources: [index.js:402-426](), [test/main.test.js:251-264]()

## Configuration Methods

### In `package.json`

You can define environment-specific configurations in your `package.json` file using nested objects:

```json
{
  "browserslist": {
    "production": [
      "> 1%",
      "not dead"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version"
    ],
    "ssr": [
      "node 12"
    ]
  }
}
```

Sources: [README.md:497-509]()

### In `.browserslistrc`

In a `.browserslistrc` file, use sections with environment names in square brackets:

```ini
[production]
> 1%
not dead

[development]
last 1 chrome version
last 1 firefox version

[ssr]
node 12
```

Sources: [README.md:514-525]()

## Environment Integration with Browserslist System

The environment system integrates with the broader Browserslist architecture as follows:

```mermaid
flowchart TD
    A["browserslist() Function"] --> B["prepareOpts()"]
    B --> C["prepareQueries()"]
    C --> D["loadConfig()"]
    D --> E["findConfig()"]
    
    F["Environment Variables"] -->|"BROWSERSLIST_ENV"| G["Environment Selection"]
    H["NODE_ENV"] -->|"Fallback"| G
    
    G --> I["Config Loader"]
    I --> J["Environment-specific Section"]
    J --> K["Browser Queries"]
    
    L["Context Object"] -->|"env property"| A
    
    K --> M["Query Resolution"]
    M --> N["Final Browser List"]
```

Sources: [index.js:366-386](), [index.js:401-426]()

## Using Environment Variables

There are two primary ways to select the environment at runtime:

### BROWSERSLIST_ENV

This environment variable takes precedence:

```sh
BROWSERSLIST_ENV="development" npx webpack
```

Sources: [README.md:676-680]()

### NODE_ENV

If BROWSERSLIST_ENV is not set, Browserslist will use NODE_ENV:

```sh
NODE_ENV="development" npx webpack
```

Sources: [test/main.test.js:251-254]()

## Environment Selection Logic

The environment selection is processed in the following order:

1. Use environment specified in `opts.env` if provided to the API
2. Use BROWSERSLIST_ENV environment variable if set
3. Use NODE_ENV environment variable if set
4. Fall back to 'production' as the default

When an environment-specific configuration doesn't exist:

- If the `throwOnMissing` option is true, Browserslist throws an error
- Otherwise, it falls back to the default queries

| Option | Description |
|--------|-------------|
| `throwOnMissing` | When true, throws an error if the requested environment is not found |
| `env` | Directly specifies which environment section to use |

Sources: [index.js:409-412](), [test/main.test.js:270-294]()

## Common Environment Patterns

Most projects typically define at least two environments:

1. **Production**: Broader browser support to reach the maximum number of users
   ```
   > 0.5%
   last 2 versions
   Firefox ESR
   not dead
   ```

2. **Development**: Only recent browsers for faster builds
   ```
   last 1 chrome version
   last 1 firefox version
   last 1 safari version
   ```

3. **Test**: Specific browsers that match your testing setup
   ```
   ie 11
   ie 10
   ```

Sources: [test/main.test.js:218-247]()

## Implementation Details

The environment handling is primarily processed in the main `browserslist` function in `index.js`. When the function is called, it processes options to determine which environment to use and then finds the appropriate configuration section.

The key implementation components:

1. `context.env` holds the selected environment name
2. `env.loadConfig` handles loading the correct environment section
3. If no queries are found for the specified environment, it falls back to defaults

Sources: [index.js:401-426]()

## Best Practices

1. **Always define a production environment**: Even if using the default, explicitly defining it makes your intentions clear

2. **Keep development environments minimal**: Target only browsers you actively develop with to speed up build times

3. **Consider a separate test environment**: If you need to test specific browsers that differ from your development setup

4. **Use SSR environments** when targeting Node.js for server-side rendering

5. **Use a staging environment** that matches production for final validation before deployment

Sources: [README.md:497-525]()

## Internal Environment Selection Mechanism

The following shows how Browserslist's internal code selects and processes environment-specific configurations:

```mermaid
flowchart TD
    A["browserslist() function"] --> B["prepareOpts()"]
    B --> C["env option processing"]
    C --> D["prepareQueries()"]
    D --> E["Is queries null?"]
    
    E -->|"Yes"| F["loadConfig()"]
    F --> G["parseConfig()"]
    G --> H["readConfig()"]
    
    H --> I{"environment section exists?"}
    I -->|"Yes"| J["Use environment queries"]
    I -->|"No"| K{"production section exists?"}
    K -->|"Yes"| L["Use production queries"]
    K -->|"No"| M["Use defaults"]
    
    E -->|"No"| N["Use provided queries"]
```

Sources: [index.js:366-386](), [test/main.test.js:218-264]()

The environment system is a powerful feature of Browserslist that allows for flexible browser targeting across different development contexts, making it easier to balance development speed with production browser compatibility.

---

# Page: Shared Configurations

# Shared Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.js](cli.js)
- [test/cli.test.js](test/cli.test.js)
- [test/extends.test.js](test/extends.test.js)

</details>



This document explains how to create and use shared browserslist configurations via npm packages. Shared configurations allow you to package and distribute standard browser targets across multiple projects, enabling consistent browser support across your organization or the community.

For information about local configuration files and methods, see [Configuration Sources](#3.1). For environment-specific configurations, see [Environments](#3.2).

## Overview

Browserslist supports extending configurations from npm packages, allowing for modular and reusable browser targeting. This is particularly useful for organizations that want to maintain consistent browser support across multiple projects.

```mermaid
flowchart TD
    A["Your Project"] -->|"extends"| B["Shared Configuration\n(npm package)"]
    B -->|"exports"| C["Browser Queries"]
    A -->|"may add"| D["Local Overrides"]
    C --> E["Final Browser List"]
    D --> E
```

Sources: [test/extends.test.js:25-29]()

## Using Shared Configurations

To use a shared configuration, add the `extends` keyword followed by the package name to your browserslist configuration.

### Basic Usage

In a `.browserslistrc` file or `package.json`:

```
extends browserslist-config-mycompany
```

This will import and use the browser queries defined in the `browserslist-config-mycompany` npm package.

You can combine shared configurations with your own queries:

```
extends browserslist-config-mycompany
not ie 9
```

This extends the shared configuration but explicitly excludes IE 9.

Sources: [test/extends.test.js:25-29](), [test/extends.test.js:86-89]()

### Package Naming Convention

For security reasons, shared configuration packages must follow a strict naming convention:

1. They must be prefixed with `browserslist-config-`
2. Or be a scoped package (e.g., `@scope/browserslist-config-name`)

```mermaid
flowchart LR
    A["Valid Package Names"]
    A -->|"Standard"| B["browserslist-config-*"]
    A -->|"Scoped"| C["@scope/browserslist-config-*"]
    A -->|"Scoped file-less"| D["@scope/browserslist-config"]
    
    E["Invalid Package Names"]
    E -->|"Missing prefix"| F["my-config"]
    E -->|"Path traversal"| G["browserslist-config-foo/../bar"]
    E -->|"node_modules in path"| H["browserslist-config-foo/node_modules/x"]
```

Sources: [test/extends.test.js:99-103](), [test/extends.test.js:106-118]()

### Using Specific Files in Packages

You can extend configurations from specific files within a package:

```
extends browserslist-config-mycompany/legacy
```

This would use the configuration defined in the `legacy.js` file of the package.

Sources: [test/extends.test.js:31-35](), [test/extends.test.js:64-68]()

### Using Scoped Packages

Scoped packages are also supported:

```
extends @company/browserslist-config
extends @company/browserslist-config-custom
extends @company/browserslist-config-custom/legacy
```

Sources: [test/extends.test.js:52-56](), [test/extends.test.js:58-62](), [test/extends.test.js:64-74]()

## Creating Shared Configurations

To create a shareable configuration, create a npm package that exports an array of browserslist queries.

### Basic Structure

Your package should have an `index.js` file that exports the configuration:

```javascript
// For browserslist-config-mycompany
module.exports = [
  '>= 1%',
  'last 2 versions',
  'not dead',
  'Chrome >= 60',
  'Firefox >= 60',
  'not IE 11'
];
```

Sources: [test/extends.test.js:11-17]()

### Supporting Environments

You can export an object with environment-specific configurations:

```javascript
module.exports = {
  production: [
    '>= 1%',
    'not dead'
  ],
  development: [
    'last 1 chrome version',
    'last 1 firefox version'
  ],
  // The 'defaults' key is used when no environment is specified
  defaults: [
    '> 0.5%',
    'not IE 11'
  ]
};
```

When a user extends your configuration, browserslist will:
1. Try to use the configuration for their current environment
2. Fall back to the `defaults` configuration if available
3. Return an empty list if neither matches

Sources: [test/extends.test.js:120-143]()

## Advanced Features

### Recursive Configuration Extending

Shared configurations can themselves extend other shared configurations, allowing for composition of browser targets:

```javascript
// browserslist-config-base
module.exports = ['> 1%', 'not IE 11'];

// browserslist-config-extended
module.exports = [
  'extends browserslist-config-base',
  'Firefox ESR'
];
```

This creates a hierarchy of configurations that can be useful for building upon base requirements.

```mermaid
flowchart TD
    A["Your Project"] -->|"extends"| B["browserslist-config-extended"]
    B -->|"extends"| C["browserslist-config-base"]
    B -->|"adds"| D["Firefox ESR"]
    C -->|"provides"| E["> 1%, not IE 11"]
    E --> F["Final Browser List"]
    D --> F
```

Sources: [test/extends.test.js:76-83]()

### Security Restrictions Bypass

By default, browserslist only extends packages with the `browserslist-config-` prefix. For special cases, this restriction can be bypassed:

1. Using the `dangerousExtend` option:
```javascript
browserslist(['extends pkg'], { dangerousExtend: true });
```

2. Setting an environment variable:
```
BROWSERSLIST_DANGEROUS_EXTEND=1
```

This should be used with caution as it reduces security by allowing arbitrary packages to be extended.

Sources: [test/extends.test.js:37-50]()

### Error Handling

Browserslist performs validation on shared configurations and will throw errors in the following cases:

- The extended package doesn't export an array or an object with environment configurations
- The package name doesn't follow the required naming conventions
- The package path contains `.` or `node_modules` segments
- The resolved configuration is null or invalid

```mermaid
flowchart TD
    A["extends browserslist-config-xyz"] --> B{"Valid\nPackage Name?"}
    B -->|"No"| C["Error: needs browserslist-config- prefix"]
    B -->|"Yes"| D{"Contains\nForbidden Path?"}
    D -->|"Yes"| E["Error: . or node_modules not allowed"]
    D -->|"No"| F{"Package\nFound?"}
    F -->|"No"| G["Error: Cannot find module"]
    F -->|"Yes"| H{"Valid\nConfig Format?"}
    H -->|"No"| I["Error: not an array of queries or object"]
    H -->|"Yes"| J["Apply Configuration"]
```

Sources: [test/extends.test.js:91-151]()

## Integration with Browserslist API

When you use the browserslist function and include an `extends` query, the browserslist resolver will:

1. Attempt to resolve the referenced package
2. Validate the package name and path
3. Load the configuration from the package
4. Merge it with any other queries provided
5. Return the final list of browsers

```javascript
const browsers = browserslist([
  'extends browserslist-config-company',
  'not IE 11'
]);
```

Sources: [test/extends.test.js:25-29]()

## Command Line Usage

While the CLI doesn't have specific options for shared configurations, you can use them in your configuration files and then reference those files using the CLI:

```bash
npx browserslist --config="path/to/config/with/extends"
```

Sources: [cli.js:11-23]()

---

# Page: CLI

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cli.js](cli.js)
- [package.json](package.json)
- [test/cli.test.js](test/cli.test.js)
- [test/extends.test.js](test/extends.test.js)

</details>



The Browserslist Command Line Interface (CLI) provides direct access to Browserslist functionality from the terminal. This page documents the CLI capabilities, usage patterns, and output formats for interacting with Browserslist via the command line.

For information about using Browserslist programmatically in your applications, see the [API Reference](#5).

## Overview

The Browserslist CLI allows you to:

- List browsers that match specific queries
- Check browser market coverage statistics
- Use various configuration sources
- Output results in different formats including JSON

Sources: [cli.js:1-156](), [package.json:42-45]()

```mermaid
flowchart TD
    A["User Terminal"] -->|"npx browserslist [options] [query]"| B["CLI (cli.js)"]
    B --> C["Parse Arguments"]
    C --> D["Process Command"]
    
    D -->|"Default Mode"| E["List Browsers"]
    D -->|"--coverage"| F["Show Market Coverage"]
    D -->|"--json"| G["Output JSON"]
    D -->|"--help/--version"| H["Show Help/Version"]
    
    I["Configuration Sources"] -->|"Use"| D
    J["Browserslist Core"] <-->|"Query Processing"| D
    
    subgraph "Configuration Sources"
        I1[".browserslistrc"]
        I2["package.json"]
        I3["BROWSERSLIST env var"]
        I4["Config specified by --config"]
    end
```

## Installation

The CLI is included when you install the browserslist package:

```
npm install -g browserslist
```

You can also use it without installation via `npx`:

```
npx browserslist "last 2 versions"
```

Sources: [package.json:1-45]()

## Basic Usage

### Listing Browsers

When executed with a query, the CLI returns a list of browsers that match the query:

```
npx browserslist "last 2 versions"
```

This will output a list of browsers, one per line.

Without any query, it uses your project's configuration file or the default query.

Sources: [cli.js:104-109]()

### Command Line Options

The CLI supports the following options:

| Option | Alias | Description |
|--------|-------|-------------|
| `--help` | `-h` | Show help information |
| `--version` | `-v` | Show version information |
| `--config=<path>` | `-b` | Use the specified config file |
| `--env=<environment>` | `-e` | Use the specified environment section from config |
| `--stats=<path>` | `-s` | Use custom usage statistics from the specified file |
| `--coverage[=<area>]` | `-c` | Show coverage information for specified regions |
| `--json` | | Output the result as JSON |
| `--mobile-to-desktop` | | Convert mobile versions to desktop versions |
| `--ignore-unknown-versions` | | Ignore unknown versions |

Sources: [cli.js:11-23](), [cli.js:51-92]()

```mermaid
flowchart LR
    A["CLI Arguments"] --> B["browserslist()"]
    
    C["Query Analysis"] --> B
    
    subgraph "Options"
        D1["--config"]
        D2["--env"]
        D3["--stats"]
        D4["--mobile-to-desktop"]
        D5["--ignore-unknown-versions"]
    end
    
    subgraph "Output Modes"
        E1["Browser List (default)"]
        E2["Coverage (--coverage)"]
        E3["JSON (--json)"]
    end
    
    D1 & D2 & D3 & D4 & D5 --> C
    B --> E1 & E2 & E3
```

## Configuration Options

### Using Config Files

The CLI can read configuration from various sources:

```
npx browserslist --config=./path/to/browserslist
```

If `--config` is not specified, it looks for configuration in the current directory and parent directories in the following order:
1. `.browserslistrc` file
2. `browserslist` field in `package.json`

Sources: [cli.js:68-69]()

### Environment-Specific Configuration

You can target specific environments defined in your configuration file:

```
npx browserslist --env="production"
```

This will use the production environment section from your configuration.

Sources: [cli.js:70-71]()

### Custom Usage Statistics

You can provide custom usage statistics file:

```
npx browserslist --stats=./path/to/stats.json
```

This allows using custom browser usage data for market share queries like `> 1% in my stats`.

Sources: [cli.js:72-73]()

## Coverage Information

The CLI can show the market coverage for the selected browsers:

```
npx browserslist --coverage "last 2 versions"
```

This shows the global market share covered by the specified browsers.

You can also check coverage for specific regions:

```
npx browserslist --coverage=US "last 2 versions"
```

Multiple regions can be specified with comma separation:

```
npx browserslist --coverage=US,RU,global "last 2 versions"
```

Sources: [cli.js:74-80](), [cli.js:110-143]()

## JSON Output

You can get the output in JSON format:

```
npx browserslist --json "last 2 versions"
```

When combined with `--coverage`, the JSON output includes both the browsers and coverage information:

```
npx browserslist --json --coverage=US "last 2 versions"
```

Example output:
```json
{
  "browsers": [
    "chrome 80",
    "firefox 74"
  ],
  "coverage": {
    "US": 85.45
  }
}
```

Sources: [cli.js:81-82](), [cli.js:146-155]()

## Special Features

### Mobile to Desktop

Convert mobile browser versions to their desktop equivalents:

```
npx browserslist --mobile-to-desktop "last 2 versions"
```

This is useful when tools don't have mobile-specific logic but you want to target mobile browsers.

Sources: [cli.js:83-85]()

### Ignore Unknown Versions

Suppress errors about unknown browser versions:

```
npx browserslist --ignore-unknown-versions "last 2 versions"
```

Sources: [cli.js:86-88]()

## Error Handling

The CLI provides clear error messages for various issues:

- Unknown browser queries
- Config file read errors
- Invalid configuration formats

Error messages include the prefix "browserslist:" to make them easily identifiable.

Sources: [cli.js:31-34](), [cli.js:95-103]()

## Examples

Here are some practical examples of using the CLI:

1. **List browsers matching default query in your project**
   ```
   npx browserslist
   ```

2. **List browsers for a specific query**
   ```
   npx browserslist "> 1%, last 2 versions"
   ```

3. **Show coverage in the US market**
   ```
   npx browserslist --coverage=US "ie 11"
   ```

4. **Use production environment from config**
   ```
   npx browserslist --env="production"
   ```

5. **Get JSON output with coverage**
   ```
   npx browserslist --json --coverage "last 2 versions"
   ```

Sources: [test/cli.test.js:64-179]()

## Legacy Features

### Update DB Command (Deprecated)

The `--update-db` command is deprecated:

```
npx browserslist --update-db
```

Instead, you should use:

```
npx update-browserslist-db@latest
```

This command updates the caniuse-lite database that powers Browserslist's data.

Sources: [cli.js:40-49](), [CHANGELOG.md:46-47]()

## Implementation Details

The CLI implementation follows a simple pattern:

1. Parse command line arguments
2. Determine the requested mode (browsers, coverage, or JSON)
3. Execute the browserslist function with provided queries and options
4. Process and format the results according to the mode
5. Output the results to stdout

The CLI seamlessly integrates with the core browserslist functionality, providing a user-friendly interface to the browserslist API.

Sources: [cli.js:1-156]()

---

# Page: CLI Commands and Options

# CLI Commands and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.js](cli.js)
- [test/cli.test.js](test/cli.test.js)
- [test/extends.test.js](test/extends.test.js)

</details>



This page documents the Command Line Interface (CLI) for Browserslist, detailing all available commands and options with examples. The CLI allows you to execute Browserslist queries directly from the terminal, check browser coverage statistics, and view results in different formats. For information about programmatic usage through the JavaScript API, see [API Reference](#5).

## Overview

The Browserslist CLI provides a convenient way to query supported browsers from the command line. It's commonly used for:

- Checking which browsers are selected by specific queries
- Calculating market coverage of selected browsers
- Testing configuration files
- Generating browser lists for integration with other tools

## Basic Syntax

```
npx browserslist [OPTIONS] [QUERIES]
```

Sources: [cli.js:11-23]()

## CLI Commands and Options Diagram

```mermaid
flowchart TD
    A["CLI Entry Point"] --> B{"Command Type"}
    
    B -->|"--help, -h"| C["Show Help"]
    B -->|"--version, -v"| D["Show Version"]
    B -->|"--update-db"| E["Update Database (Deprecated)"]
    B -->|"Queries/Options"| F["Process Queries"]
    
    F --> G{"Output Mode"}
    
    G -->|"Default"| H["List Browsers"]
    G -->|"--coverage"| I["Show Coverage"]
    G -->|"--json"| J["JSON Output"]
    
    F --> K{"Options"}
    
    K -->|"--config, -b"| L["Custom Config Path"]
    K -->|"--env, -e"| M["Environment Name"]
    K -->|"--stats, -s"| N["Custom Stats File"]
    K -->|"--mobile-to-desktop"| O["Mobile to Desktop"]
    K -->|"--ignore-unknown-versions"| P["Ignore Unknown Versions"]
```

Sources: [cli.js:25-92](), [cli.js:104-155]()

## Available Commands and Options

| Option | Alias | Description |
|--------|-------|-------------|
| `--help` | `-h` | Display help information |
| `--version` | `-v` | Show Browserslist version |
| `--config=PATH` | `-b` | Use custom config file instead of automatic detection |
| `--env=NAME` | `-e` | Use specified environment from config |
| `--stats=PATH` | `-s` | Use custom usage statistics file |
| `--coverage` | `-c` | Show browser coverage statistics |
| `--coverage=REGION` | | Show coverage for specific region(s) |
| `--json` | | Output results in JSON format |
| `--mobile-to-desktop` | | Convert mobile browser queries to desktop ones |
| `--ignore-unknown-versions` | | Ignore unknown browser versions |

Sources: [cli.js:11-23](), [cli.js:52-92]()

## Command Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (cli.js)"
    participant Core as "Browserslist Core"
    participant Output as "Output Formatter"
    
    User->>CLI: Run command with options
    CLI->>CLI: Parse arguments
    CLI->>Core: Call browserslist(query, opts)
    Core->>CLI: Return browser list
    
    alt Coverage Mode
        CLI->>Core: Call browserslist.coverage()
        Core->>CLI: Return coverage data
        CLI->>Output: Format coverage results
    else JSON Mode
        CLI->>Output: Format as JSON
    else Browser List Mode
        CLI->>Output: Format as plain text
    end
    
    Output->>User: Display results
```

Sources: [cli.js:93-155]()

## Usage Examples

### Basic Usage

To list browsers based on a query:

```
npx browserslist "last 2 versions"
```

This will output a list of browsers matching the query "last 2 versions".

### Using Configuration Files

To use a specific configuration file:

```
npx browserslist --config="path/to/browserlist/file"
```

### Displaying Coverage Statistics

To show global market coverage for selected browsers:

```
npx browserslist --coverage "last 2 versions"
```

To show coverage for specific regions:

```
npx browserslist --coverage=US,RU,global "last 2 versions"
```

### Using Specific Environment

To use a specific environment defined in your configuration:

```
npx browserslist --env="production"
```

### JSON Output

To get results in JSON format:

```
npx browserslist --json "last 2 versions"
```

Sources: [cli.js:11-23](), [test/cli.test.js:64-179]()

## Output Formats

### Browser List Format

By default, the CLI outputs a simple list of browsers, one per line:

```
chrome 80
firefox 74
safari 13
```

### Coverage Format

When using the `--coverage` option, the output shows the percentage of users covered:

```
These browsers account for 85.12% of all users globally
```

If multiple regions are specified, the output will show coverage for each region:

```
These browsers account for 88.53% of all users in the US
                           92.35% of all users in the RU
                           85.12% of all users globally
```

### JSON Format

When using the `--json` option, the output is formatted as JSON:

```json
{
  "browsers": [
    "chrome 80",
    "firefox 74",
    "safari 13"
  ],
  "coverage": {
    "global": 85.12
  }
}
```

Sources: [cli.js:104-155](), [test/cli.test.js:155-179]()

## Error Handling

The Browserslist CLI provides helpful error messages in case of issues:

- Unknown arguments: `browserslist: Unknown arguments --unknown` 
- Unknown browser query: `browserslist: Unknown browser query 'unknow'`
- Config file errors: `browserslist: Can't read ./unknown_path config`

Sources: [cli.js:31-34](), [cli.js:90-102](), [test/cli.test.js:75-117]()

## Integration with Extended Configurations

The CLI supports the `extends` keyword for sharing configurations between projects. When using the CLI, it will respect extended configurations referenced in your Browserslist configuration files.

```
# .browserslistrc
extends browserslist-config-mycompany
```

When running the CLI, it will automatically load the extended configuration.

Sources: [test/extends.test.js:25-29](), [test/extends.test.js:81-89]()

## CLI Architecture

```mermaid
graph TD
    A["CLI Entry (cli.js)"] -->|"Imports"| B["browserslist Core Module"]
    A -->|"Reads"| C["package.json"]
    
    D["User CLI Input"] -->|"Arguments"| A
    
    A -->|"Processes Arguments"| E["Query Processing"]
    A -->|"Calls"| F["browserslist() Function"]
    F -->|"Returns"| G["Browser List"]
    
    A -->|"Optional Call"| H["browserslist.coverage()"]
    H -->|"Returns"| I["Coverage Data"]
    
    A -->|"Formats"| J["Output Results"]
    J -->|"Displays"| K["Console Output"]
    
    subgraph "CLI Options Processing"
        E -->|"--config"| L["Custom Config Path"]
        E -->|"--env"| M["Environment Setting"]
        E -->|"--stats"| N["Custom Stats"]
        E -->|"--coverage"| O["Coverage Calculation"]
        E -->|"--json"| P["JSON Output Format"]
    end
```

Sources: [cli.js:3-7](), [cli.js:25-92](), [cli.js:93-155]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [browser.js](browser.js)
- [index.d.ts](index.d.ts)
- [index.js](index.js)
- [test/feature.test.js](test/feature.test.js)

</details>



This page documents the JavaScript API for using Browserslist programmatically. It covers the main functions, options, and data structures available to developers who need to integrate Browserslist into their own tools. For information about query syntax and configuration files, see [Query Engine](#2) and [Configuration System](#3).

## Overview of the API

Browserslist provides a JavaScript API that allows developers to:
- Query for supported browsers based on various criteria
- Calculate browser market coverage
- Access and parse configuration files
- Work with browser usage statistics
- Manage caching for performance optimization

```mermaid
flowchart TD
    A["Main Function: browserslist()"] --> B["Query Resolution"]
    A --> C["Configuration Loading"]
    A --> D["Browser Data"]
    
    B --> E["browserslist.parse()"]
    C --> F["browserslist.loadConfig()"]
    C --> G["browserslist.findConfig()"]
    D --> H["browserslist.coverage()"]
    
    I["Cache Management"] --> J["browserslist.clearCaches()"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [index.js:400-449](), [index.d.ts:12-15]()

## Core Function

The main entry point to Browserslist is the `browserslist()` function. It accepts query strings or arrays and returns a list of browsers that match those queries.

```mermaid
flowchart TD
    A["browserslist(queries, opts)"] --> B{"queries provided?"}
    B -- "Yes" --> C["Parse queries"]
    B -- "No" --> D["Find config file"]
    D --> E{"Config found?"}
    E -- "Yes" --> C
    E -- "No" --> F["Use defaults"]
    F --> C
    C --> G["Resolve queries to browsers"]
    G --> H["Process and sort results"]
    H --> I["Return browser list"]
    
    subgraph "Query Resolution"
    C
    G
    end
    
    subgraph "Configuration Loading"
    D
    E
    F
    end
    
    subgraph "Result Processing"
    H
    I
    end
```

Sources: [index.js:400-449](), [index.d.ts:12-15]()

### Function Signature

```typescript
function browserslist(
  queries?: string | readonly string[] | null,
  opts?: browserslist.Options
): string[]
```

The function takes two parameters:
- `queries` - Browser queries as a string or array of strings
- `opts` - Options object (see below)

If `queries` is not provided, Browserslist will search for configuration in the following order:
1. `.browserslistrc` file in current or parent directories
2. `browserslist` key in `package.json`
3. `browserslist` file in current or parent directories
4. `BROWSERSLIST` environment variable
5. Default query (`> 0.5%, last 2 versions, Firefox ESR, not dead`)

Sources: [index.js:400-449](), [README.md:183-192]()

### Examples

```javascript
// Using a string query
const browsers = browserslist('> 1%, not dead');
// => ['chrome 90', 'chrome 89', 'edge 90', ...]

// Using an array of queries
const browsers = browserslist(['> 1%', 'not dead']);
// => ['chrome 90', 'chrome 89', 'edge 90', ...]

// Using default config from .browserslistrc or package.json
const browsers = browserslist();
```

Sources: [index.js:400-449](), [README.md:568-583]()

## Options

The `opts` parameter accepts the following properties:

| Option | Type | Description |
|--------|------|-------------|
| `path` | `string \| false` | Path to processed file. Used to find config files. Default is `.` |
| `env` | `string` | Environment to use from config (e.g., 'production', 'development'). Default is `production` |
| `stats` | `object \| string` | Custom usage statistics for `> 1% in my stats` query |
| `config` | `string` | Path to config file if you want to set it manually |
| `ignoreUnknownVersions` | `boolean` | Do not throw on unknown version in direct query. Default is `false` |
| `throwOnMissing` | `boolean` | Throw an error if env is not found. Default is `false` |
| `dangerousExtend` | `boolean` | Disable security checks for `extend` query. Default is `false` |
| `mobileToDesktop` | `boolean` | Use desktop browsers if Can I Use doesn't have data about this mobile version. Default is `false` |

Sources: [index.js:366-374](), [index.d.ts:25-60](), [README.md:590-606]()

## Query Parsing

The `browserslist.parse()` function allows you to parse queries into an AST without resolving them to actual browsers.

```javascript
const browserslist = require('browserslist');

// Parse a query string into an AST
const ast = browserslist.parse('> 1%, not dead');
// => [{ type: 'popularity', ..., not: false }, { type: 'dead', ..., not: true }]
```

This function is useful for tools that need to analyze or transform queries without executing them.

### Function Signature

```typescript
function parse(
  queries?: string | readonly string[] | null,
  opts?: browserslist.Options
): Query[]
```

Where `Query` is an object with properties like `type`, `query`, `not`, and `compose`.

Sources: [index.js:461-466](), [index.d.ts:164-167]()

## Coverage Calculation

The `browserslist.coverage()` function calculates the total market coverage for a list of browsers.

```mermaid
flowchart TD
    A["browserslist.coverage(browsers, stats)"] --> B{"stats provided?"}
    B -- "Yes" --> C{"'my stats'?"}
    B -- "No" --> D["Use global statistics"]
    C -- "Yes" --> E["Use custom statistics"]
    C -- "No" --> F{"Country code?"}
    F -- "Yes" --> G["Use country statistics"]
    F -- "No" --> H["Use custom object"]
    D & E & G & H --> I["Calculate total coverage"]
    I --> J["Return percentage"]
```

Sources: [index.js:515-557](), [index.d.ts:155]()

### Function Signature

```typescript
function coverage(browsers: readonly string[], stats?: StatsOptions): number
```

Where `StatsOptions` can be:
- A string with a country code (e.g., `'US'`, `'global'`)
- The string `'my stats'` to use custom statistics
- A custom statistics object

### Examples

```javascript
// Global market coverage
const browsers = browserslist('> 1%, not dead');
browserslist.coverage(browsers);
// => 92.4

// Coverage in a specific country
browserslist.coverage(browsers, 'US');
// => 95.1

// Coverage based on custom statistics
browserslist.coverage(browsers, 'my stats');
// => 94.2

// Using CLI
// $ browserslist --coverage "> 1%"
// These browsers account for 81.4% of all users globally
```

Sources: [index.js:515-557](), [README.md:614-655]()

## Configuration Management

Browserslist provides several functions to work with configuration files:

```mermaid
classDiagram
    class "browserslist" {
        +function browserslist(queries, opts)
        +parse(queries, opts)
        +coverage(browsers, stats)
        +loadConfig(options)
        +findConfig(path)
        +parseConfig(string)
        +readConfig(file)
        +findConfigFile(path)
        +clearCaches()
    }
    
    class "Configuration Functions" {
        +loadConfig(options)
        +findConfig(path)
        +parseConfig(string)
        +readConfig(file)
        +findConfigFile(path)
    }
    
    "browserslist" --> "Configuration Functions"
```

Sources: [index.js:508-513](), [index.d.ts:178-190]()

### `browserslist.loadConfig(options)`

Returns queries from a Browserslist config.

```typescript
function loadConfig(options: LoadConfigOptions): string[] | undefined
```

Where `LoadConfigOptions` has the following properties:
- `config`: Path to config file
- `path`: Path to file to find config relatively to it
- `env`: Environment to use

Sources: [index.js:513](), [index.d.ts:178-190]()

### Additional Configuration Functions

- `browserslist.findConfig(path)`: Finds and loads the nearest config from the specified path
- `browserslist.parseConfig(string)`: Parses config string into an object
- `browserslist.readConfig(file)`: Reads and parses a specific config file
- `browserslist.findConfigFile(path)`: Finds the nearest config file from the specified path

Sources: [index.js:508-512](), [index.d.ts:182-189]()

## Cache Management

Browserslist caches parsed queries and config files for better performance. To clear these caches:

```javascript
browserslist.clearCaches();
```

This is useful when working with dynamic configurations or in test environments.

Sources: [index.js:508](), [README.md:733-747]()

## Browser Data and Properties

Browserslist exposes several data structures that you can access directly:

```mermaid
erDiagram
    "browserslist" ||--o{ "browserslist.data" : "contains"
    "browserslist.data" {
        string name
        array versions
        array released
        object releaseDate
    }
    
    "browserslist" ||--o{ "browserslist.usage" : "tracks"
    "browserslist.usage" {
        object global
        object custom
    }
    
    "browserslist" ||--o{ "browserslist.aliases" : "defines"
    "browserslist.aliases" {
        string alias
        string actualName
    }
    
    "browserslist" ||--o{ "browserslist.defaults" : "provides"
    "browserslist.defaults" {
        array queries
    }
```

Sources: [index.js:468-506](), [index.d.ts:100-136]()

### `browserslist.data`

Contains data about all supported browsers, including versions and release dates. Each browser has this structure:

```javascript
{
  name: 'chrome',
  versions: ['79', '80', '81', '82'],
  released: ['79', '80', '81'],
  releaseDate: { '79': 1573776000, '80': 1580774400, '81': 1587600000 }
}
```

Sources: [index.js:469-474](), [index.d.ts:100-111]()

### `browserslist.usage`

Contains browser usage statistics for global and custom markets:

```javascript
{
  global: { 'chrome 80': 5.76, 'chrome 79': 2.34, ... },
  custom: null  // Will be populated when using custom stats
}
```

Sources: [index.js:471-474](), [index.d.ts:115-123]()

### `browserslist.aliases`

Maps browser aliases to their canonical names:

```javascript
{
  fx: 'firefox',
  ff: 'firefox',
  ios: 'ios_saf',
  explorer: 'ie',
  // ...
}
```

Sources: [index.js:480-493](), [index.d.ts:76-78]()

### `browserslist.defaults`

Default browsers query used when no config is found:

```javascript
['> 0.5%', 'last 2 versions', 'Firefox ESR', 'not dead']
```

Sources: [index.js:477](), [index.d.ts:136]()

## Environment Variables

Browserslist behavior can be influenced by these environment variables:

| Variable | Description |
|----------|-------------|
| `BROWSERSLIST` | Specify browsers query directly |
| `BROWSERSLIST_CONFIG` | Path to config file |
| `BROWSERSLIST_ENV` | Environment to use (e.g., 'production', 'development') |
| `BROWSERSLIST_STATS` | Path to stats file for `> 1% in my stats` query |
| `BROWSERSLIST_DISABLE_CACHE` | Disable caching when set to `1` |
| `BROWSERSLIST_DANGEROUS_EXTEND` | Disable security checks for `extend` query when set to `1` |
| `BROWSERSLIST_ROOT_PATH` | Prevent reading files above this path |

Sources: [README.md:659-706](), [index.d.ts:211-220]()

## Example Usage

Here's a complete example of using the Browserslist API within a tool:

```javascript
const browserslist = require('browserslist');

// Your CSS/JS build tool code
function process(source, opts) {
  const browsers = browserslist(opts.overrideBrowserslist, {
    stats: opts.stats,
    path: opts.file,
    env: opts.env
  });
  
  // Calculate coverage
  const coverage = browserslist.coverage(browsers);
  console.log(`Selected browsers cover ${coverage.toFixed(1)}% of global users`);
  
  // Your code to add features for selected browsers
  // ...
}
```

Sources: [README.md:568-579](), [index.js:400-449]()

## Browser Query Resolution Process

This diagram illustrates how Browserslist resolves queries into browser lists:

```mermaid
flowchart TD
    A["browserslist(queries, opts)"] --> B["parseQueries(queries)"]
    B --> C["resolve(queries, context)"]
    C --> D["For each query node"]
    D --> E["select browsers by query type"]
    E --> F["Filter/combine with previous results"]
    F --> G["Final browser list"]
    
    subgraph "Context Object"
    H["path (optional)"]
    I["customUsage (optional)"]
    J["ignoreUnknownVersions"]
    K["dangerousExtend"]
    L["mobileToDesktop"]
    end
    
    H & I & J & K & L --> C
```

Sources: [index.js:321-363](), [index.js:400-449]()

## Integration with Frontend Tools

Browserslist is designed to be integrated with other frontend tools such as Autoprefixer, Babel, and PostCSS. Here's how integration typically works:

```mermaid
flowchart TD
    A["Frontend Tool (e.g., Autoprefixer)"] --> B["browserslist(queries, opts)"]
    B --> C["Get browser list"]
    C --> D["Tool processes CSS/JS according to browser list"]
    D --> E["Generated output compatible with target browsers"]
    
    F["Config Sources"] --> B
    F --> G[".browserslistrc"]
    F --> H["package.json 'browserslist'"]
    F --> I["BROWSERSLIST env var"]
```

Sources: [README.md:6-17](), [README.md:568-583]()

---

# Page: Integration with Frontend Tools

# Integration with Frontend Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [index.js](index.js)
- [package.json](package.json)

</details>



This page explains how frontend tools like Autoprefixer, Babel, ESLint, Stylelint, and others integrate with Browserslist to share target browser information. For information about the general Browserslist API, see [API Reference](#5).

## Overview

Browserslist serves as a centralized configuration layer that allows different frontend tools to share the same browser targeting information. This standardization ensures consistent cross-browser compatibility across your entire frontend toolchain.

```mermaid
flowchart TD
    subgraph "Frontend Tools"
        A["Autoprefixer"] 
        B["Babel"]
        C["ESLint"]
        D["Stylelint"]
        E["Other Tools"]
    end

    subgraph "Browserslist"
        F["browserslist()"]
        G["Configuration System"]
        H["Browser Data"]
    end

    A & B & C & D & E -->|"Use"| F
    F -->|"Consults"| G
    F -->|"Reads"| H
    F -->|"Returns browser list"| A & B & C & D & E
```

Sources: [package.json:2-4](), [README.md:6-16]()

## Integration Mechanism

Frontend tools integrate with Browserslist by requiring it as a dependency and calling the `browserslist()` function, which returns an array of browser identifiers like `'chrome 80'` or `'firefox 78'`.

```mermaid
sequenceDiagram
    participant Tool as "Frontend Tool"
    participant BL as "browserslist()"
    participant Config as "Configuration System"
    participant Data as "Browser Data"
    
    Tool->>BL: require('browserslist')
    Tool->>BL: browserslist(queries, options)
    BL->>Config: Look for configuration
    Config-->>BL: Return config
    BL->>Data: Query browser data
    Data-->>BL: Return matching browsers
    BL-->>Tool: Return array of browsers
    Tool->>Tool: Apply transformations based on browsers
```

Sources: [index.js:400-449](), [README.md:567-579]()

## Standard Integration Pattern

Most tools follow this standard pattern for integration:

```javascript
const browserslist = require('browserslist')

function process(source, opts) {
  // Get browsers based on tool-specific options or config
  const browsers = browserslist(opts.overrideBrowserslist, {
    stats: opts.stats,
    path: opts.file,
    env: opts.env
  })
  
  // Apply transformations based on the browsers
  // ...
}
```

Sources: [README.md:569-579]()

## Tool-Specific Integrations

### Autoprefixer

Autoprefixer uses Browserslist to determine which CSS vendor prefixes to add and which to remove:

```mermaid
flowchart LR
    A["CSS Input"] --> B["Autoprefixer"]
    B -->|"browserslist()"| C["Browserslist"]
    C -->|"Returns browsers"| B
    B -->|"Adds/removes prefixes"| D["CSS Output"]
```

### Babel

Babel's `@babel/preset-env` uses Browserslist to determine which JavaScript features need transpilation:

```mermaid
flowchart LR
    A["JavaScript Input"] --> B["Babel"]
    B -->|"browserslist()"| C["Browserslist"]
    C -->|"Returns browsers"| B
    B -->|"Transpiles code"| D["JavaScript Output"]
```

### ESLint (eslint-plugin-compat)

The ESLint plugin `eslint-plugin-compat` uses Browserslist to lint code for browser compatibility issues:

```mermaid
flowchart LR
    A["JavaScript Code"] --> B["eslint-plugin-compat"]
    B -->|"browserslist()"| C["Browserslist"]
    C -->|"Returns browsers"| B
    B -->|"Warns about compatibility issues"| D["Lint Results"]
```

### Stylelint (stylelint-no-unsupported-browser-features)

This Stylelint plugin uses Browserslist to warn about CSS features not supported by target browsers:

```mermaid
flowchart LR
    A["CSS Code"] --> B["stylelint-no-unsupported-browser-features"]
    B -->|"browserslist()"| C["Browserslist"]
    C -->|"Returns browsers"| B
    B -->|"Warns about unsupported features"| D["Lint Results"]
```

Sources: [README.md:8-16](), [README.md:88-144]()

## Configuration Discovery

A key benefit of Browserslist is that tools don't need their own browser target configuration. Instead, they rely on Browserslist to find and load configuration in the following order:

1. `.browserslistrc` file in current or parent directories
2. `browserslist` key in `package.json` in current or parent directories
3. `browserslist` file in current or parent directories
4. `BROWSERSLIST` environment variable
5. Default: `> 0.5%, last 2 versions, Firefox ESR, not dead`

```mermaid
flowchart TD
    subgraph "Frontend Tool"
        A["Tool Code"]
    end

    subgraph "Browserslist"
        B["browserslist()"]
        C["findConfig()"]
        D["parseConfig()"]
        E["loadConfig()"]
    end

    subgraph "Configuration Sources"
        F[".browserslistrc"]
        G["package.json"]
        H["BROWSERSLIST env var"]
        I["Default Query"]
    end

    A -->|"Calls"| B
    B -->|"Calls"| E
    E -->|"Calls"| C
    C -->|"Find"| F
    C -->|"Find"| G
    E -->|"Check"| H
    E -->|"Fallback"| I
    E -->|"Return"| B
    B -->|"Return browsers"| A
```

Sources: [index.js:377-387](), [README.md:183-192]()

## Environment Awareness

Browserslist supports different environments (production, development, etc.), which tools can leverage:

```javascript
// Tool code
const browsers = browserslist(null, { env: 'development' })
```

This allows tools to use different browser targets for different environments (e.g., broader support in production, modern browsers in development).

Sources: [README.md:490-525]()

## Integration Options

When tools call `browserslist()`, they typically pass these options:

| Option | Description |
|--------|-------------|
| `path` | Directory to find configuration files |
| `env` | Environment to use from config (default: `production`) |
| `stats` | Custom usage statistics |
| `config` | Path to custom config file |
| `ignoreUnknownVersions` | Don't throw on unknown browser versions |
| `dangerousExtend` | Disable security checks for `extend` query |
| `mobileToDesktop` | Use desktop browsers if mobile data is missing |

Sources: [README.md:590-606](), [index.js:366-373]()

## Using Browserslist Coverage Information

Tools can also use the `browserslist.coverage()` method to determine the market coverage of selected browsers:

```javascript
const coverage = browserslist.coverage(browsers)
console.log(`These browsers represent ${coverage.toFixed(2)}% of global users`)
```

This is useful for tools that want to warn users about low browser coverage.

Sources: [README.md:614-656](), [index.js:515-557]()

## Best Practices for Tool Integration

1. **Always specify the path option**: This helps Browserslist find the correct configuration files.
   ```javascript
   const browsers = browserslist(null, { path: opts.file || '.' })
   ```

2. **Honor user environments**: Respect the environment specified by users.
   ```javascript
   const browsers = browserslist(null, { 
     env: opts.env || process.env.NODE_ENV || 'production' 
   })
   ```

3. **Provide override options**: Allow users to override Browserslist config directly in your tool.
   ```javascript
   const browsers = browserslist(opts.overrideBrowserslist, options)
   ```

4. **Cache results**: Browserslist has internal caching, but tools might want to cache results as well to avoid repeated calls.

5. **Handle errors gracefully**: Catch and handle Browserslist errors to provide better error messages.

Sources: [README.md:567-579](), [index.js:400-449]()

## Putting It All Together

The following diagram illustrates how Browserslist integrates with the entire frontend toolchain:

```mermaid
flowchart TD
    subgraph "Developer"
        config[".browserslistrc/package.json"]
    end

    subgraph "Browserslist"
        bl["browserslist()"]
        data["Browser Data Sources"]
    end

    subgraph "Frontend Tools"
        autoprefixer["Autoprefixer"]
        babel["Babel"]
        eslint["eslint-plugin-compat"]
        stylelint["stylelint-plugin"]
        webpack["obsolete-webpack-plugin"]
    end

    subgraph "Artifacts"
        css["CSS with prefixes"]
        js["Transpiled JavaScript"]
        warnings["Compatibility warnings"]
        polyfills["Polyfills"]
    end

    config -->|"Configures"| bl
    data -->|"Informs"| bl
    
    bl -->|"Browser targets"| autoprefixer
    bl -->|"Browser targets"| babel
    bl -->|"Browser targets"| eslint
    bl -->|"Browser targets"| stylelint
    bl -->|"Browser targets"| webpack
    
    autoprefixer -->|"Transforms"| css
    babel -->|"Transforms"| js
    eslint -->|"Generates"| warnings
    stylelint -->|"Generates"| warnings
    webpack -->|"Adds"| polyfills
```

Sources: [README.md:6-16](), [README.md:183-192](), [package.json:2-4]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [LICENSE](LICENSE)
- [eslint.config.mjs](eslint.config.mjs)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This guide provides information for developers who want to contribute to the Browserslist project. It covers the development environment setup, coding standards, testing procedures, and release process. For information about using Browserslist in your projects, see [API Reference](#5) or [CLI Commands and Options](#4.1).

## Development Environment Setup

### Prerequisites

To contribute to Browserslist, you need:

- Node.js (multiple versions are tested, from Node.js 8 to the latest)
- pnpm (preferred package manager for the project)
- Git

### Repository Setup

1. Fork the Browserslist repository on GitHub
2. Clone your fork locally
3. Install dependencies:

```bash
pnpm install
```

Sources: [.github/workflows/test.yml:25-26]()

## Code Structure

Browserslist follows a simple and modular architecture to maintain compatibility with older Node.js versions.

```mermaid
flowchart TD
    A["browserslist()"] --> B["Query Processing"]
    A --> C["Configuration"]
    A --> D["Browser Data"]
    
    B --> B1["Query Parser"]
    B --> B2["Version Mapping"]
    
    C --> C1[".browserslistrc"]
    C --> C2["package.json"]
    C --> C3["BROWSERSLIST Env Var"]
    
    D --> D1["caniuse-lite"]
    D --> D2["node-releases"]
    D --> D3["electron-to-chromium"]
```

Sources: [browserslist.js](), [node.js]()

### Project Structure

```mermaid
flowchart LR
    A["browserslist.js"] -->|"Core API"| B["Main Export"]
    C["node.js"] -->|"Node.js Environment"| B
    D["cli.js"] -->|"Command Line Interface"| B
    E["error.js"] -->|"Error Handling"| B
    F["parse.js"] -->|"Query Parsing"| A
```

Sources: [browserslist.js](), [node.js](), [cli.js](), [error.js](), [parse.js]()

## Coding Standards

Browserslist maintains compatibility with older Node.js versions (back to Node.js 8), which influences coding style and standards.

### JavaScript Compatibility

The project avoids modern JavaScript features to ensure compatibility with older environments:

- ES5 syntax is enforced via ESLint
- No ES modules (except in test files)
- No arrow functions in production code
- No destructuring, template literals, etc.

### ESLint Configuration

Browserslist uses a custom ESLint configuration that enforces ES5 compatibility:

```mermaid
flowchart TD
    A["eslint.config.mjs"] --> B["@logux/eslint-config"]
    A --> C["eslint-plugin-es5"]
    
    B -->|"Base Rules"| D["Modern JavaScript Standards"]
    C -->|"ES5 Restrictions"| E["ES5 Compatibility"]
    
    F["Production Code"] -->|"Follows"| E
    G["Test Code"] -->|"Can Use"| D
```

Sources: [eslint.config.mjs:1-18]()

Key ESLint rules:
- ES5 compatibility for production code
- Modern JavaScript allowed in tests
- Relaxed rules for CLI (supports Node.js 12.5.0+)

Sources: [eslint.config.mjs:20-31](), [eslint.config.mjs:33-44](), [eslint.config.mjs:46-59]()

## Testing

Browserslist uses a comprehensive testing approach to ensure compatibility across multiple Node.js versions.

### Running Tests

```bash
# Run all tests
pnpm test

# Run only unit tests
pnpm unit
```

### Test Suite Structure

```mermaid
flowchart TD
    A["Test Suite"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    
    B --> B1["Browser Selection Tests"]
    B --> B2["Configuration Tests"]
    B --> B3["Query Parsing Tests"]
    
    C --> C1["CLI Tests"]
    C --> C2["Node.js API Tests"]
    
    D["uvu"] -->|"Test Runner"| A
    E["nanospy"] -->|"Test Mocks"| A
```

Sources: [.github/workflows/test.yml:28](), [.github/workflows/test.yml:53]()

### CI/CD Pipeline

Browserslist tests against multiple Node.js versions to ensure compatibility:

```mermaid
flowchart TD
    A["GitHub Actions"] --> B["Node.js Latest (23)"]
    A --> C["Node.js Recent Versions"]
    A --> D["Node.js Legacy Versions"]
    
    C --> C1["Node.js 22"]
    C --> C2["Node.js 20"]
    C --> C3["Node.js 18"]
    
    D --> D1["Node.js 16"]
    D --> D2["Node.js 14"]
    D --> D3["Node.js 12"]
    D --> D4["Node.js 10"]
    D --> D5["Node.js 8"]
    
    B -->|"Full Test Suite"| E["pnpm test"]
    C -->|"Quick Tests"| F["pnpm unit"]
    D -->|"Quick Tests"| F
```

Sources: [.github/workflows/test.yml:10-28](), [.github/workflows/test.yml:29-53](), [.github/workflows/test.yml:54-81]()

The CI testing matrix ensures Browserslist works across:
- Latest Node.js with full test suite
- Recent Node.js versions (18, 20, 22) with unit tests
- Legacy Node.js versions (8, 10, 12, 14, 16) with unit tests

## Code Coverage

The project uses `c8` for code coverage reports:

```bash
pnpm test
```

Coverage reports are saved to the `coverage/` directory, which is excluded from Git and npm.

Sources: [.gitignore:3-4](), [.npmignore:2](), [pnpm-lock.yaml:473-482]()

## Release Process

Browserslist follows a structured release process with automated GitHub releases.

### Versioning

The project follows Semantic Versioning:
- MAJOR version for incompatible API changes
- MINOR version for new features in a backward-compatible manner
- PATCH version for backward-compatible bug fixes

### Release Workflow

```mermaid
flowchart TD
    A["Update CHANGELOG.md"] --> B["Bump Version in package.json"]
    B --> C["Commit Changes"]
    C --> D["Create Git Tag"]
    D --> E["Push Tag to GitHub"]
    E --> F["GitHub Actions"]
    
    F --> G["Extract Changelog"]
    G --> H["Create GitHub Release"]
```

Sources: [.github/workflows/release.yml:1-44]()

The release process is automated through GitHub Actions:
1. Create and push a tag to trigger the release workflow
2. The workflow extracts the relevant section from `CHANGELOG.md`
3. A GitHub release is created with the extracted notes

The release content is extracted from the `CHANGELOG.md` file, matching the section that corresponds to the tag name.

Sources: [.github/workflows/release.yml:16-36](), [.github/workflows/release.yml:37-44]()

## Package Publishing

When publishing to npm, certain files are excluded using `.npmignore`:

| Excluded Directories/Files | Reason |
|---------------------------|--------|
| test/                     | Test files not needed in production |
| coverage/                 | Coverage reports |
| img/                      | Documentation images |
| tsconfig.json             | TypeScript configuration |
| grammar.w3c-ebnf          | Grammar definition file |

Sources: [.npmignore:1-7]()

## Size Limits

Browserslist uses `size-limit` to ensure the package remains small:

```bash
pnpm size-limit
```

This helps maintain performance and minimizes the impact on projects that depend on Browserslist.

Sources: [pnpm-lock.yaml:30-32](), [pnpm-lock.yaml:54-56]()

## License

Browserslist is licensed under the MIT License, which allows for maximum flexibility for contributors and users.

```
The MIT License (MIT)

Copyright 2014 Andrey Sitnik <andrey@sitnik.ru> and other contributors
```

For the complete license text, see the [LICENSE](LICENSE) file.

Sources: [LICENSE:1-21]()

## Contribution Guidelines

When contributing to Browserslist:

1. Follow the established coding standards (ES5 compatibility)
2. Add tests for new features or bug fixes
3. Update documentation as needed
4. Keep changes focused and minimal
5. Update the CHANGELOG.md for significant changes

For larger changes, open an issue first to discuss the proposed changes with maintainers.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [eslint.config.mjs](eslint.config.mjs)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [test/main.test.js](test/main.test.js)

</details>



This page documents the testing approach, tools, and methodologies used in the Browserslist project. It explains how to run tests, write new tests, and understand the test infrastructure.

## Overview

Browserslist uses a comprehensive testing strategy to ensure code quality and prevent regressions. The project employs unit tests to verify individual components and integration tests to validate the entire system's behavior.

Sources: [test/main.test.js:1-296](), [.github/workflows/test.yml:1-81]()

## Test Framework and Tools

```mermaid
flowchart TD
    A["Browserslist Testing System"]
    B["Test Runner (uvu)"]
    C["Assertions (uvu/assert)"]
    D["Test Spies (nanospy)"]
    E["Coverage Tool (c8)"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F["Test Files"]
    C --> G["Assertions"]
    G --> G1["equal()"]
    G --> G2["throws()"]
    G --> G3["is()"]
    G --> G4["type()"]
    G --> G5["not.match()"]
    
    D --> H["Function Spying"]
    H --> H1["spyOn()"]
    H --> H2["restoreAll()"]
    
    E --> I["Coverage Reports"]
```

Browserslist uses the following testing tools:

1. **uvu**: A lightweight test runner for Node.js
2. **uvu/assert**: An assertion library providing various assertion methods
3. **nanospy**: A minimalist library for creating test spies
4. **c8**: A code coverage tool that uses V8's built-in coverage

The test setup allows for:
- Isolated test cases
- Clean test fixtures
- Function spying for behavior verification
- Code coverage reporting

Sources: [test/main.test.js:3-6](), [pnpm-lock.yaml:51-53](), [pnpm-lock.yaml:57-59](), [pnpm-lock.yaml:33-35]()

## Test Structure

```mermaid
flowchart LR
    A["test/main.test.js"] --> B["browserslist() function tests"]
    A --> C["Configuration tests"]
    A --> D["Query parsing tests"]
    A --> E["Environment variable tests"]
    A --> F["Error handling tests"]
    
    G["test/fixtures/"] --> G1["explorers/"]
    G --> G2["dir/"]
    G --> G3["symlink/"]
    G --> G4["env-config/"]
    G --> G5["string/"]
    G --> G6["env-package/"]
    
    B --- G
    C --- G
    D --- G
    E --- G
    F --- G
```

Tests in Browserslist are organized into:

1. **Main test file**: Contains all test cases for core functionality
2. **Fixtures directory**: Contains test configuration files and mock directories
3. **Test helpers**: Common setup and teardown logic

Each test follows a pattern of:
- Setting up the test environment
- Executing the code under test
- Asserting expected outcomes
- Cleaning up the environment

Sources: [test/main.test.js:10-15](), [test/main.test.js:18-25]()

## Running Tests

### Local Test Execution

To run tests locally, use the following commands:

| Command | Description |
|---------|-------------|
| `pnpm test` | Runs all tests with coverage |
| `pnpm unit` | Runs only unit tests without coverage |

Sources: [.github/workflows/test.yml:27-28](), [.github/workflows/test.yml:52-53]()

### Continuous Integration

```mermaid
flowchart TD
    A["GitHub Actions CI"]
    A --> B["Full Tests"]
    A --> C["Quick Tests"]
    A --> D["Compatibility Tests"]
    
    B --> B1["Node.js 23"]
    B --> B2["Full Test Suite"]
    B --> B3["Coverage Report"]
    
    C --> C1["Node.js 22, 20, 18"]
    C --> C2["Unit Tests Only"]
    
    D --> D1["Node.js 16, 14, 12, 10, 8"]
    D --> D2["Unit Tests Only"]
    D --> D3["Compatibility Mode"]
```

Browserslist uses GitHub Actions for continuous integration testing:

1. **Full Tests**:
   - Run on Node.js 23
   - Execute the complete test suite
   - Include coverage reports

2. **Quick Tests**:
   - Run on recent Node.js versions (22, 20, 18)
   - Execute unit tests only
   - Faster execution for PR validation

3. **Compatibility Tests**:
   - Run on older Node.js versions (16, 14, 12, 10, 8)
   - Ensure backward compatibility
   - Use a compatible PNPM version

Sources: [.github/workflows/test.yml:10-28](), [.github/workflows/test.yml:29-53](), [.github/workflows/test.yml:54-81]()

## Writing Tests

### Test Case Structure

A typical test case in Browserslist follows this structure:

```javascript
test('test description', () => {
  // Arrange - set up test environment
  
  // Act - call the function under test
  
  // Assert - verify expected behavior
  equal(actual, expected)
})
```

Sources: [test/main.test.js:27-29](), [test/main.test.js:31-33]()

### Using Spies

To test function calls and interactions:

```javascript
test('uses current dir on undefined path', () => {
  let loadConfig = spyOn(browserslist, 'loadConfig')
  
  equal(browserslist(undefined, { path: undefined }), DEFAULTS)
  
  equal(loadConfig.calls, [[{ path: process.cwd() }]])
})
```

Sources: [test/main.test.js:105-111](), [test/main.test.js:3]()

### Test Environment Setup

Tests that need environment variable control:

```javascript
test.after.each(() => {
  restoreAll()
  process.env.NODE_ENV = 'test'
  delete process.env.BROWSERSLIST
  delete process.env.BROWSERSLIST_CONFIG
  delete process.env.BROWSERSLIST_ENV
  delete process.env.BROWSERSLIST_ROOT_PATH
})
```

Sources: [test/main.test.js:18-25]()

## Test Fixtures

```mermaid
flowchart LR
    A["browserslist() function"] --> B["loadConfig()"]
    B --> C["findConfig()"]
    
    D["Test Fixtures"] --> D1["explorers/.browserslistrc"]
    D --> D2["dir/.browserslistrc"]
    D --> D3["env-config/.browserslistrc"]
    D --> D4["env-package/package.json"]
    D --> D5["string/package.json"]
    D --> D6["symlink → explorers"]
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    C --> D5
    C --> D6
    
    E["Test Cases"] --> E1["Config Loading"]
    E --> E2["Environment Variables"]
    E --> E3["Query Processing"]
    E --> E4["Error Handling"]
    
    E1 --> D
    E2 --> D
```

Browserslist tests use fixtures for:

1. **Configuration files**:
   - `.browserslistrc` files with different contents
   - `package.json` files with browserslist configurations
   - Symlinks to test config resolution

2. **Test environments**:
   - Different NODE_ENV settings
   - BROWSERSLIST environment variables
   - Various configuration paths

Sources: [test/main.test.js:10-15](), [test/main.test.js:53-56](), [test/main.test.js:62-64]()

## Code Coverage

Browserslist uses c8 for code coverage analysis. Coverage reports track:

1. Statement coverage
2. Branch coverage
3. Function coverage
4. Line coverage

The `pnpm test` command automatically generates coverage reports.

Sources: [.github/workflows/test.yml:27-28](), [pnpm-lock.yaml:33-35]()

## Testing Different Browsers and Queries

```mermaid
flowchart TD
    A["browserslist() Query Tests"]
    A --> B["Single Browser Tests"]
    A --> C["Complex Query Tests"]
    A --> D["Exclusion Tests"]
    A --> E["Statistics Tests"]
    
    B --> B1["Browser Version Tests"]
    B --> B2["Browser Name Tests"]
    
    C --> C1["Multiple Browser Queries"]
    C --> C2["Range Queries"]
    
    D --> D1["Not Operator Tests"]
    D --> D2["Exclusion Logic Tests"]
    
    E --> E1["Market Share Tests"]
    E --> E2["Usage Data Tests"]
```

Browserslist tests validate various query types:

1. **Browser-specific queries**:
   - Single browser versions (`ie 11`)
   - Browser ranges (`ie 10-11`)

2. **Complex queries**:
   - Multiple browsers (`firefox 50, chrome 55`)
   - Market share queries (`> 1% in US`)
   - Last N versions (`last 2 versions`)

3. **Exclusion logic**:
   - Negative queries (`not ie 11`)
   - Combined exclusions (`> 1%, not ie 11`)

Sources: [test/main.test.js:132-140](), [test/main.test.js:142-149](), [test/main.test.js:162-166](), [test/main.test.js:169-173]()

## Configuration Testing

Browserslist tests different configuration sources:

1. **File-based configs**:
   - `.browserslistrc`
   - `package.json` with browserslist field

2. **Environment variables**:
   - `BROWSERSLIST`
   - `BROWSERSLIST_CONFIG`
   - `BROWSERSLIST_ENV`

3. **Environment-specific configs**:
   - Production vs development environments
   - Custom environments

Sources: [test/main.test.js:58-60](), [test/main.test.js:66-71](), [test/main.test.js:218-235]()

## Writing New Tests

When adding new features to Browserslist, follow these steps to create tests:

1. **Identify test cases**:
   - Normal operation cases
   - Edge cases
   - Error scenarios

2. **Create test fixtures** if needed:
   - Add configuration files
   - Define sample queries

3. **Write test cases** using the uvu framework:
   - Use descriptive test names
   - Set up the test environment
   - Execute code and assert results
   - Clean up after tests

4. **Run tests locally** before submitting:
   - `pnpm test` to run full test suite
   - Verify coverage reports

Sources: [test/main.test.js:27-29](), [test/main.test.js:151-160](), [test/main.test.js:206-212]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document outlines the process for creating and publishing new releases of the Browserslist project. It covers version management, changelog updates, testing requirements, and the automated release workflow used to publish new versions to npm and GitHub.

## Overview

Browserslist follows a systematic release process that combines manual preparation with automated publishing. The project adheres to [Semantic Versioning](http://semver.org/) and maintains a detailed changelog for each release.

```mermaid
flowchart TD
    A["Prepare Changes"] --> B["Update CHANGELOG.md"]
    B --> C["Run Tests"]
    C --> D["Update Version in package.json"]
    D --> E["Create Git Tag"]
    E --> F["Push Tag to GitHub"]
    F --> G["GitHub Actions"]
    G --> H["Automated Release Creation"]
    H --> I["npm Package Publishing"]
```

Sources: [.github/workflows/release.yml:1-45](), [CHANGELOG.md:1-5](), [package.json:1-5]()

## Version Management

Browserslist uses Semantic Versioning (SemVer) for version numbering:

- **MAJOR** version for incompatible API changes
- **MINOR** version for backward-compatible functionality additions
- **PATCH** version for backward-compatible bug fixes

The version number is maintained in `package.json` and should be updated before each release.

```mermaid
flowchart LR
    A["4.24.4"] --> B["MAJOR.MINOR.PATCH"]
    B --> C["Breaking Changes"]
    B --> D["New Features"]
    B --> E["Bug Fixes"]
    
    subgraph "Examples from CHANGELOG.md"
        F["4.0.0 'Erinaceus amurensis' - Breaking Changes"]
        G["4.6.0 - Add mobileToDesktop option"]
        H["4.24.3 - Updated Firefox ESR"]
    end
```

Sources: [package.json:1-5](), [CHANGELOG.md:2-20]()

## Preparing a Release

### 1. Code Changes

First, implement the necessary code changes, bug fixes, or new features in feature branches. All changes should be merged into the main branch after code review and testing.

### 2. Update Dependencies

Ensure dependencies are up to date, particularly `caniuse-lite`, `electron-to-chromium`, and `node-releases`, which provide browser data.

```
"dependencies": {
  "caniuse-lite": "^1.0.30001688",
  "electron-to-chromium": "^1.5.73",
  "node-releases": "^2.0.19",
  "update-browserslist-db": "^1.1.1"
}
```

Sources: [package.json:34-39]()

### 3. Update CHANGELOG.md

Add a new entry at the top of the CHANGELOG.md file with the new version number and a list of changes made in this release:

```
## X.Y.Z
* [Feature description] (by @contributor).
* [Bug fix description].
```

Important: The changelog format is critical as it's used by the automated release process to generate release notes.

Sources: [CHANGELOG.md:4-20](), [.github/workflows/release.yml:16-36]()

### 4. Run Tests

Run the full test suite to ensure all functionality works correctly across different Node.js versions:

```bash
pnpm test        # Runs all tests
pnpm unit        # Runs unit tests only
pnpm test:lint   # Runs linting checks
pnpm test:size   # Runs size limit checks
```

```mermaid
flowchart TD
    A["pnpm test"] --> B["test:coverage"]
    A --> C["test:lint"]
    A --> D["test:size"]
    B --> E["c8 pnpm unit"]
    E --> F["NODE_ENV=test uvu test .test.js"]
```

Sources: [package.json:27-33](), [.github/workflows/test.yml:1-81]()

## Executing a Release

### 1. Update Version

Update the version number in `package.json` according to SemVer.

Sources: [package.json:2-3]()

### 2. Commit Changes

Commit the version bump and changelog updates:

```bash
git add package.json CHANGELOG.md
git commit -m "Release X.Y.Z"
```

### 3. Create and Push Tag

Create a new Git tag for the version and push it:

```bash
git tag vX.Y.Z
git push origin main --tags
```

The tag name should match the version number in the CHANGELOG.md.

### 4. Automated Release Process

Once the tag is pushed, GitHub Actions automatically:
1. Extracts the relevant section from CHANGELOG.md for the version
2. Creates a GitHub release with the changelog content
3. Publishes the package to npm

```mermaid
flowchart LR
    A["Push Tag"] --> B["GitHub Actions Workflow"]
    B --> C["Extract Changelog"]
    C --> D["Create GitHub Release"]
    
    subgraph "release.yml"
        B
        C
        D
    end
```

Sources: [.github/workflows/release.yml:1-45]()

## Release Validation

The automated GitHub Actions workflow ensures that releases are properly tested across multiple Node.js environments:

```mermaid
flowchart TB
    A["GitHub Actions Test Matrix"] --> B["Node.js Latest"]
    A --> C["Node.js 22/20/18 (Current)"]
    A --> D["Node.js 16/14/12/10/8 (Older)"]
    
    B --> E["Full Test Suite"]
    C --> F["Quick Tests"]
    D --> G["Unit Tests"]
    
    E --> H["Success = Ready for Release"]
    F --> H
    G --> H
```

Sources: [.github/workflows/test.yml:10-81]()

## Special Release Types

Browserslist occasionally uses named releases for major versions:

- **4.0.0**: "Erinaceus amurensis"
- **3.0.0**: "Atelerix sclateri"
- **2.0.0**: "Atelerix frontalis" 
- **1.0.0**: "Atelerix algirus"
- **0.1.0**: "Atelerix albiventris"

These special names appear to be hedgehog species, keeping with the Browserslist logo theme.

Sources: [CHANGELOG.md:384-386](), [CHANGELOG.md:434-439](), [CHANGELOG.md:535-542](), [CHANGELOG.md:634-640](), [CHANGELOG.md:673-674]()

## Post-Release Actions

After a successful release:

1. Verify the package is correctly published on npm
2. Verify the GitHub release is created with the proper changelog content
3. Announce the release in relevant channels if needed

## Cross-Maintainer Coordination

The project has multiple funding sources and maintainers, so coordinate major releases with other team members:

```
"funding": [
  {
    "type": "opencollective",
    "url": "https://opencollective.com/browserslist"
  },
  {
    "type": "tidelift",
    "url": "https://tidelift.com/funding/github/npm/browserslist"
  },
  {
    "type": "github",
    "url": "https://github.com/sponsors/ai"
  }
]
```

Sources: [package.json:10-23]()

## Conclusion

Following this release process ensures consistency and quality in Browserslist releases. The combination of manual preparation steps and automated publishing creates a reliable workflow that maintains the project's versioning standards while reducing the potential for human error during the release process.