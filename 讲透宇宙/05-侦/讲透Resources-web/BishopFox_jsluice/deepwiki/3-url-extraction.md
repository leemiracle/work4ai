<!-- source: DeepWiki mcp.deepwiki.com · repo BishopFox/jsluice · page 3 URL Extraction · fetched 2026-11-16 -->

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

