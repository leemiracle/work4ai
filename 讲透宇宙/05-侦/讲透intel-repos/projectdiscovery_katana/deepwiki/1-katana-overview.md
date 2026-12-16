<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 1 Katana Overview · fetched 2026-11-19 -->

# Katana Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [README.md](README.md)
- [internal/runner/banner.go](internal/runner/banner.go)

</details>



Katana is a high-performance web crawling and spidering framework designed to discover endpoints and assets within web applications. It combines speed with advanced capabilities through dual engine architecture, offering both HTTP-based standard crawling and browser-based headless crawling options.

For more detailed information about the specific architectural components, see [Architecture](#2). For information about using Katana in your Go applications as a library, see [Using Katana as a Library](#10).

## Purpose and Capabilities

Katana serves as a reconnaissance tool for security researchers, penetration testers, and developers who need to efficiently map web applications. The core purpose of Katana is to provide a fast, reliable, and configurable crawling solution that can:

1. Discover endpoints through HTML parsing, JavaScript analysis, and known file patterns
2. Execute JavaScript to find dynamically generated content and URLs
3. Control crawling scope to target specific areas of interest
4. Provide flexible output formats for integration with other tools
5. Support customized form filling to access protected areas

```mermaid
flowchart TD
    A["User Input"] --> B["URL Processing"]
    B --> C{"Engine Selection"}
    C -->|"HTTP Only"| D["Standard Engine"]
    C -->|"JavaScript Rendering"| E["Hybrid Engine"]
    D --> F["URL Discovery"]
    E --> F
    F --> G["Filtering & Output"]
    H["Configuration Options"] --> B
    H --> C
    H --> F
    H --> G
```

Sources: [README.md:26-39]()

## Core Features

Katana differentiates itself from other web crawlers through several key features:

| Feature | Description |
|---------|-------------|
| Dual Engines | Standard mode for faster crawling, Headless mode for JavaScript execution |
| JavaScript Parsing | Extract endpoints from JavaScript files and execute JS code |
| Automatic Form Filling | Fill forms with predefined or custom values |
| Flexible Scope Control | Define crawling boundaries through domain, path, or regex patterns |
| Customizable Output | Multiple output formats and field filtering options |

Sources: [README.md:31-38]()

## System Architecture

Katana follows a modular architecture with clear separation of concerns. The system starts with the Runner component which processes user input, validates options, and delegates to the appropriate crawling engine.

```mermaid
classDiagram
    class Runner {
        +Options *Options
        +CrawlerOptions *CrawlerOptions
        +ExecuteCrawling()
        +Close()
    }
    
    class Engine {
        <<interface>>
        +Crawl(url) error
        +Close() error
    }
    
    class StandardEngine {
        +makeRequest()
    }
    
    class HybridEngine {
        +browser *rod.Browser
        +navigateRequest()
    }
    
    class CrawlerOptions {
        +Options *Options
        +UniqueFilter Filter
        +ScopeManager ScopeManager
        +OutputWriter Writer
        +RateLimit Limiter
        +Wappalyzer Wappalyzer
    }
    
    Runner --> Engine
    Engine <|.. StandardEngine
    Engine <|.. HybridEngine
    Runner *-- CrawlerOptions
```

Sources: [README.md:100-114](), [internal/runner/banner.go:8-16]()

## Crawling Engines

### Standard Engine

The standard engine uses Go's HTTP client for direct HTTP requests without browser rendering. It's optimized for speed and resource efficiency, making it suitable for large-scale crawling operations. This engine parses responses for links, forms, and other assets but does not execute JavaScript.

### Hybrid Engine

The hybrid engine utilizes a headless Chrome browser to render web pages and execute JavaScript. This provides more comprehensive coverage for modern web applications that rely heavily on client-side rendering and dynamic content loading. The hybrid engine can discover endpoints that would be invisible to standard HTTP-based crawling.

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant StandardEngine
    participant HybridEngine
    participant Target as "Target Website"
    
    User->>Runner: katana -u example.com
    
    alt Standard Mode
        Runner->>StandardEngine: Crawl(url)
        StandardEngine->>Target: HTTP Request
        Target->>StandardEngine: HTTP Response
        StandardEngine->>StandardEngine: Parse HTML/JS/CSS
    else Headless Mode
        Runner->>HybridEngine: Crawl(url)
        HybridEngine->>Target: Browser Navigation
        Target->>HybridEngine: Rendered Page
        HybridEngine->>HybridEngine: Extract URLs from DOM
        HybridEngine->>HybridEngine: Capture XHR Requests
    end
    
    StandardEngine->>User: Discovered URLs
    HybridEngine->>User: Discovered URLs
```

Sources: [README.md:294-324]()

## Scope Control

Katana provides flexible scoping mechanisms to control crawling boundaries:

1. **Field Scope** (`-fs, -field-scope`): Predefined scopes like root domain name (`rdn`), fully qualified domain name (`fqdn`), or domain name keyword (`dn`)

2. **Custom Scope** (`-cs, -crawl-scope`): Regex patterns to define what URLs should be followed

3. **Exclusion Scope** (`-cos, -crawl-out-scope`): Regex patterns to define what URLs should be excluded

```mermaid
flowchart TD
    A["Input URL"] --> B["Scope Control"]
    B --> C{{"Is URL in Scope?"}}
    C -->|"Yes"| D["Process URL"]
    C -->|"No"| E["Skip URL"]
    
    subgraph "Scope Configuration"
        F["Field Scope\n(rdn, fqdn, dn)"]
        G["Custom Scope\n(regex patterns)"]
        H["Exclusion Scope\n(regex patterns)"]
    end
    
    F --> B
    G --> B
    H --> B
```

Sources: [README.md:356-433]()

## Configuration and Customization

Katana offers extensive configuration options through command-line flags and configuration files:

| Category | Key Options |
|----------|-------------|
| Depth Control | `-depth` - Maximum crawling depth (default: 3) |
| JavaScript | `-js-crawl` - Enable JS parsing and crawling |
| Form Filling | `-automatic-form-fill` - Enable automatic form filling |
| Rate Limiting | `-concurrency`, `-delay`, `-rate-limit` |
| Authentication | `-headers` - Custom headers for authenticated crawling |

The crawler can be further customized through configuration files:
- Form configuration (`~/.config/katana/form-config.yaml`)
- Field configuration (`~/.config/katana/field-config.yaml`)

Sources: [README.md:454-558]()

## Output System

Katana provides versatile output options:

1. **Plain Text Output**: Default output format with discovered URLs
2. **JSONL Output**: Structured output with detailed information about requests and responses
3. **Field Filtering**: Extract specific information like domain names, paths, or query parameters
4. **Response Storage**: Save HTTP requests and responses for further analysis

```mermaid
flowchart TD
    A["Discovered URLs"] --> B{"Output Format"}
    B -->|"Plain Text"| C["URL List\n-output file.txt"]
    B -->|"JSONL"| D["Structured Data\n-jsonl -output file.jsonl"]
    B -->|"Field Filtering"| E["Specific Fields\n-field qurl,path,fqdn"]
    B -->|"Response Storage"| F["HTTP Responses\n-store-response"]
    
    subgraph "Field Extraction"
        G["URL Fields\n(url, path, fqdn)"]
        H["Parameter Fields\n(key, value, kv)"]
        I["Custom Fields\n(regex-based)"]
    end
    
    G --> E
    H --> E
    I --> E
```

Sources: [README.md:845-933]()

## Usage Examples

### Basic Crawling
```bash
katana -u https://example.com
```

### Headless Crawling with JavaScript Execution
```bash
katana -u https://example.com -headless -js-crawl
```

### Scoped Crawling with Custom Field Output
```bash
katana -u https://example.com -fs rdn -f qurl,path -o output.txt
```

### Advanced Filtering
```bash
katana -u https://example.com -mdc 'status_code == 200 && contains(endpoint, "api")'
```

Sources: [README.md:100-291]()

## Library Usage

Katana can be used as a library in Go applications by creating an instance of the `Option` struct and configuring it with the desired options. The `crawler.Crawl` method is then called to initiate the crawling process.

```go
options := &types.Options{
    MaxDepth:     3,
    FieldScope:   "rdn",
    // Other configuration options
    OnResult: func(result output.Result) {
        // Process each discovered URL
    },
}
crawlerOptions, _ := types.NewCrawlerOptions(options)
crawler, _ := standard.New(crawlerOptions)
crawler.Crawl("https://example.com")
```

Sources: [README.md:936-982]()

## Conclusion

Katana represents a powerful, flexible web crawling framework designed for security research and reconnaissance. Its dual-engine approach, combined with extensive configuration options and filtering capabilities, makes it a valuable tool for discovering endpoints and assets within web applications.

The current version of Katana is v1.1.2 as of the time of this documentation.

Sources: [internal/runner/banner.go:15]()

---

