<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 4 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/options.go](internal/runner/options.go)
- [pkg/types/crawler_options.go](pkg/types/crawler_options.go)
- [pkg/types/options.go](pkg/types/options.go)

</details>



The Katana web crawler offers extensive configuration options that allow users to fine-tune its behavior for various use cases, from basic website mapping to complex security assessments. This document explains how to configure Katana through command-line options, configuration files, and how these options flow through the system.

## Configuration Overview

Katana's configuration system is built around the `Options` struct defined in `pkg/types/options.go`. This central structure contains all available parameters that control the crawler's behavior.

```mermaid
flowchart TD
    A["User Input"] -->|"CLI flags/config files"| B["Options struct"]
    B -->|"validateOptions()"| C["Validation"]
    C -->|"NewCrawlerOptions()"| D["CrawlerOptions"]
    D --> E["Standard Engine"]
    D --> F["Hybrid Engine"]
    E --> G["Output"]
    F --> G["Output"]
```

Sources: [pkg/types/options.go:19-162](), [internal/runner/options.go:19-67]()

The configuration flow works as follows:
1. User provides input via command-line flags
2. Inputs are parsed into the `Options` struct
3. Options are validated for consistency
4. Options are transformed into `CrawlerOptions` with additional utilities
5. Crawler engines use these options to guide their behavior

## Core Configuration Options

The `Options` struct contains over 60 configuration parameters. Here are the key categories:

### Crawling Control Options

These options define the basic behavior of the crawler:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| URLs | []string | - | List of URLs to crawl |
| MaxDepth | int | 2 | Maximum crawling depth |
| CrawlDuration | time.Duration | - | Duration to crawl (alternative to MaxDepth) |
| Concurrency | int | 10 | Number of concurrent crawling goroutines |
| Parallelism | int | 10 | Number of URL processing goroutines |
| Delay | int | 0 | Delay between requests in seconds |
| RateLimit | int | 0 | Maximum requests per second |
| Strategy | string | "depth-first" | Crawling strategy (depth-first/breadth-first) |

### Scope Control Options

These options limit what the crawler will explore:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| Scope | []string | - | Regexes for in-scope URLs |
| OutOfScope | []string | - | Regexes for out-of-scope URLs |
| NoScope | bool | false | Disables host-based default scope |
| ExtensionsMatch | []string | - | Extensions to explicitly match |
| ExtensionFilter | []string | - | Extensions to filter out |
| IgnoreQueryParams | bool | false | Ignores query parameters when tracking URLs |

### HTTP Options

These options control how requests are made:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| Timeout | int | 10 | Request timeout in seconds |
| Retries | int | 1 | Retries for failed requests |
| CustomHeaders | []string | - | Custom HTTP headers |
| Proxy | string | - | Proxy server URL |
| TlsImpersonate | bool | false | TLS ClientHello randomization |
| DisableRedirects | bool | false | Disables following redirects |

### Output Options

These options control result formatting and storage:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| OutputFile | string | - | File to write output to |
| JSON | bool | false | Enables JSON output format |
| Fields | string | - | Fields to include in output |
| StoreResponse | bool | false | Stores HTTP responses |
| StoreResponseDir | string | - | Directory for stored responses |
| OmitBody | bool | false | Omits response body from output |
| ErrorLogFile | string | - | File for error logs |

Sources: [pkg/types/options.go:19-162]()

## Options Validation

Before crawling begins, options are validated by the `validateOptions` function in `internal/runner/options.go`. This ensures logical consistency and prevents runtime errors.

Key validations include:
- Either `MaxDepth` or `CrawlDuration` must be specified
- Input URLs must be provided or data must be piped in
- Headless browser options require headless mode to be enabled
- System Chrome path must exist if specified
- Regular expressions are compiled and validated

```mermaid
flowchart TD
    A["validateOptions()"] --> B{"Check MaxDepth/CrawlDuration"}
    B -->|"Invalid"| C["Return error"]
    B -->|"Valid"| D{"Check URLs"}
    D -->|"Invalid"| C
    D -->|"Valid"| E{"Check headless options"}
    E -->|"Invalid"| C
    E -->|"Valid"| F{"Check other constraints"}
    F -->|"Invalid"| C
    F -->|"Valid"| G["Compile regex patterns"]
    G --> H["Return nil (valid)"]
```

Sources: [internal/runner/options.go:19-67]()

## From Options to CrawlerOptions

The `NewCrawlerOptions` function in `pkg/types/crawler_options.go` transforms user `Options` into `CrawlerOptions`, which adds utilities needed for crawling:

