<!-- source: DeepWiki mcp.deepwiki.com · repo BishopFox/jsluice · page 4 Secret Detection · fetched 2026-11-16 -->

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

