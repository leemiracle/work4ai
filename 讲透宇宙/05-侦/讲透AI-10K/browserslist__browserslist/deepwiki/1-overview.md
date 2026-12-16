<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 1 Overview · fetched 2026-11-19 -->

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

