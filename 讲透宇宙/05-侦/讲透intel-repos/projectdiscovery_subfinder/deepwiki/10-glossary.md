<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/passive/sources.go](pkg/passive/sources.go)
- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)
- [pkg/subscraping/agent.go](pkg/subscraping/agent.go)
- [pkg/subscraping/sources/urlscan/urlscan.go](pkg/subscraping/sources/urlscan/urlscan.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



This page defines key terms, jargon, abbreviations, and domain concepts specific to the Subfinder codebase. Understanding these terms is crucial for navigating the project's architecture and contributing effectively.

## Core Concepts

### Passive Source
A "passive source" refers to an external service or API that Subfinder queries to discover subdomains without directly interacting with the target domain's infrastructure. These sources typically collect data from publicly available records, such as certificate transparency logs, search engine results, or historical DNS records. Examples include `crt.sh`, `urlscan`, and `waybackarchive` [pkg/passive/sources.go:14-67]().

Sources:
* [pkg/passive/sources.go:14-67]()

### Agent
The `Agent` (specifically `passive.Agent`) is a central component responsible for managing and orchestrating the execution of passive subdomain enumeration sources [pkg/passive/sources.go:150-155](). It selects which sources to run based on user configuration, initializes them, applies rate limits, and collects results.

Sources:
* [pkg/passive/sources.go:150-155]()

### Session
A `Session` (`subscraping.Session`) is an object passed to each passive source during its execution [pkg/subscraping/types.go:91-113](). It provides shared resources and utilities, such as an HTTP client (`Client`), a rate limiter (`MultiRateLimiter` or `RequestLimiter`), and a `SubdomainExtractor`. This ensures consistent behavior and resource management across different sources.

Sources:
* [pkg/subscraping/types.go:91-113]()

### KeyRequirement
`KeyRequirement` is an enumeration (`subscraping.KeyRequirement`) that indicates whether a passive source needs an API key to function [pkg/subscraping/types.go:39-45](). It has three possible values: `NoKey`, `OptionalKey`, and `RequiredKey`. This helps Subfinder determine which sources can be run without configuration and which require user-provided credentials.

Sources:
* [pkg/subscraping/types.go:39-45]()

### serializedSource
While not explicitly defined as a struct, the concept of a "serialized source" refers to how custom sources can be integrated into Subfinder. When using Subfinder as a library, users can register their own `subscraping.Source` implementations. These custom sources are then treated similarly to built-in sources, allowing for flexible extension of Subfinder's capabilities.

Sources:
* [pkg/subscraping/types.go:48-77]()

### Wildcard Elimination
"Wildcard elimination" is a process in Subfinder's active resolution phase (`-active` or `-nW` flags) that identifies and filters out wildcard DNS entries [pkg/runner/runner.go:166-167](). A wildcard DNS record will resolve to the same IP address for any non-existent subdomain. Subfinder detects these to avoid reporting a large number of non-unique or irrelevant subdomains. This is handled by the `resolverClient` in the `Runner`.

Sources:
* [pkg/runner/runner.go:166-167]()

### Resolution Pool
The "resolution pool" refers to the concurrent mechanism used by Subfinder to perform DNS resolutions. It's managed by the `resolve.Resolver` component, which handles a pool of DNS resolvers to efficiently resolve discovered subdomains. This pool allows for parallel resolution requests, speeding up the active enumeration process.

Sources:
* [pkg/runner/runner.go:68-71]()

### Token Manager
The term "token manager" is not explicitly defined as a distinct component in the provided code snippets. However, the `AddApiKeys` method on the `Source` interface [pkg/subscraping/types.go:73]() and the `apiKeys` field within source implementations like `urlscan.Source` [pkg/subscraping/sources/urlscan/urlscan.go:48]() indicate a mechanism for managing and distributing API keys to individual sources. This implicitly functions as a token management system, where keys are loaded from `provider-config.yaml` and then provided to the relevant sources.

Sources:
* [pkg/subscraping/types.go:73]()
* [pkg/subscraping/sources/urlscan/urlscan.go:48]()

### Recursive Source
A "recursive source" is a passive source that has the capability to accept and process subdomains (e.g., `subdomain.domain.tld`) in addition to root domains (`domain.tld`) [pkg/subscraping/types.go:62-65](). This allows for deeper enumeration by some sources that can find subdomains of subdomains. The `HasRecursiveSupport()` method on the `Source` interface indicates this capability.

Sources:
* [pkg/subscraping/types.go:62-65]()

### Statistics
The `Statistics` struct (`subscraping.Statistics`) is used to track various metrics for each passive source during its execution [pkg/subscraping/types.go:29-36](). These metrics include `TimeTaken`, `Requests` made, `Errors` encountered, `Results` found, and whether the source was `Skipped`. This data is useful for understanding the performance and effectiveness of different sources.

Sources:
* [pkg/subscraping/types.go:29-36]()

### Extractor
The `Extractor` (`subscraping.SubdomainExtractor`) is an interface that defines the contract for extracting subdomains from raw text [pkg/subscraping/types.go:79-81](). In practice, this is typically a regex-based component that parses API responses or other data to identify potential subdomains. Each `Session` object contains an `Extractor` [pkg/subscraping/types.go:93]().

Sources:
* [pkg/subscraping/types.go:79-81]()
* [pkg/subscraping/types.go:93]()

### provider-config
`provider-config.yaml` is a configuration file that stores API keys for various passive sources [pkg/runner/config.go:16-37](). Subfinder loads these keys to authenticate with external services that require them. The file can be generated or manually edited, and it supports environment variable substitution.

Sources:
* [pkg/runner/config.go:16-37]()

### runState
The term "runState" is not explicitly defined as a struct or variable in the provided code. However, it conceptually refers to the overall state and context of a Subfinder enumeration run. This includes the `Options` configured, the initialized `passive.Agent`, the `resolve.Resolver`, and the current processing context (`context.Context`) that governs the execution flow and cancellation.

Sources:
* [pkg/runner/runner.go:30-40]()
* [pkg/runner/runner.go:98-99]()

## System Components and Interactions

The following diagram illustrates the relationships between some of the key components discussed in the glossary.

```mermaid
graph TD
    subgraph "Subfinder Application"
        R[Runner] --> PA(passive.Agent)
        R --> RC(resolve.Resolver)
        R --> O(Options)
        R --> M(Match/Filter Regexes)
    end

    subgraph "Passive Subdomain Enumeration"
        PA --> S1(subscraping.Source 1)
        PA --> S2(subscraping.Source 2)
        PA --> SN(subscraping.Source N)
        PA --> MRL(ratelimit.MultiLimiter)
        S1 -- "Run(ctx, domain, Session)" --> SS(subscraping.Session)
        S2 -- "Run(ctx, domain, Session)" --> SS
        SN -- "Run(ctx, domain, Session)" --> SS
        SS --> HC(http.Client)
        SS --> SE(SubdomainExtractor)
        SS --> MRL
        SS --> RL(RequestLimiter)
        S1 -- "KeyRequirement()" --> KR1(KeyRequirement)
        S2 -- "KeyRequirement()" --> KR2(KeyRequirement)
        SN -- "KeyRequirement()" --> KRN(KeyRequirement)
        S1 -- "Statistics()" --> STAT1(Statistics)
        S2 -- "Statistics()" --> STAT2(Statistics)
        SN -- "Statistics()" --> STATN(Statistics)
    end

    subgraph "Configuration"
        O --> PC(provider-config.yaml)
        PC -- "AddApiKeys()" --> S1
        PC -- "AddApiKeys()" --> S2
        PC -- "AddApiKeys()" --> SN
    end

    subgraph "Data Flow"
        R -- "Input Domains" --> PA
        PA -- "Discovered Subdomains" --> R
        R -- "Subdomains for Resolution" --> RC
        RC -- "Resolved Subdomains" --> R
        R -- "Filtered/Matched Subdomains" --> Output
    end

    style R fill:#f9f,stroke:#333,stroke-width:2px
    style PA fill:#bbf,stroke:#333,stroke-width:2px
    style RC fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style S1 fill:#cfc,stroke:#333,stroke-width:2px
    style S2 fill:#cfc,stroke:#333,stroke-width:2px
    style SN fill:#cfc,stroke:#333,stroke-width:2px
    style SS fill:#ffc,stroke:#333,stroke-width:2px
    style HC fill:#eee,stroke:#333,stroke-width:1px
    style SE fill:#eee,stroke:#333,stroke-width:1px
    style MRL fill:#eee,stroke:#333,stroke-width:1px
    style RL fill:#eee,stroke:#333,stroke-width:1px
    style KR1 fill:#fcc,stroke:#333,stroke-width:1px
    style KR2 fill:#fcc,stroke:#333,stroke-width:1px
    style KRN fill:#fcc,stroke:#333,stroke-width:1px
    style STAT1 fill:#cff,stroke:#333,stroke-width:1px
    style STAT2 fill:#cff,stroke:#333,stroke-width:1px
    style STATN fill:#cff,stroke:#333,stroke-width:1px
    style PC fill:#fcf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style Output fill:#afa,stroke:#333,stroke-width:2px
```
**Diagram: Subfinder Core Components and Interactions**

Sources:
* [pkg/passive/sources.go:150-155]()
* [pkg/subscraping/types.go:48-77]()
* [pkg/subscraping/types.go:91-113]()
* [pkg/subscraping/types.go:29-36]()
* [pkg/subscraping/types.go:79-81]()
* [pkg/runner/runner.go:30-40]()
* [pkg/runner/runner.go:68-71]()
* [pkg/runner/config.go:16-37]()

## Enumeration Workflow

The `Runner` orchestrates the entire subdomain enumeration process. Here's a simplified view of its main steps and the components involved:

```mermaid
graph TD
    A[Start Runner.RunEnumerationWithCtx] --> B{Load Input Domains};
    B --> C{Initialize passive.Agent};
    C --> D{Initialize resolve.Resolver};
    D --> E{Compile Match/Filter Regexes};
    E --> F{Create Rate Limiters};
    F --> G{Process Domains Concurrently};

    subgraph "Per Domain Processing (Worker)"
        G --> H{EnumerateSingleDomainWithCtx};
        H --> I{passive.Agent.Enumerate};
        I --> J{Collect Raw Subdomains from Sources};
        J --> K{Deduplicate Subdomains};
        K --> L{Apply Match/Filter Regexes};
        L --> M{Optional: Active Resolution (resolve.Resolver)};
        M --> N{Optional: Wildcard Elimination};
        N --> O{Output Results};
    end

    O --> P[End Runner.RunEnumerationWithCtx];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#ffc,stroke:#333,stroke-width:2px
    style K fill:#cff,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
```
**Diagram: Subfinder Enumeration Workflow**

Sources:
* [pkg/runner/runner.go:98-100]()
* [pkg/runner/runner.go:139-218]()
* [pkg/runner/runner.go:48-50]()
* [pkg/runner/runner.go:66-67]()
* [pkg/runner/runner.go:49-50]()
* [pkg/runner/runner.go:149-157]()
* [pkg/runner/runner.go:166-167]()
* [pkg/runner/filter_test.go:28-29]()