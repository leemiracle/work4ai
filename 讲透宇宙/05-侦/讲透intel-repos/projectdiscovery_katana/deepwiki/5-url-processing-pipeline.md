<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/katana · page 5 URL Processing Pipeline · fetched 2026-11-19 -->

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

