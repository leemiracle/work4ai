<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/katana/main.go](cmd/katana/main.go)
- [pkg/engine/common/base.go](pkg/engine/common/base.go)
- [pkg/engine/hybrid/hybrid.go](pkg/engine/hybrid/hybrid.go)
- [pkg/engine/standard/standard.go](pkg/engine/standard/standard.go)

</details>



This document describes the high-level architecture of Katana, a fast and feature-rich web crawler designed for security research and content discovery. It outlines the main components, their relationships, and how data flows through the system.

For information about specific features and usage, see [Katana Overview](#1). For details on the individual crawling engines, see [Crawling Engines](#3).

## System Overview

Katana uses a dual-engine architecture that provides flexibility for different crawling scenarios. The system is designed around modular components that work together to discover and process web content effectively.

```mermaid
graph TD
    subgraph "User Interface"
        A["Command Line Options"]
        B["Configuration Files"]
    end

    subgraph "Core"
        C["Runner"]
        D["Crawler Options"]
        E["Scope Manager"]
    end

    subgraph "Engines"
        F["Standard Engine<br>(HTTP-based)"]
        G["Hybrid Engine<br>(Browser-based)"]
        H["Common Shared Logic"]
    end

    subgraph "Processing"
        I["Response Parsing"]
        J["URL Queue"]
        K["Output Writer"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    F --> H
    G --> H
    H --> I
    H --> J
    H --> K
    I --> J
    J --> F
    J --> G
    I --> K
```

Sources: [cmd/katana/main.go](), [pkg/engine/standard/standard.go](), [pkg/engine/hybrid/hybrid.go](), [pkg/engine/common/base.go]()

## Key Components

### Runner
The Runner serves as the orchestration component that coordinates the crawling process. It initializes the selected crawling engine, manages the configuration, and executes the crawling operation.

```mermaid
classDiagram
    class Runner {
        Options *Options
        CrawlerOptions *CrawlerOptions
        ExecuteCrawling()
        Close()
    }
    
    class Options {
        URLs []string
        Depth int
        Headless bool
        Scope []string
        MaxDepth int
        Strategy string
        ...
    }
    
    class CrawlerOptions {
        UniqueFilter Filter
        ScopeManager ScopeManager
        OutputWriter Writer
        RateLimit Limiter
        ...
    }
    
    Runner --> Options
    Runner --> CrawlerOptions
    Runner --> "Engine Interface"
    
    class "Engine Interface" {
        <<interface>>
        Crawl(url) error
        Close() error
    }
    
    "Engine Interface" <|-- "StandardEngine"
    "Engine Interface" <|-- "HybridEngine"
```

Sources: [cmd/katana/main.go:29-92](), [internal/runner]()

### Crawling Engines

Katana provides two distinct crawling engines:

1. **Standard Engine**: A lightweight HTTP-based crawler that directly makes HTTP requests to target websites.
2. **Hybrid Engine**: A more advanced crawler that utilizes a headless Chrome browser to render JavaScript and interact with dynamic web content.

Both engines implement a common interface and share core functionality through the `common.Shared` component.

```mermaid
classDiagram
    class "Crawler Interface" {
        <<interface>>
        Crawl(url) error
        Close() error
    }
    
    class StandardCrawler {
        *common.Shared
        Crawl(url) error
        Close() error
        makeRequest()
    }
    
    class HybridCrawler {
        *common.Shared
        browser *rod.Browser
        tempDir string
        Crawl(url) error
        Close() error
        navigateRequest()
    }
    
    class Shared {
        Headers map[string]string
        KnownFiles *files.KnownFiles
        Options *types.CrawlerOptions
        Enqueue()
        ValidateScope()
        Output()
        Do()
    }
    
    "Crawler Interface" <|-- StandardCrawler
    "Crawler Interface" <|-- HybridCrawler
    Shared <-- StandardCrawler
    Shared <-- HybridCrawler
```

Sources: [pkg/engine/standard/standard.go:10-41](), [pkg/engine/hybrid/hybrid.go:18-177](), [pkg/engine/common/base.go:28-268]()

### Crawl Session Management

Each crawling operation is managed through a `CrawlSession` that maintains the context, URL queue, and HTTP client for a specific crawling task.

```mermaid
classDiagram
    class CrawlSession {
        Ctx context.Context
        CancelFunc context.CancelFunc
        URL *url.URL
        Hostname string
        Queue *queue.Queue
        HttpClient *retryablehttp.Client
        Browser *rod.Browser
    }
    
    class Queue {
        Push(item, depth)
        Pop() channel
    }
    
    CrawlSession --> Queue
```

Sources: [pkg/engine/common/base.go:118-190]()

## Data Flow

The following diagram illustrates how data flows through the Katana system during a crawling operation:

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant Engine
    participant Queue
    participant Parser
    participant OutputWriter
    
    User->>Runner: Start crawl with options
    Runner->>Engine: Initialize (Standard or Hybrid)
    Runner->>Engine: Crawl(targetURL)
    
    Engine->>Queue: Create and populate with initial URL
    
    loop Until queue is empty or timeout
        Engine->>Queue: Pop next URL
        Queue-->>Engine: URL to process
        
        alt Standard Engine
            Engine->>Engine: makeRequest()
        else Hybrid Engine
            Engine->>Engine: navigateRequest()
        end
        
        Engine->>Parser: Parse response
        Parser-->>Engine: Extracted URLs and data
        
        Engine->>Queue: Enqueue new URLs
        Engine->>OutputWriter: Write results
    end
    
    OutputWriter-->>User: Output results
```

Sources: [pkg/engine/common/base.go:194-268](), [pkg/engine/standard/standard.go:29-41](), [pkg/engine/hybrid/hybrid.go:108-122]()

## Configuration System

Katana provides a comprehensive configuration system with over 60 options, allowing users to customize the crawler's behavior to suit various use cases.

```mermaid
graph TD
    subgraph "Configuration Sources"
        A["Command Line Flags"]
        B["Configuration File"]
        C["Default Values"]
    end
    
    subgraph "Option Categories"
        D["Input Options"]
        E["Crawling Options"]
        F["Scope Options"]
        G["Output Options"]
        H["Headless Options"]
        I["Rate Limit Options"]
    end
    
    subgraph "Options Structure"
        J["Options Struct"]
    end
    
    A --> J
    B --> J
    C --> J
    
    J --> D
    J --> E
    J --> F
    J --> G
    J --> H
    J --> I
```

The configuration options are defined in `cmd/katana/main.go` and include categories such as:

- Input options: Target URLs, exclusions
- Crawling options: Depth, strategy, timeout
- Scope options: In-scope and out-of-scope patterns
- Output options: Format, fields, filtering
- Headless options: Browser configuration
- Rate limiting options: Concurrency, delays

Sources: [cmd/katana/main.go:97-198]()

## URL Processing Pipeline

```mermaid
flowchart TD
    A["Input URL"] --> B["Scope Validation"]
    B --> C{"Valid Scope?"}
    
    C -->|"Yes"| D["Queue for Processing"]
    C -->|"No"| E["Skip or Output (if DisplayOutScope)"]
    
    D --> F{"Engine Selection"}
    
    F -->|"Standard"| G["HTTP Request"]
    F -->|"Hybrid"| H["Browser Navigation"]
    
    G --> I["Response"]
    H --> I
    
    I --> J["Response Parsing"]
    
    J --> K["URL Extraction"]
    J --> L["Form Extraction (if enabled)"]
    J --> M["JavaScript Analysis (if enabled)"]
    
    K --> N["Filtered URLs"]
    N --> O["Depth Check"]
    
    O -->|"Within Max Depth"| P["Re-enqueue"]
    O -->|"Exceeds Max Depth"| Q["Stop"]
    
    P --> B
    
    J --> R["Output Processing"]
    R --> S["Result Output"]
```

Sources: [pkg/engine/common/base.go:49-86](), [pkg/engine/common/base.go:194-268]()

## Engine-Specific Components

### Standard Engine

The Standard Engine is a lightweight HTTP-based crawler that directly makes HTTP requests to target websites.

```mermaid
graph TD
    A["Crawl(url)"] --> B["NewCrawlSessionWithURL"]
    B --> C["Do with makeRequest"]
    C --> D["HTTP Request"]
    D --> E["Process Response"]
    E --> F["Extract URLs"]
    F --> G["Enqueue New URLs"]
```

Sources: [pkg/engine/standard/standard.go:29-41]()

### Hybrid Engine

The Hybrid Engine uses a headless Chrome browser to render JavaScript and interact with dynamic web content.

```mermaid
graph TD
    A["Crawl(url)"] --> B["NewCrawlSessionWithURL"]
    B --> C["Set Browser in Session"]
    C --> D["Do with navigateRequest"]
    D --> E["Browser Navigation"]
    E --> F["Process Rendered Page"]
    F --> G["Extract URLs (incl. JavaScript)"]
    G --> H["Enqueue New URLs"]
    
    subgraph "Browser Setup"
        I["New()"] --> J["Create Chrome Launcher"]
        J --> K["Configure Browser Options"]
        K --> L["Launch Browser"]
        L --> M["Connect to Browser"]
        M --> N["Create Incognito Window"]
    end
```

Sources: [pkg/engine/hybrid/hybrid.go:108-122](), [pkg/engine/hybrid/hybrid.go:31-95](), [pkg/engine/hybrid/hybrid.go:124-177]()

## Extension Points

Katana is designed with several extension points to enhance functionality:

1. **Custom Form Filling**: The system supports automatic form filling capabilities that can be customized.
2. **JavaScript Analysis**: Enhanced JavaScript parsing for URL extraction.
3. **Custom Field Extraction**: Ability to extract and store specific fields from responses.
4. **Technology Detection**: Integration with Wappalyzer for technology stack identification.
5. **Custom Output Formatting**: Flexible output format customization.

## Error Handling and Resilience

Katana implements robust error handling and resilience features:

1. **Request Retries**: Configurable retry mechanism for failed requests.
2. **Session Resumption**: Ability to resume interrupted crawling sessions.
3. **Graceful Termination**: Proper cleanup of resources on termination.
4. **Error Logging**: Dedicated error logging for troubleshooting.

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant CrawlEngine
    participant ErrorHandler
    
    User->>Runner: Ctrl+C Signal
    Runner->>CrawlEngine: Close()
    Runner->>Runner: SaveState(resumeFilename)
    Runner->>User: Exit gracefully
    
    CrawlEngine->>ErrorHandler: Log Error
    ErrorHandler->>User: Display Error
```

Sources: [cmd/katana/main.go:49-66]()

## Conclusion

Katana's architecture is built around modular components with a dual-engine approach that provides flexibility for different crawling scenarios. The standard engine offers speed and efficiency, while the hybrid engine provides the capability to handle complex JavaScript-heavy websites. The shared components ensure consistent behavior and provide core functionality to both engines.

The URL processing pipeline manages the flow of data through the system, while the configuration system offers extensive customization options. The result is a powerful, flexible, and extensible web crawling framework suitable for security research and content discovery.

---

