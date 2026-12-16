# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer.go](analyzer.go)
- [cmd/jsluice/testdata/bad-html.html](cmd/jsluice/testdata/bad-html.html)
- [tree.go](tree.go)

</details>



This document covers the central components and design principles of JSluice's core architecture. It explains how JSluice parses and analyzes JavaScript code to enable URL extraction, secret detection, and other analysis capabilities. For specific details on URL extraction mechanisms, see [URL Extraction](#3), and for secret detection functionality, see [Secret Detection](#4).

## Core Components Overview

JSluice's architecture is built around three fundamental components that work together to parse and analyze JavaScript code:

```mermaid
classDiagram
    class "Analyzer" {
        +urlMatchers []URLMatcher
        +rootNode *Node
        +userSecretMatchers []SecretMatcher
        +NewAnalyzer(source []byte) *Analyzer
        +Query(query string, callback)
        +QueryMulti(query string, callback)
        +RootNode() *Node
        +GetURLs() []*URL
        +GetSecrets() []*Secret
    }
    
    class "Node" {
        +node *sitter.Node
        +source []byte
        +captureName string
        +Content() string
        +Type() string
        +Child() *Node
        +ChildByFieldName() *Node
        +Query(query string, callback)
        +QueryMulti(query string, callback)
        +AsGoType() any
        +AsObject() Object
        +CollapsedString() string
    }
    
    class "tree-sitter" {
        +Parser
        +Node
        +Query
        +TreeCursor
    }
    
    "Analyzer" --> "Node" : contains root
    "Node" --> "tree-sitter" : wraps
    "Analyzer" --> "tree-sitter" : uses for parsing
```

Sources: [analyzer.go:12-42](), [tree.go:20-38]()

## Analyzer Component

The `Analyzer` is the central component in JSluice. It initializes the parsing process and provides access to the parsed JavaScript through a tree of `Node` objects.

Key responsibilities of the Analyzer:
- Parsing JavaScript source code using tree-sitter
- Detecting and handling HTML documents with inline JavaScript
- Providing query mechanisms for analyzing the JavaScript AST
- Maintaining references to URL and secret matchers

```mermaid
flowchart TD
    A["Source Code\n(JavaScript or HTML)"] --> B["Analyzer.NewAnalyzer()"]
    B --> C{"Is HTML?"}
    C -->|"Yes"| D["Extract inline JavaScript"]
    C -->|"No"| E["Parse directly"]
    D --> E
    E --> F["Create root Node"]
    F --> G["Load URL matchers"]
    G --> H["Return Analyzer instance"]
```

Sources: [analyzer.go:21-43](), [analyzer.go:67-103]()

## Node System

The `Node` struct is a wrapper around tree-sitter nodes that provides convenience methods for navigating and analyzing the JavaScript AST. It serves as the primary interface for interacting with parsed JavaScript code.

Key capabilities of the Node system:
- Tree navigation (parent, child, sibling relationships)
- Content extraction and type information
- Type conversion (JavaScript to Go types)
- Querying using tree-sitter query language
- String manipulation and formatting

```mermaid
classDiagram
    class "Node" {
        +Content() string
        +Type() string
        +Parent() *Node
        +Child(index) *Node
        +ChildByFieldName(name) *Node
        +NextSibling() *Node
        +PrevSibling() *Node
        +Children() []*Node
        +ForEachChild(callback)
        +Query(query, callback)
        +AsGoType() any
        +AsMap() map[string]any
        +AsArray() []any
        +AsNumber() any
        +Format() string
    }
    
    class "QueryResult" {
        +Add(node *Node)
        +Has(captureName string) bool
        +Get(captureName string) *Node
    }
    
    class "Object" {
        +GetKey(key string) *Node
        +Keys() []string
    }
    
    "Node" --> "QueryResult" : produces
    "Node" --> "Object" : converts to
```

Sources: [tree.go:20-93](), [tree.go:382-420]()

## JavaScript Parsing Process

JSluice uses the tree-sitter library to parse JavaScript into an Abstract Syntax Tree (AST). This process involves:

1. Determining if the input is HTML (and extracting JavaScript if needed)
2. Creating a tree-sitter parser with JavaScript language support
3. Parsing the source code into a tree structure
4. Creating an Analyzer that wraps the root node of the tree

For HTML documents, JSluice extracts inline JavaScript from `<script>` tags before parsing.

```mermaid
flowchart TD
    A["Input Source"] --> B["NewAnalyzer()"]
    B --> C{"isProbablyHTML()"}
    C -->|"Yes"| D["extractInlineJS()"]
    C -->|"No"| E["Direct Parsing"]
    D --> E
    E --> F["Create tree-sitter parser"]
    F --> G["Set JavaScript language"]
    G --> H["Parse source code"]
    H --> I["Create root Node"]
    I --> J["Initialize Analyzer"]
```

Sources: [analyzer.go:21-43](), [analyzer.go:67-103]()

## Query System

JSluice provides a powerful query system based on tree-sitter's query language, allowing for targeted extraction of information from JavaScript code.

The query system has two main interfaces:
- `Query`: Executes a query and calls a callback function for each captured node
- `QueryMulti`: Groups captured nodes by their capture names and calls a callback with the grouped results

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Analyzer as "Analyzer"
    participant Node as "Node"
    participant TreeSitter as "tree-sitter"
    
    Client->>Analyzer: QueryMulti(queryString, callback)
    Analyzer->>Node: rootNode.QueryMulti(queryString, callback)
    Node->>TreeSitter: Create NewQuery
    Node->>TreeSitter: Create QueryCursor
    Node->>TreeSitter: Execute query on node
    loop For each match
        TreeSitter->>Node: NextMatch()
        Node->>Node: Create QueryResult
        Node->>Client: Call callback with QueryResult
    end
```

Sources: [tree.go:374-465](), [analyzer.go:53-60]()

## Type Conversion System

JSluice provides automatic conversion between JavaScript values and Go types through the `Node.AsGoType()` method and related functions:

| JavaScript Type | Go Type |
|-----------------|---------|
| string | string |
| number (integer) | int |
| number (float) | float64 |
| object | map[string]any |
| array | []any |
| true | true |
| false | false |
| null | nil |
| other | string (source content) |

Sources: [tree.go:217-321]()

## Component Integration

The following diagram shows how the core components of JSluice work together to analyze JavaScript code:

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["NewAnalyzer()"]
    B --> C["tree-sitter Parser"]
    C --> D["Parsed AST"]
    D --> E["Root Node"]
    E --> F["Analyzer Instance"]
    
    F --> G1["GetURLs()"]
    F --> G2["GetSecrets()"]
    F --> G3["Query()"]
    F --> G4["QueryMulti()"]
    
    G1 --> H1["URL Matchers"]
    G2 --> H2["Secret Matchers"]
    G3 --> H3["tree-sitter Query"]
    G4 --> H3
    
    H1 --> I1["URL Objects"]
    H2 --> I2["Secret Objects"]
    H3 --> I3["Analysis Results"]
```

Sources: [analyzer.go:12-65](), [tree.go:372-465]()

## HTML Handling

JSluice can process HTML documents by extracting JavaScript from `<script>` tags. This allows it to analyze JavaScript embedded in HTML pages:

```mermaid
flowchart LR
    A["HTML Document"] --> B["isProbablyHTML()"]
    B -->|"Yes"| C["extractInlineJS()"]
    C --> D["goquery HTML parsing"]
    D --> E["Find all script tags"]
    E --> F["Extract JavaScript content"]
    F --> G["Concatenate scripts"]
    G --> H["JavaScript Parser"]
```

Sources: [analyzer.go:67-103](), [cmd/jsluice/testdata/bad-html.html:1-11]()

## Key Analysis Capabilities

The core architecture provides several key capabilities that support JSluice's main functions:

1. **JavaScript Parsing**: Converting JavaScript code into an AST for analysis
2. **Tree Navigation**: Traversing the AST to find specific nodes
3. **Type Inference**: Understanding JavaScript types and converting to Go types
4. **String Manipulation**: Handling JavaScript strings, including decoding escape sequences
5. **Pattern Matching**: Using tree-sitter queries to find patterns in JavaScript code
6. **HTML Processing**: Extracting JavaScript from HTML documents

These capabilities form the foundation for JSluice's specialized functions like URL extraction and secret detection.

Sources: [tree.go:466-486](), [analyzer.go:12-20]()

## Extension Points

JSluice's core architecture provides several extension points:

1. **URL Matchers**: Custom matchers can be added to detect different URL patterns
2. **Secret Matchers**: Custom matchers can be created to identify specific types of secrets
3. **Query Processing**: Custom query callbacks can be used to process results

This extensibility allows JSluice to be adapted for various use cases and security analysis scenarios.

Sources: [analyzer.go:15-18](), [tree.go:374-393]()

---

# Page: JavaScript Parsing

# JavaScript Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer.go](analyzer.go)
- [cmd/jsluice/testdata/bad-html.html](cmd/jsluice/testdata/bad-html.html)
- [maybeurl_test.go](maybeurl_test.go)
- [set.go](set.go)
- [strings.go](strings.go)
- [strings_test.go](strings_test.go)
- [tree.go](tree.go)

</details>



## Purpose and Scope

This document details how JSluice parses JavaScript code using tree-sitter to create an abstract syntax tree (AST) which serves as the foundation for all analysis capabilities in the system. The JavaScript parsing component is responsible for transforming raw JavaScript source code (including JavaScript embedded in HTML) into a structured, traversable tree representation that can be analyzed for URLs, secrets, and other patterns.

