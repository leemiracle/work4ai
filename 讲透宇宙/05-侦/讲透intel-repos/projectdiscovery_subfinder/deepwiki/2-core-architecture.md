<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/passive/drain_test.go](pkg/passive/drain_test.go)
- [pkg/passive/passive.go](pkg/passive/passive.go)
- [pkg/passive/ratelimit_test.go](pkg/passive/ratelimit_test.go)
- [pkg/runner/doc.go](pkg/runner/doc.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)

</details>



This document explains the high-level system architecture of SubFinder, showing the relationships between the `runner.Runner` orchestrator [pkg/runner/runner.go:30-41](), the `passive.Agent` engine [pkg/passive/passive.go](), external sources, and DNS resolution components. SubFinder is designed with a modular structure that separates configuration, passive discovery, active resolution, and output filtering.

This is a parent architectural overview. For detailed deep-dives into specific subsystems, refer to the child pages:
- **Configuration System**: Documented in [Configuration System](#2.1).
- **Runner System**: Documented in [Runner System](#2.2).
- **Enumeration Pipeline**: Documented in [Enumeration Pipeline](#2.3).

Sources: [pkg/runner/runner.go:30-41](), [pkg/passive/passive.go:1]()

## Architectural Goals

SubFinder's architecture is built around several core design principles:
1. **Modularity**: Decoupling source implementations via a common interface so new providers can be added without core changes.
2. **Concurrency**: Leveraging Go routines and channels to query multiple APIs in parallel while enforcing granular rate limits.
3. **Flexibility**: Supporting both fully passive reconnaissance and optional active DNS verification [cmd/subfinder/main.go:10-23]().
4. **Resilience**: Graceful handling of timeouts, cancelled contexts, and slow consumers via proper worker draining [pkg/passive/drain_test.go:47-69]().

Sources: [pkg/runner/runner.go:30-94](), [pkg/passive/drain_test.go:47-69]()

## High-Level Component Overview

The following diagram bridges the natural language architecture to the underlying code entities (`runner.Runner`, `passive.Agent`, `resolve.Resolver`, and configuration options):

Title: SubFinder Component Relationship Diagram
```mermaid
graph TD
    subgraph "Code Entity Space: pkg/runner"
        Runner["runner.Runner\npkg/runner/runner.go"]
        Options["runner.Options\npkg/runner/options.go"]
    end

    subgraph "Code Entity Space: pkg/passive"
        PassiveAgent["passive.Agent\npkg/passive/passive.go"]
        SourceInterface["subscraping.Source\npkg/subscraping/source.go"]
    end

    subgraph "Code Entity Space: pkg/resolve"
        Resolver["resolve.Resolver\npkg/resolve/resolver.go"]
    end

    Options -->|"configures"| Runner
    Runner -->|"initializes & manages"| PassiveAgent
    Runner -->|"initializes & manages"| Resolver
    PassiveAgent -->|"queries concurrently"| SourceInterface
```

Sources: [pkg/runner/runner.go:30-94](), [pkg/passive/passive.go:1-60]()

## Subsystem Summary and Child Links

### 1. Configuration System
The configuration system handles options loading through a strict precedence hierarchy: default settings, environment variables, YAML configuration files (`config.yaml` and `providers.yaml`), and command-line flags. 
- For details, see [Configuration System](#2.1).
- Sources: [pkg/runner/runner.go:53-63]()

### 2. Runner System
The `runner.Runner` acts as the primary orchestrator (`cmd/subfinder/main.go`). It initializes workers, loads provider keys, sets up custom rate limiters (`subscraping.CustomRateLimit`), and drives domain execution flows [pkg/runner/runner.go:30-94]().
- For details, see [Runner System](#2.2).
- Sources: [pkg/runner/runner.go:30-94](), [cmd/subfinder/main.go:10-23]()

### 3. Enumeration Pipeline
The enumeration pipeline manages the flow of input domains through batch worker pools, passive discovery via `passive.Agent`, result deduplication, optional active DNS resolution (`resolve.Resolver`), and formatting output [pkg/runner/runner.go:102-218]().
- For details, see [Enumeration Pipeline](#2.3).
- Sources: [pkg/runner/runner.go:102-218]()

---

