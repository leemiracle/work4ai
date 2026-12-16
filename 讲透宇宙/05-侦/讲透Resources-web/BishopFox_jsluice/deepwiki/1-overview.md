<!-- source: DeepWiki mcp.deepwiki.com · repo BishopFox/jsluice · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.mkd](README.mkd)
- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)
- [examples/basic/main.go](examples/basic/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



JSluice is a comprehensive JavaScript analysis tool designed for extracting URLs, paths, secrets, and other interesting information from JavaScript source code. Unlike tools that rely solely on regular expressions, JSluice performs static analysis on JavaScript code, extracting information based not just on how values appear, but also on how they are used within the code context.

This page provides a high-level overview of JSluice, explaining its purpose, key features, architecture, and components. For details on specific functionality, refer to the dedicated pages for [URL Extraction](#3), [Secret Detection](#4), or the [Command-Line Interface](#5).

## Purpose and Key Features

JSluice serves as both a standalone command-line tool and a Go package that can be integrated into other applications. Its primary capabilities include:

- **URL and Path Extraction**: Identifies URLs in various JavaScript contexts such as fetch calls, location assignments, XMLHttpRequest usage, and more
- **Secret Detection**: Finds API keys, passwords, and other sensitive information stored in JavaScript code
- **JavaScript Parsing**: Uses tree-sitter to parse JavaScript into an Abstract Syntax Tree (AST) for accurate analysis
- **Query Capabilities**: Allows custom queries against the parsed JavaScript AST
- **JavaScript Formatting**: Reformats minified or obfuscated JavaScript code for better readability

Sources: [README.mkd:1-11](), [cmd/jsluice/README.mkd:1-19](), [cmd/jsluice/README.mkd:81-91]()

## High-Level Architecture

```mermaid
graph TD
    CLI["Command Line Interface"] --> Core["Core Analysis Engine"]
    Core --> |"Parse JS"| Parser["JavaScript Parser"]
    Parser --> |"AST"| Analyzer["Analyzer"]
    Analyzer --> URLExtractor["URL Extractor"]
    Analyzer --> SecretDetector["Secret Detector"]
    Analyzer --> QueryEngine["Query Engine"]
    
    subgraph "Input Sources"
        JSFiles["JavaScript Files"]
        HTMLFiles["HTML with JS"]
        WARCFiles["WARC Archives"]
        RemoteURLs["Remote URLs"]
    end
    
    subgraph "Outputs"
        URLs["Extracted URLs"]
        Secrets["Detected Secrets"]
        TreeOutput["AST Trees"]
        QueryResults["Query Results"]
        FormattedCode["Formatted Code"]
    end
    
    "Input Sources" --> CLI
    URLExtractor --> URLs
    SecretDetector --> Secrets
    QueryEngine --> QueryResults
    Analyzer --> TreeOutput
    Parser --> FormattedCode
```

JSluice processes JavaScript through several layers:

1. The **Command Line Interface** (`cmd/jsluice`) provides user access to all functionality
2. The **Core Analysis Engine** manages the parsing and analysis process
3. The **JavaScript Parser** leverages tree-sitter to convert JavaScript text into an Abstract Syntax Tree
4. The **Analyzer** examines the AST to extract information
5. Specialized components handle **URL Extraction**, **Secret Detection**, and **Queries**

JSluice accepts input from multiple sources including local JavaScript files, HTML with embedded JavaScript, WARC (Web ARChive) files, and remote URLs. Output is provided in various formats depending on the mode, with JSONL being the default for structured data.

Sources: [cmd/jsluice/README.mkd:70-91](), [README.mkd:30-47]()

## Core Components and Relationships

```mermaid
classDiagram
    class Analyzer {
        +NewAnalyzer(source []byte) *Analyzer
        +GetURLs() []*URL
        +GetSecrets() []*Secret
        +Query(query string, callback)
        +QueryMulti(query string, callback)
        +RootNode() *Node
        +AddURLMatcher(URLMatcher)
        +AddSecretMatcher(SecretMatcher)
    }
    
    class Node {
        +Content() string
        +Type() string
        +AsObject() Object
        +Query(query string, callback)
        +CollapsedString() string
        +AsGoType() any
        +Format() string
    }
    
    class URLMatcher {
        +Type string
        +Fn func(*Node) *URL
    }
    
    class SecretMatcher {
        +Query string
        +Fn func(*Node) *Secret
    }
    
    class URL {
        +URL string
        +QueryParams []string
        +Method string
        +Headers map[string]string
        +Type string
        +Source string
    }
    
    class Secret {
        +Kind string
        +Data any
        +Severity Severity
        +Context any
    }
    
    Analyzer --> Node : uses
    Analyzer --> "0..*" URLMatcher : contains
    Analyzer --> "0..*" SecretMatcher : contains
    URLMatcher --> URL : produces
    SecretMatcher --> Secret : produces
    Node --> Node : navigates
```

The core components of JSluice work together to provide its functionality:

1. **Analyzer**: The central component that orchestrates JavaScript analysis. Created with `jsluice.NewAnalyzer()`, it provides methods to extract URLs, secrets, and run queries against the AST.

2. **Node**: A wrapper around tree-sitter nodes that provides a rich API for traversing and examining the JavaScript AST. Nodes can represent any element in the JavaScript syntax tree and provide methods for querying, formatting, and navigating the structure.

3. **URL and Secret Matchers**: Extensible systems that detect patterns in the code. Built-in matchers handle common cases, while custom matchers can be added for specialized detection.

4. **URL and Secret structures**: Data containers for the extracted information, providing context and metadata about the found items.

Sources: [README.mkd:34-64](), [examples/basic/main.go:10-25](), [README.mkd:101-132](), [README.mkd:140-182]()

## URL Extraction Flow

```mermaid
graph LR
    A["JavaScript Source"] --> B["Analyzer"]
    B --> C["Parse into AST"]
    C --> D["Apply URL Matchers"]
    
    subgraph "URL Matchers"
        M1["locationAssignment"]
        M2["locationReplacement"]
        M3["windowOpen"]
        M4["fetch"]
        M5["XMLHttpRequest"]
        M6["jQuery AJAX"]
        M7["stringLiteral"]
        M8["Custom Matchers"]
    end
    
    D --> M1 & M2 & M3 & M4 & M5 & M6 & M7 & M8
    
    M1 & M2 & M3 & M4 & M5 & M6 & M7 & M8 --> E["URL Objects"]
    E --> F["Post-processing"]
    F --> G["Filter invalid schemes"]
    G --> H["Extract query params"]
    H --> I["Final URL Collection"]
```

The URL extraction process follows these steps:

1. JavaScript source code is passed to an `Analyzer` instance
2. The code is parsed into an Abstract Syntax Tree (AST)
3. Multiple URL matchers are applied to the AST:
   - Built-in matchers identify common patterns like `document.location` assignments, `fetch()` calls, etc.
   - String literal matchers look for URL-like patterns in strings (can be disabled with `-I`/`--ignore-strings`)
   - Custom matchers can be added through the API

4. Identified URLs are processed to extract additional information like query parameters, HTTP methods, and headers
5. The final collection of URL objects is returned through `analyzer.GetURLs()`

Sources: [cmd/jsluice/README.mkd:93-142](), [README.mkd:27-85]()

## Secret Detection Flow

```mermaid
graph TD
    A["JavaScript Source"] --> B["Analyzer"]
    B --> C["Parse into AST"]
    C --> D["Apply Secret Matchers"]
    
    subgraph "Secret Matchers"
        M1["AWS Keys"]
        M2["GCP Keys"]
        M3["Firebase Config"]
        M4["GitHub Keys"]
        M5["Custom Patterns"]
    end
    
    D --> M1 & M2 & M3 & M4 & M5
    
    M1 & M2 & M3 & M4 & M5 --> E["Secret Objects"]
    E --> F["Classify Severity"]
    F --> G["Low Severity"]
    F --> H["Medium Severity"]
    F --> I["High Severity"]
    G & H & I --> J["Final Secret Collection"]
```

Secret detection works similarly to URL extraction:

1. JavaScript source is analyzed and parsed into an AST
2. Both built-in and custom secret matchers are applied to the AST:
   - Built-in matchers detect common secrets like AWS keys, GCP keys, GitHub tokens, and Firebase configurations
   - Custom matchers can be added through pattern files (`-p`/`--patterns` flag) or the API

3. Detected secrets are classified by severity (info, low, medium, high)
4. The final collection of Secret objects is returned through `analyzer.GetSecrets()`

Each Secret includes the identified data, its type, severity, and contextual information from the surrounding code.

Sources: [cmd/jsluice/README.mkd:181-233](), [README.mkd:134-202]()

## Command-Line Interface

```mermaid
graph TD
    CLI["jsluice command"] --> M{"Mode"}
    
    M -->|"urls"| URLs["Extract URLs"]
    M -->|"secrets"| Secrets["Extract Secrets"]
    M -->|"tree"| Tree["Print AST"]
    M -->|"query"| Query["Run Query"]
    M -->|"format"| Format["Format JavaScript"]
    
    URLs --> O1["JSONL Output"]
    Secrets --> O1
    Tree --> O2["Text Output"]
    Query --> O1
    Format --> O3["Formatted JS"]
    
    subgraph "Global Options"
        C["Concurrency"]
        W["WARC Input"]
        H["HTTP Headers"]
        P["Placeholder Text"]
    end
    
    C & W & H & P --> CLI
    
    subgraph "Mode-Specific Options"
        U1["Ignore Strings"]
        U2["Include Source"]
        U3["Resolve Paths"]
        S1["Pattern File"]
        Q1["Query String"]
        Q2["Raw Output"]
    end
    
    U1 & U2 & U3 --> URLs
    S1 --> Secrets
    Q1 & Q2 --> Query
```

The JSluice command-line interface provides five primary modes of operation:

1. **urls**: Extracts URLs and paths from JavaScript files
2. **secrets**: Identifies secrets and sensitive information
3. **tree**: Prints syntax trees for JavaScript files (useful for understanding the code structure)
4. **query**: Runs tree-sitter queries against JavaScript files
5. **format**: Reformats JavaScript source code for better readability

Each mode comes with specific options, while global options apply across all modes. The typical command structure is:

```
jsluice <mode> [options] [file...]
```

Output is primarily in JSONL (JSON Lines) format, which can be processed with tools like `jq` for human-readable formatting and further filtering.

Sources: [cmd/jsluice/README.mkd:69-91](), [cmd/jsluice/README.mkd:486-525]()

## Installation and Basic Usage

JSluice can be used in two ways:

1. **As a command-line tool**:
   ```
   go install github.com/BishopFox/jsluice/cmd/jsluice@latest
   ```

2. **As a Go package**:
   ```
   go get github.com/BishopFox/jsluice
   ```

Basic URL extraction example in Go:

```go
analyzer := jsluice.NewAnalyzer([]byte(`
    const login = (redirect) => {
        document.location = "/login?redirect=" + redirect + "&method=oauth"
    }
`))

for _, url := range analyzer.GetURLs() {
    // Process the extracted URLs
}
```

Command-line URL extraction:

```
jsluice urls example.js | jq
```

Sources: [README.mkd:13-25](), [cmd/jsluice/README.mkd:54-66](), [examples/basic/main.go:10-25]()

## Extensibility

JSluice is designed to be extensible through custom matchers:

1. **Custom URL Matchers**: Add support for specific URL patterns or contexts not covered by the built-in matchers
2. **Custom Secret Matchers**: Define custom patterns for secrets specific to your application or organization

This extensibility enables JSluice to adapt to a wide range of use cases and JavaScript codebases, making it a versatile tool for static analysis.

Sources: [README.mkd:86-132](), [README.mkd:134-202](), [cmd/jsluice/README.mkd:231-325]()

---

