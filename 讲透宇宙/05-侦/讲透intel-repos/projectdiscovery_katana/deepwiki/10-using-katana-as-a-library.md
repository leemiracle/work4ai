<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 10 Using Katana as a Library · fetched 2026-11-19 -->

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

