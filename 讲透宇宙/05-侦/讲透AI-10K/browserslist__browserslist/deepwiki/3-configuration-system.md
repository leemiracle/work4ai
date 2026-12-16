<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 3 Configuration System · fetched 2026-11-19 -->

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

