<!-- source: DeepWiki mcp.deepwiki.com · repo browserslist/browserslist · page 4 CLI · fetched 2026-11-19 -->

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