For information about how the parsed code is used to extract URLs, see [URL Extraction](#3), and for information about secret detection, see [Secret Detection](#4).

Sources: [analyzer.go:22-43](), [tree.go:20-39]()

## Architecture Overview

JSluice employs tree-sitter, a parser generator and incremental parsing library, to create a concrete syntax tree from JavaScript source code. The parsing architecture consists of two primary components:

1. **Analyzer** - Entry point for JavaScript analysis that initializes the parser and creates the syntax tree
2. **Node** - A wrapper around tree-sitter nodes providing convenient methods for tree traversal and data extraction

```mermaid
flowchart TD
    subgraph "JavaScript Parsing System"
        JS["JavaScript Source"] --> Parser["tree-sitter Parser"]
        HTML["HTML with Embedded JS"] --> HTMLDetector["HTML Detection"]
        HTMLDetector --> JSExtractor["JavaScript Extractor"]
        JSExtractor --> Parser
        Parser --> AST["Abstract Syntax Tree"]
        AST --> NodeWrapper["Node Wrapper"]
        NodeWrapper --> TreeNavigation["Tree Navigation APIs"]
        NodeWrapper --> QuerySystem["Query System"]
        NodeWrapper --> TypeConversion["Type Conversion"]
        NodeWrapper --> StringDecoding["String Decoding"]
    end
    
    NodeWrapper --> URLExtractor["URL Extraction"]
    NodeWrapper --> SecretDetector["Secret Detection"]
    NodeWrapper --> FormatOutput["Code Formatting"]
```

Sources: [analyzer.go:3-10](), [analyzer.go:22-43](), [tree.go:13-39]()

## Core Components

### Analyzer

The `Analyzer` struct serves as the entry point for parsing and analyzing JavaScript code. It wraps the parse tree and provides methods to extract information from the parsed code.

```mermaid
classDiagram
    class Analyzer {
        -urlMatchers []URLMatcher
        -rootNode *Node
        -userSecretMatchers []SecretMatcher
        +NewAnalyzer(source []byte) *Analyzer
        +Query(q string, fn func(*Node))
        +QueryMulti(q string, fn func(QueryResult))
        +RootNode() *Node
    }
    
    class Node {
        -node *sitter.Node
        -source []byte
        -captureName string
        +Content() string
        +Type() string
        +Query() ...
        +CollapsedString() string
        +AsGoType() any
    }
    
    Analyzer --> "1" Node : contains rootNode
```

The `Analyzer` constructor function `NewAnalyzer` takes a byte slice containing JavaScript source code, detects if it's HTML (extracting JavaScript if needed), and parses it using tree-sitter to create the syntax tree.

Key features:
- Automatically extracts JavaScript from HTML
- Creates and configures a tree-sitter parser for JavaScript
- Wraps the tree-sitter root node in JSluice's `Node` structure
- Provides query methods that delegate to the root node

Sources: [analyzer.go:12-43](), [analyzer.go:49-65]()

### Node

The `Node` struct is a wrapper around tree-sitter's node type that provides convenience methods for tree navigation, data extraction, and querying.

```mermaid
classDiagram
    class Node {
        -node *sitter.Node
        -source []byte
        -captureName string
        +Content() string
        +Type() string
        +ChildByFieldName(name string) *Node
        +Child(index int) *Node
        +NamedChild(index int) *Node
        +Children() []*Node
        +NamedChildren() []*Node
        +Parent() *Node
        +NextSibling() *Node
        +PrevSibling() *Node
        +Query(query string, fn func(*Node))
        +QueryMulti(query string, fn func(QueryResult))
        +CollapsedString() string
        +DecodedString() string
        +AsGoType() any
        +AsMap() map[string]any
        +AsArray() []any
        +AsNumber() any
    }
```

Key features:
- Tree navigation methods (parent, child, siblings)
- Type and content information about nodes
- Conversion of JavaScript values to Go types
- String decoding and manipulation
- Tree-sitter query execution

Sources: [tree.go:20-39](), [tree.go:40-185](), [tree.go:216-321]()

## Parsing Process

### JavaScript Source Code Parsing

The parsing process begins with the `NewAnalyzer` function, which accepts JavaScript source code and returns an `Analyzer` instance with a fully parsed syntax tree.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Analyzer as "NewAnalyzer"
    participant HTML as "HTML Detection"
    participant Parser as "tree-sitter Parser"
    participant Node as "Node Wrapper"
    
    Client->>Analyzer: source []byte
    Analyzer->>HTML: isProbablyHTML(source)
    
    alt is HTML
        HTML->>HTML: extractInlineJS(source)
        HTML-->>Analyzer: extracted JS
    end
    
    Analyzer->>Parser: Create new parser
    Analyzer->>Parser: SetLanguage(javascript)
    Analyzer->>Parser: Parse(source)
    Parser-->>Analyzer: syntax tree
    Analyzer->>Node: Wrap root node
    Analyzer-->>Client: *Analyzer instance
```

Sources: [analyzer.go:22-43](), [analyzer.go:67-103]()

### HTML Detection and JavaScript Extraction

JSluice can handle JavaScript embedded in HTML by automatically detecting HTML content and extracting the JavaScript from `<script>` tags.

The detection logic is simple but effective:
1. Skip whitespace at the beginning of the input
2. Check if the first non-whitespace character is `<`
3. If it is, attempt to parse the input as HTML using goquery
4. Extract text content from all `<script>` tags

Sources: [analyzer.go:67-103](), [cmd/jsluice/testdata/bad-html.html:1-11]()

## Tree Navigation and Querying

### Navigating the Syntax Tree

The `Node` struct provides numerous methods for traversing the syntax tree:

| Method | Description |
|--------|-------------|
| `Child(index)` | Get child at index |
| `NamedChild(index)` | Get named child at index |
| `Children()` | Get all children |
| `NamedChildren()` | Get all named children |
| `Parent()` | Get parent node |
| `NextSibling()` | Get next sibling |
| `PrevSibling()` | Get next named sibling |
| `ChildByFieldName(name)` | Get child by field name |

Named nodes in tree-sitter are nodes that represent meaningful syntax elements rather than just punctuation or separators.

Sources: [tree.go:67-166](), [tree.go:323-337]()

### Executing Queries

JSluice leverages tree-sitter's query system to search for patterns in the syntax tree. Two primary methods are provided:

1. `Query(query, callback)` - Execute a query and call the callback for each matched node
2. `QueryMulti(query, callback)` - Execute a query and call the callback with groups of matched nodes

The query syntax follows tree-sitter's query language, allowing for complex pattern matching against the syntax tree.

```mermaid
flowchart TD
    subgraph "Query Execution"
        QS["Query String"] --> QP["tree-sitter Query Parser"]
        QP --> QC["Query Cursor"]
        AST["Abstract Syntax Tree"] --> QC
        QC --> Match["Next Match"]
        Match --> Filter["Filter Predicates"]
        Filter --> Result["QueryResult"]
        Result --> CB["Callback Function"]
    end
```

Sources: [tree.go:372-465]()

### Converting to Go Types

The `Node` struct provides methods to convert JavaScript values into equivalent Go types:

| JavaScript Type | Go Type | Method |
|-----------------|---------|--------|
| String | string | `DecodedString()` |
| Number | int or float64 | `AsNumber()` |
| Object | map[string]any | `AsMap()` |
| Array | []any | `AsArray()` |
| Boolean | bool | Direct |
| null | nil | Direct |

The `AsGoType()` method automatically converts nodes to the appropriate Go type based on the JavaScript type.

Sources: [tree.go:217-321]()

## String Handling

### JavaScript String Decoding

JavaScript strings can contain various escape sequences that need special handling. JSluice implements a custom lexer in `strings.go` for decoding JavaScript strings:

```mermaid
flowchart TD
    subgraph "String Decoding Process"
        JS["JavaScript String"] --> Dequote["Remove Quotes"]
        Dequote --> Lexer["String Lexer"]
        Lexer --> Tokenize["Tokenize String"]
        
        subgraph "Escape Sequences"
            SE["Single Escapes\n\\n, \\t, etc."]
            HE["Hex Escapes\n\\x3d"]
            OE["Octal Escapes\n\\075"]
            UE["Unicode Escapes\n\\u003d"]
            CE["Codepoint Escapes\n\\u{3d}"]
        end
        
        Tokenize --> SE & HE & OE & UE & CE
        SE & HE & OE & UE & CE --> Decode["Decode to Runes"]
        Decode --> Output["Decoded String"]
    end
```

The string decoder handles various JavaScript escape sequences:
- Single character escapes (e.g., `\n`, `\t`)
- Hex escapes (e.g., `\x3d`)
- Octal escapes (e.g., `\075`)
- Unicode escapes (e.g., `\u003d`)
- Unicode codepoint escapes (e.g., `\u{003d}`)

For example, the string `"/help/doc/user_ed.jsp?loc\x3dhelp\x26target\x3d"` would be decoded to `/help/doc/user_ed.jsp?loc=help&target=`.

Sources: [strings.go:10-250](), [strings_test.go:1-83]()

### String Concatenation Handling

When analyzing JavaScript code for URLs, handling string concatenation is important. The `CollapsedString()` method helps with this by:

1. Recognizing binary expressions (concatenation)
2. Returning the actual content of string literals
3. Replacing other expressions with a placeholder (default: "EXPR")

This allows JSluice to handle patterns like:
```javascript
'./upload.php?profile=' + res.id + '&show=' + $('.container').attr('data-val')
```

Converting it to something more parseable like:
```
./upload.php?profile=EXPR&show=EXPR
```

Sources: [tree.go:177-195]()

## Integration with Analysis System

The parsing component is the foundation for JSluice's analysis capabilities. The AST created by the parser is used by:

1. URL Extraction - To locate and extract URLs from JavaScript code
2. Secret Detection - To identify secrets and sensitive information
3. Query Engine - To run custom queries against the code
4. Code Formatting - To produce formatted JavaScript output

```mermaid
flowchart LR
    subgraph "JavaScript Parsing"
        Parser["tree-sitter Parser"] --> AST["Abstract Syntax Tree"]
        AST --> NodeAPI["Node API"]
    end
    
    NodeAPI --> URLExtractor["URL Extraction\n(*.GetURLs())"]
    NodeAPI --> SecretDetector["Secret Detection\n(*.GetSecrets())"]
    NodeAPI --> QueryEngine["Query Engine\n(*.Query(...))"]
    NodeAPI --> TreePrinter["Tree Printer\n(PrintTree(...))"]
    NodeAPI --> CodeFormatter["Code Formatter\n(*.Format())"]
```

Sources: [analyzer.go:12-20](), [tree.go:361-366](), [tree.go:510-569]()

---

# Page: Objects and Data Structures

# Objects and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer_test.go](analyzer_test.go)
- [objects.go](objects.go)
- [tree.go](tree.go)
- [url-match-jquery.go](url-match-jquery.go)

</details>



This document provides a detailed explanation of the key data structures used throughout JSluice. These data structures form the foundation of the system's ability to parse, navigate, and extract information from JavaScript code. 

For information about how JavaScript parsing works, see [JavaScript Parsing](#2.1). For details on how these data structures are used in URL extraction and secret detection, see [URL Extraction](#3) and [Secret Detection](#4).

## Core Data Structure Hierarchy

JSluice's architecture revolves around several key data structures that build upon each other to provide increasingly sophisticated analysis capabilities.

```mermaid
classDiagram
    class "tree-sitter Node" {
        Raw tree-sitter node
    }
    
    class "Node" {
        +node *sitter.Node
        +source []byte
        +captureName string
        +Content() string
        +Type() string
        +AsGoType() any
        +Query(query string) 
    }
    
    class "Object" {
        +node *Node
        +source []byte
        +GetKeys() []string
        +GetNode(key) *Node
        +GetString(key, default) string
        +AsMap() map[string]string
    }
    
    class "QueryResult" {
        map[string]*Node
        +Add(n *Node)
        +Has(captureName) bool
        +Get(captureName) *Node
    }
    
    "tree-sitter Node" <|-- "Node" : wraps
    "Node" <|-- "Object" : wraps
    "Node" --> "QueryResult" : produces via queries
```

Sources: [tree.go:20-39](). [objects.go:7-21]()

## Node System

The `Node` structure forms the foundation of JSluice's JavaScript analysis capability. It wraps a tree-sitter node and provides a rich API for navigating, querying, and extracting information from the AST.

### Node Structure

```mermaid
classDiagram
    class "Node" {
        +node *sitter.Node
        +source []byte
        +captureName string
        
        Navigation Methods
        +Parent() *Node
        +Child(index) *Node
        +NamedChild(index) *Node
        +Children() []*Node
        +NextSibling() *Node
        +PrevSibling() *Node
        
        Content Methods
        +Content() string
        +RawString() string
        +DecodedString() string
        +CollapsedString() string
        
        Type Conversion
        +AsGoType() any
        +AsMap() map[string]any
        +AsArray() []any
        +AsNumber() any
        +AsObject() Object
        
        Query Methods
        +Query(query string, callback)
        +QueryMulti(query string, callback)
    }
```

Sources: [tree.go:20-492]()

### Key Node Methods

1. **Navigation Methods**: For traversing the AST
   - `Parent()`, `Child(index)`, `NamedChild(index)`
   - `NextSibling()`, `PrevSibling()`, `NextNamedSibling()`, `PrevNamedSibling()`
   - `Children()`, `NamedChildren()`
   - `ForEachChild(fn)`, `ForEachNamedChild(fn)`

2. **Content Methods**: For accessing node content
   - `Content()`: Returns the raw source code for the node
   - `RawString()`: For string nodes, returns the string without quotes
   - `DecodedString()`: Returns the fully decoded JavaScript string
   - `CollapsedString()`: Collapses complex expressions (especially for URLs)

3. **Type Conversion**: For converting JavaScript values to Go types
   - `AsGoType()`: Converts to appropriate Go type based on JavaScript type
   - `AsMap()`: Converts JavaScript objects to Go maps
   - `AsArray()`: Converts JavaScript arrays to Go slices
   - `AsNumber()`: Converts JavaScript numbers to Go int or float64

4. **Query Methods**: For running tree-sitter queries on nodes
   - `Query(query, callback)`: Runs a query, calling callback for each match
   - `QueryMulti(query, callback)`: Runs a query, grouping captures into QueryResults

Sources: [tree.go:41-194](). [tree.go:195-321](). [tree.go:322-366](). [tree.go:374-465]()

### Type Conversion Table

The `AsGoType()` method converts JavaScript values to corresponding Go types:

| JavaScript Type | Go Type | Notes |
|-----------------|---------|-------|
| string | string | Fully decoded |
| number | int or float64 | int for integers, float64 for decimals |
| object | map[string]any | Keys and values recursively converted |
| array | []any | Elements recursively converted |
| true | bool (true) | |
| false | bool (false) | |
| null | nil | |
| other | string | Raw source as string |

Sources: [tree.go:217-253]()

## Object System

The `Object` structure provides a convenient way to work with JavaScript objects. It wraps a `Node` and provides methods for accessing object properties.

### Object Structure and Methods

```mermaid
classDiagram
    class "Object" {
        +node *Node
        +source []byte
        
        Property Access
        +GetNode(key) *Node
        +GetNodeI(key) *Node
        +GetNodeFunc(fn) *Node
        +GetString(key, default) string
        +GetStringI(key, default) string
        +GetObject(key) Object
        
        Key Enumeration
        +GetKeys() []string
        
        Conversion
        +AsMap() map[string]string
        
        Validation
        +HasValidNode() bool
    }
```

Sources: [objects.go:7-130]()

### Key Object Methods

1. **Property Access**:
   - `GetNode(key)`: Gets the node for a property by exact key match
   - `GetNodeI(key)`: Case-insensitive property lookup
   - `GetNodeFunc(fn)`: Flexible property lookup using a function
   - `GetString(key, default)`: Get property as string with default fallback
   - `GetObject(key)`: Get property as an Object for nested objects

2. **Key Enumeration**:
   - `GetKeys()`: Returns a slice of all property keys in the object

3. **Conversion**:
   - `AsMap()`: Converts object to a Go map[string]string

4. **Validation**:
   - `HasValidNode()`: Checks if the underlying node is a valid JavaScript object

Sources: [objects.go:35-130]()

## Query Result System

The `QueryResult` type is used to collect and organize the results of tree-sitter queries. It maps capture names to the corresponding nodes.

### QueryResult Structure

```mermaid
classDiagram
    class "QueryResult" {
        map[string]*Node
        +Add(n *Node)
        +Has(captureName) bool
        +Get(captureName) *Node
    }
```

Sources: [tree.go:383-420]()

### Using QueryResult

When running queries with the `QueryMulti` method, each match is collected into a `QueryResult`. This allows you to access nodes by their capture names:

```
node.QueryMulti("(call_expression function: (identifier) @func-name)", func(qr QueryResult) {
    functionName := qr.Get("func-name")
    // Process the function name...
})
```

Sources: [tree.go:426-465]()

## Output Data Structures

JSluice uses several data structures to represent extracted information. The core ones referenced in the provided code are:

### URL Structure

```mermaid
classDiagram
    class "URL" {
        +URL string
        +QueryParams []string
        +BodyParams []string
        +Method string
        +Headers map[string]string
        +ContentType string
        +Type string
        +Source string
    }
```

Sources: [url-match-jquery.go:48-51]()

The `URL` structure stores information about URLs extracted from JavaScript code:
- `URL`: The actual URL string (possibly with expressions collapsed)
- `QueryParams`: Query parameters in the URL
- `BodyParams`: Body parameters for non-GET requests
- `Method`: HTTP method (GET, POST, etc.)
- `Headers`: HTTP headers
- `ContentType`: Content-Type header
- `Type`: The type of URL (e.g., location assignment, fetch, jQuery call)
- `Source`: The original source code that generated the URL

### Secret Structure

While not fully defined in the provided code, the analyzer_test.go suggests a structure like:

```mermaid
classDiagram
    class "Secret" {
        +Kind string
        +Data any
        +Severity Severity
        +Context any
    }
```

Sources: [analyzer_test.go:23-42]()

The `Secret` structure stores information about secrets extracted from JavaScript code:
- `Kind`: The type of secret (e.g., AWSAccessKey)
- `Data`: The secret data
- `Severity`: The severity of the secret (HIGH, MEDIUM, LOW)
- `Context`: Additional context about where the secret was found

## Relationships Between Data Structures

The following diagram illustrates how these data structures relate to each other and to the overall JSluice system:

```mermaid
graph TD
    subgraph "Core Data Structures"
        A["Node"] --> B["Object"]
        A --> C["QueryResult"]
    end
    
    subgraph "Input Processing"
        JS["JavaScript Source"] --> Parser["Parser"]
        Parser --> RootNode["Root Node"]
    end
    
    subgraph "Analysis"
        RootNode --> Analyzer["Analyzer"]
        Analyzer --> URLMatcher["URL Matchers"]
        Analyzer --> SecretMatcher["Secret Matchers"]
    end
    
    subgraph "Output Structures"
        URLMatcher --> URLObj["URL Objects"]
        SecretMatcher --> SecretObj["Secret Objects"]
    end
    
    A --> RootNode
    B --> URLMatcher
    B --> SecretMatcher
    C --> Analyzer
```

Sources: [tree.go](). [objects.go](). [url-match-jquery.go](). [analyzer_test.go]()

## Summary

JSluice's data structures are designed to provide a rich, convenient API for analyzing JavaScript code. The core structures are:

1. **Node**: Wraps tree-sitter nodes and provides navigation, querying, and content extraction.
2. **Object**: Provides convenient access to JavaScript object properties.
3. **QueryResult**: Organizes the results of tree-sitter queries.
4. **URL and Secret**: Store extracted information from JavaScript code.

These data structures work together to enable JSluice's JavaScript analysis, URL extraction, and secret detection capabilities.

---

# Page: URL Extraction

# URL Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmd/jsluice/testdata/no-file-extension.js](cmd/jsluice/testdata/no-file-extension.js)
- [maybeurl.go](maybeurl.go)
- [url-matchers.go](url-matchers.go)

</details>



URL extraction is a core functionality of JSluice that identifies and extracts URLs from JavaScript source code. This system analyzes JavaScript code to find URLs in various contexts, including API endpoints, navigation targets, and resource references. For information about querying JavaScript code, see [Query Engine](#5.4), and for detecting secrets within the code, see [Secret Detection](#4).

## Overview

The URL extraction system uses a matcher-based approach to identify URLs within a JavaScript Abstract Syntax Tree (AST). These matchers target specific JavaScript patterns that commonly contain URLs, such as fetch calls, location assignments, and string literals.

```mermaid
flowchart TD
    JS["JavaScript Source"] --> Analyzer
    Analyzer --> AST["Parse into AST"]
    AST --> ApplyMatchers["Apply URL Matchers"]
    ApplyMatchers --> URLs["URL Objects"]
    URLs --> PostProcess["Post-processing"]
    PostProcess --> Filter["Filter invalid schemes"]
    Filter --> ExtractParams["Extract query params"]
    ExtractParams --> Results["Final URL Collection"]
    
    subgraph "URL Matchers"
        M1["locationAssignment"]
        M2["locationReplacement"]
        M3["windowOpen"]
        M4["fetch"]
        M5["XMLHttpRequest"]
        M6["jQueryAJAX"]
        M7["stringLiteral"]
        M8["customMatchers"]
    end
    
    ApplyMatchers --> M1 & M2 & M3 & M4 & M5 & M6 & M7 & M8
    M1 & M2 & M3 & M4 & M5 & M6 & M7 & M8 --> URLs
```

Sources: [url-matchers.go:28-105]()

## URL Structure

URLs extracted by JSluice are represented by the `URL` struct, which captures not only the URL string itself but also related metadata about how and where it was found.

```mermaid
classDiagram
    class URL {
        +URL string
        +QueryParams []string
        +BodyParams []string
        +Method string
        +Headers map[string]string
        +ContentType string
        +Type string
        +Source string
        +Filename string
    }
```

Sources: [url-matchers.go:10-26]()

### URL Fields Description

| Field | Description |
|-------|-------------|
| `URL` | The actual URL string found in the source code |
| `QueryParams` | Query parameters extracted from the URL |
| `BodyParams` | Parameters found in the request body |
| `Method` | HTTP method (GET, POST, etc.) when identifiable |
| `Headers` | HTTP headers when found in the context |
| `ContentType` | Content-Type header value when available |
| `Type` | Description of how the URL was found (e.g., "fetch", "locationAssignment") |
| `Source` | Full source code of the node containing the URL |
| `Filename` | Name of the file where the URL was found |

Sources: [url-matchers.go:10-26]()

## URL Extraction Process

The URL extraction process is handled by the `GetURLs()` method of the `Analyzer`. This method searches through the JavaScript AST for patterns that commonly contain URLs.

### Extraction Flow

1. Initialize an empty slice to store URL matches
2. For each node in the AST matching specific types (assignment_expression, call_expression, string):
   - Apply each URL matcher registered with the analyzer
   - Process and validate matches
   - Add valid matches to the results
3. Return the collected URLs

Sources: [url-matchers.go:28-105]()

### URL Processing

When a potential URL is found, several post-processing steps are applied:

1. Decode any escape sequences
2. Filter out unwanted URL schemes (data:, tel:, about:, javascript:)
3. Skip URLs that are entirely made up of expression replacements
4. Parse the URL to extract query parameters
5. Filter out certain known false positives (e.g., www.w3.org)
6. Remove duplicate query parameters

Sources: [url-matchers.go:49-96]()

## URL Matcher System

The URL Matcher system is the core mechanism for identifying URLs in JavaScript code. Each matcher focuses on a specific pattern or construct that may contain a URL.

```mermaid
classDiagram
    class URLMatcher {
        +Type string
        +Fn func(*Node) *URL
    }
    
    class Analyzer {
        +urlMatchers []URLMatcher
        +GetURLs() []*URL
        +AddURLMatcher(URLMatcher)
        +DisableDefaultURLMatchers()
    }
    
    Analyzer --> "0..*" URLMatcher: contains
```

Sources: [url-matchers.go:121-141]()

### Default URL Matchers

JSluice includes several default URL matchers that target common patterns:

| Matcher Type | Description | Node Type |
|--------------|-------------|-----------|
| locationAssignment | `location = "url"` or similar assignments | assignment_expression |
| locationReplacement | `location.replace("url")` calls | call_expression |
| window.open | `window.open("url")` calls | call_expression |
| fetch | `fetch("url", options)` calls | call_expression |
| XMLHttpRequest | `xhr.open("GET", "url")` calls | call_expression |
| jQuery | `$.ajax`, `$.get`, `$.post` calls | call_expression |
| String Literal | String literals that appear to be URLs | string |

Sources: [url-matchers.go:143-324]()

### URL Detection Heuristics

To determine if a string might be a URL, JSluice uses the `MaybeURL` function, which applies several heuristics:

1. Check if the string contains URL-like characters (`/`, `?`, `.`)
2. Ensure it doesn't contain characters typically not found in URLs (spaces, parentheses, quotes, etc.)
3. Special handling for paths that start with a slash
4. Parse as a URL and verify:
   - Valid scheme (http or https)
   - Valid-looking hostname (contains at least one dot)
   - Valid query string with at least one value
   - Known file extension

Sources: [maybeurl.go:20-81]()

## Custom URL Matchers

JSluice allows adding custom URL matchers to extend its detection capabilities:

```go
analyzer.AddURLMatcher(URLMatcher{
    Type: "node_type",
    Fn: func(n *Node) *URL {
        // Custom matching logic
        return &URL{...}
    },
})
```

The default matchers can also be disabled with `DisableDefaultURLMatchers()` if only custom matchers should be used.

Sources: [url-matchers.go:128-141]()

## Example Detection Patterns

The URL extraction system can detect URLs in various contexts:

### Navigation and Redirection

```mermaid
flowchart LR
    A["JavaScript Code"] --> |"location = '/path'"| B["locationAssignment Matcher"]
    A --> |"location.replace('/path')"| C["locationReplacement Matcher"]
    A --> |"window.open('https://example.com')"| D["windowOpen Matcher"]
    
    B & C & D --> E["URL Objects"]
```

Sources: [url-matchers.go:181-255]()

### API Requests

```mermaid
flowchart LR
    A["JavaScript Code"] --> |"fetch('/api/data')"| B["fetch Matcher"]
    A --> |"xhr.open('GET', '/api/data')"| C["XHR Matcher"]
    A --> |"$.get('/api/data')"| D["jQuery Matcher"]
    
    B & C & D --> E["URL Objects"]
```

Sources: [url-matchers.go:257-301]()

### String Literals

String literals that appear to be URLs are captured by the string literal matcher. This provides a fallback for URLs that are not part of a specific JavaScript pattern but might still be interesting.

Sources: [url-matchers.go:308-320]()

## Conclusion

The URL extraction system in JSluice provides a powerful mechanism for identifying URLs in JavaScript code. Its matcher-based approach allows for flexible and extensible URL detection across various JavaScript patterns. For more details on how to use URL extraction through the command-line interface, see [URL Mode](#5.1).

---

# Page: URL Matcher System

# URL Matcher System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objects.go](objects.go)
- [tree_test.go](tree_test.go)
- [url-match-jquery.go](url-match-jquery.go)
- [url-match-xhr.go](url-match-xhr.go)
- [url-matchers.go](url-matchers.go)

</details>



This document describes the URL Matcher System in JSluice, which is responsible for identifying and extracting URLs from JavaScript code. The system uses a pattern-matching approach to detect various ways URLs can appear in JavaScript, from direct string assignments to API calls.

For information about using the URL extraction functionality in practice, see [URL Extraction Examples](#3.2).

## Overview

The URL Matcher System is a core component of JSluice's URL extraction functionality. It consists of a collection of specialized matchers that each target specific JavaScript patterns where URLs commonly appear.

```mermaid
flowchart TD
    subgraph "Analyzer"
        GetURLs["GetURLs() method"]
    end
    
    subgraph "URL Matchers"
        direction LR
        URLMatcher["URLMatcher interface"]
        DefaultMatchers["Default Matchers"]
        CustomMatchers["Custom Matchers"]
    end
    
    subgraph "Specialized Matchers"
        direction LR
        XHR["XMLHttpRequest"]
        jQuery["jQuery AJAX"]
        Location["Location Assignment"]
        WindowOpen["Window Open"]
        Fetch["Fetch API"]
        StringLiteral["String Literals"]
    end
    
    AST["JavaScript AST"] --> GetURLs
    GetURLs --> URLMatcher
    URLMatcher --> DefaultMatchers
    URLMatcher --> CustomMatchers
    DefaultMatchers --> Specialized Matchers
    GetURLs --> "URL Objects"
    
    class GetURLs,URLMatcher emphasis
```

Sources: [url-matchers.go:28-105](), [url-matchers.go:123-126]()

## Core Components

### URL Structure

The system produces `URL` objects that contain the extracted information:

```mermaid
classDiagram
    class URL {
        +URL string
        +QueryParams []string
        +BodyParams []string
        +Method string
        +Headers map[string]string
        +ContentType string
        +Type string
        +Source string
        +Filename string
    }
```

Sources: [url-matchers.go:10-26]()

The `URL` struct includes:
- The actual URL string
- Query parameters extracted from the URL
- Body parameters (for POST requests)
- HTTP method
- HTTP headers
- Content type
- Type of matcher that found the URL
- Source code snippet
- Filename where the URL was found

### URLMatcher Interface

The core of the system is the `URLMatcher` struct that defines how to match and extract URLs:

```mermaid
classDiagram
    class URLMatcher {
        +Type string
        +Fn func(*Node) *URL
    }
```

Sources: [url-matchers.go:123-126]()

Each `URLMatcher` has:
- `Type`: The AST node type it applies to (e.g., "assignment_expression", "call_expression", "string")
- `Fn`: A function that analyzes a node and returns a URL if it matches, or nil if it doesn't

## URL Extraction Process

The `GetURLs` method performs the extraction process:

```mermaid
flowchart TD
    start["GetURLs() starts"] --> query["Query AST for nodes"]
    query --> loop["For each node"]
    loop --> matcher["Apply matching URLMatchers"]
    matcher --> check{"URL found?"}
    check -->|"No"| loop
    check -->|"Yes"| decode["Decode URL string"]
    decode --> filter["Filter unwanted schemes\n(data:, tel:, etc.)"]
    filter --> extract["Extract query parameters"]
    extract --> dedup["Deduplicate parameters"]
    dedup --> add["Add to results"]
    add --> loop
    loop --> finish["Return all matches"]
```

Sources: [url-matchers.go:28-105]()

Key steps in the process:
1. Query the AST for nodes of interest using a tree-sitter query
2. For each node, apply all URL matchers that match the node type
3. Process and validate any found URLs
4. Extract query parameters from the URL
5. Deduplicate and return the results

## Default URL Matchers

JSluice comes with several built-in URL matchers to detect common patterns:

| Matcher | Type | Description | File |
|---------|------|-------------|------|
| XMLHttpRequest | call_expression | Matches `xhr.open(method, url)` | [url-match-xhr.go]() |
| jQuery AJAX | call_expression | Matches `$.ajax()`, `$.get()`, `$.post()` | [url-match-jquery.go]() |
| Location Assignment | assignment_expression | Matches `location.href = "url"` | [url-matchers.go:181-210]() |
| Location Replacement | call_expression | Matches `location.replace("url")` | [url-matchers.go:212-233]() |
| Window Open | call_expression | Matches `window.open("url")` | [url-matchers.go:235-255]() |
| Fetch API | call_expression | Matches `fetch("url")` | [url-matchers.go:257-281]() |
| Function Calls with URL args | call_expression | Matches other function calls with URL parameters | [url-matchers.go:283-301]() |
| String Literals | string | Matches standalone URL-like strings | [url-matchers.go:303-320]() |

Sources: [url-matchers.go:144-324](), [url-match-xhr.go](), [url-match-jquery.go]()

### XMLHttpRequest Matcher

The XMLHttpRequest matcher is specialized to handle both URL extraction and header parsing:

```mermaid
flowchart TD
    start["XHR Matcher"] --> check1{"Function name\nends with .open?"}
    check1 -->|"No"| exit["Return nil"]
    check1 -->|"Yes"| check2{"First arg is\nvalid HTTP method?"}
    check2 -->|"No"| exit
    check2 -->|"Yes"| extract["Extract URL from second arg"]
    extract --> findHeaders["Find headers in scope"]
    findHeaders --> lookForSetHeader["Look for setRequestHeader calls\non same object"]
    lookForSetHeader --> collectHeaders["Collect header name/values"]
    collectHeaders --> createURL["Create URL object with\nmethod, URL, and headers"]
    createURL --> return["Return URL object"]
```

Sources: [url-match-xhr.go:34-168]()

### jQuery Matcher

The jQuery matcher handles multiple jQuery AJAX call patterns:

```mermaid
flowchart TD
    start["jQuery Matcher"] --> check1{"Is jQuery call?\n($.ajax, $.get, $.post)"}
    check1 -->|"No"| exit["Return nil"]
    check1 -->|"Yes"| check2{"First arg is string?"}
    check2 -->|"Yes"| extractURL["Extract URL from first arg"]
    check2 -->|"No"| check3{"First arg is settings object?"}
    check3 -->|"Yes"| extractFromSettings["Extract URL from settings.url"]
    check3 -->|"No"| exit
    
    extractURL --> methodCheck{"Is $.post or $.get?"}
    methodCheck -->|"$.post"| setPost["Set method=POST"]
    methodCheck -->|"$.get"| setGet["Set method=GET"]
    methodCheck -->|"$.ajax"| checkSettings["Check second arg for settings"]
    
    extractFromSettings --> extractOtherSettings["Extract method, headers, etc."]
    setPost --> checkData["Check for data object"]
    setGet --> checkData
    checkSettings --> extractOtherSettings
    
    extractOtherSettings --> createURL["Create URL object"]
    checkData --> createURL
    createURL --> return["Return URL object"]
```

Sources: [url-match-jquery.go:9-131]()

## Extensibility

The URL Matcher System is designed to be extensible. You can:

1. Add custom matchers using `Analyzer.AddURLMatcher()`
2. Disable default matchers using `Analyzer.DisableDefaultURLMatchers()`

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant Analyzer as "Analyzer"
    participant Matchers as "URL Matchers"
    
    App->>Analyzer: "Create new Analyzer"
    opt Add custom matcher
        App->>Analyzer: "AddURLMatcher(newMatcher)"
        Analyzer->>Matchers: "Register new matcher"
    end
    opt Disable defaults
        App->>Analyzer: "DisableDefaultURLMatchers()"
        Analyzer->>Matchers: "Clear default matchers"
    end
    App->>Analyzer: "GetURLs()"
    Analyzer->>Matchers: "Apply all matchers"
    Matchers-->>Analyzer: "Return matches"
    Analyzer-->>App: "Return URL objects"
```

Sources: [url-matchers.go:128-141]()

## URL Extraction Helper Functions

The system uses several helper functions to process extracted URLs:

| Function | Purpose |
|----------|---------|
| `DecodeString` | Decodes escaped characters in URLs |
| `MaybeURL` | Checks if a string is likely a URL |
| `unique` | Deduplicates a slice of values |
| `isInterestingAssignment` | Checks if an assignment target is URL-related |

Sources: [url-matchers.go:107-119](), [url-matchers.go:146-171]()

## Post-Processing

After a URL is extracted, several post-processing steps are applied:

1. URL strings are decoded to handle escape sequences
2. URLs with unusable schemes (data:, tel:, about:, javascript:) are filtered out
3. URLs that consist entirely of expression placeholders are skipped
4. Query parameters are extracted from the URL and added to the `QueryParams` field
5. Duplicate parameters are deduplicated

Sources: [url-matchers.go:49-96]()

## Integration with the Node System

The URL Matcher System relies on JSluice's Node system to analyze JavaScript AST nodes:

```mermaid
flowchart LR
    URLMatcher --> Node["Node\n(JavaScript AST Node)"]
    Node --> Content["Content()"]
    Node --> Type["Type()"]
    Node --> CollapsedString["CollapsedString()"]
    Node --> IsStringy["IsStringy()"]
    Node --> AsObject["AsObject()"]
    
    AsObject --> Object["Object\nHelper"]
    Object --> GetString["GetString()"]
    Object --> GetKeys["GetKeys()"]
    Object --> AsMap["AsMap()"]
```

Sources: [objects.go:7-130](), [tree_test.go:11-45]()

The `CollapsedString()` method is particularly important as it handles turning complex string expressions into a simplified form where variables and expressions are replaced with a placeholder:

```
"./login.php?redirect="+url  →  "./login.php?redirect=EXPR"
```

This allows the system to extract the fixed parts of URLs even when they include dynamic components.

Sources: [tree_test.go:11-45]()

---

# Page: URL Extraction Examples

# URL Extraction Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/README.mkd](cmd/README.mkd)
- [cmd/jsluice/urls.go](cmd/jsluice/urls.go)
- [examples/README.mkd](examples/README.mkd)
- [examples/secrets/main.go](examples/secrets/main.go)
- [examples/urlmatcher/main.go](examples/urlmatcher/main.go)
- [user-patterns_test.go](user-patterns_test.go)

</details>



This page provides practical examples of how to use JSluice's URL extraction functionality in different scenarios. It demonstrates how to extract URLs from JavaScript code using both the command-line interface and the Go API. For information about the underlying URL matcher system, see [URL Matcher System](#3.1).

## Basic URL Extraction

JSluice can extract various types of URLs from JavaScript code, including API endpoints, navigation URLs, and resource references. At its core, URL extraction is performed by the `Analyzer` which applies various matchers to identify URLs in the code.

### Command Line Example

The simplest way to extract URLs is using the CLI:

```bash
jsluice urls file.js
```

This produces JSONL output with details about each extracted URL:

```json
{"URL":"https://api.example.com/v1/users","QueryParams":["id","token"],"Method":"GET","Headers":{"Authorization":"Bearer ${token}"},"Type":"fetch","Source":"fetch('https://api.example.com/v1/users?id=123&token=abc')"}
```

Sources: [cmd/jsluice/urls.go:11-57]()

### API Example

Using the Go API for URL extraction:

```go
// Create an analyzer for JavaScript code
analyzer := jsluice.NewAnalyzer([]byte(`
    // JavaScript code
    fetch('https://api.example.com/data');
    location.href = 'https://example.com/page';
`))

// Extract URLs
for _, url := range analyzer.GetURLs() {
    fmt.Println(url.URL, url.Type)
}
```

Sources: [examples/urlmatcher/main.go:10-39]()

## URL Extraction Flow

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["jsluice.NewAnalyzer()"]
    B --> C["analyzer.GetURLs()"]
    C --> D["Apply Built-in Matchers"]
    C --> E["Apply Custom Matchers"]
    D --> F["URL Objects"]
    E --> F
    F --> G["Post-processing"]
    G --> H["Final URL Collection"]

    subgraph "Built-in Matchers"
        D1["fetch()"]
        D2["location.href"]
        D3["window.open()"]
        D4["String literals"]
    end

    D --> D1 & D2 & D3 & D4
```

Sources: [cmd/jsluice/urls.go:25-56]()

## Custom URL Matchers

JSluice allows you to extend its URL extraction capabilities by adding custom URL matchers. This is particularly useful for project-specific URL patterns or for supporting frameworks that aren't covered by the built-in matchers.

### Matcher Structure

A URL matcher consists of:
1. A type identifier (what kind of AST node to match)
2. A function that processes the node and returns a URL object if there's a match

```mermaid
classDiagram
    class URLMatcher {
        +Type string
        +Fn func(*Node) *URL
    }
    
    class Node {
        +DecodedString() string
        +ChildByFieldName(string) *Node
        +Parent() *Node
    }
    
    class URL {
        +URL string
        +QueryParams []string
        +Method string
        +Headers map[string]string
        +Type string
        +Source string
    }
    
    URLMatcher --> Node : processes
    URLMatcher --> URL : returns
```

Sources: [examples/urlmatcher/main.go:21-35]()

### Custom Matcher Example

Here's an example of creating a custom URL matcher that extracts `mailto:` URLs:

```go
analyzer := jsluice.NewAnalyzer(sourceCode)

// Add a custom URL matcher for mailto: links
analyzer.AddURLMatcher(
    jsluice.URLMatcher{"string", func(n *jsluice.Node) *jsluice.URL {
        val := n.DecodedString()
        if !strings.HasPrefix(val, "mailto:") {
            return nil
        }

        return &jsluice.URL{
            URL:  val,
            Type: "mailto",
        }
    }},
)

// Extract all URLs including our custom matches
urls := analyzer.GetURLs()
```

Sources: [examples/urlmatcher/main.go:10-39]()

## URL Resolution and Filtering

JSluice provides several options for processing extracted URLs, including resolving relative paths and filtering duplicates.

### Resolving Relative Paths

When extracting URLs from JavaScript embedded in HTML pages or from scripts loaded from a specific domain, you may want to resolve relative paths to full URLs:

```mermaid
flowchart LR
    A["Relative URL: /api/users"] --> B["Resolution Process"]
    C["Base URL: https://example.com"] --> B
    B --> D["Absolute URL: https://example.com/api/users"]
```

In the CLI, you can use the `--resolve` flag:

```bash
jsluice urls --resolve https://example.com file.js
```

In the API, you can resolve URLs manually after extraction:

```go
baseURL, _ := url.Parse("https://example.com")
for _, m := range urls {
    parsed, err := url.Parse(m.URL)
    if err == nil {
        m.URL = baseURL.ResolveReference(parsed).String()
    }
}
```

Sources: [cmd/jsluice/urls.go:15-43]()

### Filtering and Deduplication

The CLI tool provides options for filtering and deduplicating URLs:

1. Ignoring string literals with `--ignore-strings`
2. Removing duplicate URLs with the `--unique` flag 
3. Including or excluding the source code context with `--include-source`

```mermaid
flowchart TD
    A["Raw Extracted URLs"] --> B{"Apply Filters"}
    B -->|"--ignore-strings"| C["Remove string literals"]
    B -->|"--unique"| D["Remove duplicates"]
    C & D --> E["Filtered URL Collection"]
```

Sources: [cmd/jsluice/urls.go:25-48]()

## Advanced URL Extraction Scenarios

Let's explore some more complex URL extraction scenarios that demonstrate JSluice's capabilities.

### Extracting URLs from Configuration Objects

JavaScript applications often store URLs in configuration objects:

```javascript
const config = {
    apiEndpoint: 'https://api.example.com/v1',
    imagesCDN: 'https://cdn.example.com/images/'
};
```

JSluice can extract these URLs using string matchers, but you might want to create a custom matcher for more context:

```go
analyzer.AddURLMatcher(
    jsluice.URLMatcher{"assignment_expression", func(n *jsluice.Node) *jsluice.URL {
        // Look for assignments to config properties
        // Implementation details omitted for brevity
    }},
)
```

### Handling Template Literals and Concatenated URLs

Modern JavaScript often uses template literals for URLs:

```javascript
const userId = 123;
fetch(`https://api.example.com/users/${userId}`);
```

Or string concatenation:

```javascript
const baseUrl = 'https://api.example.com';
const endpoint = baseUrl + '/users?id=' + userId;
```

JSluice attempts to handle these cases, but complex dynamic URLs might require custom matchers or post-processing.

## Output Format

When using the CLI tool, URL extraction results are output in JSONL format with each line containing a JSON object with the following fields:

| Field | Description |
|-------|-------------|
| URL | The extracted URL string |
| QueryParams | Array of query parameter names (if present) |
| Method | HTTP method (if determinable) |
| Headers | Map of HTTP headers (if present) |
| Type | Type of matcher that found the URL |
| Source | Original source code (if included) |
| Filename | Source file path (if applicable) |

Example output:

```json
{"URL":"https://api.example.com/v1/data","QueryParams":["id","token"],"Method":"GET","Type":"fetch","Filename":"app.js"}
```

Sources: [cmd/jsluice/urls.go:50-55]()

## Integration Examples

### Combining URL Extraction with Secret Detection

URLs often contain sensitive information in query parameters. You can use JSluice's URL extraction in combination with secret detection:

```go
analyzer := jsluice.NewAnalyzer(source)

// Extract URLs
urls := analyzer.GetURLs()

// Look for sensitive query parameters
for _, url := range urls {
    for _, param := range url.QueryParams {
        if isSensitiveParam(param) {
            fmt.Printf("Sensitive parameter in URL: %s\n", url.URL)
        }
    }
}
```

### Processing Multiple Files

When analyzing a codebase, you'll often want to extract URLs from multiple files:

```go
files := []string{"file1.js", "file2.js", "file3.js"}
allURLs := make([]*jsluice.URL, 0)

for _, file := range files {
    source, err := os.ReadFile(file)
    if err != nil {
        continue
    }
    
    analyzer := jsluice.NewAnalyzer(source)
    urls := analyzer.GetURLs()
    
    // Add filename to each URL
    for _, url := range urls {
        url.Filename = file
    }
    
    allURLs = append(allURLs, urls...)
}
```

Sources: [cmd/jsluice/urls.go:11-57]()

## Summary

JSluice provides a powerful and flexible system for extracting URLs from JavaScript code. By using the built-in matchers and creating custom ones when needed, you can effectively identify endpoints, navigation targets, and resource references in web applications.

The URL extraction functionality can be used via the command-line interface or by integrating the Go API into your own tools and workflows. The system is designed to be extensible, allowing you to tailor the extraction process to your specific needs.

For more details about the underlying matcher system that powers URL extraction, see the [URL Matcher System](#3.1) documentation.

---

# Page: Secret Detection

# Secret Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [secret-matchers.go](secret-matchers.go)
- [user-patterns.go](user-patterns.go)

</details>



## Purpose and Scope

This document details JSluice's secret detection system, which identifies sensitive information in JavaScript code such as API keys, credentials, and configuration objects. The secret detection functionality analyzes JavaScript abstract syntax trees (ASTs) to locate potential secrets based on pattern matching and structural analysis.

For information about extracting URLs from JavaScript, see [URL Extraction](#3). For details on creating custom secret matchers, see [Custom Secret Matchers](#4.2).

## Secret Detection Overview

JSluice's secret detection system identifies sensitive information in JavaScript code by analyzing the AST and applying a series of pattern matchers. These matchers look for specific code structures or string patterns that might indicate the presence of secrets.

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["Analyzer.GetSecrets()"]
    B --> C["Parse JavaScript into AST"]
    C --> D["Apply Secret Matchers"]
    
    subgraph "Secret Matchers Process"
        D --> E["Run Tree-sitter Query"]
        E --> F["Apply Matcher Function"]
        F --> G["Create Secret Object"]
    end
    
    G --> H["Return Collection of Secrets"]
    
    subgraph "Secret Types"
        I["AWS Keys"]
        J["GCP Keys"]
        K["Firebase Config"]
        L["GitHub Keys"]
        M["Custom Patterns"]
    end
    
    D --> I & J & K & L & M
```

Secret detection operates by:
1. Parsing JavaScript code into an AST
2. Running tree-sitter queries to find relevant nodes
3. Applying matcher functions to those nodes to identify secrets
4. Creating structured Secret objects with metadata
5. Returning the collection of detected secrets

Sources: [secret-matchers.go:45-80]()

## Secret Data Structure

The primary data structure in the secret detection system is the `Secret` struct:

```mermaid
classDiagram
    class Secret {
        +string Kind
        +any Data
        +string Filename
        +Severity Severity
        +any Context
    }
    
    class Severity {
        <<enumeration>>
        SeverityInfo
        SeverityLow
        SeverityMedium
        SeverityHigh
    }
    
    Secret --> Severity : uses
```

Each detected secret contains:
- **Kind**: The type of secret (e.g., "aws", "gcp", "firebase")
- **Data**: The actual secret content (variable depending on the secret type)
- **Filename**: The source file where the secret was found (optional)
- **Severity**: The severity level of the finding
- **Context**: Additional contextual information about where the secret was found

The severity levels provide a standardized way to classify the importance of findings:
- **SeverityInfo**: Informational findings (lowest priority)
- **SeverityLow**: Low-risk findings
- **SeverityMedium**: Medium-risk findings 
- **SeverityHigh**: High-risk findings (highest priority)

Sources: [secret-matchers.go:9-25]()

## Secret Matcher System

JSluice uses a matcher-based architecture to identify secrets. Each matcher consists of:

1. A tree-sitter query that identifies nodes of interest in the AST
2. A function that analyzes those nodes to extract secret information

```mermaid
classDiagram
    class SecretMatcher {
        +string Query
        +function Fn(*Node) *Secret
    }
    
    class Analyzer {
        +GetSecrets() []*Secret
        +AddSecretMatcher(SecretMatcher)
        +AddSecretMatchers([]SecretMatcher)
    }
    
    Analyzer --> "many" SecretMatcher : uses
```

The matcher function receives a node from the AST and either:
- Returns a Secret object if a valid secret is found
- Returns nil if no secret is found or if the node doesn't contain the expected pattern

Sources: [secret-matchers.go:82-88](), [secret-matchers.go:28-43]()

## Built-in Secret Matchers

JSluice includes several built-in matchers for common secrets:

| Matcher | Purpose | Severity |
|---------|---------|----------|
| awsMatcher | Detects AWS access keys and secret keys | High |
| gcpKeyMatcher | Identifies Google Cloud Platform API keys | High |
| firebaseMatcher | Finds Firebase configuration objects | Medium |
| githubKeyMatcher | Detects GitHub tokens and access keys | High |

Additional matchers are included in the codebase but disabled by default due to high false positive rates:
- React application environment variables (`REACT_APP_` prefixed variables)
- Generic "secret" keyword detection

The `AllSecretMatchers()` function returns the complete list of active built-in matchers.

Sources: [secret-matchers.go:91-166]()

## Custom Pattern Detection

JSluice supports user-defined patterns for secret detection through the `UserPattern` system. This allows for flexible pattern matching based on regular expressions:

```mermaid
classDiagram
    class UserPattern {
        +string Name
        +string Key
        +string Value
        +Severity Severity
        +UserPattern[] Object
        -regexp.Regexp reKey
        -regexp.Regexp reValue
        +ParseRegex() error
        +MatchValue(string) bool
        +MatchKey(string) bool
        +SecretMatcher() SecretMatcher
    }
    
    class UserPatterns {
        +SecretMatchers() []SecretMatcher
    }
    
    UserPatterns --> "many" UserPattern : contains
```

User patterns can match in three different ways:
1. **String Matcher**: Matches against string literals using a regular expression
2. **Pair Matcher**: Matches against key-value pairs in objects where both key and value match specified patterns
3. **Object Matcher**: Matches against object structures that contain multiple specific key-value pairs

User patterns are typically defined in JSON format and can be parsed using the `ParseUserPatterns()` function.

Sources: [user-patterns.go:10-193]()

## Using the Secret Detection API

To use secret detection in JSluice:

```go
// Create a new analyzer with JavaScript source
analyzer := jsluice.NewAnalyzer(source)

// Get all secrets from the source
secrets := analyzer.GetSecrets()

// Add a custom matcher if needed
analyzer.AddSecretMatcher(jsluice.SecretMatcher{
    Query: "(string) @matches",
    Fn: func(n *jsluice.Node) *jsluice.Secret {
        // Custom logic to identify secrets
    },
})
```

### Adding Custom Matchers

Custom matchers can be created in two ways:

1. Programmatically, by creating a `SecretMatcher` with a tree-sitter query and a matcher function
2. Through the user pattern system, by creating `UserPattern` objects that are converted to matchers

```mermaid
flowchart LR
    A["JavaScript Source"] --> B["Analyzer"]
    C["Built-in Matchers"] --> B
    D["Custom Matchers"] --> B
    E["User Patterns"] --> F["Convert to Matchers"] --> D
    B --> G["Secret Collection"]
```

Sources: [secret-matchers.go:28-43](), [user-patterns.go:194-229]()

## Integration with JSluice CLI

Secret detection is exposed through the JSluice CLI via the "secrets" mode, which:
1. Processes JavaScript input (files, URLs, WARC archives)
2. Applies both built-in and optional user-defined matchers
3. Outputs detected secrets in a structured format (typically JSONL)

The CLI supports loading custom patterns from a JSON file, enabling extensible secret detection without modifying the code.

For more details about using secrets mode in the CLI, see [Secrets Mode](#5.2).

Sources: [secret-matchers.go:45-80](), [user-patterns.go:194-229]()

---

# Page: Built-in Secret Matchers

# Built-in Secret Matchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [secret-aws.go](secret-aws.go)
- [secret-gcp.go](secret-gcp.go)
- [secret-github.go](secret-github.go)
- [secret-matchers.go](secret-matchers.go)

</details>



## Purpose and Scope

This page documents the built-in secret matchers in JSluice, which are responsible for detecting various types of secrets and sensitive information within JavaScript code. These matchers are part of the secret detection functionality described in the [Secret Detection](#4) section. For information about adding your own custom secret matchers, see [Custom Secret Matchers](#4.2).

## Secret Matcher Architecture

A Secret Matcher in JSluice consists of two primary components:

1. A tree-sitter query to identify nodes of interest in the JavaScript AST
2. A function that processes each matched node to detect and extract secret information

```mermaid
classDiagram
    class SecretMatcher {
      +Query string
      +Fn func(*Node) *Secret
    }
    
    class Secret {
      +Kind string
      +Data any
      +Filename string
      +Severity Severity
      +Context any
    }
    
    class Severity {
      SeverityInfo
      SeverityLow
      SeverityMedium
      SeverityHigh
    }
    
    SecretMatcher --> Secret : produces
    Secret --> Severity : has
```

Sources: [secret-matchers.go:82-88](), [secret-matchers.go:9-15](), [secret-matchers.go:17-25]()

## Secret Detection Flow

The following diagram illustrates how secret matchers are applied to detect secrets in JavaScript code:

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["Parse into AST"]
    B --> C["Retrieve All Secret Matchers"]
    C --> D["Execute Tree-sitter Queries"]
    D --> E["Apply Matcher Functions"]
    E --> F["Collect Valid Secret Matches"]
    F --> G["Return Secret Collection"]
    
    subgraph "Built-in Secret Matchers"
        M1["awsMatcher()"]
        M2["gcpKeyMatcher()"]
        M3["firebaseMatcher()"]
        M4["githubKeyMatcher()"]
        M5["reactApp (disabled)"]
        M6["genericSecret (disabled)"]
    end
    
    C --> M1 & M2 & M3 & M4 & M5 & M6
    M1 & M2 & M3 & M4 & M5 & M6 --> E
```

Sources: [secret-matchers.go:45-80](), [secret-matchers.go:90-166]()

## Secret Object Structure

When a secret is detected, it's returned as a `Secret` struct with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| Kind | string | Type of secret (e.g., "AWSAccessKey", "gcpKey") |
| Data | any | The secret data, typically stored as a map |
| Filename | string | Optional source filename |
| Severity | Severity | Severity level (info, low, medium, high) |
| Context | any | Additional context, often the surrounding object |

Sources: [secret-matchers.go:9-15]()

### Severity Levels

JSluice uses four severity levels for detected secrets:

| Level | Description |
|-------|-------------|
| SeverityInfo | Informational findings, lowest priority |
| SeverityLow | Low-risk findings |
| SeverityMedium | Medium-risk findings |
| SeverityHigh | High-risk findings, highest priority |

Sources: [secret-matchers.go:17-25]()

## Built-in Secret Matchers

JSluice provides several built-in secret matchers that are automatically used when calling `GetSecrets()` on an Analyzer instance.

```mermaid
classDiagram
    class AllSecretMatchers {
        +Returns all built-in matchers
    }
    
    class SecretImplementations {
        awsMatcher()
        gcpKeyMatcher()
        firebaseMatcher()
        githubKeyMatcher()
        reactAppMatcher~disabled~
        genericSecretMatcher~disabled~
    }
    
    AllSecretMatchers --> SecretImplementations : returns
```

Sources: [secret-matchers.go:90-166]()

### AWS Access Key Matcher

The AWS Access Key matcher searches for AWS access keys in string literals and checks for corresponding secret keys in the same object.

**Detection Method:**
1. Looks for string literals using the tree-sitter query `(string) @matches`
2. Validates that the string matches AWS access key format (starts with one of the authorized prefixes)
3. Checks for a corresponding secret key in the same object

**Severity:**
- Low if only access key is found
- High if both access key and secret key are found

Sources: [secret-aws.go:8-94]()

### GCP API Key Matcher

The GCP API Key matcher identifies Google Cloud Platform API keys in string literals.

**Detection Method:**
1. Looks for string literals using the tree-sitter query `(string) @matches`
2. Checks if the string starts with "AIza" prefix
3. Validates the string against the regex pattern `^AIza[a-zA-Z0-9+_-]+$`

**Severity:**
- Low

Sources: [secret-gcp.go:8-49]()

### Firebase Configuration Matcher

The Firebase Configuration matcher identifies Firebase configuration objects.

**Detection Method:**
1. Looks for object literals using the tree-sitter query `(object) @matches`
2. Checks if the object has the required Firebase configuration fields:
   - apiKey
   - authDomain
   - projectId
   - storageBucket
3. Verifies that the apiKey starts with "AIza"

**Severity:**
- High

Sources: [secret-gcp.go:51-83]()

### GitHub Token Matcher

The GitHub Token matcher identifies GitHub personal access tokens in string literals.

**Detection Method:**
1. Looks for string literals using the tree-sitter query `(string) @matches`
2. Validates the string against the regex pattern for GitHub tokens: `([a-zA-Z0-9_-]{2,}:)?ghp_[a-zA-Z0-9]{30,}`

**Severity:**
- Low

Sources: [secret-github.go:7-42]()

### Disabled Matchers

JSluice also includes two additional matchers that are disabled by default due to high false positive rates:

1. **ReactApp Matcher**
   - Identifies objects containing keys with "REACT_APP_" prefixes
   - Currently disabled due to high false positive rate

2. **Generic Secret Matcher**
   - Identifies object pairs where the key contains "secret"
   - Currently disabled due to very high false positive rate

Sources: [secret-matchers.go:99-123](), [secret-matchers.go:125-164]()

## Context Enrichment

All built-in matchers attempt to enrich the detection with context. When a secret is found in an object literal, the matcher captures the entire object to provide additional context about the secret's usage.

For example, the AWS matcher will:
1. Detect an AWS access key
2. Check the parent object for a corresponding secret key
3. Include the entire object as context in the returned Secret

```mermaid
flowchart TD
    A["Detect Secret String"] --> B["Check Parent Node"]
    B --> C["If Parent is 'pair'"]
    C --> D["Check Grandparent Node"]
    D --> E["If Grandparent is 'object'"]
    E --> F["Add entire object as context"]
    F --> G["Return enriched Secret"]
```

Sources: [secret-aws.go:57-91](), [secret-gcp.go:34-46](), [secret-github.go:26-38]()

## Integration in GetSecrets Method

The `GetSecrets()` method in the Analyzer retrieves all secret matchers, applies them to the JavaScript AST, and collects the results:

1. Retrieves all built-in secret matchers via `AllSecretMatchers()`
2. Adds any custom user-defined matchers
3. Executes each matcher's query against the AST
4. Applies the matcher function to each matching node
5. Collects and returns all detected secrets

Sources: [secret-matchers.go:45-80]()

---

# Page: Custom Secret Matchers

# Custom Secret Matchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/testdata/patterns.json](cmd/jsluice/testdata/patterns.json)
- [cmd/jsluice/testdata/simple-b64.js](cmd/jsluice/testdata/simple-b64.js)
- [examples/secrets/main.go](examples/secrets/main.go)
- [examples/urlmatcher/main.go](examples/urlmatcher/main.go)
- [user-patterns.go](user-patterns.go)
- [user-patterns_test.go](user-patterns_test.go)

</details>



This document explains how to create and use custom secret matchers in JSluice. Custom secret matchers allow you to define your own patterns for identifying sensitive information in JavaScript code beyond the built-in matchers. For information about built-in secret matchers that come with JSluice, see [Built-in Secret Matchers](#4.1).

## Understanding Secret Matchers

Secret matchers are components that identify sensitive information in JavaScript code by examining the Abstract Syntax Tree (AST) produced by the JavaScript parser. Each secret matcher consists of two main parts:

1. A tree-sitter query string that selects AST nodes to examine
2. A callback function that analyzes each matched node and returns a Secret object if a secret is found

```mermaid
classDiagram
    class SecretMatcher {
        +Query string
        +Fn func(*Node) *Secret
    }
    
    class Secret {
        +Kind string
        +Data any
        +Severity Severity
        +Context any
    }
    
    SecretMatcher --> Secret : produces
```

Sources: [user-patterns.go:80-192]()

## Creating Custom Secret Matchers Programmatically

You can create custom secret matchers programmatically and add them to an Analyzer instance. This approach gives you the most flexibility for complex matching logic.

```mermaid
flowchart TD
    A["Create Analyzer"] --> B["Define Secret Matcher"]
    B --> C["Add Matcher to Analyzer"]
    C --> D["Get Secrets"]
    
    subgraph "Secret Matcher Components"
        E["Tree-sitter Query"]
        F["Matcher Function"]
    end
    
    B --- E
    B --- F
```

To add a custom secret matcher to an analyzer:

1. Create a `SecretMatcher` struct with:
   - A tree-sitter query string that selects AST nodes
   - A function that examines matched nodes and returns a `Secret` object when a match is found
2. Add the matcher to the analyzer using `AddSecretMatcher()`

Here's the structure of a matcher function:

```
func(n *jsluice.Node) *jsluice.Secret {
    // Analyze the node and its structure
    // Return a Secret object if a match is found
    // Return nil if no match is found
}
```

The Secret object should include:
- `Kind`: A string identifier for the type of secret
- `Data`: Information about the secret (typically a map)
- `Severity`: How critical the secret is (Low, Medium, High, or Info)
- `Context`: Additional contextual information (optional)

Sources: [examples/secrets/main.go:19-44]()

## Using JSON Pattern Definitions

For simpler use cases, you can define patterns in a JSON file and load them using the command-line tool or programmatically using the `ParseUserPatterns()` function.

### Pattern Types

JSluice supports three types of patterns:

```mermaid
flowchart TD
    A["User Pattern"] --> B["String Pattern"]
    A --> C["Key-Value Pattern"]
    A --> D["Object Pattern"]
    
    B["String Pattern<br>Matches string literals"]
    C["Key-Value Pattern<br>Matches property name/value pairs"]
    D["Object Pattern<br>Matches objects with specific properties"]
```

Sources: [user-patterns.go:80-192]()

### JSON Pattern Structure

A pattern definition in JSON includes the following fields:

| Field | Description | Required |
|-------|-------------|----------|
| `name` | Identifier for the pattern | Yes |
| `value` | Regex pattern to match against string values | Conditional* |
| `key` | Regex pattern to match against property names | Conditional* |
| `severity` | Importance level (low, medium, high, info) | No (defaults to info) |
| `object` | Array of sub-patterns for matching object properties | Conditional* |

*At least one of `value`, `key`, or `object` must be specified.

Sources: [user-patterns.go:10-24](), [user-patterns.go:55-57]()

## Pattern Examples

### String Pattern

Matches any string literal that matches the specified regex pattern:

```json
{
    "name": "base64",
    "value": "(eyJ|YTo|Tzo|PD[89]|rO0)[%a-zA-Z0-9+/]+={0,2}",
    "severity": "low"
}
```

This pattern identifies base64-encoded strings by looking for common prefixes followed by base64 character sets.

Sources: [cmd/jsluice/testdata/patterns.json:2-6]()

### Key-Value Pattern

Matches property name/value pairs where both the key and value match specified patterns:

```json
{
    "name": "genericSecret",
    "key": "(secret|private|apikey)",
    "value": "[%a-zA-Z0-9+/]+"
}
```

This pattern identifies properties with names containing "secret", "private", or "apikey", with alphanumeric values.

Sources: [cmd/jsluice/testdata/patterns.json:7-11]()

### Object Pattern

Matches JavaScript objects that contain all the specified properties:

```json
{
    "name": "firebaseConfig",
    "severity": "high",
    "object": [
        {"key": "apiKey", "value": "^AIza.+"},
        {"key": "authDomain"},
        {"key": "projectId"},
        {"key": "storageBucket"}
    ]
}
```

This pattern identifies Firebase configuration objects by looking for objects containing all the listed properties. Note that some sub-patterns only specify a key without a value pattern, which means they'll match any value.

Sources: [cmd/jsluice/testdata/patterns.json:12-21]()

## How Pattern Matching Works

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["Tree-sitter Parser"]
    B --> C["AST"]
    C --> D["Apply Secret Matchers"]
    
    D --> E["String Matchers"]
    D --> F["Key-Value Matchers"]
    D --> G["Object Matchers"]
    
    E & F & G --> H["Matched Secrets"]
```

When a pattern is applied:

1. For string patterns:
   - Matches string literals directly
   - The regex is applied to the string's content
   - Returns a Secret with the match data

2. For key-value patterns:
   - Matches object property pairs
   - Checks if the key matches the key regex (if provided)
   - Checks if the value matches the value regex (if provided)
   - Returns a Secret with both key and value data

3. For object patterns:
   - Finds objects in the AST
   - Checks if all required properties are present and match their respective patterns
   - Returns a Secret containing the entire object data

Sources: [user-patterns.go:94-193]()

## Using Custom Secret Matchers Programmatically

Here's an example of creating and adding a custom secret matcher programmatically:

```mermaid
sequenceDiagram
    participant App
    participant Analyzer
    participant SecretMatcher
    participant Node
    participant Secret
    
    App->>Analyzer: "NewAnalyzer(source)"
    App->>SecretMatcher: "Create matcher"
    App->>Analyzer: "AddSecretMatcher(matcher)"
    App->>Analyzer: "GetSecrets()"
    Analyzer->>SecretMatcher: "Apply to nodes"
    SecretMatcher->>Node: "Examine node"
    Node-->>SecretMatcher: "Node data"
    SecretMatcher->>Secret: "Create if match found"
    Secret-->>SecretMatcher: "Secret object"
    SecretMatcher-->>Analyzer: "Return Secret or nil"
    Analyzer-->>App: "Secret collection"
```

The process involves:

1. Creating an Analyzer with JavaScript source
2. Defining a SecretMatcher with a query and callback function
3. Adding the matcher to the Analyzer
4. Retrieving identified secrets

Sources: [examples/secrets/main.go:12-54]()

## Matcher Function Implementation Details

When implementing a custom matcher function, you can use various Node methods to examine the AST:

- `n.ChildByFieldName(name)`: Get a specific named child node
- `n.DecodedString()`: Get the decoded string value of a node
- `n.AsObject()`: Convert an object node to an Object type
- `n.Parent()`: Get the parent node
- `n.Type()`: Get the node type

For object patterns, all specified properties must be present and match their respective patterns for the matcher to return a Secret.

Sources: [user-patterns.go:94-193]()

## Best Practices

1. **Be specific**: Design patterns that minimize false positives while still catching the secrets you're looking for
2. **Use appropriate severity levels**:
   - `high`: Critical secrets like API keys, tokens
   - `medium`: Internal information that should be protected
   - `low`: Potentially sensitive information
   - `info`: Information that may be of interest but isn't necessarily sensitive

3. **Provide context**: When creating Secret objects programmatically, include the surrounding context to make identified secrets more actionable
4. **Test your patterns**: Verify your patterns against known examples to ensure they catch what you expect

## Loading User Patterns From JSON

To use patterns defined in a JSON file:

1. Create a JSON file with an array of pattern definitions
2. Parse the file using `ParseUserPatterns()`
3. Convert the patterns to secret matchers with `patterns.SecretMatchers()`
4. Add the matchers to your analyzer

Sources: [user-patterns.go:195-229]()

In the command-line interface, you can specify a patterns file with the `-p` flag when using the `secrets` mode.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)

</details>



This page documents the command-line interface (CLI) for JSluice, which serves as the primary method for users to interact with the tool's JavaScript analysis capabilities. The CLI provides access to all the core functionality including URL extraction, secret detection, syntax tree visualization, query execution, and JavaScript formatting.

For information about the underlying analysis engine, see [Core Architecture](#2).

## Overview

The JSluice CLI is designed to process JavaScript files (either local or remote) and extract valuable information based on static analysis. The CLI follows a command pattern where users specify a mode of operation followed by options and input files.

```
jsluice <mode> [options] [file...]
```

Files can be provided as command-line arguments or via standard input (one filename per line):

```
find . -name '*.js' | jsluice <mode> [options]
```

Sources: [cmd/jsluice/main.go:122-292](), [cmd/jsluice/README.mkd:68-92]()

## CLI Architecture

The command-line interface is structured around different operational modes, with both global and mode-specific options. When executed, the CLI processes arguments, reads input files, and delegates processing to the appropriate mode handler.

### CLI Processing Flow

```mermaid
flowchart TD
    A["CLI Execution\nstart"] --> B["Parse Arguments\n(pflag package)"]
    B --> C["Set Expression Placeholder"]
    C --> D["Determine Mode\n(urls, secrets, tree, query, format)"]
    D --> E["Start Output Worker"]
    E --> F["Start File Processing Workers"]
    F --> G["Read Input Files\n(local, HTTP, WARC)"]
    G --> H["Call Mode Handler Function"]
    H --> I["Output Results"]
    I --> J["Clean Up & Exit"]

    subgraph "Mode Handlers"
        H1["extractURLs"]
        H2["extractSecrets"]
        H3["printTree"]
        H4["runQuery"]
        H5["format"]
    end

    H --> H1
    H --> H2
    H --> H3
    H --> H4
    H --> H5
```

Sources: [cmd/jsluice/main.go:122-292]()

### CLI Component Structure

```mermaid
classDiagram
    class "CLI Entry Point" {
        -initialize flags
        -parse arguments
        -dispatch to mode handler
    }
    
    class "Mode Handler" {
        -process input
        -analyze JavaScript
        -format output
    }
    
    class "Input Processor" {
        -read from file
        -read from URL
        -read from WARC
    }
    
    class "Output Producer" {
        -format results
        -write to stdout
    }
    
    class "Core Analysis Engine" {
        -parse JavaScript
        -analyze structure
        -extract information
    }
    
    "CLI Entry Point" --> "Mode Handler" : dispatches to
    "Mode Handler" --> "Input Processor" : uses
    "Mode Handler" --> "Core Analysis Engine" : delegates analysis to
    "Mode Handler" --> "Output Producer" : sends results to
```

Sources: [cmd/jsluice/main.go:200-213]()

## Operational Modes

JSluice's CLI offers five distinct operational modes, each providing different functionality:

| Mode | Description | Primary Output |
|------|-------------|----------------|
| urls | Extract URLs and paths from JavaScript | JSONL with URL information |
| secrets | Find secrets and sensitive information | JSONL with secret details |
| tree | Print syntax trees for JavaScript files | Text representation of AST |
| query | Run tree-sitter queries against files | Query results (JSONL) |
| format | Format JavaScript source code | Formatted JavaScript |

Sources: [cmd/jsluice/main.go:50-56](), [cmd/jsluice/README.mkd:82-91]()

### Mode Selection and Handling

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["Mode Selection"]
    B --> C{"Mode?"}
    
    C --> |"urls"| U["extractURLs()"]
    C --> |"secrets"| S["extractSecrets()"]
    C --> |"tree"| T["printTree()"]
    C --> |"query"| Q["runQuery()"]
    C --> |"format"| F["format()"]
    
    U --> O["Output Channel"]
    S --> O
    T --> O
    Q --> O
    F --> O
    
    O --> P["Print to stdout"]
```

Sources: [cmd/jsluice/main.go:200-213]()

## Configuration Options

The CLI supports both global options that apply to all modes and mode-specific options.

### Global Options

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Concurrency | -c | --concurrency | Number of files to process concurrently (default 1) |
| Cookie | -C | --cookie | Cookies to use when making HTTP requests |
| Header | -H | --header | Headers to use when making HTTP requests (can be specified multiple times) |
| Placeholder | -P | --placeholder | Set the expression placeholder (default 'EXPR') |
| Raw Input | -j | --raw-input | Read raw JavaScript source from stdin |
| WARC | -w | --warc | Treat input files as WARC (Web ARChive) files |
| Skip Certificate Validation | -i | --no-check-certificate | Ignore validation of server certificates |

Sources: [cmd/jsluice/main.go:127-136](), [cmd/jsluice/README.mkd:90-107]()

### Mode-Specific Options

#### URLs Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Ignore Strings | -I | --ignore-strings | Ignore matches from string literals |
| Include Source | -S | --include-source | Include the source code where the URL was found |
| Resolve Paths | -R | --resolve-paths | Resolve relative paths using the specified absolute URL |
| Unique | -u | --unique | Only output each URL once per input file |

Sources: [cmd/jsluice/main.go:139-142](), [cmd/jsluice/README.mkd:109-113]()

#### Secrets Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Patterns File | -p | --patterns | JSON file containing user-defined secret patterns to look for |

Sources: [cmd/jsluice/main.go:145](), [cmd/jsluice/README.mkd:115]()

#### Query Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Query | -q | --query | Tree-sitter query to run; e.g., '(string) @matches' |
| Raw Output | -r | --raw-output | Do not convert values to native types |
| Include Filename | -f | --include-filename | Include the filename in the output |
| Format | -F | --format | Format source code in the output |

Sources: [cmd/jsluice/main.go:148-151](), [cmd/jsluice/README.mkd:117-119]()

## Input Processing

JSluice can process JavaScript files from multiple sources:

```mermaid
flowchart TD
    A["Input Source"] --> B{"Source Type?"}
    
    B --> |"Local File"| C["Read from Filesystem"]
    B --> |"HTTP/HTTPS URL"| D["HTTP GET Request"]
    B --> |"WARC Archive"| E["Extract JavaScript from WARC"]
    
    C --> F["JavaScript Source Code"]
    D --> F
    E --> F
    
    F --> G["Mode Handler"]
```

Sources: [cmd/jsluice/main.go:295-392]()

### Local Files

Local files are read directly from the filesystem.

### Remote HTTP Files

When a filename begins with `http://` or `https://`, JSluice makes an HTTP request to fetch the file. Custom headers and cookies can be provided using the `-H`/`--header` and `-C`/`--cookie` flags.

Sources: [cmd/jsluice/main.go:295-336](), [cmd/jsluice/README.mkd:434-464]()

### WARC Files

When the `-w`/`--warc` flag is specified, JSluice processes the input files as Web ARChive (WARC) files, extracting JavaScript content from HTTP responses stored in the archive.

Sources: [cmd/jsluice/main.go:343-392](), [cmd/jsluice/README.mkd:466-483]()

## Concurrency Model

JSluice uses a worker pool pattern to process multiple files concurrently:

```mermaid
flowchart TD
    A["Input Files"] --> B["Jobs Channel"]
    
    B --> W1["Worker 1"]
    B --> W2["Worker 2"]
    B --> W3["Worker 3"]
    B --> W4["Worker N"]
    
    W1 --> O["Output Channel"]
    W2 --> O
    W3 --> O
    W4 --> O
    
    O --> P["Print to stdout"]
```

The number of concurrent workers is controlled by the `-c`/`--concurrency` flag (default is 1).

Sources: [cmd/jsluice/main.go:218-246]()

## Error Handling

Errors during processing are sent to a dedicated error channel and printed to stderr. Processing continues for other files even if some files encounter errors.

```mermaid
flowchart LR
    A["Processing Worker"] --> B{"Error?"}
    
    B --> |"Yes"| C["Error Channel"]
    B --> |"No"| D["Output Channel"]
    
    C --> E["Print to stderr"]
    D --> F["Print to stdout"]
```

Sources: [cmd/jsluice/main.go:179-196]()

## Usage Examples

Below are examples of common JSluice CLI usage patterns:

1. **Extract URLs from a local file:**
   ```
   jsluice urls local_file.js
   ```

2. **Find secrets with custom patterns:**
   ```
   jsluice secrets -p patterns.json script.js
   ```

3. **Process multiple files concurrently:**
   ```
   find . -name '*.js' | jsluice urls -c 5
   ```

4. **Run a query on JavaScript files:**
   ```
   jsluice query -q '(object) @match' one.js two.js
   ```

5. **Format minified JavaScript:**
   ```
   jsluice format minified.js
   ```

6. **Process a remote file with custom headers:**
   ```
   jsluice urls -H 'Authorization: Bearer token' https://example.com/script.js
   ```

7. **Extract URLs from a WARC file:**
   ```
   jsluice urls -w archive.warc.gz
   ```

Sources: [cmd/jsluice/README.mkd:114-525]()

## Mode-Specific Details

For detailed information about each mode's operation and output format, please refer to the following pages:

- [URL Mode](#5.1)
- [Secrets Mode](#5.2)
- [Tree Mode](#5.3)
- [Query Mode](#5.4)
- [Format Mode](#5.5)

---

# Page: URL Mode

# URL Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/README.mkd](cmd/README.mkd)
- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)
- [cmd/jsluice/urls.go](cmd/jsluice/urls.go)
- [examples/README.mkd](examples/README.mkd)

</details>



The URL Mode in JSluice is used to extract URLs, API endpoints, and other path information from JavaScript source code. URL Mode not only identifies static URLs but also extracts dynamic URLs constructed from various JavaScript patterns and functions. It also captures related HTTP information such as methods, headers, and query parameters when available in the source code.

## Overview of URL Mode

URL Mode analyzes JavaScript code and identifies URLs from different contexts, extracting them along with relevant metadata. It is designed to help security researchers, developers, and penetration testers identify potential entry points and API endpoints in web applications by analyzing their JavaScript code.

```mermaid
graph TD
    A["JavaScript Source Code"] --> B["JSluice URL Analyzer"]
    B --> C["URL Extraction"]
    C --> D["URL Post-Processing"]
    D --> E["JSONL Output"]
    
    subgraph "URL Extraction Process"
        C --> C1["Extract from DOM APIs"]
        C --> C2["Extract from Fetch/XHR Calls"]
        C --> C3["Extract from jQuery"]
        C --> C4["Extract from String Literals"]
    end
    
    subgraph "Post-Processing"
        D --> D1["Filter String Literals (Optional)"]
        D --> D2["Resolve Relative Paths (Optional)"]
        D --> D3["Include Source (Optional)"]
        D --> D4["Ensure Uniqueness (Optional)"]
    end
```

Sources: [cmd/jsluice/urls.go:1-58](), [cmd/jsluice/main.go:51-56]()

## Command Line Options

The URL Mode supports several command-line options that modify its behavior:

| Option | Flag | Description |
|--------|------|-------------|
| Ignore String Literals | `-I`, `--ignore-strings` | Ignores URLs found in string literals, focusing only on URLs used in DOM APIs, fetch calls, etc. |
| Include Source | `-S`, `--include-source` | Includes the original source code where the URL was found |
| Resolve Paths | `-R`, `--resolve-paths <url>` | Resolves relative paths using the provided base URL |
| Unique URLs | `-u`, `--unique` | Outputs each URL only once per input file |

```mermaid
flowchart LR
    A["jsluice urls"] --> B["URL Extraction"]
    B --> C["JSONL Output"]
    
    subgraph "URL Mode Options"
        O1["--ignore-strings (-I)"]
        O2["--include-source (-S)"]
        O3["--resolve-paths (-R)"]
        O4["--unique (-u)"]
    end
    
    O1 --> B
    O2 --> B
    O3 --> B
    O4 --> B
```

Sources: [cmd/jsluice/main.go:138-142](), [cmd/jsluice/README.mkd:98-114]()

## Types of URL Extraction

URL Mode can extract URLs from various JavaScript patterns and functions:

1. **DOM API Manipulations**:
   - Assignments to `document.location`, `location.href`, etc.
   - Calls to `location.replace`, `window.open`

2. **HTTP Request APIs**:
   - `fetch()` calls
   - `XMLHttpRequest` usage

3. **jQuery HTTP Methods**:
   - `$.get`, `$.post`, `$.ajax`

4. **String Literals**:
   - Any string that looks like a URL or path

```mermaid
classDiagram
    class "URLMatcher" {
        +Type string
        +Match(Node) *URL
    }
    
    class "URL" {
        +URL string
        +QueryParams []string
        +BodyParams []string
        +Method string
        +Headers map[string]string
        +Type string
        +Source string
        +Filename string
    }
    
    class "URLMatchers" {
        +locationAssignment
        +locationReplacement
        +windowOpen
        +fetch
        +XMLHttpRequest
        +jQueryAjax
        +stringLiteral
    }
    
    URLMatcher <|-- URLMatchers
    URLMatcher --> URL : produces
```

Sources: [cmd/jsluice/README.mkd:95-101]()

## Implementation Details

The URL extraction process follows these steps:

1. The `extractURLs` function receives source code from a file or URL.
2. It creates a new analyzer using `jsluice.NewAnalyzer(source)`.
3. It calls `GetURLs()` to retrieve all detected URLs.
4. It applies filters based on command-line options:
   - Filters out string literals if `--ignore-strings` is specified
   - Removes source code if `--include-source` is not specified
   - Resolves relative paths if `--resolve-paths` is specified
   - Ensures uniqueness if `--unique` is specified
5. It outputs the results in JSONL format.

Sources: [cmd/jsluice/urls.go:11-57]()

## URL Output Format

The output of URL Mode is in JSONL (JSON Lines) format, with each line containing a JSON object with the following fields:

| Field | Description |
|-------|-------------|
| `url` | The extracted URL or path |
| `queryParams` | Query parameters detected in the URL |
| `bodyParams` | Body parameters detected in POST requests |
| `method` | HTTP method (GET, POST, PUT, etc.) if available |
| `headers` | HTTP headers if available |
| `type` | The type of URL (fetch, locationAssignment, $.ajax, etc.) |
| `source` | The source code where the URL was found (if `--include-source` is specified) |
| `filename` | The filename or URL of the source |

Sources: [cmd/jsluice/README.mkd:122-142]()

## Usage Examples

### Basic URL Extraction

To extract URLs from a JavaScript file:

```
jsluice urls script.js
```

This will output URLs found in the file in JSONL format:

```json
{"url":"/api/v1/posts","queryParams":[],"bodyParams":["postId"],"method":"PUT","headers":{"Content-Type":"application/json","x-backend":"prod"},"type":"$.ajax","filename":"script.js"}
```

### Resolving Relative Paths

To resolve relative paths against a base URL:

```
jsluice urls -R https://example.com/~tom/photos/2003/ script.js
```

This will resolve paths like `'../../guestbook.html'` to `'https://example.com/~tom/guestbook.html'`.

### Including Source Code

To include the source code where each URL was found:

```
jsluice urls -S script.js
```

This adds a `source` field to the output JSON.

### Combining Multiple Options

Multiple options can be combined:

```
jsluice urls -I -S -R https://example.com/ -u script.js
```

This will:
- Ignore URLs from string literals (`-I`)
- Include source code (`-S`)
- Resolve relative paths against https://example.com/ (`-R`)
- Only output each URL once (`-u`)

Sources: [cmd/jsluice/README.mkd:142-179]()

## URL Extraction Flow

The following diagram illustrates the URL extraction flow in more detail:

```mermaid
graph TD
    A["Input JavaScript"] --> B["Parse with Analyzer"]
    B --> C["Apply URL Matchers"]
    
    subgraph "URL Matchers"
        M1["locationAssignment Matcher"]
        M2["locationReplacement Matcher"]
        M3["windowOpen Matcher"]
        M4["fetch Matcher"]
        M5["XMLHttpRequest Matcher"]
        M6["jQuery Matcher"]
        M7["stringLiteral Matcher"]
    end
    
    C --> M1 & M2 & M3 & M4 & M5 & M6 & M7
    
    M1 & M2 & M3 & M4 & M5 & M6 & M7 --> D["URL Collection"]
    
    D --> E["Filter by Options"]
    
    subgraph "Option Filters"
        F1["ignoreStrings Filter"]
        F2["includeSource Handler"]
        F3["resolvePaths Handler"]
        F4["unique Handler"]
    end
    
    E --> F1 --> F2 --> F3 --> F4
    
    F4 --> G["JSON Serialization"]
    G --> H["Output"]
```

Sources: [cmd/jsluice/urls.go:11-57](), [cmd/jsluice/main.go:201-206]()

## Integration with JSluice System

The URL Mode is one of several modes in the JSluice command-line tool. It interacts with the core analyzer component to extract URLs from JavaScript code:

```mermaid
graph TD
    CLI["JSluice CLI"] --> URLs["URL Mode"]
    CLI --> Secrets["Secrets Mode"]
    CLI --> Tree["Tree Mode"]
    CLI --> Query["Query Mode"]
    CLI --> Format["Format Mode"]
    
    URLs --> Analyzer["jsluice.Analyzer"]
    
    Analyzer --> Parser["JavaScript Parser"]
    Analyzer --> URLExtractor["URL Extractor"]
    
    URLExtractor --> URLMatchers["URL Matchers"]
    URLMatchers --> OutputFormatter["JSONL Formatter"]
    OutputFormatter --> Output["Output Stream"]
```

Sources: [cmd/jsluice/main.go:200-206](), [cmd/jsluice/main.go:51-56]()

## Additional Features

### Processing Multiple Files Concurrently

URL Mode supports processing multiple files concurrently using the `-c`/`--concurrency` flag:

```
jsluice urls -c 5 file1.js file2.js file3.js
```

This will process up to 5 files simultaneously, which can significantly speed up processing of large codebases.

### Processing Remote Files

JSluice can process JavaScript files from remote URLs:

```
jsluice urls https://example.com/script.js
```

This will download the JavaScript file and extract URLs from it.

### Processing WARC Files

JSluice can extract URLs from JavaScript files contained in Web ARChive (WARC) files using the `-w`/`--warc` flag:

```
jsluice urls -w archive.warc.gz
```

This will process all JavaScript files found in the WARC archive.

Sources: [cmd/jsluice/README.mkd:467-483](), [cmd/jsluice/main.go:130]()

## Comparison with Other Modes

While URL Mode focuses on extracting URLs and paths, JSluice offers other modes for different analysis tasks:

| Mode | Purpose | Related Wiki Page |
|------|---------|-------------------|
| URLs | Extract URLs and paths | Current page |
| Secrets | Extract secrets and sensitive information | [Secrets Mode](#5.2) |
| Tree | Print syntax trees for input files | [Tree Mode](#5.3) |
| Query | Run tree-sitter queries against input files | [Query Mode](#5.4) |
| Format | Format JavaScript source code | [Format Mode](#5.5) |

Sources: [cmd/jsluice/main.go:51-56](), [cmd/jsluice/README.mkd:82-88]()

---

# Page: Secrets Mode

# Secrets Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/patterns.json](cmd/jsluice/testdata/patterns.json)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)
- [cmd/jsluice/testdata/simple-b64.js](cmd/jsluice/testdata/simple-b64.js)

</details>



## Purpose and Scope

Secrets Mode in JSluice is designed to extract sensitive information from JavaScript code, including API keys, credentials, tokens, and other potentially confidential data. This mode analyzes JavaScript source code to identify predefined patterns that indicate the presence of secrets, classifies them by severity, and outputs the findings in a structured JSONL format.

For information about extracting URLs and paths from JavaScript, see [URL Mode](#5.1). For querying specific code patterns, see [Query Mode](#5.4).

## Overview of Secrets Detection

Secrets Mode scans JavaScript files using a combination of built-in and user-defined patterns to identify sensitive information. Unlike simple regex-based approaches, JSluice leverages its JavaScript parsing capabilities to understand the context of detected secrets, providing more accurate results with fewer false positives.

```mermaid
flowchart TD
    A["JavaScript Source"] --> B["Analyzer"]
    B --> C["Parse into AST"]
    C --> D["Apply Secret Matchers"]
    
    subgraph "Secret Matchers"
        M1["Built-in Matchers"]
        M2["Custom Matchers"]
    end
    
    D --> M1 & M2
    
    M1 & M2 --> E["Secret Objects"]
    E --> F["Severity Classification"]
    F --> G["Final Secret Collection"]
    G --> H["JSONL Output"]
```

Sources: [cmd/jsluice/main.go:52-53]()

## Command-Line Usage

### Basic Command

```
jsluice secrets [options] [file...]
```

You can provide JavaScript files as arguments or pipe filenames to stdin:

```
find . -name '*.js' | jsluice secrets [options]
```

### Options

| Option | Description |
|--------|-------------|
| `-p, --patterns <file>` | JSON file containing user-defined secret patterns |
| `-c, --concurrency <n>` | Number of files to process concurrently (default: 1) |
| `-w, --warc` | Treat input files as WARC archives |
| `-j, --raw-input` | Read raw JavaScript source from stdin |

Sources: [cmd/jsluice/main.go:105-106](), [cmd/jsluice/main.go:145]()

## Built-in Secret Matchers

JSluice includes several built-in matchers to detect common types of secrets:

```mermaid
classDiagram
    class "Secret Matcher" {
        +Query string
        +Function(Node) *Secret
    }
    
    class "Built-in Matchers" {
        +AWS Keys
        +GCP Keys
        +GitHub Keys
        +Firebase Config
    }
    
    class "Custom Matchers" {
        +Pattern-based
        +Loaded from JSON
    }
    
    "Secret Matcher" <|-- "Built-in Matchers"
    "Secret Matcher" <|-- "Custom Matchers"
```

### AWS Keys

Detects AWS access key and secret key pairs, which are commonly found in configuration objects.

Example detection:

```javascript
var config = {
    bucket: "examplebucket",
    awsKey: "AKIAIOSFODNN7EXAMPLE",
    awsSecret: "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    server: "someserver.example.com"
};
```

### GCP Keys

Identifies Google Cloud Platform API keys and service account credentials.

### Firebase Configuration

Detects Firebase configuration objects, which often contain API keys and project identifiers.

### GitHub Keys

Recognizes GitHub OAuth tokens and personal access tokens.

Sources: [cmd/jsluice/README.mkd:185-191]()

## Custom Secret Matchers

You can define your own patterns to detect organization-specific secrets or other sensitive information using a JSON pattern file.

### Pattern File Format

The pattern file should contain an array of pattern objects:

```json
[
  {
    "name": "patternName",
    "severity": "medium",
    "key": "keyPattern",
    "value": "valuePattern"
  },
  ...
]
```

### Pattern Types

JSluice supports three types of pattern matching:

1. **Value Matching**: Match against string literals using regular expressions
2. **Key Matching**: Match against object property names using regular expressions
3. **Object Structure Matching**: Match against specific object structures with multiple properties

### Pattern Properties

| Property | Description | Required |
|----------|-------------|----------|
| `name` | Name for the pattern (used in output) | Yes |
| `severity` | One of: `info`, `low`, `medium`, `high` | No (default: `info`) |
| `value` | Regex to match against string values | No* |
| `key` | Regex to match against property names | No* |
| `object` | Array of sub-patterns to match against object structure | No* |

\* At least one of `value`, `key`, or `object` must be specified.

### Example Pattern File

```json
[
  { 
    "name": "base64", 
    "value": "(eyJ|YTo|Tzo|PD[89]|rO0)[%a-zA-Z0-9+/]+={0,2}", 
    "severity": "low" 
  }, 
  { 
    "name": "genericSecret", 
    "key": "(secret|private|apikey)", 
    "value": "[%a-zA-Z0-9+/]+" 
  },
  {
    "name": "firebaseConfig",
    "severity": "high",
    "object": [
      {"key": "apiKey", "value": "^AIza.+"},
      {"key": "authDomain"},
      {"key": "projectId"},
      {"key": "storageBucket"}
    ]
  }
]
```

Sources: [cmd/jsluice/testdata/patterns.json:1-22](), [cmd/jsluice/README.mkd:237-259]()

## Secret Detection Flow

The secret detection process follows these steps:

```mermaid
sequenceDiagram
    participant "CLI" as CLI
    participant "Analyzer" as Analyzer
    participant "Secret Matchers" as Matchers
    participant "Output" as Output
    
    CLI->>Analyzer: JavaScript source
    Analyzer->>Analyzer: Parse into AST
    Analyzer->>Matchers: Apply all matchers
    
    loop For each matcher
        Matchers->>Matchers: Find matching patterns
        Matchers->>Analyzer: Return Secret objects
    end
    
    Analyzer->>Analyzer: Classify severity
    Analyzer->>Output: Generate JSONL output
    Output->>CLI: Stream results
```

Sources: [cmd/jsluice/main.go:202]()

## Output Format

Secrets Mode produces output in JSONL format, with each line containing a JSON object representing a detected secret:

```json
{
  "kind": "AWSAccessKey",
  "data": {
    "key": "AKIAIOSFODNN7EXAMPLE",
    "secret": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
  },
  "filename": "awskey.js",
  "severity": "high",
  "context": {
    "awsKey": "AKIAIOSFODNN7EXAMPLE",
    "awsSecret": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
    "bucket": "examplebucket",
    "server": "someserver.example.com"
  }
}
```

### Output Fields

| Field | Description |
|-------|-------------|
| `kind` | Type of secret detected (e.g., "AWSAccessKey", "FirebaseConfig") |
| `data` | Structured data containing the detected secret values |
| `filename` | Source file where the secret was found |
| `severity` | Estimated severity level: `info`, `low`, `medium`, or `high` |
| `context` | The surrounding data structure containing the secret (when available) |

Sources: [cmd/jsluice/README.mkd:208-223]()

## Examples

### Basic Usage

Extract secrets from a JavaScript file:

```
jsluice secrets awskey.js
```

### Using Custom Patterns

Extract secrets using a custom patterns file:

```
jsluice secrets -p patterns.json simple-b64.js
```

Example output:

```json
{
  "kind": "base64",
  "data": {
    "match": "eyJsb2wiOiAic29tZSBKU09OISIsICJjb3VudCI6IDEyM30K"
  },
  "filename": "simple-b64.js",
  "severity": "low",
  "context": null
}
{
  "kind": "genericSecret",
  "data": {
    "key": "secret",
    "value": "I quite like PHP"
  },
  "filename": "simple-b64.js",
  "severity": "info",
  "context": {
    "randomStr": "abc123xyz256",
    "secret": "I quite like PHP"
  }
}
```

Sources: [cmd/jsluice/testdata/simple-b64.js:1-7](), [cmd/jsluice/README.mkd:287-309]()

### Processing Multiple Files Concurrently

Search for secrets in multiple JavaScript files with increased concurrency:

```
find . -name '*.js' | jsluice secrets -c 5 --patterns=apikeys.json
```

Sources: [cmd/jsluice/README.mkd:117]()

## Integration with Other Modes

Secrets Mode is part of JSluice's comprehensive JavaScript analysis capabilities. When deeper analysis is needed, Query Mode can be used to create custom extraction patterns beyond what's possible with the pattern file format.

```mermaid
flowchart LR
    subgraph "JSluice Modes"
        direction TB
        A["URLs Mode"] 
        B["Secrets Mode"]
        C["Tree Mode"]
        D["Query Mode"]
        E["Format Mode"]
    end
    
    Input["JavaScript Files"] --> JSluice["JSluice CLI"]
    JSluice --> "JSluice Modes"
    B --> SecretOutput["Detected Secrets"]
```

Sources: [cmd/jsluice/main.go:50-56]()

---

# Page: Tree Mode

# Tree Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)
- [cmd/jsluice/tree.go](cmd/jsluice/tree.go)

</details>



## Overview

Tree Mode is a command-line functionality in JSluice that displays the abstract syntax tree (AST) representation of JavaScript code. This mode serves to visualize the internal structure of JavaScript code as parsed by JSluice, which is particularly valuable when:

1. Understanding how JSluice interprets JavaScript code
2. Developing and debugging custom queries for use with JSluice's Query Mode (see [Query Mode](#5.4))
3. Analyzing the structure of complex JavaScript code

Tree Mode works by parsing JavaScript source code into a tree structure using tree-sitter, then printing this tree in a human-readable format.

Sources: [cmd/jsluice/main.go:53-56](), [cmd/jsluice/tree.go:10-18]()

## Architecture

Tree Mode fits into the JSluice system as follows:

```mermaid
flowchart TD
    subgraph "Tree Mode Flow"
        Input["Input JavaScript Code"] --> Parser["JavaScript Parser"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> TreeFormatter["Tree Formatter"]
        TreeFormatter --> TextOutput["Text Output"]
    end

    subgraph "Implementation Components"
        TreeCLI["printTree function"] --> JSluicePrintTree["jsluice.PrintTree"]
    end
    
    Input --> TreeCLI
    JSluicePrintTree --> TextOutput
```

Sources: [cmd/jsluice/tree.go:10-18](), [cmd/jsluice/main.go:204]()

The Tree Mode execution can be broken down into these steps:

1. JavaScript source code is read from a file or URL
2. The source is passed to the core parser which generates an AST
3. The AST is formatted into a readable text representation
4. The formatted tree is output to the console

## Command Usage

Tree Mode is invoked through the command-line interface using the `tree` subcommand:

```
jsluice tree [options] [file...]
```

### Options

Tree Mode itself doesn't have mode-specific options, but it can be used with the following global options:

| Option | Description |
|--------|-------------|
| `-c`, `--concurrency` | Number of files to process concurrently |
| `-C`, `--cookie` | Cookies to use when making requests to HTTP-based sources |
| `-H`, `--header` | Headers to use for HTTP-based sources |
| `-P`, `--placeholder` | Set the expression placeholder (default 'EXPR') |
| `-w`, `--warc` | Treat input files as WARC archives |
| `-j`, `--raw-input` | Read raw JavaScript source from stdin |
| `-i`, `--no-check-certificate` | Ignore validation of server certificates |

Sources: [cmd/jsluice/main.go:90-97](), [cmd/jsluice/main.go:122-136]()

## Output Format

Tree Mode produces a hierarchical, indented text representation of the JavaScript AST. Each node in the tree represents a syntax element, with increasing indentation levels showing parent-child relationships.

For each node, the output includes:
- The node type (e.g., `program`, `expression_statement`, `call_expression`)
- Additional metadata for certain nodes (e.g., identifiers show their name in parentheses)
- Indentation to indicate the hierarchical structure

```mermaid
graph TD
    subgraph "Node Representation Example"
        NodeType["Node Type"] --> NodeMetadata["Optional Metadata"]
        NodeType --> ChildNodes["Child Nodes (indented)"]
    end

    subgraph "Practical Example"
        Program["program"] --> ExpressionStatement["expression_statement"]
        ExpressionStatement --> CallExpression["call_expression"]
        CallExpression --> Function["function: member_expression"]
        Function --> Object["object: identifier (console)"]
        Function --> Property["property: property_identifier (log)"]
        CallExpression --> Arguments["arguments: arguments"]
        Arguments --> String["string (\"Hello, world!\")"]
    end
```

Sources: [cmd/jsluice/README.mkd:326-350]()

## Example

Here's an example of a simple JavaScript program and its Tree Mode output:

Input JavaScript:
```javascript
console.log("Hello, world!")
```

Tree Mode output:
```
hello.js:
program
  expression_statement
    call_expression
      function: member_expression
        object: identifier (console)
        property: property_identifier (log)
      arguments: arguments
        string ("Hello, world!")
```

This output shows that the program consists of an expression statement containing a call expression. The call expression has a function (which is a member expression `console.log`) and arguments (a string literal `"Hello, world!"`).

Sources: [cmd/jsluice/README.mkd:332-350]()

## Use Cases and Examples

### 1. Understanding JavaScript Structure

Tree Mode helps in understanding the structure of JavaScript code, which is useful when analyzing complex code or when learning JavaScript syntax:

```javascript
function goToLogin(){
    location.href="/login/"+document.location.hash.substring(1)
}
```

Tree Mode would reveal how this function is structured, showing the function declaration, the assignment to `location.href`, the string concatenation, and the method call on `document.location.hash`.

### 2. Preparing Tree-sitter Queries

The primary use case for Tree Mode is to help prepare queries for Query Mode. By examining the tree structure, you can identify the correct node types and patterns to target in your queries:

```mermaid
flowchart LR
    TreeMode["Tree Mode Analysis"] --> NodeIdentification["Node Type Identification"]
    NodeIdentification --> QueryConstruction["Query Construction"]
    QueryConstruction --> QueryMode["Query Mode Execution"]
```

For example, after seeing that string literals are represented as `string` nodes in the AST, you could create a query like `(string) @str` to extract all string literals.

Sources: [cmd/jsluice/README.mkd:326-327]()

### 3. Investigating jQuery AJAX Calls

Using Tree Mode to analyze jQuery AJAX calls like the one below helps understand how JSluice parses and interprets this type of structure:

```javascript
$.ajax({
    method: "PUT",
    url: "/api/v1/posts",
    data:{ postId: 324 },
    headers: {
        "Content-Type": "application/json",
        "x-backend": "prod"
    }},
    function(data, status){
        location.href = data.redirect;
    }
)
```

Tree Mode would show how this complex nested structure is represented in the AST, making it easier to write specific queries or understand how the URL extraction functionality works.

Sources: [cmd/jsluice/testdata/jquery-small.js:1-12]()

## Conclusion

Tree Mode is a diagnostic and exploratory tool in JSluice that provides visibility into the internal AST representation of JavaScript code. It serves as a foundation for understanding how JSluice interprets JavaScript and helps in constructing effective queries for the Query Mode.

While Tree Mode doesn't directly extract information like URLs or secrets, it provides the structural insights needed to effectively use JSluice's other modes and to understand the code being analyzed.

---

# Page: Query Mode

# Query Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/.gitignore](cmd/jsluice/.gitignore)
- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/query.go](cmd/jsluice/query.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/nested-object.js](cmd/jsluice/testdata/nested-object.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)

</details>



Query Mode is a feature of JSluice that allows users to run [tree-sitter](https://tree-sitter.github.io/tree-sitter/) queries against JavaScript source code. This mode provides a powerful way to search, extract, and analyze specific elements from JavaScript code using tree-sitter's query language. Query Mode is especially useful for targeted code analysis, extracting particular patterns, or gathering statistics from JavaScript codebases.

For information about other JSluice modes such as URL extraction or secret detection, see [URL Mode](#5.1) or [Secrets Mode](#5.2).

## Query Mode Architecture

Query Mode is integrated into the JSluice command-line interface and leverages the core analysis engine to execute tree-sitter queries against parsed JavaScript code. Below is a diagram showing how Query Mode fits into the JSluice architecture:

```mermaid
flowchart TD
    CLI["CLI (Command Line Interface)"] --> |"query mode"| QueryHandler["Query Command Handler"]
    QueryHandler --> Analyzer["Analyzer"]
    Analyzer --> Parser["JavaScript Parser"]
    Parser --> |"AST"| QueryExecutor["Query Executor"]
    QueryExecutor --> |"query results"| ResultProcessor["Result Processor"]
    ResultProcessor --> |"JSON output"| Output["JSONL Output"]
    
    subgraph "Input"
        JSFiles["JavaScript Files"]
        WARCFiles["WARC Archives"]
        RemoteURLs["Remote URLs"]
        RawJS["Raw JavaScript"]
    end
    
    Input --> CLI
    
    subgraph "Query Processing"
        QueryExecutor
        TSQuery["Tree-sitter Query"]
    end
    
    TSQuery --> QueryExecutor
```

Sources: [cmd/jsluice/main.go:53-54](), [cmd/jsluice/main.go:206](), [cmd/jsluice/query.go:11-61]()

## Query Mode Data Flow

The data flow in Query Mode illustrates how a query is processed from CLI input to JSON output:

```mermaid
sequenceDiagram
    participant User
    participant RunQuery as "runQuery function"
    participant Analyzer as "jsluice.NewAnalyzer"
    participant QueryMulti as "analyzer.QueryMulti"
    participant Callback as "enter callback"
    participant Output as "JSON Output"
    
    User->>RunQuery: query string, source code
    RunQuery->>Analyzer: create analyzer with source
    RunQuery->>Callback: define callback function
    RunQuery->>QueryMulti: execute query with callback
    QueryMulti->>Callback: for each match
    Callback->>Callback: process results based on options
    Callback->>Output: output formatted JSON
    RunQuery->>Output: return final results
```

Sources: [cmd/jsluice/query.go:11-61]()

## Command-Line Usage

Query Mode is accessed through the JSluice command-line interface using the `query` subcommand. The basic syntax is:

```
jsluice query [options] [file...]
```

### Command-Line Options

Query Mode supports several command-line options to customize how queries are executed and results are formatted:

| Option | Flag | Description |
|--------|------|-------------|
| Query String | `-q`, `--query` | Tree-sitter query to run (required) |
| Raw Output | `-r`, `--raw-output` | Do not convert values to native types |
| Include Filename | `-f`, `--include-filename` | Include the filename in the output |
| Format Code | `-F`, `--format` | Format source code in the output |

Additionally, Query Mode supports all global JSluice options such as concurrency, HTTP headers, and WARC file handling.

Sources: [cmd/jsluice/main.go:44-47](), [cmd/jsluice/main.go:148-151]()

## Query Syntax

Query Mode uses tree-sitter's query syntax, which allows for pattern matching against the JavaScript abstract syntax tree. The query syntax is fully documented on the [Tree-sitter project site](https://tree-sitter.github.io/tree-sitter/using-parsers#query-syntax).

A query pattern consists of S-expressions that match nodes in the syntax tree. Each pattern can include named captures identified with the `@` symbol, which determine what gets extracted from the matches.

### Basic Query Examples

Here are some examples of queries that can be run with Query Mode:

#### Extract all string literals:
```
jsluice query -q '(string) @str' file.js
```

#### Find all function declarations:
```
jsluice query -q '(function_declaration name: (identifier) @name) @func' file.js
```

#### Extract all object literals:
```
jsluice query -q '(object) @obj' file.js
```

Sources: [cmd/jsluice/README.mkd:354-386]()

## Query Processing

When a query is executed, JSluice performs the following steps:

1. Parses the JavaScript source into an abstract syntax tree using tree-sitter
2. Executes the provided query against the AST
3. For each match, calls a callback function with the query results
4. Processes the results based on the provided options
5. Outputs the results in JSONL format

```mermaid
flowchart LR
    Source["JavaScript Source"] --> Analyzer["jsluice.NewAnalyzer"]
    Analyzer --> AST["Abstract Syntax Tree"]
    Query["Tree-sitter Query"] --> QueryExecutor["analyzer.QueryMulti"]
    AST --> QueryExecutor
    QueryExecutor --> |"for each match"| Callback["enter callback"]
    
    subgraph "Result Processing"
        Callback --> Options{Options}
        Options -->|"format=true"| Formatted["Format code"]
        Options -->|"rawOutput=false"| NativeTypes["Convert to native types"]
        Options -->|"includeFilename=true"| AddFilename["Add filename to output"]
    end
    
    Result --> JSONOutput["JSON Output"]
```

Sources: [cmd/jsluice/query.go:17-56]()

## Output Handling

Query Mode attempts to produce valid JSONL (JSON Lines) output that can be easily parsed by other tools. The output behavior can be customized with command-line options:

### Native Type Conversion

By default, JSluice tries to convert matched syntax tree nodes to their native JavaScript types (strings, numbers, objects, arrays, etc.). This can be disabled with the `-r`/`--raw-output` flag to get the raw string content of the nodes.

### Output Format

Query results are processed and formatted as follows:

1. If there is only one captured node in the query, its value is output directly
2. If there are multiple captured nodes, they are output as a JSON object with the capture names as keys
3. If `--include-filename` is enabled, the filename is added to the output
4. If `--format` is enabled, source code nodes are formatted before output

### Single Capture vs. Multiple Captures

For a query with a single capture like `(string) @str`:
```json
"example string"
```

For a query with multiple captures like `(function_declaration name: (identifier) @name) @func`:
```json
{
  "name": "myFunction",
  "func": "function myFunction() { ... }"
}
```

Sources: [cmd/jsluice/query.go:17-56](), [cmd/jsluice/README.mkd:354-386]()

## Integration with Other Tools

Query Mode outputs JSONL, making it easy to integrate with other command-line tools for further processing:

- Use `jq` for filtering and formatting the output
- Pipe results to other analysis tools
- Store results in databases or other storage systems

Example pipeline:
```
jsluice query -q '(object) @obj' file.js | jq 'select(.server != null)'
```

This would extract all object literals and filter for only those containing a "server" property.

Sources: [cmd/jsluice/README.mkd:354-386]()

## Use Cases

Query Mode is particularly useful for:

1. Extracting specific code patterns from a large codebase
2. Finding security-relevant code constructs
3. Gathering statistics about code usage patterns
4. Creating custom code analysis tools by combining with other command-line utilities
5. Analyzing JavaScript code in ways not covered by the built-in URL and Secret modes

For example, you might use Query Mode to find all instances of eval() or document.write() to identify potential security issues, or to extract all API endpoint definitions from a JavaScript client.

Sources: [cmd/jsluice/README.mkd:354-386]()

## Implementation Details

The Query Mode is implemented in the `runQuery` function in [cmd/jsluice/query.go](). This function:

1. Creates a new analyzer from the source code
2. Sets up a callback function to process query results
3. Executes the query with `analyzer.QueryMulti`
4. Formats and outputs the results

The callback function processes each query result by:
1. Extracting the content of each captured node
2. Applying formatting if requested
3. Converting to native types if not using raw output
4. Adding the filename if requested
5. Marshaling to JSON and writing to output

Sources: [cmd/jsluice/query.go:11-61]()

## Summary

Query Mode provides a powerful and flexible way to analyze JavaScript code using tree-sitter queries. It allows users to extract specific patterns, structures, or information from JavaScript sources, with options for formatting and processing the output. When combined with other command-line tools, Query Mode enables sophisticated code analysis workflows that can be tailored to specific requirements.

---

# Page: Format Mode

# Format Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/format.go](cmd/jsluice/format.go)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/conditional.js](cmd/jsluice/testdata/conditional.js)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/location.min.js](cmd/jsluice/testdata/location.min.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)

</details>



Format Mode is a functionality within the JSluice command-line tool designed to beautify and format JavaScript source code. This mode takes minified or poorly formatted JavaScript and transforms it into well-structured, readable code with proper indentation and spacing. Format Mode is useful for analyzing obfuscated JavaScript or for improving the readability of minified code before performing further analysis with other JSluice modes.

## Overview of Format Mode

Format Mode uses the [jsbeautifier-go](https://github.com/ditashi/jsbeautifier-go) library to parse and reformat JavaScript source code. Unlike other JSluice modes that extract information from JavaScript, Format Mode modifies the code itself to improve readability while preserving all functionality.

```mermaid
graph TD
    subgraph "Input Sources"
        JSFiles["JavaScript Files"]
        HTMLFiles["HTML with JS"]
        WARCFiles["WARC Archives"]
        RemoteURLs["Remote URLs"]
    end

    subgraph "JSluice Format Mode"
        Parser["JavaScript Parser"]
        Beautifier["jsbeautifier-go"]
    end
    
    JSFiles --> Parser
    HTMLFiles --> Parser
    WARCFiles --> Parser
    RemoteURLs --> Parser
    
    Parser --> Beautifier
    Beautifier --> FormattedCode["Formatted JavaScript Code"]
```

Sources: [cmd/jsluice/format.go:1-18](), [cmd/jsluice/main.go:50-56]()

## Using Format Mode

To use Format Mode, invoke JSluice with the `format` command followed by one or more JavaScript files:

```
jsluice format [file...]
```

You can also pipe a list of files from other commands:

```
find . -name "*.js" | jsluice format
```

The formatted JavaScript code is output to standard output, which you can redirect to a file:

```
jsluice format minified.js > formatted.js
```

### Format Mode Internal Flow

The following diagram shows how the Format Mode processes JavaScript code:

```mermaid
sequenceDiagram
    participant "CLI" as CLI
    participant "format()" as FormatFunc
    participant "jsluice.Analyzer" as Analyzer
    participant "Node.Format()" as Format
    
    CLI->>FormatFunc: "filename, source[]"
    FormatFunc->>Analyzer: "NewAnalyzer(source)"
    Analyzer->>FormatFunc: "analyzer"
    FormatFunc->>Format: "RootNode().Format()"
    Format->>FormatFunc: "formatted string"
    FormatFunc->>CLI: "output formatted code"
```

Sources: [cmd/jsluice/format.go:7-18](), [cmd/jsluice/main.go:206]()

## Implementation Details

Format Mode is implemented in the JSluice codebase through these key components:

1. The `format` function in the CLI processes the JavaScript source by:
   - Creating a new analyzer with the source code
   - Calling the `Format()` method on the root node of the parsed AST
   - Outputting the formatted code to the user

2. The actual formatting happens in the `Format()` method of the Node type, which leverages the jsbeautifier-go library.

```mermaid
graph LR
    subgraph "format.go"
        formatFunc["format() function"]
    end
    
    subgraph "Analyzer System"
        analyzer["jsluice.Analyzer"]
        node["Node"]
        formatMethod["Node.Format()"]
    end
    
    formatFunc --> analyzer
    analyzer --> node
    node --> formatMethod
    formatMethod --> formattedOutput["Formatted JavaScript"]
```

Sources: [cmd/jsluice/format.go:7-18]()

## Examples

### Before Formatting

Minified or obfuscated JavaScript is typically compressed into a single line with minimal spacing:

```javascript
function goToLogin(){location.href="/login/"+document.location.hash.substring(1)} let logout=()=>{document.location.replace("/logout")}
```

### After Formatting

After processing with Format Mode, the code becomes much more readable:

```javascript
function goToLogin() {
    location.href = "/login/" + document.location.hash.substring(1)
}
let logout = () => {
    document.location.replace("/logout")
}
```

Sources: [cmd/jsluice/testdata/location.min.js:1](), [cmd/jsluice/README.mkd:420-432]()

## Integration with Other JSluice Functionality

Format Mode can be particularly useful as a preprocessing step before using other JSluice modes. For example, you might format JavaScript code to make it more readable, then use Query Mode to extract specific information or URL Mode to identify endpoints.

```mermaid
graph TD
    originalJS["Minified JavaScript"] --> formatMode["Format Mode"]
    formatMode --> formattedJS["Formatted JavaScript"]
    
    formattedJS --> urlMode["URL Mode"]
    formattedJS --> secretsMode["Secrets Mode"]
    formattedJS --> treeMode["Tree Mode"]
    formattedJS --> queryMode["Query Mode"]
    
    urlMode --> URLs["Extracted URLs"]
    secretsMode --> Secrets["Detected Secrets"]
    treeMode --> TreeOutput["AST Trees"]
    queryMode --> QueryResults["Query Results"]
```

Sources: [cmd/jsluice/main.go:50-56](), [cmd/jsluice/README.mkd:82-88]()

## Command-Line Options

Format Mode primarily uses global options applicable to all JSluice modes:

| Option | Description |
|--------|-------------|
| `-c, --concurrency <int>` | Number of files to process concurrently (default 1) |
| `-C, --cookie <string>` | Cookies to use when making requests to remote JavaScript files |
| `-H, --header <string>` | Headers to use when making requests to remote JavaScript files |
| `-w, --warc` | Treat input files as WARC (Web ARChive) files |
| `-j, --raw-input` | Read raw JavaScript source from stdin |

Format Mode does not have any mode-specific options like other modes (e.g., URLs or Secrets modes).

Sources: [cmd/jsluice/main.go:22-48](), [cmd/jsluice/README.mkd:489-525]()

## Limitations

Format Mode has a few limitations to be aware of:

1. It focuses exclusively on formatting and doesn't perform any syntax validation or error checking
2. Complex obfuscated code might still be difficult to analyze even after formatting
3. Some heavily obfuscated code might not format correctly if it uses unconventional syntax constructs

Despite these limitations, Format Mode is a valuable tool for improving code readability before conducting deeper analysis with other JSluice modes.