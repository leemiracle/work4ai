<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [THANKS.md](THANKS.md)
- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)

</details>



This document provides a comprehensive introduction to `subfinder`, a fast passive subdomain enumeration tool. It explains the tool's core purpose, key features (such as 46+ passive sources, passive and active modes, and rate limiting), and its high-level system architecture. 

For installation methods including Go install, binary releases, Docker containers, and building from source, see [Installation](#1.1). For basic usage examples covering single domains, domain lists, piped input, and essential flags, see [Quick Start](#1.2).

## What is subfinder?

`subfinder` is a subdomain discovery tool that identifies valid subdomains for websites by querying passive online sources. It features a modular architecture optimized for speed, efficiency, and stealth. The tool is specifically designed for passive subdomain enumeration, focusing on doing one task exceptionally well while complying with passive source licenses and usage restrictions [README.md:29-33]().

Key features include:
- **46+ Curated Passive Sources**: Maximizes subdomain discovery coverage without directly probing target infrastructure [README.md:29-43]().
- **Passive and Active Modes**: Operates primarily via passive APIs, with optional active DNS resolution (`-active` / `-nW`) and wildcard elimination [README.md:42]().
- **Advanced Rate Limiting**: Global and per-source rate limiting (`-rl`, `-rls`) to prevent API blocks and manage request quotas [README.md:77-79]().
- **Multiple Output Formats**: Supports JSONL (`-oJ`), plain text, host-IP inclusion (`-oI`), and source collection (`-cs`) [README.md:44,86-91]().
- **Workflow Integration**: Full `STDIN` and `STDOUT` support for chaining into larger security toolchains [README.md:46]().

Sources: [README.md:29-46](), [pkg/runner/options.go:34-82]()

---

## High-Level System Architecture

The architecture of `subfinder` is structured around a central orchestrator (`runner.Runner`) that coordinates configuration parsing (`runner.Options`), passive discovery (`passive.Agent`), optional active resolution (`resolve.Resolver`), and output formatting [pkg/runner/runner.go:28-41]().

**Diagram: System-to-Code Architecture Mapping**
```mermaid
graph TD
    User["User"] -->|invokes| CLI["cmd/subfinder/main.go"]
    CLI -->|parses flags into| Options["runner.Options\n(pkg/runner/options.go)"]
    Options -->|initializes| Runner["runner.Runner\n(pkg/runner/runner.go)"]
    
    Runner -->|manages| PassiveAgent["passive.Agent\n(pkg/passive/agent.go)"]
    Runner -->|manages| Resolver["resolve.Resolver\n(pkg/resolve/resolver.go)"]
    
    PassiveAgent -->|queries| SourceInterface["subscraping.Source\n(pkg/subscraping/source.go)"]
    
    subgraph "Passive Sources (46+ implementations)"
        SourceInterface --> GitHub["github.Source"]
        SourceInterface --> Crtsh["crtsh.Source"]
        SourceInterface --> Wayback["waybackarchive.Source"]
        SourceInterface --> OtherSources["...other sources"]
    end
    
    PassiveAgent -->|extracts via| Extractor["subscraping.SubdomainExtractor"]
    Runner -->|resolves / filters| Resolver
    Runner -->|writes via| OutputWriter["io.Writer / Output Channels"]
```
Sources: [README.md:29-46](), [pkg/runner/runner.go:28-41](), [pkg/runner/options.go:34-82]()

---

## Core Components

`subfinder` consists of several decoupled packages and structs that interact during the enumeration lifecycle:

1. **CLI Entrypoint (`cmd/subfinder/main.go`)**: Parses command-line inputs and initializes the core runtime [cmd/subfinder/main.go:10-23]().
2. **Options (`runner.Options`)**: Manages configuration flags, environment variables, and YAML configurations [pkg/runner/options.go:34-82]().
3. **Runner (`runner.Runner`)**: The central orchestrator that coordinates worker pools, domain streams, and output formatting [pkg/runner/runner.go:28-41]().
4. **Passive Agent (`passive.Agent`)**: Dispatches queries across selected `subscraping.Source` instances, managing shared HTTP sessions and rate limits.
5. **Sources (`subscraping.Source`)**: Modular integrations that query external APIs or datasets and emit raw candidate strings [pkg/subscraping/source.go]().
6. **Resolver (`resolve.Resolver`)**: Handles concurrent DNS resolution and wildcard elimination when active mode is requested [pkg/runner/runner.go:33]().

**Diagram: Component Class Relationships**
```mermaid
classDiagram
    class Runner {
        -options *Options
        -passiveAgent *passive.Agent
        -resolverClient *resolve.Resolver
        +NewRunner(options) (*Runner, error)
        +RunEnumeration() error
        +EnumerateSingleDomainWithCtx(ctx, domain, writers)
    }
    
    class Options {
        +Sources goflags.StringSlice
        +ExcludeSources goflags.StringSlice
        +Domain goflags.StringSlice
        +DomainsFile string
        +RemoveWildcard bool
        +JSON bool
        +ProviderConfig string
    }
    
    class Agent {
        -sources []Source
        +NewAgent(sources) *Agent
        +EnumerateSubdomainsWithCtx(ctx, domain, session, results)
    }
    
    class Session {
        +Client *http.Client
        +MultiRateLimiter ratelimit.MultiLimiter
        +Extractor *SubdomainExtractor
    }
    
    class Source {
        <<interface>>
        +Run(ctx, domain, session) chan Result
        +Name() string
        +IsDefault() bool
        +HasRecursiveSupport() bool
        +NeedsKey() bool
    }
    
    Runner "1" -- "1" Options : configures
    Runner "1" -- "1" Agent : orchestrates
    Agent "1" -- "n" Source : executes
    Agent "1" -- "1" Session : shares
```
Sources: [pkg/runner/runner.go:28-41](), [pkg/runner/options.go:34-82]()

---

## Enumeration Workflow Overview

The following sequence diagram demonstrates how `runner.Runner` delegates tasks to `passive.Agent`, aggregates results from `subscraping.Source` implementations, filters output, and passes candidates through the resolution and output pipeline [pkg/runner/runner.go:103-212]().

**Diagram: Subdomain Enumeration Process Flow**
```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant Runner as "runner.Runner"
    participant Agent as "passive.Agent"
    participant Source as "subscraping.Source"
    participant Resolver as "resolve.Resolver"
    participant Output as "io.Writer"

    User->>Runner: RunEnumeration()
    Runner->>Agent: EnumerateSubdomainsWithCtx(domain)
    
    loop For each active/selected source
        Agent->>Source: Run(ctx, domain, session)
        Source-->>Agent: emits subscraping.Result channel
    end
    
    Agent-->>Runner: raw subdomain candidates
    
    opt If RemoveWildcard / Active Mode Enabled
        Runner->>Resolver: Resolve(subdomain)
        Resolver-->>Runner: verified IP / status
    end
    
    Runner->>Output: write formatted result (JSON/Text)
    Output-->>User: display results
```
Sources: [pkg/runner/runner.go:103-212]()

---

## Source Selection Architecture

`subfinder` provides granular options to include, exclude, or filter sources by capabilities (such as recursive support or API key requirements) [README.md:65-69]().

**Diagram: Source Selection and Filtering Flow**
```mermaid
flowchart TD
    AllSources["All Registered Sources\n(46+ implementations)"] --> FilterDefault["Check -s, -all, or Default Status"]
    FilterDefault --> ApplyExclusions["Apply -es / ExcludeSources"]
    ApplyExclusions --> ApplyRecursive["Apply -recursive Filter"]
    ApplyRecursive --> FinalSet["Final Source Execution Set"]
    FinalSet --> AgentExec["passive.Agent Execution Loop"]
```
Sources: [README.md:65-69](), [pkg/runner/options.go:102-107]()

---

## Summary of CLI Options

| Category | Flags | Description |
|----------|-------|-------------|
| **Input** | `-d`, `-dL` | Specify target domains or input file (`-dL`) [README.md:62-63]() |
| **Source** | `-s`, `-es`, `-all`, `-recursive`, `-ls` | Control source selection, exclusions, and capabilities [README.md:66-70,108]() |
| **Filter** | `-m`, `-f`, `-match-regex`, `-filter-regex` | Filter output subdomains via strings or Go regex [README.md:72-75]() |
| **Rate-Limit** | `-rl`, `-rls`, `-t` | Configure global/per-source HTTP request limits and active threads [README.md:78-80]() |
| **Output** | `-o`, `-oJ`, `-oD`, `-cs`, `-oI` | Configure output files, JSONL format, source collection, and IPs [README.md:87-91]() |
| **Configuration**| `-config`, `-pc`, `-r`, `-rL`, `-nW`, `-proxy` | Set configuration paths, resolvers, active mode, and proxies [README.md:94-100]() |

Sources: [README.md:57-114](), [pkg/runner/options.go:88-150]()

---

