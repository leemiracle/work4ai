<!-- source: DeepWiki mcp.deepwiki.com · repo BishopFox/jsluice · page 2 Core Architecture · fetched 2026-11-16 -->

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