```mermaid
classDiagram
    class Options {
        +URLs []string
        +MaxDepth int
        +Timeout int
        +CustomHeaders []string
        +Scope []string
        +OutputFile string
        +JSON bool
        +TechDetect bool
        +...
    }
    
    class CrawlerOptions {
        +Options *Options
        +ExtensionsValidator *extensions.Validator
        +ScopeManager *scope.Manager
        +UniqueFilter filters.Filter
        +OutputWriter output.Writer
        +RateLimit *ratelimit.Limiter
        +Dialer *fastdialer.Dialer
        +Wappalyzer *wappalyzer.Wappalyze
        +ValidatePath(path string) bool
        +ValidateScope(absURL, rootHostname string) (bool, error)
    }
    
    Options <-- CrawlerOptions : Contains
```

Key components created during transformation:
- `ExtensionsValidator`: Validates file extensions based on include/exclude patterns
- `ScopeManager`: Validates if a URL is in scope based on scope rules
- `UniqueFilter`: Deduplicates URLs to avoid recrawling
- `OutputWriter`: Handles output in the specified format
- `RateLimit`: Controls request rate if enabled
- `Dialer`: Handles DNS resolution and connections
- `Wappalyzer`: Performs technology detection if enabled

Sources: [pkg/types/crawler_options.go:19-154]()

## Custom Form Configuration

For automated form filling, Katana uses a YAML configuration file that maps form field names to values. This is controlled by the `FormConfig` option:

```mermaid
flowchart TD
    A["User enables form filling"] --> B{"FormConfig specified?"}
    B -->|"Yes"| C["Read specified file"]
    B -->|"No"| D{"Default config exists?"}
    D -->|"Yes"| E["Read default config"]
    D -->|"No"| F["Create template config"]
    C --> G["Parse YAML into FormFillData"]
    E --> G
    F --> G
    G --> H["Use during crawling"]
```

The default configuration path is `~/.config/katana/form-config.yaml`, and it contains entries like:

```yaml
email: test@example.com
name: John Doe
phone: "123456789"
```

Sources: [internal/runner/options.go:69-138]()

## Configuration Usage in Crawler Engines

The configuration affects crawler behavior in several key ways:

### Depth Control
The `MaxDepth` option limits how deep the crawler will follow links from the initial URL. For example, with `MaxDepth=2`, Katana will crawl the initial page (depth 0), all links from that page (depth 1), and all links from those pages (depth 2).

### Scope Control
The `ScopeManager` created from scope options determines which URLs are crawled and which are skipped:

```mermaid
sequenceDiagram
    participant "Crawler Engine" as CE
    participant "ScopeManager" as SM
    
    CE->>SM: "ValidateScope(https://api.example.com/v1, example.com)"
    SM->>SM: "Check against scope rules"
    alt URL matches scope
        SM-->>CE: "true (proceed with crawling)"
    else URL out of scope
        SM-->>CE: "false (skip URL)"
    end
```

### Rate Limiting
If `RateLimit` is set, the crawler uses a token bucket rate limiter to control request frequency:

```mermaid
sequenceDiagram
    participant "Crawler Engine" as CE
    participant "RateLimiter" as RL
    
    CE->>RL: "Take()"
    alt Token available
        RL-->>CE: "Return immediately"
    else No tokens available
        RL-->>CE: "Block until token available"
    end
    CE->>CE: "Make HTTP request"
```

Sources: [pkg/types/crawler_options.go:130-154]()

## Command Line Examples

Here are common configuration examples using command-line flags:

### Basic crawling
```bash
katana -u https://example.com
```

### Setting depth and concurrency
```bash
katana -u https://example.com -d 5 -c 20
```

### Limiting scope and using headless mode
```bash
katana -u https://example.com -scope "example.com" -hl
```

### Output customization
```bash
katana -u https://example.com -j -o results.json -f "url,status_code,title"
```

### Rate limiting and custom headers
```bash
katana -u https://example.com -rl 10 -H "User-Agent: Custom"
```

### Enabling JavaScript analysis and technology detection
```bash
katana -u https://example.com -js -tech
```

## Configuration Best Practices

1. **Set appropriate depth**: Higher depths explore more but take longer. Start with lower values and increase as needed.

2. **Use scope control**: Limit crawling to relevant parts with the `-scope` option to avoid wasting time.

3. **Be mindful of rate limits**: Set reasonable rate limits with `-rl` to avoid overwhelming servers.

4. **Consider headless mode for complex sites**: For JavaScript-heavy sites, use `-hl` for more accurate crawling.

5. **Use filters**: Apply extension or regex filters to focus on specific content types.

## Related Topics

- For details on crawler engines, see [Crawling Engines](#3)
- For URL processing information, see [URL Processing Pipeline](#5)
- For output customization, see [Output System](#6)
- For advanced features like form filling, see [Advanced Features](#7)

Sources: [pkg/types/options.go:19-162](), [internal/runner/options.go:19-138](), [pkg/types/crawler_options.go:19-154]()

---

