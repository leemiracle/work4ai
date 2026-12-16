<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 3 Crawling Engines · fetched 2026-11-19 -->

# Crawling Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/hybrid/hybrid.go](pkg/engine/hybrid/hybrid.go)
- [pkg/engine/standard/standard.go](pkg/engine/standard/standard.go)

</details>



## Purpose and Scope

This document details Katana's dual crawling engine architecture, which is a core architectural feature of the web crawler. Katana employs two distinct crawling engines—Standard and Hybrid—each optimized for different crawling scenarios. This page explains how these engines work, their unique capabilities, and how they integrate into the overall crawling system.

For information on the overall architecture and core components, see [Architecture](#2) and [Core Components](#2.1).

## Dual Engine Architecture

Katana's architecture is built around two complementary crawling engines that serve different purposes and capabilities:

```mermaid
graph TD
    subgraph "Katana Crawling Engines"
        A["Engine Interface"]
        B["Standard Engine"] --> A
        C["Hybrid Engine"] --> A
        
        B -->|"Uses"| D["Direct HTTP Requests"]
        C -->|"Uses"| E["Headless Chrome Browser"]
        
        F["common.Shared"] --> B
        F --> C
        
        D -->|"Cannot execute"| G["JavaScript"]
        E -->|"Can execute"| G
        
        B -->|"Uses"| H["makeRequest()"]
        C -->|"Uses"| I["navigateRequest()"]
        
        J["Runner"] -->|"Selects"| A
    end
```

**Diagram: Katana's Dual Crawling Engine Architecture**

Sources: [pkg/engine/standard/standard.go:10-13](), [pkg/engine/hybrid/hybrid.go:17-29]()

### Key Characteristics

| Feature | Standard Engine | Hybrid Engine |
|---------|----------------|---------------|
| Implementation | Direct HTTP requests | Headless Chrome browser |
| JavaScript Execution | No | Yes |
| Speed | Faster | Slower but more thorough |
| Resource Usage | Lower | Higher |
| Use Case | Static content, performance-critical scanning | Modern web apps, JavaScript-heavy sites |
| Main Method | `makeRequest()` | `navigateRequest()` |

Sources: [pkg/engine/standard/standard.go](), [pkg/engine/hybrid/hybrid.go]()

## Engine Selection

The engine selection occurs within the Runner component, which evaluates user options to determine the appropriate crawling engine:

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant StandardEngine
    participant HybridEngine
    participant Chrome

    User->>Runner: katana [options] -u example.com
    
    alt Headless Mode Specified
        Runner->>HybridEngine: New(options)
        HybridEngine->>Chrome: Launch headless browser
        HybridEngine-->>Runner: Return crawler
    else Standard Mode (Default)
        Runner->>StandardEngine: New(options)
        StandardEngine-->>Runner: Return crawler
    end
    
    Runner->>Runner: ExecuteCrawling()
```

**Diagram: Engine Selection Flow**

Sources: [pkg/engine/standard/standard.go:15-22](), [pkg/engine/hybrid/hybrid.go:31-95]()

## Common Engine Interface

Both engines implement a common interface, allowing the Runner to interact with them uniformly:

```mermaid
classDiagram
    class Engine {
        <<interface>>
        +Crawl(rootURL string) error
        +Close() error
    }
    
    class Crawler {
        <<common>>
        +Shared *common.Shared
    }
    
    class StandardCrawler {
        +makeRequest()
        +Crawl(rootURL string) error
        +Close() error
    }
    
    class HybridCrawler {
        +browser *rod.Browser
        +tempDir string
        +navigateRequest()
        +Crawl(rootURL string) error
        +Close() error
    }
    
    Engine <|.. StandardCrawler
    Engine <|.. HybridCrawler
    Crawler <|-- StandardCrawler
    Crawler <|-- HybridCrawler
```

**Diagram: Crawling Engine Class Structure**

Sources: [pkg/engine/standard/standard.go:10-41](), [pkg/engine/hybrid/hybrid.go:17-122]()

## Standard Engine

The Standard Engine is a lightweight HTTP-based crawler that makes direct HTTP requests to target URLs. It processes responses without executing JavaScript, making it faster but potentially less thorough than the Hybrid Engine.

### Implementation Details

The Standard Engine is implemented in the `standard` package and consists of:

1. A `Crawler` struct that embeds the `common.Shared` struct
2. Methods for creating, using, and closing the crawler
3. The `makeRequest` function for processing URLs

```mermaid
flowchart TD
    A["StandardCrawler.Crawl()"] --> B["NewCrawlSessionWithURL()"]
    B --> C["Do(session, makeRequest)"]
    C --> D["Process each URL in queue"]
    D --> E["makeRequest()"]
    E --> F["HTTP Request"]
    F --> G["Parse Response"]
    G --> H["Extract URLs"]
    H --> I["Add to queue"]
```

**Diagram: Standard Engine Crawling Flow**

Sources: [pkg/engine/standard/standard.go:29-41]()

## Hybrid Engine

The Hybrid Engine uses a headless Chrome browser to crawl websites, allowing it to execute JavaScript and interact with dynamic web content. This makes it more capable of discovering URLs in modern web applications but at the cost of increased resource usage and slower performance.

### Implementation Details

The Hybrid Engine is implemented in the `hybrid` package and consists of:

1. A `Crawler` struct that embeds `common.Shared` and adds Chrome browser management
2. Methods for browser initialization, navigation, and cleanup
3. The `navigateRequest` function for processing URLs through the browser

```mermaid
flowchart TD
    A["HybridCrawler.Crawl()"] --> B["NewCrawlSessionWithURL()"]
    B --> C["Do(session, navigateRequest)"]
    C --> D["Process each URL in queue"]
    D --> E["navigateRequest()"]
    E --> F["Chrome Browser Navigation"]
    F --> G["Wait for page load"]
    G --> H["Execute JavaScript"]
    H --> I["Extract URLs from DOM"]
    I --> J["Add to queue"]
```

**Diagram: Hybrid Engine Crawling Flow**

Sources: [pkg/engine/hybrid/hybrid.go:109-122]()

### Chrome Browser Integration

The Hybrid Engine integrates with Chrome through the `rod` package:

```mermaid
graph TD
    A["HybridCrawler"] -->|"Initializes"| B["Chrome Launcher"]
    B -->|"Configures"| C["Chrome Options"]
    C -->|"Include"| D["User Data Directory"]
    C -->|"Include"| E["Headless Mode"]
    C -->|"Include"| F["Proxy Settings"]
    B -->|"Launches"| G["Chrome Process"]
    G -->|"Creates"| H["WebSocket URL"]
    A -->|"Connects to"| H
    A -->|"Creates"| I["Browser Object"]
    I -->|"Creates"| J["Incognito Mode"]
    A -->|"Uses"| J
```

**Diagram: Chrome Browser Integration**

Sources: [pkg/engine/hybrid/hybrid.go:124-177]()

## URL Processing Workflow

Both engines follow a similar workflow for processing URLs, with key differences in how they fetch and parse content:

```mermaid
sequenceDiagram
    participant Runner
    participant Engine as "Crawling Engine"
    participant Queue
    participant Fetcher as "Fetcher (HTTP/Browser)"
    participant Parser
    participant Output

    Runner->>Engine: Crawl(rootURL)
    Engine->>Engine: NewCrawlSessionWithURL(rootURL)
    
    loop Until queue is empty or depth reached
        Engine->>Queue: Get next URL
        Queue-->>Engine: Return URL
        
        alt Standard Engine
            Engine->>Fetcher: makeRequest(URL)
            Fetcher->>Fetcher: HTTP GET request
        else Hybrid Engine
            Engine->>Fetcher: navigateRequest(URL)
            Fetcher->>Fetcher: Browser navigation
        end
        
        Fetcher-->>Engine: Response/DOM
        Engine->>Parser: Parse content
        Parser-->>Engine: Extracted URLs
        
        loop For each extracted URL
            Engine->>Engine: Filter and validate URL
            Engine->>Queue: Add to queue if new
        end
        
        Engine->>Output: Write results
    end
    
    Engine-->>Runner: Crawling complete
```

**Diagram: URL Processing Workflow**

Sources: [pkg/engine/standard/standard.go:29-41](), [pkg/engine/hybrid/hybrid.go:109-122]()

## Engine Configuration Options

Katana provides several configuration options to control the behavior of both engines:

| Option | Description | Engine Affected |
|--------|-------------|----------------|
| `--headless` | Use Chrome in headless mode | Hybrid |
| `--chrome-data-dir` | Custom Chrome user data directory | Hybrid |
| `--chrome-path` | Path to Chrome executable | Hybrid |
| `--show-browser` | Display browser UI during crawling | Hybrid |
| `--no-sandbox` | Disable Chrome sandbox (for containerized environments) | Hybrid |
| `--crawler-depth` | Maximum crawling depth | Both |
| `--crawler-max-urls` | Maximum URLs to crawl | Both |
| `--timeout` | Request timeout | Both |
| `--proxy` | Proxy URL for requests | Both |

Sources: [pkg/engine/hybrid/hybrid.go:124-177]()

## Conclusion

Katana's dual engine architecture provides flexibility for different crawling scenarios:

1. **Standard Engine** offers faster, more efficient crawling for static content and performance-critical tasks
2. **Hybrid Engine** provides more thorough crawling for modern web applications with dynamic JavaScript content

The appropriate engine is selected based on user requirements, and both engines share common functionality while providing specialized capabilities for their respective use cases.

---

