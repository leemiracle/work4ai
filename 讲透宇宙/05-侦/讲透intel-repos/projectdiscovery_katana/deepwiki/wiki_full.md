# Page: Katana Overview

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

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/katana/main.go](cmd/katana/main.go)
- [internal/runner/executer.go](internal/runner/executer.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [pkg/engine/common/http.go](pkg/engine/common/http.go)

</details>



This document details the central components of Katana that orchestrate the web crawling process. It explains the foundational elements responsible for initializing, configuring, and executing crawls within the system. For information about crawler engines specifically, see [Crawling Engines](#3).

## Overview

Katana's core components provide the infrastructure for initializing crawl operations, handling configurations, and orchestrating the crawling process. These components serve as the bridge between user inputs and the actual crawling functionality.

```mermaid
flowchart TD
    subgraph "Core Components"
        A["Runner"] --- B["Options System"]
        A --- C["Engine Selection"]
        A --- D["NetworkPolicy"]
        A --- E["RunnerState"]
        
        C -.- F["StandardEngine"]
        C -.- G["HybridEngine"]
        
        H["ExecuteCrawling()\nFlow"] --- A
    end
    
    I["User Input"] --> A
    A --> J["Crawl Results"]
```

Sources: [internal/runner/runner.go](), [cmd/katana/main.go]()

## Runner Component

The `Runner` is the central orchestration component that initializes and manages the crawling process. It handles input parsing, crawler initialization, and execution of the crawl operation.

### Structure and Responsibility

The Runner component is defined in [internal/runner/runner.go:25-34]() and consists of:

```mermaid
classDiagram
    class Runner {
        crawlerOptions *types.CrawlerOptions
        stdin bool
        crawler engine.Engine
        options *types.Options
        state *RunnerState
        networkpolicy *networkpolicy.NetworkPolicy
        
        New(options *types.Options) *Runner
        ExecuteCrawling() error
        Close() error
        SaveState(resumeFilename string) error
    }
    
    class RunnerState {
        InFlightUrls *mapsutil.SyncLockMap[string, struct{}]
    }
    
    Runner --> RunnerState
```

Sources: [internal/runner/runner.go](), [internal/runner/executer.go]()

### Initialization Process

The Runner is initialized through the `New()` function, which performs the following steps:

1. Validates the provided options
2. Initializes form fill configuration if needed
3. Creates crawler options from the input options
4. Selects and initializes the appropriate crawler engine (Standard or Hybrid)
5. Sets up network policy for URL validation

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "Main Function"
    participant Runner as "Runner"
    participant Options as "Options Validator"
    participant Engine as "Engine Factory"
    
    User->>Main: Start Katana with parameters
    Main->>Runner: New(options)
    Runner->>Options: validateOptions(options)
    Runner->>Runner: initExampleFormFillConfig()
    Runner->>Runner: types.NewCrawlerOptions(options)
    Runner->>Engine: Select and initialize engine
    alt headless option enabled
        Engine->>Runner: hybrid.New(crawlerOptions)
    else standard mode
        Engine->>Runner: standard.New(crawlerOptions)
    end
    Runner->>Runner: Setup NetworkPolicy
    Runner-->>Main: Return initialized Runner
    Main->>Runner: ExecuteCrawling()
```

Sources: [internal/runner/runner.go:40-144](), [cmd/katana/main.go:29-47]()

## Options System

The Options system manages and validates the configuration for Katana's crawling operations.

### Options Structure

The Options structure is declared in the `pkg/types/options.go` file and holds all user-configurable settings for Katana. This includes:

- Crawl depth, scope, and rate limiting configurations
- Engine-specific settings (standard vs. headless)
- Output format controls
- Request handling parameters

The options are populated from command-line flags, configuration files, or programmatic settings when used as a library.

### Validation Process

Before crawling begins, the options are validated by the `validateOptions()` function in [internal/runner/options.go:20-67](). This ensures:

1. Either max-depth or crawl-duration is specified
2. Input URLs are provided
3. Headless-specific options are only used with headless mode
4. Regular expressions for URL matching/filtering are valid
5. Other logical validations of interdependent options

Sources: [internal/runner/options.go](), [cmd/katana/main.go:97-211]()

## Crawler Options

The `CrawlerOptions` type wraps user options with additional functionality needed by the crawler engines:

```mermaid
classDiagram
    class CrawlerOptions {
        Options *Options
        UniqueFilter Filter
        ScopeManager ScopeManager
        OutputWriter Writer
        RateLimit Limiter
        Wappalyzer Wappalyzer
    }
    
    class Options {
        URLs []string
        Depth int
        Timeout int
        Headers map[string]string
        Scope []string
        OutputFile string
        ...many more fields
    }
    
    CrawlerOptions --> Options
```

This wrapper provides:
- Filtered access to user options
- Utilities for managing crawl scope
- Output writing capabilities
- Rate limiting functionality
- Unique URL filtering

Sources: [internal/runner/runner.go]()

## Network Policy

The Network Policy component validates URLs against inclusion and exclusion rules:

- IP/CIDR range exclusions
- ASN-based exclusions
- Port filtering
- Regular expression-based filtering

```mermaid
flowchart TD
    A["ExecuteCrawling()"] --> B["parseInputs()"]
    B --> C["Process each input URL"]
    C --> D{"networkpolicy.Validate(url)?"}
    D -->|Yes| E["crawler.Crawl(url)"]
    D -->|No| F["Skip excluded host"]
```

Sources: [internal/runner/executer.go:12-46](), [internal/runner/runner.go:107-133]()

## Execution Flow

The `ExecuteCrawling()` method in [internal/runner/executer.go:12-46]() orchestrates the main crawling process:

1. Parses and validates input URLs
2. Creates a parallelized workflow using `sizedwaitgroup`
3. For each valid URL:
   - Validates against network policy
   - Adds the URL to in-flight tracking
   - Launches a goroutine to crawl the URL
   - Marks the URL as completed when done
4. Waits for all crawling operations to complete

```mermaid
sequenceDiagram
    participant Runner
    participant NetworkPolicy
    participant Engine
    participant WaitGroup
    
    Runner->>Runner: parseInputs()
    Runner->>WaitGroup: New(parallelism)
    
    loop For each input URL
        Runner->>NetworkPolicy: Validate(url)
        alt URL is valid
            Runner->>Runner: Add to InFlightUrls
            Runner->>WaitGroup: Add()
            Runner->>Engine: Crawl(url) [goroutine]
            Engine-->>Runner: Crawling completed
            Runner->>Runner: Remove from InFlightUrls
            Runner->>WaitGroup: Done()
        else URL is invalid
            Runner->>Runner: Skip URL
        end
    end
    
    Runner->>WaitGroup: Wait()
```

Sources: [internal/runner/executer.go]()

## HTTP Client Factory

The core components include a common HTTP client factory used by both crawling engines:

```mermaid
flowchart TD
    A["BuildHttpClient()"] --> B["Configure retryable options"]
    B --> C["Set up transport"]
    C --> D{"TLS Impersonation?"}
    D -->|Yes| E["Configure TLS impersonation"]
    D -->|No| F["Standard TLS setup"]
    C --> G{"Proxy configured?"}
    G -->|Yes| H["Set up proxy"]
    G -->|No| I["Direct connection"]
    C --> J["Configure redirect handling"]
    J --> K["Return client"]
```

The HTTP client is built with configurable options including:
- Retry policies
- TLS configuration
- Proxy support
- Custom redirect handling

Sources: [pkg/engine/common/http.go]()

## State Management

Katana maintains state through the `RunnerState` structure, which tracks:

- URLs currently being processed (`InFlightUrls`)

This state can be saved to and loaded from disk to support resumable crawling operations:

```mermaid
flowchart TD
    A["SaveState()"] --> B["Marshal RunnerState to JSON"]
    B --> C["Write to file"]
    
    D["New(options)"] --> E{"Resume mode?"}
    E -->|Yes| F["Read resume file"]
    F --> G["Unmarshal JSON to RunnerState"]
    G --> H["Populate options.URLs from InFlightUrls"]
    E -->|No| I["Create new RunnerState"]
```

Sources: [internal/runner/runner.go:36-38](), [internal/runner/runner.go:154-158](), [cmd/katana/main.go:48-66]()

## Component Interactions

The following diagram illustrates how the core components interact during the initialization and execution phases:

```mermaid
sequenceDiagram
    participant Main
    participant Runner
    participant Options
    participant Engine
    participant HTTP
    
    Main->>Runner: New(options)
    Runner->>Options: validateOptions()
    Runner->>Runner: types.NewCrawlerOptions()
    alt Headless option enabled
        Runner->>Engine: hybrid.New()
    else Standard mode
        Runner->>Engine: standard.New()
    end
    Engine->>HTTP: BuildHttpClient()
    Main->>Runner: ExecuteCrawling()
    Runner->>Runner: parseInputs()
    
    loop For each URL
        Runner->>Engine: Crawl(url)
        Engine->>Engine: Process URL and follow links
        Engine-->>Runner: Crawling complete
    end
    
    Main->>Runner: Close()
    Runner->>Engine: Close()
```

Sources: [cmd/katana/main.go](), [internal/runner/runner.go](), [internal/runner/executer.go]()

## Closing and Cleanup

Katana handles graceful shutdown through:

1. Signal handling via `os.Interrupt` and `syscall.SIGTERM`
2. State saving for resumable operations
3. Resource cleanup via the `Close()` method
4. Removal of temporary files

This ensures proper cleanup of resources and state persistence when the crawler is interrupted.

Sources: [cmd/katana/main.go:48-66](), [internal/runner/runner.go:146-152]()

---

# Page: Crawling Engines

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

# Page: Standard Engine

# Standard Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/common/base.go](pkg/engine/common/base.go)
- [pkg/engine/standard/crawl.go](pkg/engine/standard/crawl.go)
- [pkg/navigation/response.go](pkg/navigation/response.go)

</details>



The Standard Engine is Katana's primary HTTP-based crawling engine that processes web pages without executing JavaScript. It offers high-performance crawling through direct HTTP requests, making it suitable for scenarios where JavaScript rendering is not required or when optimization for speed and resource usage is preferred.

For scenarios requiring JavaScript execution and browser-based interactions, see [Hybrid Engine](#3.2).

## 1. Overview and Architecture

The Standard Engine implements Katana's crawling capabilities using direct HTTP requests rather than a full browser. It follows a pipeline approach for processing web pages, extracting links, and crawling discovered URLs.

```mermaid
flowchart TD
    A["Runner"] --> B["Standard Engine"]
    B --> C["makeRequest()"]
    C --> D["HTTP Client"]
    D --> E["Web Server"]
    E --> D
    D --> C
    C --> F["Response Processing"]
    F --> G["URL Extraction"]
    G --> H["URL Queue"]
    H --> B
    
    subgraph "Common Components"
        I["Scope Validation"]
        J["URL Filtering"]
        K["Output Processing"]
    end
    
    B -.-> I
    B -.-> J
    B -.-> K
```

Sources: [pkg/engine/standard/crawl.go:1-111](), [pkg/engine/common/base.go:28-268]()

## 2. Core Components

The Standard Engine consists of several key components that work together to implement the crawling functionality:

### 2.1 Crawler Structure

The `Crawler` struct in the Standard Engine contains the core logic for HTTP-based crawling. It relies on the `Shared` struct from the common package for functionality shared with the Hybrid Engine.

```mermaid
classDiagram
    class Crawler {
        +Headers map[string]string
        +*Shared
        +makeRequest(session, request) Response
    }
    
    class Shared {
        +Headers map[string]string
        +KnownFiles *KnownFiles
        +Options *CrawlerOptions
        +Enqueue(queue, requests)
        +ValidateScope(URL, root) bool
        +Output(request, response, err)
        +Do(session, doRequest) error
    }
    
    class CrawlSession {
        +Ctx context.Context
        +URL *url.URL
        +Hostname string
        +Queue *queue.Queue
        +HttpClient *retryablehttp.Client
    }
    
    Crawler --> Shared : uses
    Shared --> CrawlSession : creates
```

Sources: [pkg/engine/standard/crawl.go:1-111](), [pkg/engine/common/base.go:28-96](), [pkg/engine/common/base.go:118-190]()

### 2.2 HTTP Request and Response Flow

The Standard Engine's core functionality is in the `makeRequest` method, which handles HTTP requests and processes responses:

```mermaid
sequenceDiagram
    participant Crawler
    participant HttpClient
    participant WebServer
    participant Parser
    
    Crawler->>HttpClient: Create HTTP request with headers
    HttpClient->>WebServer: Send request
    WebServer-->>HttpClient: Return response
    HttpClient-->>Crawler: Process response
    Crawler->>Crawler: Check content uniqueness
    Crawler->>Parser: Parse HTML with goquery
    Parser-->>Crawler: Return parsed document
    Crawler->>Crawler: Extract forms (if enabled)
    Crawler->>Crawler: Return navigation.Response
```

Sources: [pkg/engine/standard/crawl.go:22-111]()

## 3. Key Functionality

### 3.1 HTTP Request Generation and Execution

The Standard Engine creates and sends HTTP requests with appropriate headers, including:
- Custom user-agent
- Request-specific headers
- Global headers defined for the crawler

The engine uses a retryable HTTP client to ensure reliability and handles redirects according to configuration.

```
// Code sample showing how the makeRequest function creates and executes HTTP requests
```

Sources: [pkg/engine/standard/crawl.go:22-70]()

### 3.2 Response Processing

When a response is received, the engine:
1. Reads the response body (limited by the configured body read size)
2. Checks if the content is unique using a content filter
3. Identifies technologies using Wappalyzer (if enabled)
4. Parses the HTML using goquery
5. Extracts form fields (if form extraction is enabled)
6. Creates a structured `navigation.Response` object with all this information

The `navigation.Response` structure contains:

| Field | Description |
|-------|-------------|
| StatusCode | HTTP status code |
| Headers | HTTP response headers |
| Body | Response body content |
| ContentLength | Length of the response |
| Technologies | Detected technologies |
| Forms | Extracted HTML forms |
| Raw | Raw HTTP response |

Sources: [pkg/engine/standard/crawl.go:70-110](), [pkg/navigation/response.go:30-44]()

## 4. URL Processing Pipeline

The Standard Engine uses a shared URL processing pipeline implemented in the common package:

### 4.1 URL Discovery and Validation

URLs are discovered during response parsing and then go through several validation steps:

1. URL format validation
2. Uniqueness check (to avoid crawling the same URL twice)
3. Cycle detection (to prevent crawling loops)
4. Scope validation (to ensure the URL is within the defined scope)
5. Depth checking (to respect the maximum crawl depth)

Only URLs that pass all these checks are added to the crawl queue.

Sources: [pkg/engine/common/base.go:49-86]()

### 4.2 Crawling Execution Flow

The crawling execution is managed by the `Do` method in the `Shared` structure:

```mermaid
flowchart TD
    A["Do() Method"] --> B["Queue.Pop()"]
    B --> C{"URL Valid?"}
    C -->|No| B
    C -->|Yes| D{"Path Valid?"}
    D -->|No| B
    D -->|Yes| E{"In Scope?"}
    E -->|No| B
    E -->|Yes| F["Launch Goroutine"]
    F --> G["RateLimit.Take()"]
    G --> H["Apply Delay (if configured)"]
    H --> I["Execute doRequest (makeRequest)"]
    I --> J["Output Results"]
    J --> K["Parse Response"]
    K --> L["Enqueue New URLs"]
    L --> B
```

Sources: [pkg/engine/common/base.go:194-268]()

## 5. Differences from Hybrid Engine

The Standard Engine differs from the Hybrid Engine in several key ways:

| Feature | Standard Engine | Hybrid Engine |
|---------|----------------|--------------|
| JavaScript Execution | No | Yes |
| Resource Usage | Lower | Higher |
| Speed | Faster | Slower |
| DOM Interaction | Static parsing only | Full browser interaction |
| SPA Support | Limited | Full support |
| Form Submissions | Basic | Advanced |

The Standard Engine is ideal for:
- Scenarios where JavaScript execution is not required
- High-performance crawling with minimal resource usage
- Large-scale crawling tasks where browser overhead would be prohibitive

Sources: [pkg/engine/standard/crawl.go:1-111]()

## 6. Integration with Common Crawler Logic

The Standard Engine relies on several components from the common package:

1. **Shared**: Provides common functionality for both engines, including URL enqueuing, scope validation, and output handling
2. **CrawlSession**: Represents a crawling session for a specific URL, containing context, queue, and HTTP client
3. **DoRequestFunc**: A function type for making requests, implemented by `makeRequest` in the Standard Engine

This shared architecture allows for code reuse while enabling specialized capabilities in each engine.

Sources: [pkg/engine/common/base.go:28-268]()

## 7. Under the Hood: makeRequest Method

The `makeRequest` function is the core of the Standard Engine, responsible for:

1. Creating an HTTP request with appropriate headers and body
2. Executing the request using the retryable HTTP client
3. Reading the response body with size limits
4. Checking content uniqueness
5. Detecting technologies
6. Parsing the HTML using goquery
7. Extracting forms (if enabled)
8. Creating a structured navigation.Response object

This method encapsulates the entire HTTP-based crawling process in a single function.

Sources: [pkg/engine/standard/crawl.go:22-111]()

## 8. Usage Examples

The Standard Engine is used when JavaScript execution is not required or when optimization for speed and resource usage is preferred. It's the default engine in Katana unless headless mode is explicitly requested.

Sources: [pkg/engine/common/base.go:156-176]()

---

# Page: Hybrid Engine

# Hybrid Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/hybrid/crawl.go](pkg/engine/hybrid/crawl.go)
- [pkg/engine/hybrid/hybrid.go](pkg/engine/hybrid/hybrid.go)
- [pkg/engine/standard/standard.go](pkg/engine/standard/standard.go)

</details>



The Hybrid Engine is Katana's headless browser-based crawler implementation that enables crawling of modern web applications with JavaScript-heavy interfaces. Unlike the [Standard Engine](#3.1) which makes direct HTTP requests, the Hybrid Engine utilizes a real browser (Chrome/Chromium) to execute JavaScript, handle dynamic content, and interact with the DOM in a way that simulates actual user browsing.

## Core Architecture

The Hybrid Engine is built around the Go-Rod library, which provides a DevTools Protocol client for Chrome/Chromium. This architecture allows the engine to execute JavaScript, handle single-page applications (SPAs), and extract content from dynamic pages that would otherwise be inaccessible to traditional crawlers.

### Components Diagram

```mermaid
graph TD
    A["HybridEngine"] --> B["go-rod Browser"]
    A --> C["Crawler"]
    C --> D["navigateRequest()"]
    
    B --> E["Chrome/Chromium Browser"]
    D --> F["PageRouter/Hijack"]
    D --> G["DOM Traversal"]
    
    F --> H["Request/Response Interception"]
    G --> I["Shadow DOM Processing"]
    
    H --> J["XHR Request Capture"]
    I --> K["URL Discovery"]
    
    C --> L["URL Processing Queue"]
    K --> L
    J --> L
```

Sources: [pkg/engine/hybrid/hybrid.go:16-29](), [pkg/engine/hybrid/crawl.go:28-43]()

## Initialization Process

The Hybrid Engine initialization involves setting up a Chrome/Chromium browser instance with specific configuration parameters tailored for web crawling. The engine can either connect to an existing Chrome instance via WebSocket URL or launch a new browser process.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant "HybridEngine" as Engine
    participant "ChromeLauncher" as Launcher
    participant "Browser" as Browser
    
    Client->>Engine: New(options)
    
    alt Using Chrome WebSocket URL
        Engine->>Browser: Connect to existing Chrome instance
    else Launch new Chrome instance
        Engine->>Launcher: buildChromeLauncher(options, dataStore)
        Launcher->>Launcher: Configure browser flags
        Launcher->>Browser: Launch()
        Browser-->>Engine: Return WebSocket URL
        Engine->>Browser: Connect
    end
    
    alt Not using Incognito
        Engine->>Browser: Use main browser context
    else Using Incognito
        Engine->>Browser: browser.Incognito()
        Browser-->>Engine: Return incognito browser
    end
    
    Engine->>Engine: Initialize Shared components
    Engine-->>Client: Return configured Crawler
```

Sources: [pkg/engine/hybrid/hybrid.go:31-95]()

## Browser Configuration

The Hybrid Engine provides extensive configuration options for the Chrome/Chromium browser instance:

| Option | Description | Implementation Reference |
|--------|-------------|--------------------------|
| Chrome Data Directory | Custom user data directory for Chrome | [pkg/engine/hybrid/hybrid.go:34-42]() |
| Chrome WebSocket URL | Connect to existing Chrome instance | [pkg/engine/hybrid/hybrid.go:49-51]() |
| System Chrome Path | Use installed Chrome browser | [pkg/engine/hybrid/hybrid.go:139-152]() |
| Show Browser | Display browser UI during crawling | [pkg/engine/hybrid/hybrid.go:154-158]() |
| No Sandbox | Run Chrome without sandbox | [pkg/engine/hybrid/hybrid.go:160-162]() |
| Proxy | Configure proxy for browser requests | [pkg/engine/hybrid/hybrid.go:164-170]() |
| Custom Flags | Additional Chrome command line flags | [pkg/engine/hybrid/hybrid.go:172-174]() |

Sources: [pkg/engine/hybrid/hybrid.go:124-177]()

## Crawling Process

The core of the Hybrid Engine is its ability to navigate to URLs using a real browser, executing JavaScript and processing the resulting DOM to discover new URLs and content.

### The Navigation Request Process

When the Hybrid Engine crawls a URL, it follows a sophisticated process to handle the complexities of modern web applications:

```mermaid
flowchart TD
    A["navigateRequest()"] --> B["Create browser page"]
    B --> C["Add custom headers"]
    C --> D["Set up request/response hijacking"]
    D --> E["Configure timeout"]
    E --> F["Navigate to target URL"]
    F --> G["Wait for page load"]
    G --> H["Wait for network idle"]
    H --> I["Get DOM document"]
    I --> J["Process shadow DOM elements"]
    J --> K["Extract HTML content"]
    K --> L["Extract and process forms"]
    L --> M["Parse response for new URLs"]
    M --> N["Return navigation response"]
```

Sources: [pkg/engine/hybrid/crawl.go:28-244]()

## Key Features

### 1. Request/Response Hijacking

The Hybrid Engine uses a page router to intercept all network requests and responses made by the browser. This allows it to:

- Capture complete request and response data
- Process responses for URL discovery
- Extract XHR requests made by JavaScript
- Detect technologies used on the page

Implementation: [pkg/engine/hybrid/crawl.go:42-169]()

### 2. Shadow DOM Traversal

One of the unique capabilities of the Hybrid Engine is its ability to process Shadow DOM elements:

```mermaid
graph TD
    A["traverseDOMNode()"] --> B["Process current node"]
    B --> C["Process template content"]
    C --> D["Process content document"]
    D --> E["Process child nodes"]
    E --> F["Process shadow roots"]
    F --> G["Process pseudo elements"]
```

The engine traverses the complete DOM tree, including Shadow DOM and pseudo-elements that aren't accessible through regular HTML parsing. This allows it to discover links and content that would be missed by standard crawlers.

Sources: [pkg/engine/hybrid/crawl.go:276-333]()

### 3. Form Extraction

The Hybrid Engine can extract form fields and values from the page, which can be useful for further crawling or security testing:

```
response.Forms = append(response.Forms, utils.ParseFormFields(response.Reader)...)
```

Sources: [pkg/engine/hybrid/crawl.go:233-235]()

### 4. XHR Request Capture

The engine captures XMLHttpRequest (XHR) requests made by JavaScript, which often reveal API endpoints and dynamic content:

```
if e.ResourceType == "XHR" && c.Options.Options.XhrExtraction {
    xhr := navigation.Request{
        URL:    httpreq.URL.String(),
        Method: httpreq.Method,
        Body:   e.Request.PostData,
        // Headers processing...
    }
    xhrRequests = append(xhrRequests, xhr)
}
```

Sources: [pkg/engine/hybrid/crawl.go:133-145]()

## Differences from Standard Engine

| Feature | Standard Engine | Hybrid Engine |
|---------|----------------|---------------|
| Request Method | Direct HTTP requests | Browser-based navigation |
| JavaScript Execution | No | Yes |
| Dynamic Content | Limited | Full support |
| Shadow DOM Access | No | Yes |
| Resource Usage | Low | Higher |
| Speed | Faster | Slower but more thorough |
| XHR Request Discovery | No | Yes |
| Memory Footprint | Low | Higher (requires Chrome) |

Sources: [pkg/engine/standard/standard.go:10-41](), [pkg/engine/hybrid/hybrid.go:16-29]()

## Usage

To use the Hybrid Engine in Katana, you need to specify the `--headless` flag:

```bash
katana --url https://example.com --headless
```

Additional browser-specific options can be configured:

```bash
katana --url https://example.com --headless --chrome-ws-url ws://127.0.0.1:9222/devtools/browser/abc123
katana --url https://example.com --headless --system-chrome --chrome-path /usr/bin/chromium
katana --url https://example.com --headless --show-browser --no-sandbox
```

## Integration with Katana

The Hybrid Engine integrates with Katana's core architecture by implementing the Engine interface, which requires the `Crawl()` and `Close()` methods. This allows Katana to seamlessly switch between Standard and Hybrid engines based on user configuration.

Sources: [pkg/engine/hybrid/hybrid.go:107-122](), [pkg/engine/hybrid/hybrid.go:97-106]()

---

# Page: Configuration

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

# Page: URL Processing Pipeline

# URL Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/integration-test/library.go](cmd/integration-test/library.go)
- [pkg/engine/common/base.go](pkg/engine/common/base.go)
- [pkg/engine/parser/parser.go](pkg/engine/parser/parser.go)
- [pkg/engine/parser/parser_test.go](pkg/engine/parser/parser_test.go)
- [pkg/navigation/request.go](pkg/navigation/request.go)
- [pkg/output/fields.go](pkg/output/fields.go)
- [pkg/output/fields_test.go](pkg/output/fields_test.go)
- [pkg/output/format_json.go](pkg/output/format_json.go)
- [pkg/output/format_screen.go](pkg/output/format_screen.go)
- [pkg/utils/queue/queue.go](pkg/utils/queue/queue.go)
- [pkg/utils/queue/stragegy.go](pkg/utils/queue/stragegy.go)

</details>



This document explains how Katana discovers, processes, and manages URLs throughout the crawling process. It covers the URL flow from initial discovery to output, including validation, prioritization, and processing mechanisms. For information about the crawling engines that actually fetch the content, see [Crawling Engines](#3).

## Overview

The URL Processing Pipeline is a core component of Katana that governs how URLs are discovered, validated, queued, processed, and ultimately output. This pipeline ensures efficient crawling by managing resource allocation and maintaining the crawler's scope.

```mermaid
flowchart TD
    A["URL Sources"] --> B["URL Discovery"]
    B --> C["URL Validation"]
    C --> D["URL Queue"]
    D --> E["URL Processing"]
    E --> F["Response Parsing"]
    F --> G["URL Output"]
    F --> B
    
    subgraph "Sources"
        A1["Command Line Input"]
        A2["HTML Parsing"]
        A3["Header Parsing"]
        A4["JavaScript Parsing"]
        A5["Known Files"]
    end
    A1 --> A
    A2 --> A
    A3 --> A
    A4 --> A
    A5 --> A
```

Sources: [pkg/engine/common/base.go:49-86](), [pkg/engine/parser/parser.go:74-86]()

## Pipeline Components

### 1. URL Discovery

URLs are discovered from multiple sources within HTTP responses:

```mermaid
classDiagram
    class Response {
        Headers
        Body
        StatusCode
    }
    
    class ParserSystem {
        ParseResponse(resp)
        headerParsers[]
        bodyParsers[]
        contentParsers[]
    }
    
    class NavigationRequest {
        URL
        Method
        Depth
        Source
        Tag
        Attribute
    }
    
    Response --> ParserSystem: Input to
    ParserSystem --> NavigationRequest: Generates
```

Katana implements a comprehensive set of parsers to extract URLs from various parts of HTTP responses:

1. **Header parsers**: Extract URLs from HTTP headers like `Content-Location`, `Link`, and `Refresh`
2. **Body parsers**: Extract URLs from HTML elements like `<a>`, `<img>`, `<script>`, etc.
3. **Content parsers**: Extract URLs from JavaScript files, CSS, and other content types

These parsers are defined in `pkg/engine/parser/parser.go` and consolidated in a list called `responseParsers`.

Sources: [pkg/engine/parser/parser.go:16-71](), [pkg/engine/parser/parser.go:74-86]()

### 2. URL Validation and Filtering

Discovered URLs undergo validation and filtering before being added to the crawl queue:

```mermaid
flowchart TD
    A["New URL"] --> B{"Valid URL?"}
    B -->|No| C["Discard"]
    B -->|Yes| D{"Unique URL?"}
    D -->|No| C
    D -->|Yes| E{"In Scope?"}
    E -->|No| F{"Display Out of Scope?"}
    F -->|Yes| G["Output (don't crawl)"]
    F -->|No| C
    E -->|Yes| H{"Max Depth Exceeded?"}
    H -->|Yes| C
    H -->|No| I["Enqueue URL"]
```

Key validation steps include:

1. **URL Syntax**: Verifying the URL has a valid format
2. **Uniqueness**: Ensuring the URL hasn't been processed before
3. **Scope Validation**: Checking if the URL is within the defined scope
4. **Depth Checking**: Verifying the URL doesn't exceed maximum crawl depth

Validation is primarily handled by the `Enqueue` method in `pkg/engine/common/base.go`.

Sources: [pkg/engine/common/base.go:49-86](), [pkg/engine/common/base.go:88-96]()

### 3. URL Queuing System

Katana implements a flexible queuing system to prioritize URL processing:

```mermaid
classDiagram
    class Queue {
        Strategy
        Push(item, priority)
        Pop() chan
        Len() int
    }
    
    class Strategy {
        <<enumeration>>
        BreadthFirst
        DepthFirst
    }
    
    class PriorityQueue {
        Push(item, priority)
        Pop() item
    }
    
    class Stack {
        Push(item)
        Pop() item
    }
    
    Queue --> Strategy: uses
    Queue --> PriorityQueue: if BreadthFirst
    Queue --> Stack: if DepthFirst
```

The Queue supports two strategies:

1. **Breadth-First**: Processes URLs level by level, with lower-priority URLs processed first
2. **Depth-First**: Processes URLs using LIFO (Last In, First Out) order

URLs are pushed into the queue with a priority value (typically the depth), which determines their processing order.

Sources: [pkg/utils/queue/queue.go:9-105](), [pkg/utils/queue/stragegy.go:1-24]()

### 4. URL Processing Workflow

Once a URL is dequeued, it goes through the following processing workflow:

```mermaid
sequenceDiagram
    participant Queue
    participant DoFunc as "Do Function"
    participant Engine as "Crawler Engine"
    participant Parser as "Response Parser"
    participant Output as "Output Writer"
    
    Queue->>DoFunc: Pop URL Request
    Note over DoFunc: Check context errors, validate URL
    DoFunc->>Engine: doRequest(req)
    Engine->>Engine: Make HTTP request or Browser navigation
    Engine-->>DoFunc: Return Response
    DoFunc->>Output: Output(req, resp, err)
    DoFunc->>Parser: ParseResponse(resp)
    Parser-->>DoFunc: Return new URL requests
    DoFunc->>Queue: Enqueue new URLs
```

The `Do` method in `pkg/engine/common/base.go` is responsible for processing URLs from the queue. It:

1. Pops items from the queue
2. Validates URLs before processing
3. Applies rate limiting and delays as configured
4. Calls the appropriate request function (HTTP or browser-based)
5. Outputs results
6. Parses responses to discover new URLs
7. Enqueues new discovered URLs

Sources: [pkg/engine/common/base.go:192-268](), [pkg/engine/common/base.go:156-176]()

### 5. Response Parsing

Response parsing is a critical component that extracts new URLs from HTTP responses:

```mermaid
flowchart TD
    A["HTTP Response"] --> B["Parse Response"]
    B --> C{"Response Type"}
    C -->|"Headers"| D["Parse Headers"]
    C -->|"Body"| E["Parse HTML"]
    C -->|"Content"| F["Parse JS/CSS"]
    
    D --> G["Extract URLs from Headers"]
    E --> H["Extract URLs from HTML Elements"]
    F --> I["Extract URLs from JS/CSS Content"]
    
    G --> J["Navigation Requests"]
    H --> J
    I --> J
    
    J --> K["Return to Crawler"]
```

The parser system is implemented in `pkg/engine/parser/parser.go` and provides specialized parsers for different parts of the response:

1. **Header parsers**: Extract URLs from HTTP response headers
2. **Body parsers**: Extract URLs from HTML elements using the goquery library
3. **Content parsers**: Extract URLs from JavaScript and CSS using regex patterns

Each parser generates `navigation.Request` objects that represent new URLs to be crawled.

Sources: [pkg/engine/parser/parser.go:74-86](), [pkg/engine/parser/parser.go:16-71]()

### 6. Output Processing

Discovered URLs and their responses are processed for output:

```mermaid
classDiagram
    class Result {
        Request
        Response
        Timestamp
        Error
    }
    
    class OutputWriter {
        Write(result)
        WriteErr(error)
    }
    
    class StandardWriter {
        formatJSON(result)
        formatScreen(result)
        formatField(result)
    }
    
    Result --> OutputWriter: Input to
    OutputWriter <|-- StandardWriter: Implementation
```

The output system formats results based on the configured output type:

1. **JSON output**: Formats results as JSON objects
2. **Screen output**: Formats results for terminal display
3. **Field output**: Extracts specific fields from results

The output system also supports custom field extraction using regular expressions.

Sources: [pkg/output/format_screen.go:1-49](), [pkg/output/format_json.go:1-13](), [pkg/output/fields.go:1-269]()

## Custom Field Processing

Katana supports custom field extraction from crawled content:

```mermaid
flowchart TD
    A["HTTP Response"] --> B["customFieldRegexParser"]
    B --> C{"Match RegEx?"}
    C -->|Yes| D["Extract Fields"]
    C -->|No| E["No Custom Fields"]
    D --> F["Add to CustomFields Map"]
    F --> G["Include in Output"]
```

Custom fields allow you to extract specific pieces of information from responses:

1. **Body fields**: Extract data from response bodies using regex patterns
2. **Header fields**: Extract data from response headers using regex patterns
3. **Combined fields**: Extract data from both headers and bodies

This functionality is particularly useful for identifying specific patterns like API keys, email addresses, or other sensitive information during crawling.

Sources: [pkg/engine/parser/parser.go:689-731](), [pkg/output/fields.go:17-33]()

## URL Processing Lifecycle

The complete lifecycle of a URL in the Katana processing pipeline:

```mermaid
stateDiagram-v2
    [*] --> Discovered
    Discovered --> Validated: URL validation
    Validated --> Queued: Enqueue with priority
    Queued --> Processing: Pop from queue
    Processing --> RequestSent: HTTP/Browser request
    RequestSent --> ResponseReceived: Response handling
    ResponseReceived --> URLsExtracted: Parse response
    URLsExtracted --> Discovered: New URLs
    ResponseReceived --> OutputGenerated: Format result
    OutputGenerated --> [*]
```

This lifecycle ensures efficient crawling by:

1. Discovering new URLs from various sources
2. Validating URLs based on configurable criteria
3. Prioritizing URLs using a queue system
4. Processing URLs with appropriate rate limiting
5. Extracting new URLs from responses
6. Generating consistent, configurable output

Sources: [pkg/engine/common/base.go:156-176](), [pkg/engine/common/base.go:192-268](), [pkg/engine/parser/parser.go:74-86](), [pkg/engine/common/base.go:98-116]()

## Customizing the Pipeline

The URL processing pipeline can be customized through various configuration options:

| Option | Description | Impact on Pipeline |
|--------|-------------|-------------------|
| `--depth` | Maximum depth to crawl | Controls when URLs are filtered from the queue |
| `--scope` | Crawling scope definition | Determines which URLs are considered in-scope |
| `--field` | Fields to display in output | Configures the output processor |
| `--strategy` | Queue strategy (depth-first/breadth-first) | Changes how URLs are prioritized |
| `--rate-limit` | Request rate limit | Controls processing speed |
| `--delay` | Delay between requests | Adds intentional delay in processing |

These options can be configured through command-line flags or when using Katana as a library:

```go
options := &types.Options{
    MaxDepth:  2,
    FieldScope: "rdn",
    Strategy: queue.DepthFirst.String(),
    RateLimit: 150,
}
```

Sources: [cmd/integration-test/library.go:24-34]()

## Conclusion

The URL Processing Pipeline is a central component of Katana that manages the discovery, validation, queuing, processing, and output of URLs during crawling. Its modular design allows for flexible configuration and extension, making Katana suitable for a wide range of web crawling scenarios.

Understanding this pipeline is essential for effective use of Katana, especially when customizing its behavior for specific crawling requirements or integrating it into larger security workflows.

---

# Page: Response Parsing

# Response Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/parser/parser.go](pkg/engine/parser/parser.go)
- [pkg/engine/parser/parser_test.go](pkg/engine/parser/parser_test.go)
- [pkg/output/fields.go](pkg/output/fields.go)

</details>



Response parsing is a core component of the Katana web crawler that extracts URLs and relevant information from HTTP responses. This system processes HTTP headers, HTML content, and JavaScript to discover new URLs for crawling, enabling comprehensive web exploration. For information about how discovered URLs are processed, see [URL Discovery](#5.2).

## Architecture Overview

The response parsing system in Katana uses a modular approach with specialized parsers for different parts of HTTP responses. The system is designed to be extensible with a clear separation between parser types.

```mermaid
flowchart TD
    A["Navigation Response"] --> B["ParseResponse()"]
    
    B --> C["Header Parsers"]
    B --> D["Body Parsers"]
    B --> E["Content Parsers"]
    
    C --> F["headerContentLocationParser()"]
    C --> G["headerLinkParser()"]
    C --> H["headerRefreshParser()"]
    
    D --> I["bodyATagParser()"]
    D --> J["bodyLinkHrefTagParser()"]
    D --> K["bodyImgTagParser()"]
    D --> L["... 20+ other parsers"]
    D --> N["customFieldRegexParser()"]
    
    E --> O["scriptJSFileRegexParser()"]
    
    F --> P["Navigation Requests"]
    G --> P
    H --> P
    I --> P
    J --> P
    K --> P
    L --> P
    N --> P
    O --> P
```

Sources: [pkg/engine/parser/parser.go:17-86](https://github.com/projectdiscovery/katana)

## Parser Types and Registration

Katana's parser system defines three main parser types:

1. **Header Parsers**: Extract URLs from HTTP response headers
2. **Body Parsers**: Parse HTML document structure to find URLs
3. **Content Parsers**: Process raw response content for URL extraction

Each parser is registered in the `responseParsers` slice and follows a common function signature that takes a response and returns navigation requests.

```mermaid
classDiagram
    class ResponseParserFunc {
        +func(resp *navigation.Response) []*navigation.Request
    }
    
    class responseParser {
        +parserType responseParserType
        +parserFunc ResponseParserFunc
    }
    
    class responseParserType {
        <<enumeration>>
        headerParser
        bodyParser
        contentParser
    }
    
    responseParser --> ResponseParserFunc
    responseParser --> responseParserType
```

Sources: [pkg/engine/parser/parser.go:17-31](https://github.com/projectdiscovery/katana)

The main entry point for response parsing is the `ParseResponse` function, which iterates through all registered parsers and applies them based on their type and the available response data:

| Parser Type | Required Response Component | Example Parsers |
|-------------|---------------------------|----------------|
| headerParser | `resp.Resp` (HTTP response) | `headerContentLocationParser`, `headerLinkParser` |
| bodyParser | `resp.Reader` (goquery document) | `bodyATagParser`, `bodyImgTagParser` |
| contentParser | `resp.Body` (raw body content) | Custom content parsers |

Sources: [pkg/engine/parser/parser.go:73-86](https://github.com/projectdiscovery/katana)

## Header-Based Parsers

Header parsers extract URLs from HTTP response headers. The system includes parsers for common headers that may contain URLs:

| Header Parser | Target Header | Description |
|---------------|--------------|-------------|
| `headerContentLocationParser` | Content-Location | Extracts alternate locations for the returned resource |
| `headerLinkParser` | Link | Parses Link header values (typically used for preloading, pagination, etc.) |
| `headerRefreshParser` | Refresh | Extracts redirection URLs from Refresh headers |

Here's an example of how the Link header is parsed:

```
Link: </test/resource.css>; rel="preload"
```

The parser extracts `/test/resource.css` and creates a new navigation request with this URL.

Sources: [pkg/engine/parser/parser.go:92-137](https://github.com/projectdiscovery/katana)

## Body-Based Parsers

Body parsers comprise the largest group of parsers in the system. They use the goquery library to parse the HTML document structure and extract URLs from various elements and attributes.

```mermaid
flowchart TD
    A["HTML Document"] --> B["goquery.Document"]
    
    B --> C["Link Elements"]
    B --> D["Media Elements"]
    B --> E["Frame Elements"]
    B --> F["Form Elements"]
    B --> G["Other Elements"]
    
    C --> C1["a[href]"]
    C --> C2["link[href]"]
    
    D --> D1["img[src]"]
    D --> D2["audio[src]"]
    D --> D3["video[src]"]
    
    E --> E1["iframe[src]"]
    E --> E2["frame[src]"]
    
    F --> F1["form[action]"]
    F --> F2["button[formaction]"]
    
    G --> G1["script[src]"]
    G --> G2["object[data]"]
    G --> G3["20+ other element types"]
    
    C1 --> H["Navigation Requests"]
    C2 --> H
    D1 --> H
    D2 --> H
    D3 --> H
    E1 --> H
    E2 --> H
    F1 --> H
    F2 --> H
    G1 --> H
    G2 --> H
    G3 --> H
```

Sources: [pkg/engine/parser/parser.go:142-641](https://github.com/projectdiscovery/katana)

The body parsers can be categorized into several groups:

### Link Element Parsers

Extract URLs from typical linking elements:
- `bodyATagParser`: Parses `<a href>` and `<a ping>` attributes
- `bodyLinkHrefTagParser`: Extracts URLs from `<link href>` tags
- `bodyBaseHrefTagParser`: Gets the base URL from `<base href>` tags

### Media Element Parsers

Extract URLs from various media elements:
- `bodyImgTagParser`: Processes various image attributes (`src`, `srcset`, `dynsrc`, etc.)
- `bodyAudioTagParser`: Extracts URLs from audio elements and nested source elements
- `bodyVideoTagParser`: Parses video sources, poster images, and track sources
- `bodySvgTagParser`: Extracts URLs embedded in SVG elements

### Frame Element Parsers

Process frame-related elements:
- `bodyIframeTagParser`: Extracts URLs from iframe `src` and `srcdoc` attributes
- `bodyFrameTagParser`: Processes frame `src` attributes

### Form Element Parsers

Parse form-related elements:
- `bodyFormTagParser`: Processes form submissions, handling both GET and POST methods
- `bodyButtonFormactionTagParser`: Extracts URLs from button formaction attributes

### Modern Web Framework Parsers

Handle modern web frameworks:
- `bodyHtmxAttrParser`: Processes HTMX attributes like `hx-get`, `hx-post`, `hx-put`, and `hx-patch`

Sources: [pkg/engine/parser/parser.go:143-640](https://github.com/projectdiscovery/katana)

## JavaScript and Content Parsing

Katana also extracts URLs from JavaScript content using regex-based approaches:

- `scriptContentRegexParser`: Extracts URLs from inline script content
- `scriptJSFileRegexParser`: Processes external JavaScript files
- `bodyScrapeEndpointsParser`: Uses regex to find URLs in HTML body content

JavaScript parsing uses utility functions to extract relative endpoints from script content.

Sources: [pkg/engine/parser/parser.go:646-686](https://github.com/projectdiscovery/katana)

## Custom Field Extraction

In addition to URL extraction, Katana supports custom field extraction using regex patterns. This feature enables users to extract specific data patterns from responses, such as:

- Email addresses
- API keys
- Sensitive information
- Custom application-specific patterns

The `customFieldRegexParser` can extract data from:
- Response headers
- Response body
- Entire response (both headers and body)

```mermaid
flowchart LR
    A["HTTP Response"] --> B["customFieldRegexParser()"]
    
    B --> C["Part Selection"]
    
    C --> D["Body"]
    C --> E["Header"]
    C --> F["Response (Both)"]
    
    D --> G["Apply Regex Patterns"]
    E --> G
    F --> G
    
    G --> H["Extract Matched Groups"]
    
    H --> I["Custom Fields Map"]
    
    I --> J["Navigation Request with Custom Fields"]
```

Sources: [pkg/engine/parser/parser.go:689-731](https://github.com/projectdiscovery/katana), [pkg/output/fields.go:261-269](https://github.com/projectdiscovery/katana)

## Navigation Request Creation

The output of each parser is a set of `navigation.Request` objects that contain:
- The discovered URL
- The HTTP method to use
- The source URL
- The depth level
- The tag and attribute that contained the URL
- Any custom fields that were extracted

For most URLs, Katana creates requests using the `NewNavigationRequestURLFromResponse` helper function, which:
1. Resolves relative URLs to absolute URLs
2. Preserves the depth and root hostname information
3. Records the source element (tag and attribute)

Sources: [pkg/engine/parser/parser.go:73-86](https://github.com/projectdiscovery/katana)

## Form Handling

Form parsing deserves special mention as it involves more complex processing:

1. For GET forms, parameters are added to the URL as query parameters
2. For POST forms, parameters are encoded in the request body
3. Different content types are handled appropriately (application/x-www-form-urlencoded, multipart/form-data)
4. Form fields are filled with suggested values

```mermaid
flowchart TD
    A["HTML Form"] --> B["bodyFormTagParser()"]
    
    B --> C{"Method?"}
    
    C -->|"GET"| D["Add Parameters to URL"]
    C -->|"POST"| E["Add Parameters to Body"]
    
    E --> F{"Content Type?"}
    
    F -->|"multipart/form-data"| G["Multipart Encoding"]
    F -->|"application/x-www-form-urlencoded"| H["URL Encoding"]
    
    D --> I["Navigation Request"]
    G --> I
    H --> I
```

Sources: [pkg/engine/parser/parser.go:494-588](https://github.com/projectdiscovery/katana)

## Testing and Validation

The response parsing system is extensively tested with unit tests to ensure correct URL extraction from various HTML structures, HTTP headers, and JavaScript content. These tests validate the parsing logic against known patterns and edge cases.

Sources: [pkg/engine/parser/parser_test.go:16-525](https://github.com/projectdiscovery/katana)

## Integration in the Crawler Pipeline

In the overall Katana architecture, the response parsing system sits between the HTTP client and the URL queue:

1. The crawler fetches a URL
2. The response is passed to `ParseResponse`
3. Parsers extract new URLs and create navigation requests
4. These requests are filtered and added to the crawler's queue
5. The process continues until the queue is empty or limits are reached

This modular design allows Katana to be extended with new parsers without changing the core crawling logic.

---

# Page: URL Discovery

# URL Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/parser/files/request.go](pkg/engine/parser/files/request.go)
- [pkg/engine/parser/files/robotstxt.go](pkg/engine/parser/files/robotstxt.go)
- [pkg/engine/parser/files/sitemapxml.go](pkg/engine/parser/files/sitemapxml.go)
- [pkg/engine/parser/parser.go](pkg/engine/parser/parser.go)
- [pkg/engine/parser/parser_test.go](pkg/engine/parser/parser_test.go)
- [pkg/output/fields.go](pkg/output/fields.go)
- [pkg/utils/jsluice.go](pkg/utils/jsluice.go)
- [pkg/utils/jsluice_test.go](pkg/utils/jsluice_test.go)

</details>



URL Discovery is a core functionality of Katana that extracts and identifies URLs from various sources within web pages and responses. This process is essential for the crawler to navigate websites effectively, find new endpoints, and map the structure of a web application. This document details how Katana discovers URLs across different content types and sources.

For information about how these discovered URLs are parsed once fetched, see [Response Parsing](#5.1).

## 1. URL Discovery Process Overview

Katana employs a multi-faceted approach to URL discovery, extracting URLs from HTTP headers, HTML elements, JavaScript files, and special web files like robots.txt and sitemaps.

```mermaid
flowchart TD
    A["HTTP Response"] --> B["ParseResponse()"]
    B --> C["Header Parsers"]
    B --> D["Body Parsers"]
    B --> E["Content Parsers"]
    
    C --> F["Parse Headers"]
    D --> G["Parse HTML Elements"]
    E --> H["Parse Raw Content"]
    
    F --> I["Extract URLs from Headers"]
    G --> J["Extract URLs from HTML Tags"]
    H --> K["Extract URLs from JS/CSS"]
    
    I --> L["Navigation Requests"]
    J --> L
    K --> L
    
    L --> M["Add to Crawler Queue"]
```

Sources: [pkg/engine/parser/parser.go:74-86]()

## 2. Parser Types

Katana organizes its URL discovery mechanisms into three main types of parsers, each specialized for different parts of HTTP responses:

| Parser Type | Purpose | Examples |
|-------------|---------|----------|
| Header Parsers | Extract URLs from HTTP headers | Content-Location, Link, Refresh |
| Body Parsers | Extract URLs from HTML body elements | a, img, script, iframe tags |
| Content Parsers | Extract URLs from raw response content | JavaScript endpoints, custom regex |

Sources: [pkg/engine/parser/parser.go:21-27](), [pkg/engine/parser/parser.go:35-71]()

### 2.1 Registration of Parsers

The system registers multiple parser functions, each responsible for extracting URLs from specific sources:

```mermaid
classDiagram
    class ResponseParser {
        parserType: responseParserType
        parserFunc: ResponseParserFunc
    }
    
    class ResponseParserFunc {
        <<function>>
        func(resp *navigation.Response) []*navigation.Request
    }
    
    class ResponseParserType {
        <<enum>>
        headerParser
        bodyParser
        contentParser
    }
    
    ResponseParser --> ResponseParserFunc : uses
    ResponseParser --> ResponseParserType : has type
```

Sources: [pkg/engine/parser/parser.go:17-32](), [pkg/engine/parser/parser.go:35-71]()

## 3. Header-Based URL Discovery

Katana extracts URLs from various HTTP headers that commonly contain links or references to other resources.

### 3.1 Header Parser Implementation

The following header parsers are implemented:

1. **Content-Location Parser**: Extracts URLs from the Content-Location header
2. **Link Parser**: Extracts URLs from the Link header (often used for preload, prefetch)
3. **Location Parser**: Extracts URLs from the Location header (used in redirects)
4. **Refresh Parser**: Extracts URLs from the Refresh header (used for timed redirects)

```mermaid
flowchart LR
    A["HTTP Headers"] --> B["Content-Location"]
    A --> C["Link"]
    A --> D["Location"]
    A --> E["Refresh"]
    
    B --> F["headerContentLocationParser()"]
    C --> G["headerLinkParser()"]
    D --> H["headerLocationParser()"]
    E --> I["headerRefreshParser()"]
    
    F --> J["Navigation Requests"]
    G --> J
    H --> J
    I --> J
```

Sources: [pkg/engine/parser/parser.go:88-137]()

## 4. HTML Element Parsing

A significant portion of URL discovery comes from parsing HTML elements that contain references to other resources.

### 4.1 HTML Element Parser Types

Katana implements parsers for a wide range of HTML elements:

```mermaid
flowchart TD
    A["HTML Document"] --> B["Link Elements"]
    A --> C["Media Elements"]
    A --> D["Frame Elements"]
    A --> E["Form Elements"]
    A --> F["Other Elements"]
    
    B --> B1["a tags - href, ping"]
    B --> B2["link tags - href"]
    
    C --> C1["img tags - src, srcset"]
    C --> C2["audio/video tags - src"]
    C --> C3["object tags - data, codebase"]
    
    D --> D1["iframe tags - src, srcdoc"]
    D --> D2["frame tags - src"]
    
    E --> E1["form tags - action"]
    E --> E2["button tags - formaction"]
    
    F --> F1["script tags - src"]
    F --> F2["base tags - href"]
    F --> F3["meta tags - content"]
    F --> F4["svg elements - href"]
```

Sources: [pkg/engine/parser/parser.go:143-641]()

### 4.2 Example: A Tag Parser

Here's how Katana extracts URLs from anchor tags:

```
bodyATagParser finds URLs in <a> elements by extracting:
1. href attribute values
2. ping attribute values (used for tracking clicks)

It creates a navigation request for each discovered URL.
```

Sources: [pkg/engine/parser/parser.go:143-156]()

### 4.3 HTMX Support

Katana also supports modern HTMX attributes for URL discovery:

```
bodyHtmxAttrParser extracts URLs from HTMX attributes:
- hx-get
- hx-post
- hx-put
- hx-patch

This enables discovery of AJAX endpoints in modern web applications.
```

Sources: [pkg/engine/parser/parser.go:605-641]()

## 5. JavaScript URL Discovery

Extracting URLs from JavaScript files requires specialized techniques beyond simple HTML parsing.

### 5.1 Script Content Extraction

Katana employs two approaches for JavaScript URL discovery:

1. **Inline Script Parsing**: Extracts URLs from script tags within HTML
2. **External JS File Analysis**: Analyzes .js files for potential endpoints

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["Inline Scripts"]
    A --> C["External .js Files"]
    
    B --> D["scriptContentRegexParser()"]
    C --> E["scriptJSFileRegexParser()"]
    
    D --> F["Extract relative endpoints"]
    E --> F
    
    F --> G["Navigation Requests"]
```

Sources: [pkg/engine/parser/parser.go:647-677](), [pkg/utils/jsluice.go:1-52]()

### 5.2 JSluice Integration

For more sophisticated JavaScript analysis, Katana integrates the JSluice library:

```
ExtractJsluiceEndpoints uses BishopFox's JSluice to extract endpoints from JavaScript with optimizations:
1. Skip common JS libraries (jQuery, React, etc.)
2. Skip excessively long lines
3. Extract URL patterns from the JavaScript code
```

Sources: [pkg/utils/jsluice.go:22-52]()

## 6. Special File Parsers

Katana includes specialized parsers for common web files that contain valuable URL information.

### 6.1 Robots.txt Parser

The robotsTxtCrawler extracts URLs from robots.txt files:

```mermaid
flowchart TD
    A["robots.txt"] --> B["Request file"]
    B --> C["Parse lines"]
    C --> D["Extract paths from Allow/Disallow directives"]
    D --> E["Create Navigation Requests"]
```

Sources: [pkg/engine/parser/files/robotstxt.go:16-60]()

### 6.2 Sitemap.xml Parser

The sitemapXmlCrawler extracts URLs from XML sitemaps:

```mermaid
flowchart TD
    A["sitemap.xml"] --> B["Request file"]
    B --> C["Parse XML"]
    C --> D["Extract <url> and <sitemap> elements"]
    D --> E["Create Navigation Requests"]
```

Sources: [pkg/engine/parser/files/sitemapxml.go:16-76]()

### 6.3 Known Files Processor

Katana can process multiple special files through a unified interface:

```
KnownFiles struct manages specialized file parsers:
- robotsTxtCrawler for robots.txt
- sitemapXmlCrawler for sitemap.xml

The Request() method fetches and processes these files to discover URLs.
```

Sources: [pkg/engine/parser/files/request.go:8-46]()

## 7. Custom Field Extraction

For advanced use cases, Katana supports custom regular expressions to extract URLs and other data.

### 7.1 Custom Regex Parser

The customFieldRegexParser can extract data using user-defined patterns from:
- Response body
- HTTP headers
- Full response

```mermaid
flowchart TD
    A["HTTP Response"] --> B["customFieldRegexParser()"]
    B --> C["Apply user-defined regex patterns"]
    C --> D["Extract matched strings"]
    D --> E["Store in CustomFields map"]
    E --> F["Create Navigation Request with custom fields"]
```

Sources: [pkg/engine/parser/parser.go:689-731](), [pkg/output/fields.go:17-269]()

## 8. URL Output and Field Processing

After URL discovery, Katana provides flexible options for formatting and outputting the discovered URLs.

### 8.1 Field Formatting

The formatField function processes discovered URLs into various formats:

| Field Name | Description | Example |
|------------|-------------|---------|
| url | Full URL | https://example.com/path?query=value |
| path | URL path | /path |
| fqdn | Fully qualified domain name | example.com |
| rdn | Registered domain name | example.com |
| qurl | URL with query parameters | https://example.com/path?query=value |
| qpath | Path with query parameters | /path?query=value |
| file | Filename from path | file.js |
| dir | Directory from path | /path/to/ |

Sources: [pkg/output/fields.go:97-196]()

## Summary

Katana's URL discovery capabilities are comprehensive, covering extraction from:

1. HTTP headers like Content-Location, Link, and Refresh
2. HTML elements including a, img, script, iframe, and many others
3. JavaScript code through both regex and specialized JSluice analysis
4. Special web files like robots.txt and sitemap.xml
5. Custom user-defined regex patterns

This multi-faceted approach ensures thorough exploration of web applications and maximizes the discovery of endpoints and resources.

Sources: [pkg/engine/parser/parser.go:35-71]()

---

# Page: Output System

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/output/options.go](pkg/output/options.go)
- [pkg/output/output.go](pkg/output/output.go)

</details>



## Purpose and Scope

The Output System in Katana handles how crawling results are processed, formatted, and written to various destinations. This system is responsible for standardizing output formats, implementing filtering mechanisms, and managing response storage. It serves as the final stage in the [URL Processing Pipeline](#5).

Sources: [pkg/output/output.go:33-41]()

## Architecture Overview

The Output System uses a writer-based architecture with a central interface and implementation. 

```mermaid
classDiagram
    class Writer {
        <<interface>>
        +Close() error
        +Write(result *Result) error
        +WriteErr(err *Error) error
    }
    
    class StandardWriter {
        -storeFields []string
        -fields string
        -json bool
        -verbose bool
        -aurora Aurora
        -outputFile *fileWriter
        -outputMutex *sync.Mutex
        -storeResponse bool
        -storeResponseDir string
        -noClobber bool
        -omitRaw bool
        -omitBody bool
        -errorFile *fileWriter
        -matchRegex []*regexp.Regexp
        -filterRegex []*regexp.Regexp
        -extensionValidator *extensions.Validator
        -outputMatchCondition string
        -outputFilterCondition string
        +Write(result *Result) error
        +WriteErr(err *Error) error
        +Close() error
    }
    
    Writer <|.. StandardWriter
```

The `Writer` interface defines the core contract for output handling, while the `StandardWriter` struct implements this interface with various formatting, filtering, and storage capabilities.

Sources: [pkg/output/output.go:33-41](), [pkg/output/output.go:42-62]()

## Data Flow

The following diagram illustrates how data flows through the Output System:

```mermaid
flowchart TD
    A["Crawl Result"] --> B["Output System"]
    B --> C{"Match/Filter Check"}
    C -->|"Passes Filters"| D["Format Result"]
    C -->|"Fails Filters"| Z["Discard"]
    
    D --> E{"Output Format?"}
    E -->|"JSON"| F["JSON Formatter"]
    E -->|"Standard"| G["Screen Formatter"]
    
    F --> H["Output Writers"]
    G --> H
    
    H --> I["Console Output"]
    H --> J["File Output"]
    
    B --> K{"Store Response?"}
    K -->|"Yes"| L["Save Response to File"]
    
    B --> M{"Store Fields?"}
    M -->|"Yes"| N["Extract & Store Fields"]
```

Sources: [pkg/output/output.go:152-230](), [pkg/output/output.go:314-350]()

## Key Components

### Writer Interface

The `Writer` interface is the central abstraction of the Output System, defining three key methods:

- `Write(result *Result) error` - Writes a crawl result
- `WriteErr(err *Error) error` - Writes an error message
- `Close() error` - Closes the writer and any associated resources

Sources: [pkg/output/output.go:33-41]()

### StandardWriter

`StandardWriter` is the primary implementation of the `Writer` interface, handling:

- Output formatting (JSON or human-readable)
- Response storage
- Field extraction and storage
- Output filtering
- Multi-destination output (console, file)

Sources: [pkg/output/output.go:42-62]()

## Configuration Options

The output system can be extensively configured through the `Options` struct:

| Option | Type | Description |
|--------|------|-------------|
| Colors | bool | Enable colored output |
| JSON | bool | Output in JSON format |
| Verbose | bool | Enable verbose output |
| StoreResponse | bool | Store HTTP responses to disk |
| NoClobber | bool | Don't overwrite existing files |
| OmitRaw | bool | Omit raw request/response |
| OmitBody | bool | Omit response body |
| OutputFile | string | Path to output file |
| Fields | string | Custom fields to display |
| StoreFields | string | Fields to extract and store |
| StoreResponseDir | string | Directory for stored responses |
| StoreFieldDir | string | Directory for stored fields |
| FieldConfig | string | Custom field configuration |
| ErrorLogFile | string | File for error logging |
| MatchRegex | []*regexp.Regexp | Regexes to match URLs |
| FilterRegex | []*regexp.Regexp | Regexes to filter URLs |
| ExtensionValidator | *extensions.Validator | Validates file extensions |
| OutputMatchCondition | string | DSL condition to match output |
| OutputFilterCondition | string | DSL condition to filter output |

Sources: [pkg/output/options.go:9-30]()

## Filtering Capabilities

```mermaid
flowchart LR
    A["Result"] --> B{"Extension Filter"}
    B -->|"Pass"| C{"Match Regex"}
    B -->|"Fail"| Z1["Discard"]
    
    C -->|"Match Found"| E{"Filter Regex"}
    C -->|"No Match"| C1{"Match DSL"}
    C1 -->|"Pass"| E
    C1 -->|"Fail"| Z2["Discard"]
    
    E -->|"Filter Found"| Z3["Discard"]
    E -->|"No Filter"| E1{"Filter DSL"}
    E1 -->|"Filtered"| Z4["Discard"]
    E1 -->|"Not Filtered"| F["Output Result"]
```

The Output System provides two primary filtering mechanisms:

1. **Regex-based Filtering**:
   - `matchRegex`: Only include URLs matching these patterns
   - `filterRegex`: Exclude URLs matching these patterns

2. **DSL Expression Filtering**:
   - `outputMatchCondition`: Advanced matching with DSL expressions
   - `outputFilterCondition`: Advanced filtering with DSL expressions

Sources: [pkg/output/output.go:314-350](), [pkg/output/output.go:353-417]()

## Output Formats

### JSON Output

When JSON output is enabled, results are serialized to JSON format for machine readability.

### Custom Field Output

The system supports custom field selection, allowing users to specify which fields to include in the output:

1. Fields are specified as a comma-separated string
2. Custom fields are validated against available field names
3. Field extraction uses reflection to access the specified fields

Sources: [pkg/output/output.go:95-115]()

## Response Storage

The system can store HTTP responses to disk for further analysis:

```mermaid
flowchart TD
    A["Write Method"] --> B{"StoreResponse Enabled?"}
    B -->|"No"| C["Skip Storage"]
    B -->|"Yes"| D["Get Response Filename"]
    D --> E["Create File"]
    E --> F["Write Response"]
    F --> G["Update Index"]
```

Key features:

1. Responses are stored in a configurable directory (default: `katana_response`)
2. An index file tracks stored responses
3. NoClobber option prevents overwriting existing files

Sources: [pkg/output/output.go:122-148](), [pkg/output/output.go:175-193]()

## Integration Points

The Output System integrates with the rest of Katana in several ways:

1. The `Runner` component creates and configures the output writer
2. Crawling engines send results to the writer
3. Parser components may add data to results before they reach the output system

Sources: [pkg/output/output.go:64-150]()

## Use Cases

Common use cases for the Output System include:

1. **Security Analysis**: Saving responses for vulnerability analysis
2. **Content Discovery**: Filtering and formatting discovered URLs
3. **Data Extraction**: Selecting specific fields from responses
4. **Integration**: Using JSON output to pipe results to other tools

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/engine/hybrid/crawl.go](pkg/engine/hybrid/crawl.go)
- [pkg/utils/formfields.go](pkg/utils/formfields.go)
- [pkg/utils/formfields_test.go](pkg/utils/formfields_test.go)
- [pkg/utils/formfill.go](pkg/utils/formfill.go)
- [pkg/utils/formfill_test.go](pkg/utils/formfill_test.go)
- [pkg/utils/jsluice.go](pkg/utils/jsluice.go)
- [pkg/utils/jsluice_test.go](pkg/utils/jsluice_test.go)

</details>



This page documents the advanced capabilities of Katana beyond basic web crawling. Here we cover features like headless browsing, form filling, JavaScript analysis, and other sophisticated functionality that makes Katana a powerful tool for comprehensive web discovery.

For basic information about Katana's architecture and core crawling engines, please see [Architecture](#2) and [Crawling Engines](#3).

## Headless Browsing

Katana's hybrid engine uses headless Chrome for JavaScript-heavy websites that require browser rendering. This enables Katana to crawl single-page applications (SPAs) and JavaScript-driven websites that standard HTTP crawlers cannot effectively process.

```mermaid
flowchart TD
    A["User Input: -u example.com --headless"] --> B["Runner"]
    B --> C["Hybrid Engine"]
    C --> D["rod.Browser (Chrome)"]
    D --> E["navigateRequest()"]
    E --> F["Process Page"]
    F --> G1["Extract Shadow DOM"]
    F --> G2["Wait for JS Execution"]
    F --> G3["Process XHR Requests"]
    F --> G4["Form Detection"]
    G1 --> H["Parse Results"]
    G2 --> H
    G3 --> H
    G4 --> H
    H --> I["Return Response"]
```

The hybrid engine uses headless Chrome to:
1. Execute JavaScript and render the page
2. Access shadow DOM content (often missed by standard crawlers)
3. Wait for page loads and network requests to complete
4. Capture XHR requests initiated by JavaScript
5. Extract content from dynamically generated elements

Sources: [pkg/engine/hybrid/crawl.go:28-245]()

## Automated Form Handling

Katana can detect forms in web pages and intelligently fill them with appropriate values. This enables deeper crawling of websites that require form submissions to access content.

```mermaid
flowchart TD
    A["HTML Page with Forms"] --> B["ParseFormFields()"]
    B --> C["Extract Forms"]
    C --> C1["Form Actions"]
    C --> C2["Form Methods"]
    C --> C3["Form Parameters"]
    
    D["Form Elements"] --> E["ConvertGoquerySelectionToFormField()"]
    E --> E1["FormInput"]
    E --> E2["FormSelect"]
    E --> E3["FormTextArea"]
    
    E1 --> F["FormInputFillSuggestions()"]
    E2 --> G["FormSelectFill()"]
    E3 --> H["FormTextAreaFill()"]
    
    F --> I["Generated Form Values"]
    G --> I
    H --> I
    
    I --> J["Submit Form"]
    J --> K["Crawl New Content"]
```

### Form Field Detection

The system extracts various types of form elements:
- Input fields (text, email, password, checkbox, radio, etc.)
- Select dropdowns
- Textareas

For each field, Katana determines the appropriate value based on:
- Field name
- Field type
- Existing values or constraints (min/max for numbers)
- Placeholder attributes

Sources: [pkg/utils/formfields.go:14-81]()

### Intelligent Form Filling

Katana provides intelligent suggestions for filling form fields:

| Field Type | Fill Strategy |
|------------|---------------|
| Email | Random email at example.org |
| Password | Default secure password |
| Checkbox/Radio | Use predefined value |
| Number/Range | Use value within min/max constraints |
| Color | Default color value |
| Select | Use selected option or first option |
| Textarea | Default placeholder text |

Default values can be customized through the form configuration settings.

Sources: [pkg/utils/formfill.go:65-193]()

## JavaScript Analysis

Katana includes advanced JavaScript analysis capabilities to extract hidden endpoints, API URLs, and other valuable information from JavaScript files.

```mermaid
flowchart TD
    A["JavaScript Files"] --> B["IsPathCommonJSLibraryFile()"]
    B -->|"Common Library (Skip)"| C["Skipped JS Libraries"]
    B -->|"Application JS"| D["ExtractJsluiceEndpoints()"]
    D --> E["jsluice.Analyzer"]
    E --> F["Extract URLs"]
    F --> G["URL Collection"]
    G --> H["Add to Crawler Queue"]
```

### JavaScript Endpoint Extraction

Katana uses the `jsluice` library to extract endpoints from JavaScript files. The extraction process:

1. Filters out common JavaScript libraries to reduce noise
2. Parses JavaScript code to identify URL patterns
3. Categorizes discovered URLs by type
4. Adds relevant URLs to the crawling queue

The system can detect various types of endpoints:
- API endpoints
- WebSocket URLs
- Asset paths
- Configuration URLs

Sources: [pkg/utils/jsluice.go:26-52]()

## XHR Request Capture

The hybrid engine can intercept and record XHR (XMLHttpRequest) calls made by JavaScript on a page. This is particularly valuable for discovering API endpoints that may not be directly visible in the HTML.

```mermaid
sequenceDiagram
    participant Browser as "Headless Browser"
    participant Router as "PageRouter (Hijack)"
    participant Handler as "FetchRequestPaused Handler"
    participant Processor as "Response Processor"
    participant Queue as "Crawler Queue"
    
    Browser->>Router: Start Navigation
    Router->>Router: SetPattern("*")
    Browser->>Router: Request Paused Event
    Router->>Handler: Process Request
    Handler->>Handler: Extract URL & Headers
    Handler->>Handler: Check if XHR
    Handler->>Processor: Process Response
    Processor->>Queue: Enqueue URLs
    Handler->>Router: Continue Request
```

When XHR extraction is enabled (`--xhr-extraction`), the hybrid engine:
1. Intercepts all network requests made during page navigation
2. Identifies XHR requests based on resource type
3. Extracts URL, method, headers, and body
4. Stores and processes these requests like other discovered URLs

This provides visibility into AJAX calls and API interactions that traditional crawlers miss.

Sources: [pkg/engine/hybrid/crawl.go:48-145]()

## Shadow DOM Access

Modern web applications often use Shadow DOM to encapsulate components. The hybrid engine can access this content by traversing the DOM completely, including Shadow DOM elements.

```mermaid
flowchart TD
    A["DOM Node"] --> B["traverseDOMNode()"]
    B --> C["Process Current Node"]
    B --> D["Process Template Content"]
    B --> E["Process Content Document"]
    B --> F["Process Children"]
    B --> G["Process Shadow Roots"]
    B --> H["Process Pseudo Elements"]
    C --> I["Extract URLs"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["Add to Crawler Queue"]
```

The Shadow DOM traversal:
1. Builds a pseudo-HTML representation of the complete DOM
2. Includes template content, content documents, and children
3. Processes Shadow DOM roots that are normally inaccessible
4. Handles pseudo-elements that may contain relevant content
5. Parses the constructed representation to extract URLs

This allows Katana to discover content that is hidden within component encapsulation.

Sources: [pkg/engine/hybrid/crawl.go:276-333]()

## Technology Detection

Katana can identify technologies used by websites through header and body analysis, which is useful for security assessments and understanding the technology stack.

When enabled, the crawler:
1. Analyzes HTTP headers for technology fingerprints
2. Examines HTML body content for framework signatures
3. Identifies JavaScript libraries and frameworks
4. Records detected technologies with crawled results

This information can be used to identify potential vulnerabilities or to focus testing on specific technologies.

Sources: [pkg/engine/hybrid/crawl.go:106-113]()

## Custom Headers and Browser Configuration

Katana's hybrid engine supports configuring the headless browser with custom headers, user agents, and other settings to mimic different clients or bypass security checks.

The system:
1. Sets custom headers for all requests
2. Configures user agent appropriately
3. Ensures headers are applied consistently across all requests
4. Properly handles browser configuration for accurate request representation

Sources: [pkg/engine/hybrid/crawl.go:247-274]()

## Integration with Output System

All data extracted through these advanced features is integrated with Katana's output system, allowing for consistent reporting regardless of the crawling method used.

Advanced features contribute the following to output:
- Discovered URLs from JavaScript analysis
- Form structures and parameters
- XHR request details
- Shadow DOM content
- Detected technologies

For information on how these outputs are formatted and processed, see [Output System](#6).

## Summary of Advanced Features

| Feature | Description | Configuration Flag |
|---------|-------------|-------------------|
| Headless Browsing | Uses Chrome to crawl JavaScript-heavy sites | `--headless` |
| Form Filling | Automatically fills and submits forms | `--form-extraction` |
| JavaScript Analysis | Extracts endpoints from JS files | Enabled by default |
| XHR Capture | Records AJAX requests made by the page | `--xhr-extraction` |
| Shadow DOM Access | Accesses encapsulated DOM content | Included with headless |
| Technology Detection | Identifies technologies used by sites | `--tech-detection` |

These advanced features work together to provide comprehensive web discovery capabilities, especially for modern web applications where traditional crawling approaches fall short.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/dockerhub-push.yml](.github/workflows/dockerhub-push.yml)
- [.github/workflows/release-binary.yml](.github/workflows/release-binary.yml)
- [Dockerfile](Dockerfile)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the various methods for deploying Katana, a fast web crawling system, in different environments. It covers installation options, containerization strategies, and deployment considerations. For information about Katana's architecture and components, see [Architecture](#2).

## Installation Methods

Katana can be deployed through multiple methods, each suited for different environments and use cases.

```mermaid
flowchart TD
    subgraph "DeploymentOptions"
        A["Binary Installation"] --> A1["Pre-built Binaries"]
        A --> A2["Build from Source"]
        B["Container Deployment"] --> B1["Docker"]
        C["CI/CD Integration"] --> C1["GitHub Actions"]
    end
```

Sources: [Dockerfile](), [.github/workflows/release-binary.yml](), [.github/workflows/dockerhub-push.yml]()

### Binary Installation

Pre-built binaries are available for various operating systems:

| Operating System | Architectures | Release Workflow |
|------------------|---------------|------------------|
| Linux            | amd64, arm64  | goreleaser       |
| macOS            | amd64, arm64  | goreleaser       |
| Windows          | amd64         | goreleaser       |

To install Katana from binaries:

1. Download the appropriate binary for your system from the [GitHub Releases page](https://github.com/projectdiscovery/katana/releases)
2. Extract the archive
3. Move the binary to a location in your PATH

Sources: [.github/workflows/release-binary.yml:9-82]()

### Docker Deployment

Katana provides official Docker images that include all necessary dependencies, including Chromium for headless browsing capability.

#### Docker Image Structure

```mermaid
flowchart TD
    subgraph "KatanaDockerImage"
        A["Alpine Base Image"] --> B["Installed Dependencies"]
        B --> B1["bind-tools"]
        B --> B2["ca-certificates"]
        B --> B3["chromium"]
        A --> C["Katana Binary"]
        C --> D["ENTRYPOINT"]
    end
```

Sources: [Dockerfile:8-12]()

#### Basic Docker Usage

```bash
# Basic usage
docker run projectdiscovery/katana -u https://example.com

# With volume mounting for output
docker run -v $(pwd):/output projectdiscovery/katana -u https://example.com -o /output/results.txt
```

Sources: [Dockerfile]()

## Docker Image Architecture

The Katana Docker image uses a multi-stage build process to create an optimized container:

```mermaid
flowchart TD
    subgraph "BuildStage"
        A["golang:1.23-alpine"] --> B["Install Build Dependencies"]
        B --> B1["git"]
        B --> B2["gcc"]
        B --> B3["musl-dev"]
        B --> C["Copy Source Code"]
        C --> D["Download Go Modules"]
        D --> E["Build Katana Binary"]
    end
    
    subgraph "FinalStage"
        F["alpine:3.20.3"] --> G["Install Runtime Dependencies"]
        G --> G1["bind-tools"]
        G --> G2["ca-certificates"]
        G --> G3["chromium"]
        E --> H["Copy Binary from Build Stage"]
        H --> I["Set ENTRYPOINT to katana"]
    end
```

Sources: [Dockerfile:1-12]()

The multi-stage build approach provides several advantages:
- Smaller final image size
- Only necessary runtime dependencies included
- Separation of build and runtime environments

## CI/CD Pipeline

Katana employs GitHub Actions for continuous integration and delivery, automatically building and publishing releases.

```mermaid
flowchart TD
    A["New Git Tag (v*)"] --> B["Release Binary Workflow"]
    B --> C1["Build for Linux"]
    B --> C2["Build for macOS"]
    B --> C3["Build for Windows"]
    C1 --> D["GitHub Release"]
    C2 --> D
    C3 --> D
    D --> E["Docker Push Workflow"]
    E --> F["Build Multi-architecture Images"]
    F --> G["Push to Docker Hub"]
    G --> G1["Tag: latest"]
    G --> G2["Tag: version specific"]
```

Sources: [.github/workflows/release-binary.yml:1-82](), [.github/workflows/dockerhub-push.yml:1-40]()

### Binary Release Process

The binary release workflow:
1. Triggers when a new tag with pattern "v*" is pushed
2. Builds executables for multiple platforms (Linux, macOS, Windows)
3. Uses goreleaser to package and publish releases to GitHub
4. Supports both amd64 and arm64 architectures for Linux and macOS

Sources: [.github/workflows/release-binary.yml:9-82]()

### Docker Image Publication

The Docker publication workflow:
1. Triggers after the binary release workflow completes
2. Builds multi-architecture Docker images (amd64, arm64)
3. Publishes images to Docker Hub with appropriate tags
4. Uses the version from the GitHub release as the Docker image tag

Sources: [.github/workflows/dockerhub-push.yml:1-40]()

## Deployment Considerations

### System Requirements

Minimum requirements for running Katana:

| Deployment Method | CPU     | RAM   | Storage | Notes                                |
|-------------------|---------|-------|---------|--------------------------------------|
| Binary            | 1 core  | 512MB | 100MB   | More resources needed for large crawls |
| Docker            | 2 cores | 1GB   | 500MB   | Includes Docker overhead and Chromium |

### Headless Browser Support

When deploying Katana with headless browser support:

1. For binary installations, ensure Chromium/Chrome is installed on the host system
2. For Docker deployment, Chromium is pre-installed in the container

The Docker image includes Chromium by default, making it ready for headless browser crawling without additional configuration.

Sources: [Dockerfile:9]()

### Security Considerations

For secure deployment:

1. Run with appropriate permissions
2. Follow the security policy for reporting vulnerabilities
3. Keep Katana and its dependencies updated

Sources: [SECURITY.md:1-5]()

## Dependency Management

Katana uses GitHub's Dependabot for automatic dependency updates:

- Go modules are updated weekly
- Docker base images are updated weekly
- GitHub Actions dependencies are maintained automatically

This ensures that deployments remain secure and up-to-date with the latest dependency versions.

Sources: [.github/dependabot.yml:1-45]()

## Related Pages

- For understanding Katana's architecture and components, see [Architecture](#2)
- For configuration options, see [Configuration](#4)
- For using Katana as a library in your applications, see [Using Katana as a Library](#10)

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/lint-test.yml](.github/workflows/lint-test.yml)
- [go.mod](go.mod)

</details>



This guide provides detailed information for developers who want to contribute to or extend the Katana web crawler. It covers setting up a development environment, understanding the project structure, contribution guidelines, and common development tasks.

For information about using Katana as a library in other Go applications, see [Using Katana as a Library](#10).

## Setting Up a Development Environment

### Prerequisites

- Go 1.21 or later
- Git
- For headless browser functionality: Chrome/Chromium installed
- golangci-lint (for code quality checks)

### Getting the Source Code

```bash
git clone https://github.com/projectdiscovery/katana.git
cd katana
```

### Building from Source

```bash
# Build the main binary
cd cmd/katana
go build .

# For development with race condition detection
go build -race .

# Install to GOPATH
go install
```

Sources: [.github/workflows/build-test.yml:32-48]()

## Project Structure

Katana follows a modular architecture with clear separation of concerns. The high-level project structure is organized as follows:

```mermaid
graph TD
    A["cmd/katana"] --> B["internal/runner"]
    B --> C["pkg/engine"]
    C --> D["pkg/engine/standard"]
    C --> E["pkg/engine/hybrid"]
    C --> F["pkg/engine/common"]
    B --> G["pkg/types"]
    F --> H["pkg/engine/parser"]
    F --> I["pkg/navigation"]
    F --> J["pkg/output"]
    H --> I
    D --> H
    E --> H
```

Key directories:

| Directory | Purpose |
|-----------|---------|
| `cmd/katana` | Main executable entry point |
| `internal/runner` | Orchestrates the crawling process |
| `pkg/engine` | Contains crawler engines |
| `pkg/engine/standard` | HTTP-based crawling engine |
| `pkg/engine/hybrid` | Headless browser-based crawling engine |
| `pkg/engine/common` | Shared functionality between engines |
| `pkg/engine/parser` | Response parsing functionality |
| `pkg/navigation` | URL processing and request handling |
| `pkg/output` | Results formatting and output |
| `pkg/types` | Common data structures and interfaces |
| `integration_tests` | Integration testing framework |

Sources: [.github/workflows/build-test.yml:27-40](), [go.mod:1-151]()

## Development Workflow

The recommended workflow for contributing to Katana is illustrated in the following diagram:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests Locally"]
    E -->|Tests Pass| F["Create Pull Request"]
    E -->|Tests Fail| D
    F --> G["Code Review"]
    G -->|Changes Requested| D
    G -->|Approved| H["Merge to Dev"]
```

Sources: [.github/workflows/lint-test.yml:1-30](), [.github/workflows/build-test.yml:1-51]()

## Continuous Integration

Katana uses GitHub Actions for continuous integration, which automatically runs on pull requests:

```mermaid
flowchart TD
    A["Pull Request Created"] --> B["Lint Tests"]
    A --> C["Build Tests"]
    C --> D["Unit Tests"]
    C --> E["Integration Tests"]
    C --> F["Race Condition Tests"]
    B -->|All Pass| G["Ready for Review"]
    D -->|All Pass| G
    E -->|All Pass| G
    F -->|All Pass| G
```

Sources: [.github/workflows/lint-test.yml:1-30](), [.github/workflows/build-test.yml:1-51]()

## Code Architecture for Developers

The following diagram shows the key components and their relationships in the Katana codebase:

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
    
    class Parser {
        +ParseResponse()
        +extractURLs()
        +extractForms()
    }
    
    class Navigation {
        +Request struct
        +Response struct
    }
    
    class Options {
        +URLs []string
        +Depth int
        +Timeout int
        +Headers map[string]string
        +Scope []string
        +OutputFile string
    }
    
    Runner --> Engine : creates
    Engine <|.. StandardEngine : implements
    Engine <|.. HybridEngine : implements
    StandardEngine --> Parser : uses
    HybridEngine --> Parser : uses
    Parser --> Navigation : creates
    Runner --> Options : configures
```

Sources: [go.mod:1-151]()

## Adding New Features

When adding new features to Katana, follow these general steps:

1. **Identify Component**: Determine which component needs to be modified
2. **Interface Compatibility**: Ensure changes maintain interface compatibility
3. **Testing**: Add appropriate unit and integration tests
4. **Documentation**: Update documentation to reflect changes

### Extending Crawling Capabilities

To extend crawling capabilities, you will typically work with one of the following components:

```mermaid
flowchart TD
    A["New Crawling Feature"] --> B{"Feature Type?"}
    B -->|"URL Discovery"| C["Modify pkg/engine/parser"]
    B -->|"Browser Interactions"| D["Modify pkg/engine/hybrid"]
    B -->|"HTTP Handling"| E["Modify pkg/engine/standard"]
    B -->|"Output Format"| F["Modify pkg/output"]
    B -->|"Request Filtering"| G["Modify pkg/navigation"]
```

Sources: [go.mod:1-151]()

## Testing Your Changes

Katana has several levels of tests that should be run when making changes:

### Unit Tests

```bash
# Run all unit tests
go test ./...

# Run tests for a specific package
go test ./pkg/engine/parser
```

### Integration Tests

```bash
# Run integration tests
cd integration_tests
bash run.sh
```

Sources: [.github/workflows/build-test.yml:28-40]()

## Dependency Management

Katana uses Go modules for dependency management. Key dependencies include:

| Dependency | Purpose |
|------------|---------|
| github.com/go-rod/rod | Headless browser automation |
| github.com/PuerkitoBio/goquery | HTML document parsing |
| github.com/BishopFox/jsluice | JavaScript analysis |
| github.com/projectdiscovery/retryablehttp-go | Resilient HTTP client |
| github.com/projectdiscovery/gologger | Logging functionality |
| github.com/projectdiscovery/wappalyzergo | Technology detection |

To add a new dependency:

```bash
go get github.com/example/dependency
```

To update dependencies:

```bash
go get -u ./...
# Or for a specific dependency
go get -u github.com/example/dependency
```

Sources: [go.mod:5-30]()

## Pull Request Guidelines

When submitting pull requests to Katana:

1. **Branch from Dev**: Always branch from and target the `dev` branch
2. **Lint Your Code**: Ensure code passes linting checks
3. **Test Coverage**: Include tests for new functionality
4. **Descriptive PR**: Provide a clear description of changes
5. **Focused Changes**: Keep PRs focused on a single issue/feature

Sources: [.github/workflows/lint-test.yml:3-10]()

## Common Development Tasks

### Implementing a New URL Discovery Method

1. Add the URL extraction logic to `pkg/engine/parser`
2. Ensure proper URL filtering and validation
3. Add tests for the new extraction method
4. Update documentation

### Adding Support for New Output Format

1. Extend the output writer in `pkg/output`
2. Implement format-specific writer
3. Add option to select the new format
4. Add tests for the new format

### Modifying Browser Behavior

1. Update the browser handling code in `pkg/engine/hybrid`
2. Consider browser compatibility across platforms
3. Test with various configurations and websites
4. Document any new browser-specific options

Sources: [go.mod:1-151]()

## Code Quality Checks

Katana uses golangci-lint for code quality checks. Run it locally before submitting PRs:

```bash
golangci-lint run
```

The specific lint configuration used in CI is defined in the workflow file.

Sources: [.github/workflows/lint-test.yml:25-29]()

## Performance Considerations

When developing for Katana, keep these performance considerations in mind:

1. **Memory Usage**: Crawling can consume significant memory, especially with large sites
2. **Concurrency**: Properly manage goroutines to avoid resource exhaustion
3. **Rate Limiting**: Respect the rate limiting settings to avoid overloading targets
4. **Resource Cleanup**: Ensure all resources (connections, files, etc.) are properly closed

## Building for Distribution

To build Katana for distribution:

```bash
# For the current platform
cd cmd/katana
go build .

# For a specific platform (example: Linux)
GOOS=linux GOARCH=amd64 go build .
```

Sources: [.github/workflows/build-test.yml:32-34]()

## Troubleshooting Development Issues

Common development issues and their solutions:

| Issue | Solution |
|-------|----------|
| Build errors | Ensure Go 1.21+ is installed and GOPATH is correctly set |
| Test failures | Check if Chrome/Chromium is installed for headless browser tests |
| Linting errors | Run `golangci-lint run` locally to identify and fix issues |
| Dependency issues | Run `go mod tidy` to clean up and organize dependencies |

For additional troubleshooting information, see [Troubleshooting and FAQs](#11).

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a comprehensive overview of the external libraries and packages that Katana relies on to function properly. Understanding these dependencies is crucial for developers who want to contribute to the project, understand how different components interact, or use Katana as a library in their own applications. For information about using Katana as a library, see [Using Katana as a Library](#10).

## 1. Dependency Overview

Katana utilizes a variety of dependencies to power its web crawling capabilities. These dependencies can be categorized based on their functionality and purpose within the system.

### Dependency Categories

```mermaid
flowchart TD
    katana["Katana Web Crawler"]
    
    katana --> core["Core Crawling Dependencies"]
    katana --> http["HTTP & Networking"]
    katana --> parsing["Parsing & Analysis"]
    katana --> util["Utility Libraries"]
    katana --> output["Output & Formatting"]
    katana --> testing["Testing"]
    
    core --> rod["go-rod/rod\n(Headless Browser)"]
    core --> fastdialer["projectdiscovery/fastdialer\n(Network Connections)"]
    core --> ratelimit["projectdiscovery/ratelimit\n(Request Rate Limiting)"]
    
    http --> retryablehttp["projectdiscovery/retryablehttp-go\n(HTTP Client)"]
    http --> networkpolicy["projectdiscovery/networkpolicy\n(Network Controls)"]
    
    parsing --> goquery["PuerkitoBio/goquery\n(HTML Parsing)"]
    parsing --> jsluice["BishopFox/jsluice\n(JavaScript Analysis)"]
    parsing --> wappalyzer["projectdiscovery/wappalyzergo\n(Tech Detection)"]
    parsing --> srcset["lukasbob/srcset\n(Image Srcset Parsing)"]
    
    util --> hmap["projectdiscovery/hmap\n(HashMap Implementation)"]
    util --> dsl["projectdiscovery/dsl\n(Expression Evaluation)"]
    util --> goflags["projectdiscovery/goflags\n(CLI Options)"]
    util --> gologger["projectdiscovery/gologger\n(Logging)"]
    util --> sizedwaitgroup["remeh/sizedwaitgroup\n(Concurrency Control)"]
    
    output --> jsoniter["json-iterator/go\n(JSON Processing)"]
    output --> yaml["gopkg.in/yaml.v3\n(YAML Processing)"]
    output --> aurora["logrusorgru/aurora\n(Terminal Colors)"]
    
    testing --> testify["stretchr/testify\n(Testing Framework)"]
```

Sources: [go.mod:5-30]()

## 2. Core Crawling Dependencies

These dependencies form the foundation of Katana's crawling capabilities, enabling both standard HTTP-based crawling and headless browser-based crawling.

### 2.1 Headless Browser Automation

Katana's hybrid engine relies on `go-rod/rod` for headless browser automation, allowing it to execute JavaScript and interact with dynamic web content.

```mermaid
graph TD
    A["Hybrid Engine"] --> B["go-rod/rod"]
    B --> C["Chrome/Chromium Browser"]
    B --> D["DOM Navigation"]
    B --> E["JavaScript Execution"]
    B --> F["Event Handling"]
    
    subgraph "Key Rod Components"
        D
        E
        F
        G["Screenshot Capture"]
        H["Browser Pool Management"]
    end
```

**Key functionalities provided by go-rod:**
- Browser automation and control
- DOM element selection and manipulation
- JavaScript execution in page context
- Handling of browser events
- Management of browser resources

Sources: [go.mod:8]()

### 2.2 Network Connection Management

`projectdiscovery/fastdialer` provides optimized network connection handling with features like connection reuse and DNS caching.

**Main capabilities:**
- Connection pooling for performance
- DNS caching to reduce lookup times
- Configurable timeout handling
- Support for custom resolvers

Sources: [go.mod:15]()

### 2.3 Rate Limiting

`projectdiscovery/ratelimit` manages request rates to prevent overwhelming target servers and avoid IP blocking/banning.

**Features:**
- Global rate limiting across all targets
- Per-host rate limiting
- Configurable limit policies
- Thread-safe implementation

Sources: [go.mod:20]()

## 3. HTTP and Networking Libraries

These dependencies handle the HTTP communication, request construction, and response processing.

### 3.1 HTTP Client

```mermaid
flowchart TD
    A["Katana Crawler"] -->|"uses"| B["retryablehttp-go"]
    B -->|"provides"| C["Automatic Retries"]
    B -->|"provides"| D["Configurable Timeouts"]
    B -->|"provides"| E["Custom Headers"]
    B -->|"provides"| F["Redirect Handling"]
    B -->|"provides"| G["Error Handling"]
    
    C -->|"helps with"| H["Network Instability"]
    D -->|"prevents"| I["Request Hangs"]
    E -->|"enables"| J["Identity Customization"]
    F -->|"supports"| K["Crawling Across Domains"]
    G -->|"improves"| L["Robustness"]
```

`projectdiscovery/retryablehttp-go` provides a robust HTTP client with automatic retry capabilities, crucial for reliable web crawling.

**Key features:**
- Automatic retry on temporary network errors
- Configurable retry policy
- Request/response logging
- Custom header support
- Proxy support

Sources: [go.mod:21]()

### 3.2 Network Policy Enforcement

`projectdiscovery/networkpolicy` enforces constraints on network connections, ensuring the crawler follows the defined scope and security policies.

**Functionalities:**
- IP range restrictions
- Domain scope enforcement
- Request filtering
- Connection security policies

Sources: [go.mod:128]()

## 4. Parsing and Analysis Dependencies

These libraries enable Katana to parse and analyze various web content types.

### 4.1 HTML Parsing

```mermaid
graph TD
    A["Response HTML"] -->|"fed into"| B["goquery Parser"]
    B -->|"extracts"| C["Links"]
    B -->|"extracts"| D["Forms"]
    B -->|"extracts"| E["Images"]
    B -->|"extracts"| F["Scripts"]
    B -->|"extracts"| G["Metadata"]
    
    C -->|"added to"| H["Crawl Queue"]
    D -->|"processed by"| I["Form Handler"]
    F -->|"analyzed by"| J["JavaScript Analyzer"]
```

`PuerkitoBio/goquery` provides jQuery-like syntax for HTML parsing and manipulation in Go, making it easy to extract links and other elements from web pages.

**Main uses in Katana:**
- Selecting and extracting HTML elements
- Navigating HTML document structure
- Extracting attributes from HTML tags
- Processing forms and inputs

Sources: [go.mod:7]()

### 4.2 JavaScript Analysis

`BishopFox/jsluice` extracts valuable information from JavaScript files, including:
- Hidden endpoints
- API keys
- Hard-coded credentials
- Internal URLs
- Configuration data

Sources: [go.mod:6]()

### 4.3 Technology Detection

`projectdiscovery/wappalyzergo` identifies web technologies, frameworks, and libraries used by websites based on their response characteristics.

**Detectable components:**
- Web servers (Apache, Nginx, etc.)
- Programming languages (PHP, Ruby, etc.)
- JavaScript frameworks (React, Angular, Vue, etc.)
- Content management systems (WordPress, Drupal, etc.)
- Analytics tools and widgets

Sources: [go.mod:23]()

### 4.4 Image Source Set Parsing

`lukasbob/srcset` parses HTML `srcset` attributes to extract image URLs from responsive image definitions.

Sources: [go.mod:11]()

## 5. Utility Libraries

These dependencies provide general-purpose functionality used throughout the codebase.

### 5.1 Data Structures

```mermaid
flowchart LR
    A["Katana Core"] -->|"stores unique URLs"| B["hmap"]
    A -->|"tracks scope"| C["mapcidr"]
    
    B -->|"implements"| D["Persistent Storage"]
    B -->|"implements"| E["In-Memory Storage"]
    B -->|"provides"| F["Thread-Safe Access"]
    
    C -->|"manages"| G["IP Ranges"]
    C -->|"validates"| H["URL Against Scope"]
```

`projectdiscovery/hmap` provides high-performance hashmap implementations with optional persistence capabilities.

**Features:**
- In-memory and on-disk map storage
- Thread-safe operations
- High performance for lookups
- Support for custom serialization

Sources: [go.mod:18]()

### 5.2 Command Line Parsing

`projectdiscovery/goflags` handles command-line argument parsing, configuration file reading, and environment variable integration.

**Capabilities:**
- Structured flag definition
- Automatic help text generation
- Support for multiple input sources
- Strong typing for configuration options

Sources: [go.mod:16]()

### 5.3 Logging System

`projectdiscovery/gologger` provides a structured logging system with support for different output formats and verbosity levels.

**Features:**
- Multiple log levels (info, warning, error, etc.)
- Colored terminal output
- Silent mode for non-interactive use
- Structured logging capabilities

Sources: [go.mod:17]()

### 5.4 Concurrency Control

`remeh/sizedwaitgroup` extends Go's standard `sync.WaitGroup` with a size limit to control concurrent goroutines.

**Key benefit:** Prevents resource exhaustion by limiting the number of concurrent operations.

Sources: [go.mod:24]()

### 5.5 Domain-Specific Language

`projectdiscovery/dsl` provides a flexible expression language for defining matching conditions and transformations.

**Used for:**
- Filtering crawled results
- Custom field extraction
- Conditional processing
- Data transformation

Sources: [go.mod:14]()

## 6. Output and Formatting Dependencies

These libraries handle data serialization, formatting, and presentation.

### 6.1 JSON Processing

`json-iterator/go` is a high-performance JSON parser and serializer used for structured data output.

**Advantages:**
- Faster than standard library JSON
- API compatible with standard library
- Memory efficient

Sources: [go.mod:9]()

### 6.2 YAML Processing

`gopkg.in/yaml.v3` handles YAML configuration parsing and output formatting.

Sources: [go.mod:29]()

### 6.3 Terminal Formatting

`logrusorgru/aurora` provides terminal coloring capabilities for improved readability of console output.

Sources: [go.mod:10]()

## 7. Testing Dependencies

`stretchr/testify` provides a comprehensive testing toolkit with assertion functions, mocks, and test suite capabilities.

**Components:**
- Assertion library
- Mocking framework
- Test suite structure
- HTTP response recorders

Sources: [go.mod:26]()

## 8. Dependency Management and Versioning

Katana follows Go's module system for dependency management, with versions specified in the `go.mod` file. All dependencies are versioned using semantic versioning to ensure compatibility and stability.

```mermaid
graph TD
    A["go.mod File"] -->|"defines"| B["Direct Dependencies"]
    A -->|"tracks"| C["Indirect Dependencies"]
    A -->|"specifies"| D["Go Version (1.21)"]
    
    B -->|"include"| E["Required APIs"]
    C -->|"are"| F["Dependencies of Dependencies"]
    
    E -->|"used by"| G["Katana Core Components"]
    F -->|"support"| E
    
    H["New Release"] -->|"may update"| A
    I["Contributor"] -->|"may modify"| A
    J["Bug Fix"] -->|"may require updating"| A
```

### 8.1 ProjectDiscovery Ecosystem

Many of Katana's dependencies are part of the larger ProjectDiscovery ecosystem, ensuring good integration and consistent behavior:

| Module | Purpose | Version |
|--------|---------|---------|
| projectdiscovery/dsl | Expression evaluation | v0.3.5 |
| projectdiscovery/fastdialer | Network dialing | v0.2.11 |
| projectdiscovery/goflags | CLI flags | v0.1.64 |
| projectdiscovery/gologger | Logging | v1.1.33 |
| projectdiscovery/hmap | HashMap | v0.0.69 |
| projectdiscovery/mapcidr | CIDR handling | v1.1.34 |
| projectdiscovery/ratelimit | Rate limiting | v0.0.64 |
| projectdiscovery/retryablehttp-go | HTTP client | v1.0.88 |
| projectdiscovery/utils | Utilities | v0.3.1-* |
| projectdiscovery/wappalyzergo | Tech detection | v0.2.5 |
| projectdiscovery/networkpolicy | Network policies | v0.0.9 |

Sources: [go.mod:14-23](), [go.mod:128]()

## 9. Key Dependency Relationships

The following diagram illustrates how major dependencies interact with Katana's core components:

```mermaid
graph TD
    A["Katana Runner"] --> B["Standard Engine"]
    A --> C["Hybrid Engine"]
    
    B -->|"makes requests with"| D["retryablehttp-go"]
    B -->|"parses responses with"| E["goquery"]
    B -->|"extracts URLs from JS with"| F["jsluice"]
    B -->|"identifies technologies with"| G["wappalyzergo"]
    
    C -->|"controls browser with"| H["go-rod"]
    C -->|"parses responses with"| E
    C -->|"extracts URLs from JS with"| F
    C -->|"identifies technologies with"| G
    
    A -->|"controls concurrency with"| I["sizedwaitgroup"]
    A -->|"logs with"| J["gologger"]
    A -->|"processes flags with"| K["goflags"]
    A -->|"filters results with"| L["dsl"]
    A -->|"formats output with"| M["json-iterator/yaml"]
    
    D -->|"uses"| N["fastdialer"]
    D -->|"respects"| O["ratelimit"]
    D -->|"follows"| P["networkpolicy"]
```

Sources: [go.mod:5-30](), [go.mod:128]()

## 10. Version Compatibility

Katana requires Go 1.21 or later and is regularly tested against the dependencies specified in the `go.mod` file to ensure compatibility.

Sources: [go.mod:3]()

---

# Page: Using Katana as a Library

# Using Katana as a Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/types/options.go](pkg/types/options.go)

</details>



This document explains how to integrate Katana's powerful web crawling capabilities into your Go applications. Instead of using Katana as a command-line tool, you can leverage its functionality programmatically by using the Katana packages directly. This approach allows you to customize crawling behavior, process results within your application, and integrate web crawling into your existing workflows.

For information about running Katana as a standalone command-line tool, see [Katana Overview](#1).

## Key Components Overview

Before diving into implementation details, it's important to understand the main components involved when using Katana as a library:

```mermaid
classDiagram
    class "Options" {
        +URLs []string
        +MaxDepth int
        +Timeout int
        +FieldScope string
        +Strategy string
        +OnResult callback
        +...many more options
    }
    
    class "CrawlerOptions" {
        +Options *Options
        +UniqueFilter Filter
        +ScopeManager ScopeManager
        +OutputWriter Writer
        +RateLimiter Limiter
        +Wappalyzer Wappalyzer
        +...
    }
    
    class "Crawler" {
        <<interface>>
        +Crawl(url string) error
        +Close() error
    }
    
    class "StandardCrawler" {
        +makeRequest()
        +...
    }
    
    class "HybridCrawler" {
        +browser *rod.Browser
        +...
    }
    
    Options --> CrawlerOptions : used to create
    CrawlerOptions --> Crawler : configures
    Crawler <|.. StandardCrawler : implements
    Crawler <|.. HybridCrawler : implements
```

Sources: [pkg/types/options.go:19-162](), [README.md:936-982]()

## Basic Implementation

Here's the basic flow for using Katana as a library in your applications:

```mermaid
flowchart TD
    A["Import required packages"] --> B["Configure Options struct"]
    B --> C["Create CrawlerOptions"]
    C --> D["Initialize Crawler (Standard or Hybrid)"]
    D --> E["Call Crawl method"]
    E --> F["Process results via callback"]
    
    subgraph "Result Handling"
        F --> G["Access URLs"]
        F --> H["Access response data"]
        F --> I["Store or process data"]
    end
```

Sources: [README.md:936-982]()

### 1. Required Imports

To use Katana as a library, you'll need to import several packages:

```go
import (
    "github.com/projectdiscovery/gologger"
    "github.com/projectdiscovery/katana/pkg/engine/standard"  // For standard crawler
    "github.com/projectdiscovery/katana/pkg/engine/hybrid"    // For headless browser crawler
    "github.com/projectdiscovery/katana/pkg/output"
    "github.com/projectdiscovery/katana/pkg/types"
)
```

Sources: [README.md:942-948]()

### 2. Configuring Options

The `Options` struct is the primary way to configure how Katana will crawl websites. It provides the same capabilities as the command-line flags but in a programmatic way.

Basic example of configuring options:

```go
options := &types.Options{
    MaxDepth:     3,             // Maximum depth to crawl
    FieldScope:   "rdn",         // Crawling Scope Field (root domain name)
    Timeout:      10,            // Timeout for requests in seconds
    Concurrency:  10,            // Number of concurrent crawlers
    Parallelism:  10,            // Number of parallel URL processors
    Strategy:     "depth-first", // Visit strategy
    OnResult: func(result output.Result) {
        // Process each result as it's found
        gologger.Info().Msg(result.Request.URL)
    },
}
```

Sources: [pkg/types/options.go:19-162](), [README.md:952-965]()

### 3. Creating a Crawler

Once you've configured the options, you need to create crawler options and then initialize a crawler:

```go
// Create crawler options from the configured options
crawlerOptions, err := types.NewCrawlerOptions(options)
if err != nil {
    // Handle error
}
defer crawlerOptions.Close()

// Choose between standard or hybrid (headless) crawler
crawler, err := standard.New(crawlerOptions)
if err != nil {
    // Handle error
}
defer crawler.Close()
```

Sources: [README.md:966-975]()

### 4. Performing Crawling

With a configured crawler, you can start crawling a website:

```go
var input = "https://example.com"
err = crawler.Crawl(input)
if err != nil {
    // Handle crawling error
}
```

Sources: [README.md:976-980]()

## Standard vs. Hybrid Crawler

Katana offers two different crawling engines that can be used when integrating as a library:

```mermaid
graph TD
    subgraph "Crawling Engines"
        A["Crawler Interface"] --> B["Standard Crawler"]
        A --> C["Hybrid Crawler"]
        
        B -->|"Uses" | D["Go HTTP Client"]
        C -->|"Uses" | E["Headless Chrome"]
        
        B -->|"Provides" | F["Faster crawling<br>Lower resource usage"]
        C -->|"Provides" | G["JS execution<br>DOM rendering<br>Better coverage"]
    end
```

Sources: [README.md:296-305]()

### Standard Crawler

The standard crawler uses Go's native HTTP client and is faster but cannot execute JavaScript or render the DOM:

```go
import "github.com/projectdiscovery/katana/pkg/engine/standard"

crawler, err := standard.New(crawlerOptions)
```

### Hybrid (Headless) Crawler

The hybrid crawler uses a headless Chrome browser to render pages and execute JavaScript:

```go
import "github.com/projectdiscovery/katana/pkg/engine/hybrid"

// Enable headless mode in options
options.Headless = true

crawler, err := hybrid.New(crawlerOptions)
```

## Processing Results

The most flexible way to process crawling results is by using the `OnResult` callback in the Options struct:

```go
options := &types.Options{
    // ... other options
    OnResult: func(result output.Result) {
        // Access the URL
        url := result.Request.URL
        
        // Access response details
        statusCode := result.Response.StatusCode
        body := result.Response.Body
        
        // Access detected technologies
        technologies := result.Response.Technologies
        
        // Custom processing logic
        if statusCode == 200 && strings.Contains(body, "admin") {
            // Do something with potential admin pages
        }
    },
}
```

The `Result` struct provides detailed information about each crawled endpoint, including the full request and response data.

## Advanced Configuration

### Scope Control

Scope configuration determines which URLs Katana will follow during crawling:

```go
options := &types.Options{
    // ... other options
    
    // Scope options
    Scope:         []string{"login", "admin"}, // In-scope URL patterns
    OutOfScope:    []string{"logout"},         // Out-of-scope URL patterns
    NoScope:       false,                      // Disable default host-based scope
    FieldScope:    "rdn",                      // Scope field: "rdn" (default), "fqdn", or "dn"
}
```

Sources: [README.md:356-436]()

### Rate Limiting

To control the crawling speed and avoid overwhelming the target:

```go
options := &types.Options{
    // ... other options
    
    // Rate limiting options
    Concurrency:     10,  // Concurrent fetchers
    Parallelism:     10,  // Concurrent input processors
    Delay:           2,   // Delay between requests in seconds
    RateLimit:       150, // Maximum requests per second
    RateLimitMinute: 500, // Maximum requests per minute
}
```

Sources: [README.md:785-841]()

### JavaScript Crawling

To extract and crawl URLs from JavaScript files:

```go
options := &types.Options{
    // ... other options
    
    // Enable JavaScript crawling
    ScrapeJSResponses: true,
}
```

Sources: [README.md:467-475](), [pkg/types/options.go:92-95]()

## Complete Example

Here's a complete example showing how to use Katana as a library with standard crawling:

```go
package main

import (
    "math"

    "github.com/projectdiscovery/gologger"
    "github.com/projectdiscovery/katana/pkg/engine/standard"
    "github.com/projectdiscovery/katana/pkg/output"
    "github.com/projectdiscovery/katana/pkg/types"
)

func main() {
    options := &types.Options{
        MaxDepth:     3,             // Maximum depth to crawl
        FieldScope:   "rdn",         // Crawling Scope Field
        BodyReadSize: math.MaxInt,   // Maximum response size to read
        Timeout:      10,            // Timeout is the time to wait for request in seconds
        Concurrency:  10,            // Concurrency is the number of concurrent crawling goroutines
        Parallelism:  10,            // Parallelism is the number of urls processing goroutines
        Delay:        0,             // Delay is the delay between each crawl requests in seconds
        RateLimit:    150,           // Maximum requests to send per second
        Strategy:     "depth-first", // Visit strategy (depth-first, breadth-first)
        OnResult: func(result output.Result) { // Callback function to execute for result
            gologger.Info().Msg(result.Request.URL)
        },
    }
    
    crawlerOptions, err := types.NewCrawlerOptions(options)
    if err != nil {
        gologger.Fatal().Msg(err.Error())
    }
    defer crawlerOptions.Close()
    
    crawler, err := standard.New(crawlerOptions)
    if err != nil {
        gologger.Fatal().Msg(err.Error())
    }
    defer crawler.Close()
    
    var input = "https://www.example.com"
    err = crawler.Crawl(input)
    if err != nil {
        gologger.Warning().Msgf("Could not crawl %s: %s", input, err.Error())
    }
}
```

Sources: [README.md:939-982]()

## Integration Patterns

### Using Katana in a Web Scanner

```mermaid
sequenceDiagram
    participant Scanner as "Security Scanner"
    participant Katana as "Katana Library"
    participant Target as "Target Website"
    
    Scanner->>Katana: Configure options
    Scanner->>Katana: Initialize crawler
    Katana->>Target: Send HTTP requests
    Target->>Katana: Return responses
    Katana->>Scanner: Process results via callback
    Scanner->>Scanner: Check vulnerabilities
    Scanner->>Scanner: Generate report
```

### Using Katana for Content Discovery

```mermaid
flowchart TD
    A["Your Application"] -->|"Configure Options"| B["Katana Library"]
    B -->|"Crawl"| C["Target Websites"]
    C -->|"Return pages"| B
    B -->|"OnResult Callback"| D["URL Collection"]
    D -->|"Filter unique URLs"| E["Save to Database"]
    E --> F["API Endpoint"]
    F -->|"Serve discovered content"| G["Frontend UI"]
```

## Common Options Reference

| Option Category | Key Fields | Description |
|-----------------|------------|-------------|
| Basic Crawling | MaxDepth, Timeout, Strategy | Control the crawling depth and behavior |
| Scope Control | Scope, OutOfScope, FieldScope, NoScope | Define which URLs to follow |
| Rate Limiting | Concurrency, Parallelism, Delay, RateLimit | Control crawling speed |
| JavaScript | ScrapeJSResponses, ScrapeJSLuiceResponses | Extract URLs from JavaScript |
| Headless | Headless, UseInstalledChrome, ShowBrowser | Configure headless browser crawling |
| Results | OnResult | Callback for processing results |

Sources: [pkg/types/options.go:19-162]()

## Error Handling and Resources

Always ensure proper error handling and resource cleanup:

1. Check for errors when creating `crawlerOptions` and `crawler`
2. Use `defer` to properly close resources
3. Handle errors from the `Crawl` method

```go
crawlerOptions, err := types.NewCrawlerOptions(options)
if err != nil {
    // Handle error
}
defer crawlerOptions.Close() // Important!

crawler, err := standard.New(crawlerOptions)
if err != nil {
    // Handle error
}
defer crawler.Close() // Important!

err = crawler.Crawl(input)
if err != nil {
    // Handle crawling error
}
```

Sources: [README.md:966-980]()

## Performance Considerations

When using Katana as a library in your applications, consider these performance factors:

1. **Memory Usage**: The `BodyReadSize` option controls how much of the response body is read and stored in memory
2. **CPU Usage**: Headless mode (hybrid crawler) is more CPU-intensive than standard mode
3. **Network Impact**: Use rate limiting options to avoid overwhelming target servers
4. **Resource Cleanup**: Always use `defer` to close crawlers and crawler options

Sources: [pkg/types/options.go:19-162](), [README.md:966-975]()

---

# Page: Troubleshooting and FAQs

# Troubleshooting and FAQs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/release.yml](.github/release.yml)
- [README.md](README.md)
- [internal/runner/banner.go](internal/runner/banner.go)
- [internal/runner/options.go](internal/runner/options.go)

</details>



This page provides solutions to common issues encountered when using Katana and answers frequently asked questions. For information about Katana's architecture and components, see [Architecture](#2), and for details on using Katana as a library, see [Using Katana as a Library](#10).

## Common Installation Issues

### CGO_ENABLED Not Set During Installation

**Issue:** Installation fails with errors related to CGO.

**Solution:** Ensure CGO is enabled during installation:

```bash
CGO_ENABLED=1 go install github.com/projectdiscovery/katana/cmd/katana@latest
```

**Explanation:** Katana requires CGO for certain functionality, particularly for the headless browser capabilities.

Sources: [README.md:43-47]()

### Chrome Installation for Headless Mode

**Issue:** Headless mode fails to work with errors about Chrome not being found.

**Solution:** Install Chrome or specify the path to your Chrome installation:

```bash
# For Ubuntu
sudo apt update
sudo sh -c 'echo "deb http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list'
sudo apt update 
sudo apt install google-chrome-stable

# Use with system Chrome
katana -u https://example.com -headless -system-chrome
```

**Explanation:** Headless mode requires a Chrome browser installation. You can use the system Chrome with `-system-chrome` or specify a custom path with `-system-chrome-path`.

Sources: [README.md:75-89](), [README.md:148-156]()

## Crawling Issues

### Katana Not Finding Any URLs

**Issue:** Katana runs but doesn't discover any URLs.

**Solution:** Check the following:

1. Ensure your target URL is accessible:
   ```bash
   curl -I https://yourtarget.com
   ```

2. Try increasing the crawl depth:
   ```bash
   katana -u https://example.com -d 5
   ```

3. Ensure you're not using overly restrictive scope settings:
   ```bash
   # Try disabling scope limits
   katana -u https://example.com -no-scope
   ```

**Explanation:** By default, Katana crawls to a depth of 3 and limits scope to the root domain. These restrictions might prevent URL discovery in some cases.

Sources: [README.md:458-464]()

### Headless Mode Not Working

**Issue:** Headless mode fails with permission or sandbox errors.

**Solution:** Use the no-sandbox option:

```bash
katana -u https://example.com -headless -no-sandbox
```

**Explanation:** When running as root or in containerized environments, Chrome may require the no-sandbox option.

Sources: [README.md:326-334]()

### Rate Limiting or IP Blocking

**Issue:** Target website blocks crawling with 429 (Too Many Requests) or 403 (Forbidden) responses.

**Solution:** Use rate limiting options to slow down the crawl:

```bash
# Limit to 10 requests per second
katana -u https://example.com -rate-limit 10

# Add delay between requests
katana -u https://example.com -delay 2

# Reduce concurrency
katana -u https://example.com -concurrency 5
```

**Explanation:** Aggressive crawling can trigger rate limiting or blocking mechanisms on target websites.

Sources: [README.md:784-841]()

## Output and Filtering Issues

### Too Many Irrelevant Results

**Issue:** Katana returns too many unwanted URLs.

**Solution:** Use filtering options:

```bash
# Filter out specific file types
katana -u https://example.com -extension-filter png,jpg,css

# Only include specific file types
katana -u https://example.com -extension-match js,php,aspx

# Use regex filtering
katana -u https://example.com -filter-regex ".*\\.css$"
```

**Explanation:** Katana provides multiple filtering mechanisms to refine output to only the URLs you're interested in.

Sources: [README.md:708-742]()

### JSON Output Format Issues

**Issue:** JSON output contains more information than needed or is difficult to parse.

**Solution:** Use jq to filter the JSON output or use field options:

```bash
# Output only specific fields
katana -u https://example.com -jsonl | jq '.response.url'

# Use field option for simpler output
katana -u https://example.com -field path
```

**Explanation:** Katana's JSON output contains detailed information about requests and responses, which may be more than needed for some workflows.

Sources: [README.md:846-897]()

## Configuration Issues

### Incorrect Form Configuration

**Issue:** Automatic form filling doesn't work as expected.

**Solution:** Modify the form configuration file:

```bash
# Edit the default form configuration
vi ~/.config/katana/form-config.yaml

# Or specify a custom form configuration
katana -u https://example.com -automatic-form-fill -form-config custom-form-config.yaml
```

**Explanation:** Katana uses a YAML configuration file to define how forms should be automatically filled. If the default values don't work, you may need to customize them.

Sources: [internal/runner/options.go:69-138]()

### Incompatible Options

**Issue:** Katana reports errors about incompatible options.

**Solution:** Check for common incompatibility issues:

1. Automatic form filling is disabled in headless mode:
   ```bash
   # This won't work
   katana -u https://example.com -headless -automatic-form-fill
   ```

2. Headless-specific options require headless mode:
   ```bash
   # This won't work
   katana -u https://example.com -system-chrome
   
   # This will work
   katana -u https://example.com -headless -system-chrome
   ```

**Explanation:** Some options are incompatible with each other, and Katana will validate these relationships during startup.

Sources: [internal/runner/options.go:19-67]()

## Frequently Asked Questions

### General Questions

#### What is the difference between standard and headless mode?

**Standard mode** uses Go's HTTP library to make requests, which is faster but doesn't execute JavaScript or render the DOM. **Headless mode** uses a Chrome browser to render pages and execute JavaScript, providing better coverage for JavaScript-heavy sites but at the cost of speed.

```mermaid
flowchart TD
    A["URL Input"] --> B{"Mode Selection"}
    B -->|"Standard Mode"| C["Direct HTTP Requests"]
    B -->|"Headless Mode"| D["Chrome Browser"]
    C --> E["Parse HTML Response"]
    D --> F["Render Page with JavaScript"]
    F --> G["Extract URLs from Rendered DOM"]
    E --> H["Discovered URLs"]
    G --> H
```

**When to use standard mode:**
- For static websites or basic crawling
- When performance is a priority
- When you don't need JavaScript execution

**When to use headless mode:**
- For JavaScript-heavy applications
- When you need to interact with the page
- When you need to extract URLs from JavaScript execution

Sources: [README.md:294-305]()

#### How does scope control work in Katana?

Katana provides multiple layers of scope control:

```mermaid
flowchart TD
    A["URL Discovery"] --> B{"Scope Checks"}
    B -->|"Field Scope"| C{"Domain Check"}
    C -->|"rdn (default)"| D["*.example.com"]
    C -->|"fqdn"| E["Only exact subdomain"]
    C -->|"dn"| F["Any domain with keyword"]
    
    B -->|"Custom Scope"| G{"Regex Match"}
    G -->|"Crawl Scope"| H["Match URLs to crawl"]
    G -->|"Crawl Out Scope"| I["Exclude URLs from crawl"]
    
    B -->|"No Scope (-ns)"| J["Crawl everything"]
    
    D --> K["URL Processing"]
    E --> K
    F --> K
    H --> K
    I --> K
    J --> K
```

By default, Katana limits crawling to the root domain and its subdomains (`-fs rdn`). You can:
- Use `-no-scope` to disable all scope limits
- Use `-field-scope` with `dn`, `rdn`, or `fqdn` for predefined scopes
- Use `-crawl-scope` and `-crawl-out-scope` for custom regex-based scopes
- Use `-display-out-scope` to show discovered out-of-scope URLs without crawling them

Sources: [README.md:356-451]()

#### How can I limit the crawling to prevent it from running too long?

Katana provides multiple ways to limit crawling:

1. **Depth limitation** (default: 3): 
   ```bash
   katana -u https://example.com -depth 5
   ```

2. **Duration limitation**:
   ```bash
   katana -u https://example.com -crawl-duration 2m
   ```

3. **Rate limitation**:
   ```bash
   katana -u https://example.com -rate-limit 50
   ```

These can be combined to create appropriate boundaries for your crawling needs.

Sources: [README.md:458-464](), [README.md:476-483](), [README.md:813-820]()

### Technical Questions

#### How does Katana handle JavaScript files and AJAX requests?

By default, Katana doesn't crawl JavaScript files. To enable JavaScript crawling:

```bash
katana -u https://example.com -js-crawl
```

In headless mode, Katana can also capture XHR requests:

```bash
katana -u https://example.com -headless -xhr-extraction
```

The JavaScript crawling works as follows:

```mermaid
flowchart TD
    A["JavaScript File"] --> B["Parse JavaScript"]
    B --> C{"JS Crawling Enabled?"}
    C -->|"Yes"| D["Extract URLs/Endpoints"]
    C -->|"No"| E["Skip JavaScript Analysis"]
    D --> F["Add to Crawl Queue"]
    
    G["Headless Browser"] --> H["Execute JavaScript"]
    H --> I["Monitor XHR Requests"]
    I --> J{"XHR Extraction Enabled?"}
    J -->|"Yes"| K["Capture XHR Endpoints"]
    J -->|"No"| L["Ignore XHR"]
    K --> F
```

Sources: [README.md:467-475](), [README.md:157-158]()

#### Can I use Katana with authenticated sessions?

Yes, you can use Katana with authenticated sessions in several ways:

1. **Using cookies/headers**:
   ```bash
   katana -u https://example.com -H "Cookie: session=1234567890"
   ```

2. **Using a cookie file**:
   ```bash
   katana -u https://example.com -H cookie.txt
   ```

3. **Using an active browser session**:
   ```bash
   # Start Chrome with remote debugging
   chrome --remote-debugging-port=9222
   
   # Connect Katana to the browser
   katana -u https://example.com -headless -chrome-ws-url ws://127.0.0.1:9222/... -no-incognito
   ```

Sources: [README.md:504-533](), [README.md:561-593]()

#### How can I filter the output to only get the information I need?

Katana provides extensive filtering capabilities:

1. **Field extraction**:
   ```bash
   # Only show paths
   katana -u https://example.com -field path
   
   # Only show JavaScript files
   katana -u https://example.com -field file -extension-match js
   ```

2. **Custom field extraction**:
   ```bash
   # Extract emails
   katana -u https://example.com -field email
   ```

3. **Advanced filtering with DSL**:
   ```bash
   # Only show 200 responses
   katana -u https://example.com -match-condition 'status_code == 200'
   ```

Sources: [README.md:596-683](), [README.md:743-762]()

## Diagnostic and Debugging

### Using Health Check

**Issue:** You're unsure if Katana is configured correctly.

**Solution:** Run the health check to diagnose configuration issues:

```bash
katana -health-check
```

**Explanation:** The health check verifies that your environment is properly configured for Katana.

### Enabling Verbose Output

**Issue:** You need more information about what Katana is doing.

**Solution:** Use the verbose or debug flags:

```bash
# Verbose output
katana -u https://example.com -verbose

# Debug output
katana -u https://example.com -debug
```

**Explanation:** Verbose mode provides additional information about the crawling process, while debug mode offers extensive details useful for troubleshooting.

### Capturing Error Logs

**Issue:** You need to capture error logs for debugging or reporting issues.

**Solution:** Use the error log option:

```bash
katana -u https://example.com -error-log errors.txt
```

**Explanation:** This redirects error messages to a file for later analysis.

Sources: [README.md:143-146]()

## Common Error Messages and Solutions

### "Either max-depth or crawl-duration must be specified"

**Issue:** Katana reports that max-depth or crawl-duration must be specified.

**Solution:** Provide either a depth limit or a duration limit:

```bash
# Set depth limit (default is 3)
katana -u https://example.com -depth 3

# Or set duration limit
katana -u https://example.com -crawl-duration 5m
```

**Explanation:** Katana requires boundaries for crawling to prevent infinite crawling.

Sources: [internal/runner/options.go:20-23]()

### "No inputs specified for crawler"

**Issue:** Katana reports that no inputs were specified.

**Solution:** Provide URL input:

```bash
# Direct URL
katana -u https://example.com

# URL list
katana -list urls.txt

# Stdin
echo https://example.com | katana
```

**Explanation:** You must provide at least one URL to crawl.

Sources: [internal/runner/options.go:24-26]()

### "Headless mode is required if -ho, -nos or -scp are set"

**Issue:** You used headless-specific options without enabling headless mode.

**Solution:** Enable headless mode:

```bash
katana -u https://example.com -headless -system-chrome
```

**Explanation:** Some options only work with headless mode and will cause an error if used without it.

Sources: [internal/runner/options.go:35-37]()

### "Specified system chrome binary does not exist"

**Issue:** The Chrome path specified with `-system-chrome-path` doesn't exist.

**Solution:** Provide the correct path to the Chrome executable:

```bash
# For Linux
katana -u https://example.com -headless -system-chrome-path /usr/bin/google-chrome

# For macOS
katana -u https://example.com -headless -system-chrome-path /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome

# For Windows
katana -u https://example.com -headless -system-chrome-path "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

**Explanation:** When specifying a custom Chrome path, ensure the file exists at that location.

Sources: [internal/runner/options.go:38-42]()

## Katana Configuration Flow

The following diagram illustrates how configuration options are validated and processed in Katana:

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Parse Options"]
    B --> C["Validate Options"]
    C -->|"Valid"| D["Initialize Components"]
    C -->|"Invalid"| E["Error Message"]
    
    D --> F["Create Crawler Options"]
    F --> G["Select Engine"]
    G -->|"Standard"| H["Standard Engine"]
    G -->|"Headless"| I["Hybrid Engine"]
    
    H --> J["Execute Crawling"]
    I --> J
    
    J --> K["Process Results"]
    K --> L["Output Results"]
    
    M["Configuration Files"] --> B
    N["Form Config"] --> D
    O["Field Config"] --> D
```

Sources: [internal/runner/options.go:19-67]()