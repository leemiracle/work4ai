<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 3 Passive Subdomain Enumeration · fetched 2026-11-19 -->

# Passive Subdomain Enumeration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/main.go](examples/main.go)
- [pkg/passive/doc.go](pkg/passive/doc.go)
- [pkg/passive/drain_test.go](pkg/passive/drain_test.go)
- [pkg/passive/passive.go](pkg/passive/passive.go)
- [pkg/passive/ratelimit_test.go](pkg/passive/ratelimit_test.go)
- [pkg/passive/sources_w_auth_test.go](pkg/passive/sources_w_auth_test.go)

</details>



## Purpose and Scope

Passive subdomain enumeration is the core capability of subfinder, responsible for querying external APIs, certificate transparency logs, search engines, and web archives to discover subdomains without directly probing target infrastructure. By operating entirely through third-party data sources, passive enumeration maintains high stealth and avoids generating direct network traffic toward target assets.

As a parent page, this document provides a high-level overview of the passive enumeration subsystem, its orchestration through `Agent`, and its integration with sources and sessions. For granular technical details, refer to the following child pages:
- **Passive Agent**: See [Passive Agent](#3.1) for details on `Agent`, configuration handling, and source execution management.
- **Source Interface**: See [Source Interface](#3.2) for the `subscraping.Source` interface contract, required methods, and statistics reporting.
- **Source Implementations**: See [Source Implementations](#3.3) for a catalog of the 46+ source implementations, default statuses, and deep dives into specific providers (GitHub, Certificate Transparency, Web Archives).
- **Session Management**: See [Session Management](#3.4) for shared HTTP clients, rate limiting structures, and connection handling via `subscraping.Session`.
- **Subdomain Extraction**: See [Subdomain Extraction](#3.5) for regex-based hostname extraction, normalization, and handling of raw API responses.

Sources: [pkg/passive/doc.go:1-3](), [pkg/passive/passive.go:1-22]()

## System Overview

The passive enumeration subsystem is structured across the `pkg/passive` and `pkg/subscraping` packages. It coordinates pluggable external data connectors through a centralized orchestration engine.

```mermaid
graph TB
    subgraph "pkg/passive"
        Agent["passive.Agent"]
        Enumerate["EnumerateSubdomainsWithCtx()"]
        RateLimiter["buildMultiRateLimiter()"]
    end
    
    subgraph "pkg/subscraping"
        Session["subscraping.Session"]
        SourceInterface["subscraping.Source"]
    end
    
    subgraph "External Sources"
        SrcImpl["Source Implementations (46+)"]
    end
    
    Agent -->|"configures"| Enumerate
    Enumerate -->|"builds limits"| RateLimiter
    Enumerate -->|"initializes"| Session
    Enumerate -->|"executes Run()"| SourceInterface
    SourceInterface -.->|"implemented by"| SrcImpl
```

**Passive Subsystem Architecture** - High-level relationships between `passive.Agent`, `subscraping.Session`, and `subscraping.Source`.

Sources: [pkg/passive/passive.go:63-135](), [pkg/passive/sources.go:1-50]()

## Execution Model and Rate Limiting

The primary execution driver for passive enumeration is `Agent.EnumerateSubdomainsWithCtx` [pkg/passive/passive.go:63-135](). When invoked, it sets up a multi-source execution pipeline:

1. **Rate Limiter Initialization**: It constructs or borrows a multi-limiter via `buildMultiRateLimiter` [pkg/passive/passive.go:137-167]() to enforce global (`-rl`) and per-source (`-rls`) limits [pkg/passive/passive.go:172-191]().
2. **Session Creation**: It provisions a shared `subscraping.Session` bound to the target domain, proxy, rate limiter, and timeout settings [pkg/passive/passive.go:89-106]().
3. **Parallel Source Execution**: It launches a worker goroutine for each configured source, invoking `source.Run(ctxWithValue, domain, session)` [pkg/passive/passive.go:112-130]().
4. **Context & Channel Draining**: It monitors context cancellation and drains underlying channels to prevent goroutine leaks during timeouts or early termination [pkg/passive/passive.go:119-128](), [pkg/passive/drain_test.go:47-69]().

```mermaid
graph TD
    Start["EnumerateSubdomainsWithCtx()"] --> InitRate["buildMultiRateLimiter()"]
    InitRate --> InitSession["subscraping.NewSession()"]
    InitSession --> LaunchWorkers["For each source in Agent.sources"]
    
    LaunchWorkers --> RunSource["source.Run(ctx, domain, session)"]
    RunSource --> ReadChannel["Stream Results via chan subscraping.Result"]
    ReadChannel --> CheckCtx{"Context Done / Cancelled?"}
    
    CheckCtx -->|"Yes"| Drain["Drain remaining channel buffer<br/>preventing goroutine leaks"]
    CheckCtx -->|"No"| Forward["Forward result to consumer"]
    
    Drain --> End["Close results channel"]
    Forward --> CheckCtx
```

**Execution and Draining Flow** - Lifecycle of an enumeration run across sources.

For details on source configuration and management, see [Passive Agent](#3.1). For details on the shared session and HTTP client management, see [Session Management](#3.4).

Sources: [pkg/passive/passive.go:63-191](), [pkg/passive/drain_test.go:47-69]()

## Source Selection and Categories

Sources are filtered during `Agent` construction based on user flags (`-all`, `-s`, `-es`, `-recursive`). Subfinder hosts over 46 modular source implementations categorizable by:
- **Default Status**: Enabled out-of-the-box (`IsDefault() == true`) vs requiring explicit opt-in (`-all` or `-s`).
- **Key Requirements**: Operating keylessly vs requiring API tokens via `provider-config.yaml` or environment variables (e.g., `GITHUB_API_KEY`).
- **Recursive Support**: Supporting multi-level subdomain enumeration (`HasRecursiveSupport() == true`).

For a complete breakdown of all 46+ sources, categorization rules, and deep dives into specific provider integrations (such as GitHub, Certificate Transparency, and Web Archives), see [Source Implementations](#3.3).

Sources: [pkg/passive/sources.go:59-190](), [pkg/passive/sources_w_auth_test.go:21-82]()

## Summary of Child Pages

| Section | Title | Description |
| ------- | ----- | ----------- |
| **3.1** | [Passive Agent](#3.1) | Manages source selection, initialization, rate limiters, and parallel execution. |
| **3.2** | [Source Interface](#3.2) | Defines the `subscraping.Source` contract (`Run`, `NeedsKey`, `HasRecursiveSupport`, etc.). |
| **3.3** | [Source Implementations](#3.3) | Catalogs 46+ sources, default statuses, and specific provider deep dives (GitHub, CT, Archives). |
| **3.4** | [Session Management](#3.4) | Details `subscraping.Session`, shared HTTP clients, connection handling, and rate-limiting. |
| **3.5** | [Subdomain Extraction](#3.5) | Documents regex-based hostname extraction, normalization, and raw response parsing. |

Sources: [pkg/passive/passive.go:1-22](), [pkg/passive/sources.go:1-50]()

---

