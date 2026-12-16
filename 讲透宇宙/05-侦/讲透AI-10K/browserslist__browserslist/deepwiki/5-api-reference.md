<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 5 API Reference · fetched 2026-11-19 -->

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

