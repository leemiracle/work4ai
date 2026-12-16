# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/runner/stats.go](pkg/runner/stats.go)

</details>



This document provides technical installation details for SubFinder, covering Go installation, pre-built binary releases, containerized deployment via Docker, and building directly from the source repository. SubFinder is an optimized passive subdomain enumeration tool written in Go.

Sources: [README.md:29-30]()

## Prerequisites

To successfully install and run SubFinder, ensure your environment meets the following requirements:
- **Go Toolchain**: Version **1.26.0** or later (for Go installation and building from source).
- **Container Runtime**: Docker (for containerized execution).
- **Build Utilities**: Git, make (optional, for source builds).

Sources: [README.md:125](), [go.mod:3]()

## Installation Methods Overview

```mermaid
flowchart TD
    User["User"] --> Choice["Select Installation Method"]
    Choice --> GoInstall["Go Toolchain\ngo install"]
    Choice --> BinRelease["GitHub Release\nGoReleaser Binary"]
    Choice --> DockerContainer["Docker Container\nDockerfile / dockers_v2"]
    Choice --> SourceBuild["Source Repository\ncmd/subfinder/main.go"]
    
    GoInstall --> GoBin["Install to $GOPATH/bin"]
    BinRelease --> ReleaseBin["Extract Executable"]
    DockerContainer --> ImageRun["projectdiscovery/subfinder"]
    SourceBuild --> LocalBin["go build ./cmd/subfinder"]
    
    GoBin --> Verify["Verification:\nsubfinder -version"]
    ReleaseBin --> Verify
    ImageRun --> Verify
    LocalBin --> Verify
```

Sources: [README.md:125-129](), [Dockerfile:1-15](), [.goreleaser.yml:8-27]()

---

## Method 1: Using Go Install (Recommended)

Installing via `go install` fetches the latest version, resolves dependencies using `go.mod`, and places the compiled executable into your Go binary directory (`$GOPATH/bin`).

```bash
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
```

### Path Configuration
Ensure that `$GOPATH/bin` is included in your system `PATH` environment variable so that the `subfinder` command can be invoked globally.

Sources: [README.md:125-129](), [go.mod:1-21]()

---

## Method 2: Binary Releases

ProjectDiscovery uses GoReleaser to compile pre-built statically linked binaries across multiple architectures and operating systems (`linux`, `darwin`, `windows` for `amd64`, `arm64`, `386`, etc.).

### Release Process & Binaries
Releases are packaged as `.zip` archives containing the `subfinder` executable compiled from `cmd/subfinder/main.go` with `CGO_ENABLED=0`. You can download release archives directly from the GitHub Releases page.

Sources: [.goreleaser.yml:1-33]()

---

## Method 3: Docker Containers

SubFinder provides official multi-architecture Docker container images hosted on DockerHub (`projectdiscovery/subfinder`). 

### Running the Container
```bash
docker pull projectdiscovery/subfinder
docker run projectdiscovery/subfinder -d example.com
```

### Volume Mounting Configuration
To persist configuration files and save output results locally, mount the configuration directory and output volume:
```bash
docker run -v $HOME/.config/subfinder:/root/.config/subfinder \
           -v $(pwd):/output \
           projectdiscovery/subfinder -d example.com -o /output/results.txt
```

### Dockerfile Architecture and Runtime Flow

```mermaid
flowchart TD
    subgraph ContainerBuild["Docker Build Context"]
        TargetPlatform["TARGETPLATFORM"] --> CopyBin["COPY $TARGETPLATFORM/subfinder /usr/local/bin/"]
    end
    
    subgraph AlpineRuntime["alpine:latest Runtime Image"]
        BaseImage["FROM alpine:latest"] --> ApkAdd["apk add bind-tools ca-certificates"]
        ApkAdd --> BinPlace["Place /usr/local/bin/subfinder"]
        BinPlace --> Entry["ENTRYPOINT [subfinder]"]
    end
    
    CopyBin -.-> BinPlace
```

The container relies on an Alpine Linux base image (`alpine:latest`) supplemented with `bind-tools` (for DNS resolution lookup tasks) and `ca-certificates` (for secure HTTPS connections to passive API endpoints), executing `subfinder` as its entrypoint.

Sources: [Dockerfile:1-15](), [.goreleaser.yml:37-56]()

---

## Method 4: Building from Source

Building from the source code repository allows developers to inspect or modify internal packages (such as `pkg/runner` or `pkg/passive`).

### Build Execution Flow

```mermaid
flowchart LR
    subgraph GitRepo["GitHub Repository"]
        SourceFiles["cmd/subfinder/main.go"]
        ModuleFile["go.mod"]
    end
    
    subgraph CLI["Build Commands"]
        Clone["git clone"]
        ModTidy["go mod tidy"]
        Build["go build ./cmd/subfinder"]
    end
    
    subgraph Output["Artifacts"]
        LocalBinary["subfinder binary"]
    end
    
    SourceFiles --> Clone
    ModuleFile --> Clone
    Clone --> ModTidy
    ModTidy --> Build
    Build --> LocalBinary
```

### Build Commands
```bash
git clone https://github.com/projectdiscovery/subfinder.git
cd subfinder
go mod tidy
go build ./cmd/subfinder
```

The compiled binary will be generated locally in the repository root or within `cmd/subfinder/`. Local binary artifacts are ignored by `.gitignore`.

Sources: [.gitignore:1-6](), [.goreleaser.yml:1-6]()

---

## Post-Installation Configuration

Upon successful installation, SubFinder initializes default configuration locations if none are present. Configuration paths are resolved by `pkg/runner/options.go` using system defaults or environment overrides:

| Configuration Type | Default Path | Environment Variable Override |
|---|---|---|
| General Config | `$HOME/.config/subfinder/config.yaml` | `SUBFINDER_CONFIG` |
| Provider Config | `$HOME/.config/subfinder/provider-config.yaml` | `SUBFINDER_PROVIDER_CONFIG` |

Sources: [pkg/runner/options.go:27-30]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)

</details>



This page provides basic usage examples for subfinder to help you get started quickly with common enumeration scenarios. It covers single domain enumeration, domain list processing, piped input, and essential command-line flags, detailing how input options are parsed by `runner.ParseOptions()` [pkg/runner/options.go:87-110]() and orchestrated by `runner.Runner` [pkg/runner/runner.go:28-41]().

For detailed installation instructions, see [Installation](#1.1). For comprehensive configuration including API keys, see [Configuration System](#2.1) and [API Key Configuration](#4). For advanced features like rate limiting and recursive enumeration, see [Advanced Usage](#9).

---

## Purpose and Scope

This guide demonstrates practical usage examples for immediate productivity with subfinder. Each example includes the exact command syntax and expected behavior, mapping CLI options to their respective fields in `runner.Options` [pkg/runner/options.go:34-82](). After completing this guide, you should be able to:

- Enumerate subdomains for single domains or domain lists using `runner.Runner.RunEnumerationWithCtx()` [pkg/runner/runner.go:103-129]()
- Integrate subfinder into command pipelines via `os.Stdin` [pkg/runner/runner.go:125-127]()
- Configure basic output options and custom filters
- Select specific enumeration sources via `runner.Options.Sources` [pkg/runner/options.go:56]()
- Enable active DNS resolution via `runner.Options.RemoveWildcard` [pkg/runner/options.go:41]()

Sources: [README.md:29-47](), [pkg/runner/options.go:34-82](), [pkg/runner/runner.go:28-129]()

---

## Basic Single Domain Enumeration

The simplest use case is enumerating subdomains for a single domain using default sources configured by `runner.NewRunner()` [pkg/runner/runner.go:46-94]():

```bash
subfinder -d example.com
```

This command:
1. Parses flags via `runner.ParseOptions()` [pkg/runner/options.go:87-110]()
2. Initializes the orchestrator `runner.NewRunner()` [pkg/runner/runner.go:46-94]()
3. Queries default passive sources through `passive.Agent` [pkg/runner/runner.go:32]()
4. Outputs results to STDOUT, one subdomain per line [README.md:29-30]()

**Example output:**
```
www.example.com
mail.example.com
api.example.com
```

To reduce output verbosity and show only subdomains without progress information:

```bash
subfinder -d example.com -silent
```

### Basic Execution Flow

Title: "Single Domain Execution Data Flow"
```mermaid
flowchart LR
    CLI["main() <br/> (cmd/subfinder/main.go:10-23)"]
    ParseOpts["runner.ParseOptions() <br/> (pkg/runner/options.go:87-110)"]
    NewRunner["runner.NewRunner() <br/> (pkg/runner/runner.go:46-94)"]
    RunEnum["runner.Runner.RunEnumeration() <br/> (pkg/runner/runner.go:97-100)"]
    PassiveAgent["passive.Agent <br/> (pkg/passive/agent.go)"]
    
    CLI --> ParseOpts
    ParseOpts --> NewRunner
    NewRunner --> RunEnum
    RunEnum --> PassiveAgent
```

Sources: [cmd/subfinder/main.go:10-23](), [pkg/runner/options.go:87-110](), [pkg/runner/runner.go:46-100]()

---

## Domain List Processing

For enumerating multiple domains from a file (`runner.Options.DomainsFile` [pkg/runner/options.go:52()]), use the `-dL` flag:

```bash
subfinder -dL domains.txt
```

**Input file format** (`domains.txt`):
```
example.com
test.com
target.com
```

**Expected behavior:**
- `runner.Runner.RunEnumerationWithCtx()` opens `DomainsFile` and iterates lines [pkg/runner/runner.go:112-122]()
- Processes each domain concurrently up to `runner.Options.Threads` workers [pkg/runner/runner.go:145-213]()
- Outputs all discovered subdomains to STDOUT

To write results to separate files per domain using `runner.Options.OutputDirectory` [pkg/runner/options.go:55()]:

```bash
subfinder -dL domains.txt -oD output_directory
```

This creates:
- `output_directory/example.com.txt`
- `output_directory/test.com.txt`
- `output_directory/target.com.txt`

### Domain List Processing Flow

Title: "Domain List Processing Architecture"
```mermaid
flowchart TD
    Input["DomainsFile <br/> (pkg/runner/options.go:52)"]
    RunEnumWithCtx["runner.Runner.RunEnumerationWithCtx() <br/> (pkg/runner/runner.go:103-129)"]
    EnumerateMult["runner.Runner.EnumerateMultipleDomainsWithCtx() <br/> (pkg/runner/runner.go:139-213)"]
    WorkerPool["Worker Goroutines <br/> (pkg/runner/runner.go:195-213)"]
    SingleDomain["runner.Runner.EnumerateSingleDomainWithCtx() <br/> (pkg/runner/runner.go)"]
    OutputDir["OutputDirectory <br/> (pkg/runner/options.go:55)"]
    
    Input --> RunEnumWithCtx
    RunEnumWithCtx --> EnumerateMult
    EnumerateMult --> WorkerPool
    WorkerPool --> SingleDomain
    SingleDomain --> OutputDir
```

Sources: [pkg/runner/options.go:52-55](), [pkg/runner/runner.go:103-213]()

---

## Piped Input Integration

Subfinder accepts domains via STDIN (`runner.Options.Stdin` [pkg/runner/options.go:43()]), enabling integration with other reconnaissance tools:

```bash
echo "example.com" | subfinder -silent
```

**Pipeline example with multiple tools:**
```bash
cat targets.txt | subfinder -silent | httpx -silent
```

This pattern:
1. Reads domains from `os.Stdin` when `options.Stdin` is detected [pkg/runner/runner.go:125-127]()
2. Enumerates subdomains via `runner.Runner` [pkg/runner/runner.go:28-41]()
3. Pipes results to the next tool (httpx checks HTTP status)

The STDIN input mode is automatically detected by `runner.ParseOptions()` [pkg/runner/options.go:87-110]() and handled in `RunEnumerationWithCtx()` [pkg/runner/runner.go:125-127]().

### Input/Output Methods

Title: "Input and Output Routing Architecture"
```mermaid
flowchart LR
    subgraph "Input Handling"
        Domain["runner.Options.Domain <br/> (pkg/runner/options.go:51)"]
        DomainsFile["runner.Options.DomainsFile <br/> (pkg/runner/options.go:52)"]
        Stdin["runner.Options.Stdin <br/> (pkg/runner/options.go:43)"]
    end
    
    subgraph "Orchestration"
        Runner["runner.Runner <br/> (pkg/runner/runner.go:28-41)"]
    end
    
    subgraph "Output Sinks"
        Stdout["io.Writer STDOUT <br/> (pkg/runner/runner.go:104)"]
        OutputFile["runner.Options.OutputFile <br/> (pkg/runner/options.go:54)"]
        OutputDirectory["runner.Options.OutputDirectory <br/> (pkg/runner/options.go:55)"]
    end
    
    Domain --> Runner
    DomainsFile --> Runner
    Stdin --> Runner
    
    Runner --> Stdout
    Runner --> OutputFile
    Runner --> OutputDirectory
```

Sources: [pkg/runner/options.go:43-55](), [pkg/runner/runner.go:28-41](), [pkg/runner/runner.go:104-127]()

---

## Essential Flags and Options

### Output Options

| Flag | Purpose | Corresponding Option Field | Example |
|------|---------|---|---------|
| `-o` | Write output to file | `OutputFile` [pkg/runner/options.go:54]() | `subfinder -d example.com -o results.txt` |
| `-oJ` | JSON Lines format | `JSON` [pkg/runner/options.go:37]() | `subfinder -d example.com -oJ -o results.json` |
| `-oD` | Directory for per-domain files | `OutputDirectory` [pkg/runner/options.go:55]() | `subfinder -dL list.txt -oD results/` |
| `-silent` | Suppress progress output | `Silent` [pkg/runner/options.go:39]() | `subfinder -d example.com -silent` |
| `-v` | Verbose output with source info | `Verbose` [pkg/runner/options.go:35]() | `subfinder -d example.com -v` |

**JSON output example:**
```bash
subfinder -d example.com -oJ -o output.json
```

Sources: [README.md:86-91](), [pkg/runner/options.go:35-55]()

### Source Selection

By default, subfinder uses default sources. You can customize source selection via `runner.Options.Sources` [pkg/runner/options.go:56()] or `runner.Options.ExcludeSources` [pkg/runner/options.go:57()]:

| Flag | Purpose | Option Field | Example |
|------|---------|--------------|---------|
| `-s` | Use specific sources only | `Sources` [pkg/runner/options.go:56]() | `subfinder -d example.com -s crtsh,github` |
| `-es` | Exclude specific sources | `ExcludeSources` [pkg/runner/options.go:57]() | `subfinder -d example.com -es alienvault` |
| `-all` | Use all sources (slower) | `All` [pkg/runner/options.go:46]() | `subfinder -d example.com -all` |
| `-recursive` | Use only recursive sources | `OnlyRecursive` [pkg/runner/options.go:45]() | `subfinder -d example.com -recursive` |
| `-ls` | List all available sources | `ListSources` [pkg/runner/options.go:40]() | `subfinder -ls` |

Sources: [README.md:65-70](), [pkg/runner/options.go:40-57]()

### Active Resolution

By default, subfinder performs passive enumeration only. Active resolution validates subdomains via DNS queries when `runner.Options.RemoveWildcard` [pkg/runner/options.go:41()] is enabled:

```bash
subfinder -d example.com -nW
```

The `-nW` (active) flag invokes the resolution pool managed by `resolve.Resolver` [pkg/runner/runner.go:33()] to filter wildcard DNS entries and verify reachability.

Sources: [README.md:96](), [pkg/runner/options.go:41](), [pkg/runner/runner.go:33]()

---

## Common Usage Patterns

### Pattern 1: Quick Scan with File Output
```bash
subfinder -d example.com -silent -o subdomains.txt
```

### Pattern 2: Comprehensive Enumeration
```bash
subfinder -d example.com -all -recursive -v -o results.txt
```

### Pattern 3: Validated Subdomains Only
```bash
subfinder -d example.com -nW -silent -o active_hosts.txt
```

### Pattern 4: Pipeline Integration
```bash
cat scope.txt | subfinder -silent | httpx -silent
```

Sources: [README.md:48-114](), [pkg/runner/runner.go:103-129]()

---

## Next Steps

After mastering these basic usage patterns:

- Configure API keys for maximum source coverage: [API Key Configuration](#4)
- Learn about advanced features like rate limiting and proxies: [Advanced Usage](#9)
- Integrate subfinder as a Go library: [Using as a Library](#8)
- Understand the complete enumeration pipeline: [Enumeration Pipeline](#2.3)

Sources: [README.md:149-152]()

---

# Page: Core Architecture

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

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/runner/config_concurrency_test.go](pkg/runner/config_concurrency_test.go)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/runner/validate.go](pkg/runner/validate.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



This page documents the configuration system in Subfinder, detailing the configuration hierarchy (defaults → environment variables → YAML files → CLI flags), the `Options` struct, provider configuration via `provider-config.yaml`, and option validation implemented in `pkg/runner/validate.go`. For information about the orchestrator that consumes these options, see [Runner System](#2.2).

## Overview & Configuration Hierarchy

Subfinder resolves its runtime configuration through a strict precedence hierarchy. Settings are evaluated in the following order (from lowest to highest precedence, where later stages overwrite earlier ones):

1. **Hardcoded Defaults**: Base values defined within code structures (e.g., default timeouts, thread counts).
2. **Configuration Files (`config.yaml`)**: Persistent global user settings.
3. **Environment Variables**: System-level overrides such as `SUBFINDER_CONFIG` and `SUBFINDER_PROVIDER_CONFIG`.
4. **CLI Flags**: Command-line arguments parsed via `goflags` inside `ParseOptions()` [pkg/runner/options.go:88]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Defaults["Hardcoded Defaults"]
        MainYaml["config.yaml File"]
        EnvVars["Environment Variables"]
        CliFlags["CLI Flags"]
    end

    subgraph "Code Entity Space"
        OptionsStruct["Options Struct\npkg/runner/options.go:34"]
        ParseFunc["ParseOptions()\npkg/runner/options.go:88"]
        ValidateFunc["validateOptions()\npkg/runner/validate.go:18"]
        RunnerInit["NewRunner()\npkg/runner/runner.go"]
    end

    Defaults --> OptionsStruct
    MainYaml --> ParseFunc
    EnvVars --> ParseFunc
    CliFlags --> ParseFunc
    ParseFunc --> OptionsStruct
    OptionsStruct --> ValidateFunc
    ValidateFunc --> RunnerInit

    style OptionsStruct fill:#fff,stroke:#000,stroke-width:1px
    style ParseFunc fill:#fff,stroke:#000,stroke-width:1px
    style ValidateFunc fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [pkg/runner/options.go:26-88](), [pkg/runner/validate.go:18-61]()

---

## The `Options` Struct

The central data structure governing Subfinder's execution tuning is `Options`, defined in `pkg/runner/options.go` [pkg/runner/options.go:34-82](). It captures all inputs, source filters, rate limits, output formats, and operational parameters.

```mermaid
classDiagram
    class Options {
        +bool Verbose
        +bool NoColor
        +bool JSON
        +bool HostIP
        +bool Silent
        +bool ListSources
        +bool RemoveWildcard
        +bool CaptureSources
        +bool Stdin
        +bool Version
        +bool OnlyRecursive
        +bool All
        +bool Statistics
        +int Threads
        +int Timeout
        +int MaxEnumerationTime
        +StringSlice Domain
        +string DomainsFile
        +io.Writer Output
        +string OutputFile
        +string OutputDirectory
        +StringSlice Sources
        +StringSlice ExcludeSources
        +StringSlice Resolvers
        +string ResolverList
        +string Config
        +string ProviderConfig
        +string Proxy
        +int RateLimit
        +RateLimitMap RateLimits
        +bool ExcludeIps
        +StringSlice Match
        +StringSlice Filter
        +StringSlice MatchRegex
        +StringSlice FilterRegex
        +OnResultCallback ResultCallback
        +bool DisableUpdateCheck
        +int MaxResults
        +int MaxResponseBodySize
        +validateOptions() error
        +ConfigureOutput()
    }
```

Sources: [pkg/runner/options.go:34-82](), [pkg/runner/validate.go:18-116]()

---

## Configuration Files and Environment Variables

Subfinder manages two primary YAML configuration files located in the user configuration directory (defaulting to `$HOME/.config/subfinder/`):
- `config.yaml`: General tool settings.
- `provider-config.yaml`: API keys for keyed passive sources.

Environment variables control the resolution paths for these configuration files [README.md:116-122]():
- `SUBFINDER_CONFIG`: Overrides the default path for `config.yaml` [pkg/runner/options.go:28]().
- `SUBFINDER_PROVIDER_CONFIG`: Overrides the default path for `provider-config.yaml` [pkg/runner/options.go:29]().

```mermaid
flowchart TD
    subgraph "File System / Config Space"
        EnvConfig["SUBFINDER_CONFIG Env Var"]
        EnvProvider["SUBFINDER_PROVIDER_CONFIG Env Var"]
        DefaultDir["AppConfigDirOrDefault()\npkg/runner/options.go:27"]
        ConfigYaml["config.yaml"]
        ProviderYaml["provider-config.yaml"]
    end

    subgraph "Code Execution Space"
        LoadProv["loadProviderConfig()\npkg/runner/config.go:55"]
        Unmarshal["UnmarshalFrom()\npkg/runner/config.go:40"]
        CreateProv["createProviderConfigYAML()\npkg/runner/config.go:16"]
        AddKeys["Source.AddApiKeys()\npkg/subscraping/types.go:73"]
    end

    EnvConfig --> DefaultDir
    EnvProvider --> DefaultDir
    DefaultDir --> ConfigYaml
    DefaultDir --> ProviderYaml
    
    ProviderYaml --> LoadProv
    LoadProv -->|"YAML Decode"| Unmarshal
    LoadProv -->|"File Not Found"| CreateProv
    CreateProv --> LoadProv
    Unmarshal --> AddKeys

    style LoadProv fill:#fff,stroke:#000,stroke-width:1px
    style Unmarshal fill:#fff,stroke:#000,stroke-width:1px
    style CreateProv fill:#fff,stroke:#000,stroke-width:1px
    style AddKeys fill:#fff,stroke:#000,stroke-width:1px
```

### Provider Configuration Loading & Environment Substitution

When loading `provider-config.yaml`, Subfinder utilizes `fileutil.SubstituteConfigFromEnvVars()` to support environment variable expansion inside the YAML file before parsing [pkg/runner/config.go:55-65](). If `provider-config.yaml` is missing, `createProviderConfigYAML()` automatically generates a template containing all sources requiring API keys (`RequiredKey` or `OptionalKey`) [pkg/runner/config.go:16-38](), [pkg/subscraping/types.go:38-45]().

Sources: [pkg/runner/options.go:26-30](), [pkg/runner/config.go:16-65]()

---

## Option Validation and Preprocessing

Once options are parsed from CLI flags and configuration files, `validateOptions()` executes safety checks and parameter consistency validations [pkg/runner/validate.go:18-61]().

### Validation Rules enforced in `validateOptions()`:
1. **Input Presence**: Ensures at least one input source (`Domain`, `DomainsFile`, or `Stdin`) is provided [pkg/runner/validate.go:21-23]().
2. **Conflicting Log Levels**: Rejects executions where both `Verbose` and `Silent` are enabled [pkg/runner/validate.go:26-28]().
3. **Thread and Timeout Bounds**: Requires `Threads > 0` and `Timeout != 0` [pkg/runner/validate.go:31-37]().
4. **HostIP Consistency**: Enforces that `HostIP` is used strictly alongside `RemoveWildcard` [pkg/runner/validate.go:40-42]().
5. **Non-Negative Limits**: Validates that `MaxResults` and `MaxResponseBodySize` are non-negative [pkg/runner/validate.go:44-52]().
6. **Rate Limit Map Validation**: Ensures all source names specified in the `-rls` (`RateLimits`) flag map to valid registered passive sources in `passive.NameSourceMap` [pkg/runner/validate.go:54-59]().

### Filter Compilation
Post-validation, `Runner.compileFilters()` compiles glob patterns and regular expressions (`Match`, `Filter`, `MatchRegex`, `FilterRegex`) into reusable `regexp.Regexp` objects for high-performance result filtering [pkg/runner/validate.go:65-96]().

Sources: [pkg/runner/validate.go:18-116]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/concurrency_test.go](pkg/runner/concurrency_test.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)
- [pkg/runner/util.go](pkg/runner/util.go)
- [pkg/runner/util_test.go](pkg/runner/util_test.go)
- [pkg/subscraping/sources/shodanct/shodanct.go](pkg/subscraping/sources/shodanct/shodanct.go)

</details>



The Runner System is the core orchestration component of subfinder, responsible for coordinating the entire subdomain enumeration process. It manages the passive agent for discovering subdomains, handles the DNS resolver for validating discoveries, and processes the results according to the user's configuration. This page documents the Runner's architecture, initialization process, and how it performs subdomain enumeration.

Sources: [pkg/runner/runner.go:28-41]()

## Runner Structure and Components

The Runner is composed of several key components that work together to perform subdomain enumeration:

```mermaid
classDiagram
    class Runner {
        -options *Options
        -passiveAgent *passive.Agent
        -resolverClient *resolve.Resolver
        -rateLimit *subscraping.CustomRateLimit
        -newPassiveAgent func() *passive.Agent
        -sharedRateLimiter subscraping.RequestLimiter
        -outputMu *sync.Mutex
        -domainOutput bool
        -matchRegexes []*regexp.Regexp
        -filterRegexes []*regexp.Regexp
        +NewRunner(options *Options) (*Runner, error)
        +RunEnumeration() error
        +RunEnumerationWithCtx(ctx context.Context) error
        +EnumerateMultipleDomainsWithCtx(ctx context.Context, reader io.Reader, writers []io.Writer) error
    }
    
    class Options {
        +Domain []string
        +DomainsFile string
        +RemoveWildcard bool
        +JSON bool
        +Silent bool
        +Sources []string
        +ExcludeSources []string
        +Timeout int
        +Threads int
        +RateLimit int
        +RateLimits RateLimitMap
        ... many more options ...
    }
    
    class Agent {
        -sources []subscraping.Source
        +NewWithProviderConfig(sources []string, excluded []string, all bool, recursive bool, keys map[string][]string) *Agent
        +NewRateLimiter(ctx context.Context, rateLimit int, customRateLimit *subscraping.CustomRateLimit) (subscraping.RequestLimiter, error)
    }
    
    class Resolver {
        +DNSClient *dnsx.DNSX
        +Resolvers []string
        -lookupSlots chan struct{}
        +NewResolutionPoolWithCtx(ctx context.Context, workers int, removeWildcard bool) *ResolutionPool
        +WithConcurrencyLimit(limit int) *Resolver
    }

    Runner "1" *-- "1" Options : contains
    Runner "1" *-- "1" Agent : manages
    Runner "1" *-- "1" Resolver : manages
    Runner "1" *-- "1" CustomRateLimit : uses
```

Sources: [pkg/runner/runner.go:28-41](), [pkg/resolve/client.go:23-28]()

### Key Components

1. **`Runner`**: The central orchestrator struct defined in `pkg/runner/runner.go` that holds configuration options, references to the `passive.Agent`, `resolve.Resolver`, and concurrent worker pool states [pkg/runner/runner.go:28-41]().
2. **`passive.Agent`**: Manages source selection, initialization, rate limiters, and concurrent source execution for passive discovery [pkg/runner/initialize.go:16-39]().
3. **`resolve.Resolver`**: Wraps `dnsx.DNSX` to perform DNS validation and handle wildcard elimination via resolution pools [pkg/resolve/client.go:23-41]().
4. **`CustomRateLimit`**: Tracks and enforces per-source rate limits and durations using thread-safe maps [pkg/runner/runner.go:74-91]().

Sources: [pkg/runner/runner.go:28-41](), [pkg/runner/initialize.go:16-39](), [pkg/resolve/client.go:23-41]()

## Runner Initialization

The Runner is initialized through the `NewRunner` function, which sets up all necessary components, compiles regex filters, loads API keys, and initializes the passive engine and DNS resolver:

```mermaid
flowchart TD
    A["NewRunner(options *Options)"] --> B["runner.compileFilters()"]
    B --> C{"fileutil.FileExists(options.ProviderConfig)?"}
    C -->|"Yes"| D["options.loadProvidersFrom(options.ProviderConfig)"]
    C -->|"No"| E["options.loadProvidersFrom(defaultProviderConfigLocation)"]
    D --> F["runner.initializePassiveEngine(providerKeys)"]
    E --> F
    F --> G["runner.initializeResolver()"]
    G --> H["Initialize custom.RateLimit & RateLimits map"]
    H --> I["Return *Runner, nil"]
```

During initialization, the Runner:
1. Compiles match and filter regular expressions via `runner.compileFilters()` [pkg/runner/runner.go:49-51]().
2. Loads provider configuration credentials from the path specified in options or the default provider configuration location [pkg/runner/runner.go:57-63]().
3. Calls `runner.initializePassiveEngine(providerKeys)` to setup source adapters and environment key overrides [pkg/runner/initialize.go:16-39]().
4. Calls `runner.initializeResolver()` to configure `dnsx.DNSX` with custom or default resolvers [pkg/runner/initialize.go:41-75]().
5. Configures the `subscraping.CustomRateLimit` structure from `options.RateLimits` [pkg/runner/runner.go:74-91]().

Sources: [pkg/runner/runner.go:43-94](), [pkg/runner/initialize.go:16-75]()

## Enumeration Workflow and Worker Pools

The Runner coordinates multi-domain and single-domain enumeration workflows. When input contains multiple domains (via arguments, file, or stdin), `EnumerateMultipleDomainsWithCtx` spawns a worker pool controlled by `options.Threads` [pkg/runner/runner.go:139-213]().

```mermaid
sequenceDiagram
    participant Caller
    participant Runner as Runner.EnumerateMultipleDomainsWithCtx
    participant Limiter as RequestLimiter
    participant WorkerPool as Worker Goroutines (Threads)
    participant PassiveAgent as passive.Agent
    participant OutputWriter as OutputWriter

    Caller->>Runner: EnumerateMultipleDomainsWithCtx(ctx, reader, writers)
    Runner->>Limiter: passiveAgent.NewRateLimiter(ctx, RateLimit, rateLimit)
    Runner->>WorkerPool: Spawn worker goroutines (count = Threads)
    
    loop For each domain scanned from reader
        Runner->>WorkerPool: Send domain to jobs channel
        WorkerPool->>PassiveAgent: EnumerateSingleDomainWithCtx(ctx, domain, writers)
        PassiveAgent-->>WorkerPool: Discovered subdomains
        WorkerPool->>OutputWriter: Format & write results (thread-safe)
    end
    
    WorkerPool-->>Runner: WaitGroup complete
    Runner-->>Caller: Return error status
```

Key aspects of the worker pool architecture:
- **Worker Allocation**: `EnumerateMultipleDomainsWithCtx` creates a worker pool sizing up to `max(1, r.options.Threads)` [pkg/runner/runner.go:145]().
- **Cloned State**: Each worker instantiates a fresh `passive.Agent` via `r.newPassiveAgent()` to isolate mutable execution state per domain [pkg/runner/runner.go:204-206]().
- **Batch Rate Limiter**: A shared batch rate limiter is created via `r.passiveAgent.NewRateLimiter(...)` and passed to all concurrent worker tasks [pkg/runner/runner.go:149-162]().
- **Thread-Safe Output**: Output writes and callbacks are protected by `batch.outputMu` to prevent concurrent write corruption across workers [pkg/runner/runner.go:163-176]().

Sources: [pkg/runner/runner.go:139-213]()

## Configuration Options

The Runner relies heavily on the `Options` struct to control source selection, rate limiting, threading, and output routing.

| Option Field | Type | Description |
|--------------|------|-------------|
| `Domain` | `[]string` | Direct list of target domains to enumerate |
| `DomainsFile` | `string` | Path to a file containing domains (one per line) |
| `Stdin` | `bool` | Read target domains from standard input |
| `Sources` | `[]string` | Specific passive sources to use |
| `ExcludeSources` | `[]string` | Passive sources to exclude |
| `Threads` | `int` | Concurrency level for worker pools and resolution |
| `RateLimit` | `int` | Global maximum requests per second |
| `RateLimits` | `goflags.StringSlice` / Map | Per-source rate limit overrides |
| `ResolverList` | `string` | Path to a custom resolver list file |
| `Resolvers` | `[]string` | List of DNS resolver addresses |
| `RemoveWildcard` | `bool` | Enable active DNS resolution and wildcard elimination |
| `ResultCallback` | `func(*resolve.HostEntry)` | Custom callback executed for every found result |

Sources: [pkg/runner/runner.go:28-41](), [pkg/runner/initialize.go:16-75]()

## Summary

The Runner System acts as the central backbone of subfinder, ensuring robust concurrency, rate-limiting isolation across sources, proper signal propagation via context cancellation, and thread-safe output formatting.

Sources: [pkg/runner/runner.go:28-41](), [pkg/runner/initialize.go:16-75]()

---

# Page: Enumeration Pipeline

# Enumeration Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/runner/enumerate.go](pkg/runner/enumerate.go)
- [pkg/runner/enumerate_test.go](pkg/runner/enumerate_test.go)

</details>



## Purpose and Scope

This document describes the complete enumeration pipeline that processes domains from input through passive discovery, deduplication, optional active resolution, and output formatting. The pipeline is implemented primarily in [pkg/runner/enumerate.go]() and orchestrates the interaction between the passive agent (`passive.Agent`), resolution system (`resolve.ResolutionPool`), and output formatting (`OutputWriter`).

The enumeration pipeline represents the core data flow of subfinder, executing each time a domain is processed.

---

## Pipeline Architecture Overview

The enumeration pipeline consists of sequential stages, with an optional active resolution branch managed by [pkg/runner/enumerate.go]():

```mermaid
flowchart TD
    Input["Input Stage<br/>\"domain string\""]
    WildcardInit["Wildcard Initialization<br/>\"resolve.ResolutionPool.InitWildcards\""]
    PassiveEnum["Passive Discovery<br/>\"passive.Agent.EnumerateSubdomainsWithCtx\""]
    ResultProc["Result Processing<br/>\"goroutine\""]
    Dedup["Deduplication & Filtering<br/>\"uniqueMap, sourceMap\""]
    ActiveCheck{"Active Mode<br/>\"options.RemoveWildcard\"?"}
    ResolutionQueue["Resolution Queue<br/>\"resolutionPool.Tasks\""]
    ResolutionProc["Resolution Processing<br/>\"resolutionPool.Results\""]
    OutputStage["Output Stage<br/>\"OutputWriter\""]
    
    Input --> WildcardInit
    WildcardInit --> PassiveEnum
    PassiveEnum --> ResultProc
    ResultProc --> Dedup
    Dedup --> ActiveCheck
    ActiveCheck -->|"Yes"| ResolutionQueue
    ActiveCheck -->|"No"| OutputStage
    ResolutionQueue --> ResolutionProc
    ResolutionProc --> OutputStage
```

**Sources:** [pkg/runner/enumerate.go:38-189]()

---

## Initialization Stage

When `EnumerateSingleDomainWithCtx` is invoked with a domain, the pipeline performs initial setup:

### Wildcard Pool Creation

If the `RemoveWildcard` option is enabled (via `-nW` or `-active` flags), the pipeline creates a resolution pool and initializes wildcard detection for the target domain via [pkg/runner/enumerate.go:44-52]():

```mermaid
graph LR
    Check{"\"options.RemoveWildcard\"?"}
    CreatePool["\"resolverClient.NewResolutionPoolWithCtx\"<br/>(ctx, threads, removeWildcard)"]
    InitWild["\"resolutionPool.InitWildcards\"<br/>(domain)"]
    Continue["Continue Pipeline"]
    
    Check -->|"true"| CreatePool
    Check -->|"false"| Continue
    CreatePool --> InitWild
    InitWild --> Continue
```

The resolution pool is configured with the thread count (`options.Threads`, default 10) and wildcard removal flag. The `InitWildcards` method probes the domain to identify wildcard patterns before enumeration begins.

**Sources:** [pkg/runner/enumerate.go:44-52]()

---

## Passive Discovery Phase

The passive discovery phase queries external sources to collect subdomains without directly probing the target infrastructure:

### Passive Agent Invocation

The pipeline invokes `passiveAgent.EnumerateSubdomainsWithCtx` [pkg/runner/enumerate.go:56]() with the following parameters:

| Parameter | Type | Description | Source |
|-----------|------|-------------|--------|
| `ctx` | `context.Context` | Cancellation context | Function argument |
| `domain` | `string` | Target domain | Function argument |
| `proxy` | `string` | HTTP proxy URL | `options.Proxy` |
| `rateLimit` | `int` | Global rate limit | `options.RateLimit` |
| `timeout` | `int` | Source timeout | `options.Timeout` |
| `maxEnumerationTime` | `time.Duration` | Maximum enumeration time | `options.MaxEnumerationTime` |
| `customRateLimit` | Custom rate limiter | Per-source rate limits | `r.rateLimit` |

The passive agent returns a **channel** (`chan subscraping.Result`) that emits results asynchronously as sources complete their queries.

**Sources:** [pkg/runner/enumerate.go:56]()

### Result Channel Structure

Each result emitted on the `passiveResults` channel is a `subscraping.Result` struct:

```mermaid
classDiagram
    class Result {
        +ResultType Type
        +string Value
        +string Source
        +error Error
    }
    class ResultType {
        <<enumeration>>
        Subdomain
        Error
    }
    Result --> ResultType
```

The `Type` field distinguishes between successful subdomain discoveries (`subscraping.Subdomain`) and errors (`subscraping.Error`).

**Sources:** [pkg/runner/enumerate.go:66-131]()

---

## Result Processing and Deduplication

A dedicated goroutine processes results from the passive discovery phase, performing filtering, deduplication, and source tracking [pkg/runner/enumerate.go:66-138]():

```mermaid
flowchart TD
    Channel["passiveResults<br/>\"chan subscraping.Result\""]
    TypeSwitch{"result.Type"}
    ErrorLog["Log Warning<br/>\"gologger.Warning\""]
    SubdomainProc["Subdomain Processing"]
    Sanitize["Sanitize Subdomain<br/>\"replacer.Replace\""]
    SuffixCheck{"Suffix Matches<br/>\".domain\"?"}
    FilterMatch["\"r.filterAndMatchSubdomain\"<br/>Apply -m, -f flags"]
    CheckUnique{"Already in<br/>\"uniqueMap\"?"}
    AddSource["Add to \"sourceMap\""]
    SkipCount["Increment \"skippedCounts\""]
    AddUnique["Add to \"uniqueMap\""]
    SendResolve{"\"RemoveWildcard\"?"}
    ToResolution["Send to \"resolutionPool.Tasks\""]
    Continue["Continue"]
    
    Channel --> TypeSwitch
    TypeSwitch -->|"Error"| ErrorLog
    TypeSwitch -->|"Subdomain"| SubdomainProc
    SubdomainProc --> Sanitize
    Sanitize --> SuffixCheck
    SuffixCheck -->|"No"| SkipCount
    SuffixCheck -->|"Yes"| FilterMatch
    FilterMatch -->|"Pass"| CheckUnique
    FilterMatch -->|"Fail"| Continue
    CheckUnique -->|"Yes"| AddSource
    CheckUnique -->|"No"| AddUnique
    AddSource --> SkipCount
    AddUnique --> SendResolve
    SendResolve -->|"Yes"| ToResolution
    SendResolve -->|"No"| Continue
```

**Sources:** [pkg/runner/enumerate.go:66-138]()

### Key Data Structures

The result processing goroutine maintains three critical data structures:

| Data Structure | Type | Purpose | Line Reference |
|----------------|------|---------|----------------|
| `uniqueMap` | `map[string]resolve.HostEntry` | Deduplicates subdomains across all sources | [pkg/runner/enumerate.go:61]() |
| `sourceMap` | `map[string]map[string]struct{}` | Tracks which sources discovered each subdomain | [pkg/runner/enumerate.go:63]() |
| `skippedCounts` | `map[string]int` | Counts duplicates and invalid results per source | [pkg/runner/enumerate.go:64]() |

### Subdomain Sanitization

Before validation, each subdomain is sanitized using a string replacer [pkg/runner/enumerate.go:24-31]() that removes common prefixes and protocols:

```mermaid
graph LR
    Raw["Raw Subdomain<br/>\"https://*.example.com\""]
    Replace["\"replacer.Replace\"<br/>Remove: /, •., •, *., http://, https://"]
    Clean["Sanitized Subdomain<br/>\"example.com\""]
    
    Raw --> Replace --> Clean
```

The replacer is defined as a global variable and removes:
- Forward slashes (`/`)
- Bullet points with dots (`•.`, `•`)
- Wildcard prefixes (`*.`)
- HTTP/HTTPS protocols

**Sources:** [pkg/runner/enumerate.go:24-31](), [pkg/runner/enumerate.go:76-77]()

### Filtering and Matching

The `filterAndMatchSubdomain` method applies user-specified filters and matchers:

```mermaid
flowchart TD
    Input["Subdomain"]
    CheckFilter{"filterRegexes<br/>configured?"}
    ApplyFilter["Apply filters<br/>-f flag"]
    FilterMatch{"Matches<br/>filter?"}
    RejectFilter["Return false"]
    CheckMatcher{"matchRegexes<br/>configured?"}
    ApplyMatcher["Apply matchers<br/>-m flag"]
    MatcherMatch{"Matches<br/>matcher?"}
    RejectMatcher["Return false"]
    Accept["Return true"]
    
    Input --> CheckFilter
    CheckFilter -->|"Yes"| ApplyFilter
    CheckFilter -->|"No"| CheckMatcher
    ApplyFilter --> FilterMatch
    FilterMatch -->|"Yes"| RejectFilter
    FilterMatch -->|"No"| CheckMatcher
    CheckMatcher -->|"Yes"| ApplyMatcher
    CheckMatcher -->|"No"| Accept
    ApplyMatcher --> MatcherMatch
    MatcherMatch -->|"Yes"| Accept
    MatcherMatch -->|"No"| RejectMatcher
```

- **Filters** (`-f` flag): Regexes that **reject** matching subdomains
- **Matchers** (`-m` flag): Regexes that **accept** matching subdomains; if configured, only matches are accepted

**Sources:** [pkg/runner/enumerate_test.go:10-145]()

---

## Active Resolution Phase

When `RemoveWildcard` is enabled, subdomains are validated through DNS resolution and wildcard elimination:

### Resolution Pool Architecture

```mermaid
graph TB
    subgraph "Result Processing Goroutine"
        ValidSubdomain["Valid Subdomain<br/>\"uniqueMap\" entry"]
        ToTasks["Send to \"resolutionPool.Tasks\""]
    end
    
    subgraph "resolve.ResolutionPool"
        Tasks["Tasks Channel<br/>\"chan resolve.HostEntry\""]
        Workers["Worker Goroutines<br/>\"options.Threads\""]
        DNSResolve["DNS Resolution<br/>A/AAAA Queries"]
        WildcardCheck["Wildcard Detection<br/>Compare to patterns"]
        Results["Results Channel<br/>\"chan resolve.Result\""]
    end
    
    subgraph "Main Goroutine"
        FromResults["Receive from \"resolutionPool.Results\""]
        FoundResults["\"foundResults\" Map<br/>\"map[string]resolve.Result\""]
    end
    
    ValidSubdomain --> ToTasks
    ToTasks --> Tasks
    Tasks --> Workers
    Workers --> DNSResolve
    DNSResolve --> WildcardCheck
    WildcardCheck --> Results
    Results --> FromResults
    FromResults --> FoundResults
```

**Sources:** [pkg/runner/enumerate.go:123-159]()

### Resolution Result Processing

The main goroutine blocks on the `resolutionPool.Results` channel after passive discovery completes [pkg/runner/enumerate.go:145-159]():

```mermaid
flowchart TD
    ResultsChannel["\"resolutionPool.Results\"<br/>Channel"]
    TypeSwitch{"result.Type"}
    ErrorType["resolve.Error"]
    SubdomainType["resolve.Subdomain"]
    LogError["Log Warning<br/>\"Could not resolve host\""]
    CheckFound{"Already in<br/>\"foundResults\"?"}
    AddFound["Add to \"foundResults\""]
    Callback{"\"ResultCallback\"<br/>configured?"}
    InvokeCallback["Invoke callback<br/>with HostEntry"]
    Continue["Continue"]
    
    ResultsChannel --> TypeSwitch
    TypeSwitch --> ErrorType
    TypeSwitch --> SubdomainType
    ErrorType --> LogError
    SubdomainType --> CheckFound
    CheckFound -->|"No"| AddFound
    CheckFound -->|"Yes"| Continue
    AddFound --> Callback
    Callback -->|"Yes"| InvokeCallback
    Callback -->|"No"| Continue
```

The `foundResults` map stores only subdomains that:
1. Successfully resolved via DNS
2. Did not match wildcard patterns

**Sources:** [pkg/runner/enumerate.go:142-159]()

### Channel Coordination

The resolution phase uses careful channel management to avoid deadlocks:

```mermaid
sequenceDiagram
    participant Main as Main Goroutine
    participant Proc as Processing Goroutine
    participant Pool as resolve.ResolutionPool
    
    Main->>Pool: Create resolutionPool
    Main->>Proc: Start goroutine
    Main->>Pool: Start blocking read on Results
    
    loop For each passive result
        Proc->>Proc: Process and deduplicate
        Proc->>Pool: Send to Tasks channel
    end
    
    Proc->>Pool: Close Tasks channel
    Proc->>Main: Signal Done (wg.Done)
    
    Pool->>Pool: Workers drain Tasks
    Pool->>Pool: Close Results channel
    
    Main->>Main: Drain Results channel
    Main->>Main: Continue to output
```

The processing goroutine closes the `Tasks` channel after all passive results are processed [pkg/runner/enumerate.go:134](), signaling workers to complete. Workers automatically close the `Results` channel when all tasks are done, allowing the main goroutine to exit the reading loop.

**Sources:** [pkg/runner/enumerate.go:121-137]()

---

## Output Formatting Stage

After all results are collected (either in `uniqueMap` for passive mode or `foundResults` for active mode), the pipeline writes output using `NewOutputWriter` [pkg/runner/enumerate.go:180]():

```mermaid
flowchart TD
    CreateWriter["\"NewOutputWriter\"<br/>(options.JSON)"]
    CheckHostIP{"\"options.HostIP\"?"}
    WriteHostIP["WriteHostIP<br/>(foundResults)"]
    CheckWildcard{"\"options.RemoveWildcard\"?"}
    WriteNoWildcard["WriteHostNoWildcard<br/>(foundResults)"]
    CheckSources{"\"options.CaptureSources\"?"}
    WriteSources["WriteSourceHost<br/>(sourceMap)"]
    WriteHost["WriteHost<br/>(uniqueMap)"]
    
    CreateWriter --> CheckHostIP
    CheckHostIP -->|"Yes"| WriteHostIP
    CheckHostIP -->|"No"| CheckWildcard
    CheckWildcard -->|"Yes"| WriteNoWildcard
    CheckWildcard -->|"No"| CheckSources
    CheckSources -->|"Yes"| WriteSources
    CheckSources -->|"No"| WriteHost
```

**Sources:** [pkg/runner/enumerate.go:180]()

### Output Writer Methods

The `OutputWriter` provides methods corresponding to different output modes:

| Method | Condition | Data Source | Description |
|--------|-----------|-------------|-------------|
| `WriteHostIP` | `options.HostIP == true` | `foundResults` | Includes resolved IP addresses (requires active mode) |
| `WriteHostNoWildcard` | `options.RemoveWildcard == true` | `foundResults` | Outputs only validated subdomains after wildcard removal |
| `WriteSourceHost` | `options.CaptureSources == true` | `sourceMap` | Includes source information for each subdomain (JSON only) |
| `WriteHost` | Default | `uniqueMap` | Basic subdomain list |

**Sources:** [pkg/runner/enumerate.go:180]()

---

## Pipeline Coordination and Synchronization

The enumeration pipeline uses goroutines and channels to achieve concurrent processing while maintaining data integrity:

```mermaid
graph TB
    subgraph "Main Goroutine Timeline"
        M1["Create resolutionPool<br/>\"if RemoveWildcard\""]
        M2["Start passive enumeration<br/>\"passiveAgent.EnumerateSubdomainsWithCtx\""]
        M3["Start processing goroutine<br/>\"wg.Add(1)\""]
        M4["Block on resolutionPool.Results<br/>\"if RemoveWildcard\""]
        M5["Wait for processing goroutine<br/>\"wg.Wait()\""]
        M6["Write output"]
        M7["Log statistics"]
    end
    
    subgraph "Processing Goroutine"
        P1["Range over passiveResults"]
        P2["Filter and deduplicate"]
        P3["Send to resolutionPool.Tasks<br/>\"if RemoveWildcard\""]
        P4["Close Tasks channel<br/>\"if RemoveWildcard\""]
        P5["Signal completion<br/>\"wg.Done()\""]
    end
    
    subgraph "passive.Agent"
        A1["Query sources in parallel"]
        A2["Send results to channel"]
        A3["Close passiveResults"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    
    A1 --> A2
    A2 --> A3
    
    M2 -.->|"Returns channel"| P1
    A3 -.->|"Closes channel"| P1
    P3 -.->|"Sends entries"| M4
    P5 -.->|"wg.Done"| M5
```

**Sources:** [pkg/runner/enumerate.go:38-161]()

### WaitGroup Usage

A single `sync.WaitGroup` coordinates the processing goroutine with the main goroutine:

1. Main goroutine calls `wg.Add(1)` before starting the processing goroutine [pkg/runner/enumerate.go:59]()
2. Processing goroutine calls `wg.Done()` after processing finishes [pkg/runner/enumerate.go:137]()
3. Main goroutine calls `wg.Wait()` after handling resolution results [pkg/runner/enumerate.go:161]()

**Sources:** [pkg/runner/enumerate.go:58-161]()

---

## Pipeline Entry Points

The enumeration pipeline provides two entry points for invocation:

### EnumerateSingleDomain

```mermaid
graph LR
    Entry["EnumerateSingleDomain<br/>(domain, writers)"]
    CreateCtx["context.Background"]
    Delegate["EnumerateSingleDomainWithCtx<br/>(ctx, domain, writers)"]
    
    Entry --> CreateCtx
    CreateCtx --> Delegate
```

A convenience wrapper that creates an empty context and delegates to the full implementation [pkg/runner/enumerate.go:33-36]().

**Sources:** [pkg/runner/enumerate.go:33-36]()

### EnumerateSingleDomainWithCtx

The full implementation [pkg/runner/enumerate.go:38-195]() that accepts a cancellation context, allowing callers to cancel enumeration mid-flight.

**Sources:** [pkg/runner/enumerate.go:38-195]()

---

## Return Value

The pipeline returns source mapping and error information:

```mermaid
classDiagram
    class Return {
        +map~string,map~string,struct{}~~ sourceMap
        +error err
    }
```

1. **`sourceMap`**: `map[string]map[string]struct{}` - Maps each subdomain to the set of sources that discovered it.
2. **`error`**: Error from output writing operations; otherwise `nil`.

**Sources:** [pkg/runner/enumerate.go:38-39]()

---

# Page: Passive Subdomain Enumeration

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

# Page: Passive Agent

# Passive Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/passive/custom_sources_test.go](pkg/passive/custom_sources_test.go)
- [pkg/passive/drain_test.go](pkg/passive/drain_test.go)
- [pkg/passive/limiter.go](pkg/passive/limiter.go)
- [pkg/passive/limiter_test.go](pkg/passive/limiter_test.go)
- [pkg/passive/passive.go](pkg/passive/passive.go)
- [pkg/passive/ratelimit_test.go](pkg/passive/ratelimit_test.go)
- [pkg/passive/sources.go](pkg/passive/sources.go)
- [pkg/subscraping/sources/urlscan/urlscan.go](pkg/subscraping/sources/urlscan/urlscan.go)

</details>



The Passive Agent is the core component in SubFinder responsible for managing and coordinating multiple sources for passive subdomain enumeration. It abstracts the complexity of interacting with dozens of external services, handles parallel execution of queries, and implements rate limiting to ensure responsible use of these services.

Sources: [pkg/passive/sources.go:150-155](), [pkg/passive/passive.go:58-135]()

## Architecture Overview

The Passive Agent wraps the `subscraping` package to provide a unified interface for subdomain discovery. It maintains a collection of source implementations (`[]subscraping.Source`) and orchestrates their execution to find subdomains for a given target domain.

```mermaid
graph TD
    subgraph "Natural Language Space: Passive Subsystem"
        AgentSystem["Passive Agent Manager"]
        SourceCollection["External Source Engines"]
        RateControl["Rate Limit System"]
    end

    subgraph "Code Entity Space: pkg/passive"
        AgentStruct["Agent struct\n(pkg/passive/sources.go:153)"] --> |contains| SourcesList["sources []subscraping.Source\n(pkg/passive/sources.go:154)"]
        AgentStruct --> |invokes| EnumMethod["EnumerateSubdomainsWithCtx()\n(pkg/passive/passive.go:63)"]
        EnumMethod --> |builds| LimiterBuilder["buildMultiRateLimiter()\n(pkg/passive/passive.go:137)"]
        EnumMethod --> |allocates| SessionObj["subscraping.NewSession()\n(pkg/subscraping/session.go)"]
    end

    AgentSystem ==> AgentStruct
    SourceCollection ==> SourcesList
    RateControl ==> LimiterBuilder
```
Sources: [pkg/passive/sources.go:150-155](), [pkg/passive/passive.go:63-137]()

## Agent Structure and Initialization

The Passive Agent is represented by the `Agent` struct defined in `pkg/passive/sources.go`. It is initialized via `New()` or `NewWithProviderConfig()` which handles filtering against enabled defaults, custom source names, exclusion lists, and recursive support flags.

```mermaid
classDiagram
    class Agent {
        -sources []subscraping.Source
        +EnumerateSubdomains(domain string, proxy string, rateLimit int, timeout int, maxEnumTime time.Duration, options ...EnumerateOption) chan subscraping.Result
        +EnumerateSubdomainsWithCtx(ctx context.Context, domain string, proxy string, rateLimit int, timeout int, maxEnumTime time.Duration, options ...EnumerateOption) chan subscraping.Result
        +NewRateLimiter(ctx context.Context, globalRateLimit int, custom *subscraping.CustomRateLimit) (*RateLimiter, error)
        +GetStatistics() map[string]subscraping.Statistics
    }

    class NewFunction {
        <<function>>
        +New(sourceNames []string, excludedSourceNames []string, useAllSources bool, useSourcesSupportingRecurse bool) *Agent
    }

    NewFunction --> Agent : "instantiates"
```
Sources: [pkg/passive/sources.go:150-173]()

## Source Selection and Filtering

Source selection follows a strict hierarchy controlled by CLI flags and internal logic in `pkg/passive/sources.go`.

```mermaid
flowchart TD
    Start["New() Called"] --> CheckAll["useAllSources == true?"]
    CheckAll -->|Yes| LoadAll["Load all AllSources\n(pkg/passive/sources.go:71)"]
    CheckAll -->|No| CheckNames["len(sourceNames) > 0?"]
    
    CheckNames -->|Yes| LoadNamed["Select named sources from NameSourceMap\n(pkg/passive/sources.go:138)"]
    CheckNames -->|No| LoadDefault["Select sources where IsDefault() == true"]
    
    LoadAll --> FilterExcl["Apply excludedSourceNames filtering"]
    LoadNamed --> FilterExcl
    LoadDefault --> FilterExcl
    
    FilterExcl --> CheckRecurse["useSourcesSupportingRecurse == true?"]
    CheckRecurse -->|Yes| FilterRecurse["Keep only HasRecursiveSupport() == true"]
    CheckRecurse -->|No| FinalSet["Final agent.sources slice"]
    FilterRecurse --> FinalSet
```
Sources: [pkg/passive/sources.go:71-173]()

## Subdomain Enumeration Process

The core execution flow is driven by `EnumerateSubdomainsWithCtx()`, which spawns parallel goroutines for each source, coordinates context cancellation/timeouts, and drains channels to prevent goroutine leaks.

```mermaid
sequenceDiagram
    participant Caller
    participant Agent as "Agent\n(pkg/passive/passive.go:63)"
    participant MultiLimiter as "MultiLimiter\n(ratelimit.MultiLimiter)"
    participant Session as "Session\n(subscraping.Session)"
    participant Source as "Source.Run()\n(subscraping.Source)"

    Caller->>Agent: EnumerateSubdomainsWithCtx(ctx, domain, ...)
    Agent->>Agent: buildMultiRateLimiter()
    Agent->>Session: subscraping.NewSession(domain, proxy, multiRateLimiter, timeout)
    Agent->>Agent: context.WithTimeout(ctx, maxEnumTime)

    loop Parallel Source Execution
        Agent->>Source: Run(ctxWithValue, domain, session)
        loop Source Activity
            Source->>MultiLimiter: Take(sourceName)
            MultiLimiter-->>Source: Token Granted
            Source->>Source: HTTP Request & Extractor.Extract()
            Source-->>Agent: chan subscraping.Result
        end
    end

    Agent->>Caller: Stream subscraping.Result
    Agent->>Session: Close() / CloseIdleConnections()
```
Sources: [pkg/passive/passive.go:63-135]()

## Rate Limiting Management

Rate limiting is managed through `buildMultiRateLimiter()` and `resolveSourceRateLimit()`, supporting global limits (`-rl`), per-source custom limits, and custom durations (`-rls`).

```mermaid
graph TD
    subgraph "Rate Limit Configuration"
        GlobalRL["Global Rate Limit (-rl)\n(passive.go:172)"] --> ResolveFn["resolveSourceRateLimit()\n(passive.go:172)"]
        CustomRL["CustomRateLimit Map\n(-rls per-source limits)"] --> ResolveFn
    end

    subgraph "Limiter Construction"
        ResolveFn --> CheckCustom{{"Per-source limit exists?"}}
        CheckCustom -->|Yes| ApplyCustom["Use custom rate & duration"]
        CheckCustom -->|No| ApplyGlobal["Fall back to global limit"]
        ApplyCustom --> MultiLimiter["ratelimit.MultiLimiter\n(pkg/passive/passive.go:137)"]
        ApplyGlobal --> MultiLimiter
    end
```
Sources: [pkg/passive/passive.go:137-198]()

## Available Sources

Subfinder integrates over 50 passive source engines (54 default sources defined in `newSources()`), spanning certificate transparency logs, search engines, web archives, DNS query services, and threat intelligence feeds.

Sources: [pkg/passive/sources.go:73-133]()

## Statistics and Monitoring

Each source instance tracks its performance metrics via `subscraping.Statistics`, which captures requests made, errors encountered, results returned, execution duration, and whether the source was skipped (e.g., due to missing API keys).

Sources: [pkg/subscraping/sources/urlscan/urlscan.go:45-78](), [pkg/subscraping/agent.go:10-25]()

## Integration with Runner

The Runner component initializes the `Agent` via `New()` or `NewWithProviderConfig()`, passing user-selected options such as source filters, exclusion lists, and API keys. The results streamed from the Agent are then fed into the active resolution and filtering pipeline.

Sources: [pkg/passive/sources.go:157-173]()

## Key Features and Capabilities

1. **Parallel Source Execution**: Concurrently invokes all configured `subscraping.Source` implementations.
2. **Context and Timeout Management**: Supports fine-grained per-enumeration timeouts (`maxEnumTime`) and channel draining to prevent goroutine leaks on cancellation.
3. **Flexible Filtering**: Granular source selection supporting default-only, all sources, named overrides, exclusions, and recursive capabilities.
4. **Advanced Rate Limiting**: Multi-tiered rate limiter (`MultiLimiter` / `RateLimiter`) with per-source frequency and duration adjustments.

Sources: [pkg/passive/passive.go:58-135](), [pkg/passive/sources.go:150-173](), [pkg/passive/limiter.go:18-76]()

---

# Page: Source Interface

# Source Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/subscraping/doc.go](pkg/subscraping/doc.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



This page defines the `subscraping.Source` interface contract, which governs how passive subdomain enumeration sources are implemented, registered, and executed within subfinder.

## Interface Definition

The `subscraping.Source` interface is defined in `pkg/subscraping/types.go` and specifies the required contract for all passive sources.

```mermaid
classDiagram
    class Source {
        <<interface>>
        +Run(context.Context, string, *Session) chan Result
        +Name() string
        +IsDefault() bool
        +HasRecursiveSupport() bool
        +KeyRequirement() KeyRequirement
        +NeedsKey() bool
        +AddApiKeys([]string)
        +Statistics() Statistics
    }

    class Session {
        +Extractor SubdomainExtractor
        +Client *http.Client
        +MultiRateLimiter *ratelimit.MultiLimiter
        +RequestLimiter RequestLimiter
        +Timeout int
        +MaxResults int
        +MaxResponseBodySize int64
    }

    class Result {
        +Type ResultType
        +Source string
        +Value string
        +Error error
    }

    class Statistics {
        +TimeTaken time.Duration
        +Requests int
        +Errors int
        +Results int
        +Skipped bool
    }

    class KeyRequirement {
        <<enumeration>>
        NoKey
        OptionalKey
        RequiredKey
    }

    Source --> Session : "receives"
    Source --> Result : "produces via channel"
    Source --> Statistics : "returns"
    Source --> KeyRequirement : "defines"
```

**Figure 3.2.1: Source Interface Type Relationships**

Sources: [pkg/subscraping/types.go:30-77](), [pkg/subscraping/types.go:89-113](), [pkg/subscraping/types.go:115-121]()

### Method Specifications

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Run` | `Run(context.Context, string, *Session) <-chan Result` | Executes source-specific enumeration logic. Returns a read-only channel that emits `Result` structs. Must be non-blocking (runs in goroutine). |
| `Name` | `Name() string` | Returns lowercase source identifier (e.g., `"crtsh"`, `"github"`). Used in configuration, logging, and result attribution. |
| `IsDefault` | `IsDefault() bool` | Returns `true` if source should run by default when no `-s` flag is specified. |
| `HasRecursiveSupport` | `HasRecursiveSupport() bool` | Returns `true` if source accepts subdomains (e.g., `api.example.com`) not just root domains (`example.com`). |
| `KeyRequirement` | `KeyRequirement() KeyRequirement` | Returns the granular API key requirement level (`NoKey`, `OptionalKey`, or `RequiredKey`). |
| `NeedsKey` | `NeedsKey() bool` | Returns `true` if the source requires an API key. **Deprecated**: Use `KeyRequirement()` instead for granular control. |
| `AddApiKeys` | `AddApiKeys([]string)` | Injects API keys into source. Called during initialization if keys are found in `provider-config.yaml` or environment variables. |
| `Statistics` | `Statistics() Statistics` | Returns execution metrics: time taken, request count, error count, result count, and whether source was skipped. |

Sources: [pkg/subscraping/types.go:30-77]()

## Standard Source Implementation Pattern

All source implementations follow a common asynchronous pattern inside their `Run` method.

```mermaid
sequenceDiagram
    participant PA as "passive.Agent"
    participant S as "Source.Run()"
    participant G as "Goroutine"
    participant Ext as "External API"
    
    PA->>S: Run(ctx, domain, session)
    S->>S: results = make(chan Result)
    S->>G: go func() { ... }
    S-->>PA: return results channel
    
    Note over G: Goroutine executes async
    
    G->>G: startTime = time.Now()
    G->>G: Check KeyRequirement()
    
    alt Keys available or not required
        G->>Ext: HTTP request via session.Client
        Ext-->>G: API response
        G->>G: Parse response & extract subdomains
        
        loop For each subdomain found
            G->>PA: results <- Result{Type: Subdomain, Value: subdomain}
            G->>G: s.results++
        end
    else Missing required keys
        G->>G: s.skipped = true
    else Error occurs
        G->>PA: results <- Result{Type: Error, Error: err}
        G->>G: s.errors++
    end
    
    G->>G: s.timeTaken = time.Since(startTime)
    G->>PA: close(results)
```

**Figure 3.2.2: Source Execution Flow**

Sources: [pkg/subscraping/types.go:48-77]()

### Implementation Requirements

Every source implementation must:

1. **Create a result channel**: `results := make(chan subscraping.Result)`
2. **Spawn a goroutine**: Execute enumeration logic asynchronously to avoid blocking the caller.
3. **Defer cleanup and stats**: Record time elapsed using `time.Since(startTime)` and close the result channel.
4. **Check key requirements**: Verify configuration state using `KeyRequirement()` or `NeedsKey()`.
5. **Use the provided session**: Access `session.Client` for HTTP requests and `session.Extractor` for parsing.
6. **Emit results and errors**: Send `subscraping.Result` elements over the channel.
7. **Track statistics**: Increment `Results`, `Errors`, and `Requests` counters.

Sources: [pkg/subscraping/types.go:30-77]()

## Statistics Reporting

The `subscraping.Statistics` struct tracks execution metrics for each source during an enumeration run [pkg/subscraping/types.go:30-36]():

```go
type Statistics struct {
	TimeTaken time.Duration
	Requests  int
	Errors    int
	Results   int
	Skipped   bool
}
```

- `TimeTaken`: Duration of the source's execution.
- `Requests`: Total HTTP requests made by the source.
- `Errors`: Number of errors encountered.
- `Results`: Number of valid subdomains successfully extracted.
- `Skipped`: Boolean indicator set when a source is bypassed (e.g., due to missing required API keys).

Sources: [pkg/subscraping/types.go:30-36]()

## API Key Requirements and Configuration

Sources classify their authentication needs using the `KeyRequirement` type [pkg/subscraping/types.go:38-45]():

```go
const (
	NoKey KeyRequirement = iota
	OptionalKey
	RequiredKey
)
```

During initialization in `runner.UnmarshalFrom()`, the runner evaluates each source's requirement level against loaded keys from `provider-config.yaml` [pkg/runner/config.go:28-53]():

```mermaid
flowchart TD
    Start["runner.UnmarshalFrom()"] --> Loop["For each source in passive.AllSources"]
    Loop --> CheckReq["source.KeyRequirement()"]
    CheckReq -->|RequiredKey or OptionalKey| LoadConfig["Load keys from provider-config.yaml"]
    CheckReq -->|NoKey| SkipKeys["No keys needed"]
    LoadConfig --> HasKeys{"len(apiKeys) > 0?"}
    HasKeys -->|Yes| AddKeys["source.AddApiKeys(apiKeys)"]
    HasKeys -->|No| Next["Proceed"]
```

**Figure 3.2.3: API Key Injection Flow**

Sources: [pkg/runner/config.go:28-53](), [pkg/subscraping/types.go:38-45]()

---

# Page: Source Implementations

# Source Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/sources/alienvault/alienvault.go](pkg/subscraping/sources/alienvault/alienvault.go)
- [pkg/subscraping/sources/anubis/anubis.go](pkg/subscraping/sources/anubis/anubis.go)
- [pkg/subscraping/sources/bevigil/bevigil.go](pkg/subscraping/sources/bevigil/bevigil.go)
- [pkg/subscraping/sources/bufferover/bufferover.go](pkg/subscraping/sources/bufferover/bufferover.go)
- [pkg/subscraping/sources/builtwith/builtwith.go](pkg/subscraping/sources/builtwith/builtwith.go)
- [pkg/subscraping/sources/c99/c99.go](pkg/subscraping/sources/c99/c99.go)
- [pkg/subscraping/sources/chaos/chaos.go](pkg/subscraping/sources/chaos/chaos.go)
- [pkg/subscraping/sources/chinaz/chinaz.go](pkg/subscraping/sources/chinaz/chinaz.go)
- [pkg/subscraping/sources/digitalyama/digitalyama.go](pkg/subscraping/sources/digitalyama/digitalyama.go)
- [pkg/subscraping/sources/driftnet/driftnet.go](pkg/subscraping/sources/driftnet/driftnet.go)
- [pkg/subscraping/sources/hackertarget/hackertarget.go](pkg/subscraping/sources/hackertarget/hackertarget.go)
- [pkg/subscraping/sources/intelx/intelx.go](pkg/subscraping/sources/intelx/intelx.go)
- [pkg/subscraping/sources/leakix/leakix.go](pkg/subscraping/sources/leakix/leakix.go)
- [pkg/subscraping/sources/merklemap/merklemap.go](pkg/subscraping/sources/merklemap/merklemap.go)
- [pkg/subscraping/sources/netlas/netlas.go](pkg/subscraping/sources/netlas/netlas.go)
- [pkg/subscraping/sources/onyphe/onyphe.go](pkg/subscraping/sources/onyphe/onyphe.go)
- [pkg/subscraping/sources/quake/quake.go](pkg/subscraping/sources/quake/quake.go)
- [pkg/subscraping/sources/rapiddns/rapiddns.go](pkg/subscraping/sources/rapiddns/rapiddns.go)
- [pkg/subscraping/sources/reconeer/reconeer.go](pkg/subscraping/sources/reconeer/reconeer.go)
- [pkg/subscraping/sources/redhuntlabs/redhuntlabs.go](pkg/subscraping/sources/redhuntlabs/redhuntlabs.go)
- [pkg/subscraping/sources/response_body_test.go](pkg/subscraping/sources/response_body_test.go)
- [pkg/subscraping/sources/rsecloud/rsecloud.go](pkg/subscraping/sources/rsecloud/rsecloud.go)
- [pkg/subscraping/sources/securitytrails/securitytrails.go](pkg/subscraping/sources/securitytrails/securitytrails.go)
- [pkg/subscraping/sources/shodan/shodan.go](pkg/subscraping/sources/shodan/shodan.go)
- [pkg/subscraping/sources/threatminer/threatminer.go](pkg/subscraping/sources/threatminer/threatminer.go)

</details>



This page provides a high-level overview of the 46+ source implementations in SubFinder that power its passive subdomain enumeration capabilities. Each source integrates with a third-party intelligence service, search engine, certificate log, or code repository, implementing the `subscraping.Source` interface contract. 

Because this is a parent overview page, detailed deep-dives into specific subsystems are delegated to dedicated child pages:
- For GitHub and GitLab code-search API mechanics, see [GitHub Source](#3.3.1).
- For Certificate Transparency log analysis and SQL/HTTP parsing, see [Certificate Transparency Sources](#3.3.2).
- For web archive indexing and decoding helpers, see [Web Archive and Crawl Sources](#3.3.3).

---

## Overview of Source Implementations

SubFinder incorporates over 46 individual source packages located under `pkg/subscraping/sources/`. Each package defines a concrete `Source` struct managing its own execution state, API keys, error counters, and statistics tracking [pkg/subscraping/sources/securitytrails/securitytrails.go:31-35](), [pkg/subscraping/sources/merklemap/merklemap.go:21-25](), [pkg/subscraping/sources/driftnet/driftnet.go:27-31]().

```mermaid
graph TD
    subgraph "Natural Language: Passive Sources"
        A["SecurityTrails Source"] --> B["Source Interface"]
        C["Merklemap Source"] --> B
        D["Driftnet Source"] --> B
    end
    subgraph "Code Entity Space: pkg/subscraping/sources/"
        B --> E["subscraping.Source interface<br/>Run(ctx, domain, session)<br/>Name()<br/>IsDefault()<br/>HasRecursiveSupport()<br/>NeedsKey()<br/>AddApiKeys()<br/>Statistics()"]
        A --> F["securitytrails.Source struct<br/>pkg/subscraping/sources/securitytrails/securitytrails.go:31-35"]
        C --> G["merklemap.Source struct<br/>pkg/subscraping/sources/merklemap/merklemap.go:21-25"]
        D --> H["driftnet.Source struct<br/>pkg/subscraping/sources/driftnet/driftnet.go:27-31"]
    end
```
Sources: [pkg/subscraping/sources/securitytrails/securitytrails.go:31-35](), [pkg/subscraping/sources/merklemap/merklemap.go:21-25](), [pkg/subscraping/sources/driftnet/driftnet.go:27-31]()

---

## Source Categorization and Capabilities

Sources are categorized based on their default enablement status, API key requirements (`KeyRequirement`), and whether they support recursive subdomain expansion (`HasRecursiveSupport`).

```mermaid
graph TD
    subgraph "Source Subsystems"
        S["Source Implementations (46+)"]
        S --> CS["Certificate Transparency Sources<br/>(crtsh, certspotter)"]
        S --> GS["GitHub & GitLab Code Search<br/>(github, gitlab)"]
        S --> AS["Web Archive & Crawl Sources<br/>(waybackarchive, commoncrawl)"]
        S --> OS["API & DNS Intelligence<br/>(securitytrails, shodan, hackertarget)"]
    end
    subgraph "Child Pages & Packages"
        CS --> CP2["3.3.2 Certificate Transparency Sources<br/>pkg/subscraping/sources/crtsh/crtsh.go"]
        GS --> CP1["3.3.1 GitHub Source<br/>pkg/subscraping/sources/github/github.go"]
        AS --> CP3["3.3.3 Web Archive and Crawl Sources<br/>pkg/subscraping/sources/waybackarchive/waybackarchive.go"]
    end
```
Sources: [pkg/subscraping/sources/securitytrails/securitytrails.go:31-184](), [pkg/subscraping/sources/merklemap/merklemap.go:21-177]()

### Representative Source Matrix

| Source Package | File Path | Default Status (`IsDefault`) | Key Requirement (`KeyRequirement`) | Recursive Support (`HasRecursiveSupport`) |
|----------------|-----------|------------------------------|-------------------------------------|-------------------------------------------|
| `securitytrails` | `pkg/subscraping/sources/securitytrails/securitytrails.go` | `true` | `RequiredKey` [pkg/subscraping/sources/securitytrails/securitytrails.go:165-167]() | `true` [pkg/subscraping/sources/securitytrails/securitytrails.go:161-163]() |
| `intelx` | `pkg/subscraping/sources/intelx/intelx.go` | `true` [pkg/subscraping/sources/intelx/intelx.go:157-159]() | `RequiredKey` [pkg/subscraping/sources/intelx/intelx.go:165-167]() | `false` [pkg/subscraping/sources/intelx/intelx.go:161-163]() |
| `driftnet` | `pkg/subscraping/sources/driftnet/driftnet.go` | `true` [pkg/subscraping/sources/driftnet/driftnet.go:114-116]() | `RequiredKey` [pkg/subscraping/sources/driftnet/driftnet.go:124-126]() | `true` [pkg/subscraping/sources/driftnet/driftnet.go:119-121]() |
| `shodan` | `pkg/subscraping/sources/shodan/shodan.go` | `true` [pkg/subscraping/sources/shodan/shodan.go:125-127]() | `RequiredKey` [pkg/subscraping/sources/shodan/shodan.go:133-135]() | `false` [pkg/subscraping/sources/shodan/shodan.go:129-131]() |
| `hackertarget` | `pkg/subscraping/sources/hackertarget/hackertarget.go` | `true` [pkg/subscraping/sources/hackertarget/hackertarget.go:92-94]() | `OptionalKey` [pkg/subscraping/sources/hackertarget/hackertarget.go:100-102]() | `true` [pkg/subscraping/sources/hackertarget/hackertarget.go:96-98]() |
| `bufferover` | `pkg/subscraping/sources/bufferover/bufferover.go` | `true` [pkg/subscraping/sources/bufferover/bufferover.go:120-122]() | `RequiredKey` [pkg/subscraping/sources/bufferover/bufferover.go:128-130]() | `true` [pkg/subscraping/sources/bufferover/bufferover.go:124-126]() |
| `alienvault` | `pkg/subscraping/sources/alienvault/alienvault.go` | `true` [pkg/subscraping/sources/alienvault/alienvault.go:99-101]() | `RequiredKey` [pkg/subscraping/sources/alienvault/alienvault.go:107-109]() | `true` [pkg/subscraping/sources/alienvault/alienvault.go:103-105]() |
| `merklemap` | `pkg/subscraping/sources/merklemap/merklemap.go` | `false` [pkg/subscraping/sources/merklemap/merklemap.go:149-151]() | `RequiredKey` [pkg/subscraping/sources/merklemap/merklemap.go:158-160]() | `true` [pkg/subscraping/sources/merklemap/merklemap.go:154-156]() |
| `netlas` | `pkg/subscraping/sources/netlas/netlas.go` | `false` [pkg/subscraping/sources/netlas/netlas.go:182-184]() | `RequiredKey` [pkg/subscraping/sources/netlas/netlas.go:190-192]() | `false` [pkg/subscraping/sources/netlas/netlas.go:186-188]() |
| `onyphe` | `pkg/subscraping/sources/onyphe/onyphe.go` | `true` [pkg/subscraping/sources/onyphe/onyphe.go:161-163]() | `RequiredKey` [pkg/subscraping/sources/onyphe/onyphe.go:169-171]() | `false` [pkg/subscraping/sources/onyphe/onyphe.go:165-167]() |

Sources: [pkg/subscraping/sources/securitytrails/securitytrails.go:161-167](), [pkg/subscraping/sources/intelx/intelx.go:157-171](), [pkg/subscraping/sources/driftnet/driftnet.go:114-126](), [pkg/subscraping/sources/shodan/shodan.go:125-135](), [pkg/subscraping/sources/hackertarget/hackertarget.go:92-102](), [pkg/subscraping/sources/bufferover/bufferover.go:120-130](), [pkg/subscraping/sources/alienvault/alienvault.go:99-109](), [pkg/subscraping/sources/merklemap/merklemap.go:149-160](), [pkg/subscraping/sources/netlas/netlas.go:182-192](), [pkg/subscraping/sources/onyphe/onyphe.go:161-171]()

---

## Deep-Dive Subsections

For detailed implementation analyses, refer to the child pages:
1. **GitHub Source** — See [GitHub Source](#3.3.1) for API token rotation, rate limiting, pagination, and raw file content extraction.
2. **Certificate Transparency Sources** — See [Certificate Transparency Sources](#3.3.2) for SQL/HTTP log querying (`crt.sh`, `certspotter`) and certificate parsing.
3. **Web Archive and Crawl Sources** — See [Web Archive and Crawl Sources](#3.3.3) for archive decoding helpers and CDX API integration (`waybackarchive`, `commoncrawl`).

Sources: [pkg/subscraping/sources/securitytrails/securitytrails.go:31-184](), [pkg/subscraping/sources/merklemap/merklemap.go:21-177]()

---

# Page: GitHub Source

# GitHub Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/discard_test.go](pkg/subscraping/discard_test.go)
- [pkg/subscraping/sources/github/github.go](pkg/subscraping/sources/github/github.go)
- [pkg/subscraping/sources/github/retry_budget_test.go](pkg/subscraping/sources/github/retry_budget_test.go)
- [pkg/subscraping/sources/github/tokenmanager.go](pkg/subscraping/sources/github/tokenmanager.go)
- [pkg/subscraping/sources/gitlab/gitlab.go](pkg/subscraping/sources/gitlab/gitlab.go)

</details>



## Purpose and Scope

This document provides a detailed technical deep dive into the GitHub and GitLab code-search source implementations within Subfinder (`pkg/subscraping/sources/github/` and `pkg/subscraping/sources/gitlab/`). These sources query external code search APIs to discover subdomains referenced within source code repositories, managing authentication, token rotation, rate-limiting retry budgets, pagination, and raw file content extraction.

For information about the general source interface that these sources implement, see [Source Interface](#3.2). For details on API key configuration, see [API Key Configuration](#4). For session management shared across all scrapers, see [Session Management](#3.4).

Sources: [pkg/subscraping/sources/github/github.go:1-25](), [pkg/subscraping/sources/gitlab/gitlab.go:1-40]()

---

## GitHub Source Architecture

The GitHub source implements the `subscraping.Source` interface using a concurrent architecture that coordinates authenticated search queries, token management pools, pagination link headers, and parallel raw file fetching.

```mermaid
graph TB
    subgraph "GitHub Source Entity"
        Source["Source struct<br/>- mu sync.Mutex<br/>- stats subscraping.Statistics<br/>- apiKeys []string"]
        Run["Run(ctx, domain, session)<br/>Entry point"]
    end
    
    subgraph "Token Management"
        TokenManager["NewTokenManager(apiKeys)<br/>pkg/subscraping/sources/github/tokenmanager.go"]
        Tokens["Tokens struct<br/>- current int<br/>- pool []Token"]
    end
    
    subgraph "Search & Enumeration Pipeline"
        enumerate["enumerate()<br/>Recursive search & retry loop"]
        processItems["processItems()<br/>Parallel item worker pool"]
        rawURL["rawURL()<br/>Convert to raw.githubusercontent.com"]
    end
    
    subgraph "Session & HTTP Layer"
        Session["subscraping.Session<br/>HTTP Client & Rate Limiter"]
        GitHubAPI["GitHub Code Search API<br/>api.github.com/search/code"]
        RawGitHub["Raw Content Server<br/>raw.githubusercontent.com"]
    end

    Source --> Run
    Run --> TokenManager
    TokenManager --> Tokens
    Run --> enumerate
    enumerate --> Session
    Session --> GitHubAPI
    enumerate --> processItems
    processItems --> rawURL
    rawURL --> Session
    Session --> RawGitHub
```

Sources: [pkg/subscraping/sources/github/github.go:43-90](), [pkg/subscraping/sources/github/tokenmanager.go:14-31]()

---

## GitHub Token Management & Retry Budget

### Token Pool and Rotation

The GitHub source uses a dedicated `Tokens` manager (`pkg/subscraping/sources/github/tokenmanager.go`) to distribute requests across multiple API keys in a round-robin fashion [pkg/subscraping/sources/github/tokenmanager.go:43-55](). Each `Token` holds its hash, error state, retry-after delay, and the timestamp when the limit was exceeded [pkg/subscraping/sources/github/tokenmanager.go:6-10]().

```mermaid
sequenceDiagram
    participant Source as enumerate()
    participant TM as Tokens (TokenManager)
    participant T as Token struct
    participant API as GitHub API

    Source->>TM: Get()
    TM->>TM: resetExceededTokens()
    TM-->>Source: *Token (round-robin)
    Source->>API: GET search/code (Authorization: token)
    API-->>Source: 403 Forbidden (X-Ratelimit-Remaining: 0)
    Source->>TM: setCurrentTokenExceeded(RetryAfter)
    Note over TM,T: Sets ExceededTime and RetryAfter duration
    Source->>Source: Check retry budget (retries < len(pool))
    Source->>TM: Get() (Next token)
    Source->>API: Retry request with new token
```

Sources: [pkg/subscraping/sources/github/tokenmanager.go:1-66](), [pkg/subscraping/sources/github/github.go:95-142]()

### Per-URL Retry Budget

When a `403 Forbidden` response is received with zero remaining rate limit, the source inspects the `Retry-After` header, marks the current token as exceeded, and recurses to retry the same URL with the next token [pkg/subscraping/sources/github/github.go:118-141](). 

As verified by `TestRateLimitRetryBudgetIsPerURL`, the retry budget is tracked *per URL*, not globally across the entire run [pkg/subscraping/sources/github/retry_budget_test.go:31-122](). A page that fails once due to an exhausted token but succeeds on the second attempt with a healthy token resets its retry counter for subsequent pagination pages [pkg/subscraping/sources/github/retry_budget_test.go:95-122](). If every token in the pool is exhausted for a given URL, an error result is emitted [pkg/subscraping/sources/github/github.go:130-137]().

Sources: [pkg/subscraping/sources/github/github.go:95-141](), [pkg/subscraping/sources/github/retry_budget_test.go:31-122]()

---

## GitHub Search and Raw File Extraction Flow

The enumeration process executes the following pipeline:
1. **Initial Search Query**: Constructs `https://api.github.com/search/code?per_page=100&q=%s&sort=created&order=asc` [pkg/subscraping/sources/github/github.go:85]().
2. **Headers**: Sets `"Accept": "application/vnd.github.v3.text-match+json"` and `"Authorization": "token " + token.Hash` [pkg/subscraping/sources/github/github.go:103-105]().
3. **Response Parsing**: Decodes JSON via `jsoniter` into `response` and `item` structs [pkg/subscraping/sources/github/github.go:37-40, 143-152]().
4. **Item Processing**: Spawns concurrent workers via `sync.WaitGroup` to fetch raw file content from `raw.githubusercontent.com` [pkg/subscraping/sources/github/github.go:184-213]() and scans line-by-line using `bufio.Scanner` to match subdomains [pkg/subscraping/sources/github/github.go:216-240]().
5. **Pagination**: Parses the `Link` header via `linkheader.Parse` and recursively calls `enumerate` for any `"next"` link relations [pkg/subscraping/sources/github/github.go:163-181]().

Sources: [pkg/subscraping/sources/github/github.go:83-182]()

---

## GitLab Code Search Source

In addition to GitHub, Subfinder provides a GitLab code-search source (`pkg/subscraping/sources/gitlab/gitlab.go`) that queries GitLab's blob search API (`https://gitlab.com/api/v4/search?scope=blobs`) [pkg/subscraping/sources/gitlab/gitlab.go:70]().

```mermaid
graph TB
    subgraph "GitLab Source"
        GitLabRun["Run(ctx, domain, session)<br/>Picks random API key"]
        GitLabEnum["enumerate()<br/>GET /api/v4/search?scope=blobs"]
        GitLabParse["Decode []item JSON"]
        GitLabWorkers["Concurrent Workers<br/>sync.WaitGroup"]
        GitLabRaw["GET /api/v4/projects/{id}/repository/files/{path}/raw"]
        GitLabExtract["Extract Subdomains<br/>bufio.Scanner + domainRegexp"]
    end

    GitLabRun --> GitLabEnum
    GitLabEnum --> GitLabParse
    GitLabParse --> GitLabWorkers
    GitLabWorkers --> GitLabRaw
    GitLabRaw --> GitLabExtract
```

Sources: [pkg/subscraping/sources/gitlab/gitlab.go:43-161]()

### GitLab Implementation Details

- **Authentication**: Requires a private token passed via the `PRIVATE-TOKEN` HTTP header [pkg/subscraping/sources/gitlab/gitlab.go:68, 181-187]().
- **Item Structure**: Decodes search items containing `data`, `project_id`, `path`, and `ref` [pkg/subscraping/sources/gitlab/gitlab.go:35-40]().
- **Raw File Retrieval**: Constructs the raw file URL using URL-escaped paths: `https://gitlab.com/api/v4/projects/%d/repository/files/%s/raw?ref=%s` [pkg/subscraping/sources/gitlab/gitlab.go:111]().
- **Pagination**: Parses standard RFC 5988 `Link` headers for `"next"` relations to continue multi-page blob enumeration [pkg/subscraping/sources/gitlab/gitlab.go:141-158]().

Sources: [pkg/subscraping/sources/gitlab/gitlab.go:68-158]()

---

## Session and Discard Error Handling

Both GitHub and GitLab sources rely on `subscraping.Session` to execute HTTP requests and manage response bodies [pkg/subscraping/sources/github/github.go:109](), [pkg/subscraping/sources/gitlab/gitlab.go:86](). To prevent connection leaks during failures or early returns, responses are consistently discarded and closed using `session.DiscardHTTPResponse(resp)` [pkg/subscraping/sources/github/github.go:114](), [pkg/subscraping/discard_test.go:34-42]().

Sources: [pkg/subscraping/sources/github/github.go:109-116](), [pkg/subscraping/sources/gitlab/gitlab.go:86-94](), [pkg/subscraping/discard_test.go:34-55]()

---

# Page: Certificate Transparency Sources

# Certificate Transparency Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/sources/censys/censys_maxresults_test.go](pkg/subscraping/sources/censys/censys_maxresults_test.go)
- [pkg/subscraping/sources/certspotter/certspotter.go](pkg/subscraping/sources/certspotter/certspotter.go)
- [pkg/subscraping/sources/certspotter/certspotter_test.go](pkg/subscraping/sources/certspotter/certspotter_test.go)
- [pkg/subscraping/sources/crtname/crtname.go](pkg/subscraping/sources/crtname/crtname.go)
- [pkg/subscraping/sources/crtname/crtname_test.go](pkg/subscraping/sources/crtname/crtname_test.go)
- [pkg/subscraping/sources/crtsh/crtsh.go](pkg/subscraping/sources/crtsh/crtsh.go)
- [pkg/subscraping/sources/dnsdumpster/dnsdumpster.go](pkg/subscraping/sources/dnsdumpster/dnsdumpster.go)
- [pkg/subscraping/sources/sitedossier/sitedossier.go](pkg/subscraping/sources/sitedossier/sitedossier.go)

</details>



## Purpose and Scope

This document details the Certificate Transparency (CT) log sources implemented in subfinder for passive subdomain enumeration. CT sources query public certificate transparency logs to discover subdomains from SSL/TLS certificates issued for target domains. This page focuses on the implementation details of CT-based sources, particularly the `crtsh` source which represents the primary CT data provider.

For general information about the source plugin architecture, see [Source Interface](#3.2). For an overview of all 46+ source implementations, see [Source Implementations](#3.3).

---

## Certificate Transparency Overview

Certificate Transparency logs are public, append-only repositories of SSL/TLS certificates. When Certificate Authorities issue certificates, they submit them to CT logs. These logs contain the Subject Alternative Names (SANs) and Common Names (CNs) from certificates, which often include subdomains. By querying CT logs, subfinder can discover subdomains without directly probing target infrastructure.

**Key characteristics of CT sources:**
- No authentication required (public data) for some sources (e.g., `crtsh`).
- High subdomain yield due to wildcard certificates.
- Historical data (certificates remain in logs after expiration).
- Passive enumeration (no direct interaction with target).

---

## Certificate Transparency Sources in Subfinder

The primary CT source implementation in subfinder is **crt.sh**, which queries the Comodo CT log aggregator. Other CT sources include `certspotter` and `crtname`.

| Source Name | Default | Recursive | API Key Required | Access Method |
|-------------|---------|-----------|------------------|---------------|
| crtsh       | Yes     | Yes       | No               | PostgreSQL + HTTP |
| certspotter | Yes     | Yes       | Yes              | HTTP          |
| crtname     | Yes     | No        | Optional         | HTTP          |

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:199-201](), [pkg/subscraping/sources/certspotter/certspotter.go:73-76](), [pkg/subscraping/sources/crtname/crtname.go:103-113]()

---

## crt.sh Source Implementation

The `crtsh` source is implemented in [pkg/subscraping/sources/crtsh/crtsh.go:1-201]() and provides dual access methods: direct PostgreSQL database queries and HTTP API requests. This redundancy ensures reliability when one method fails.

### Dual-Access Architecture

```mermaid
flowchart TD
    Run["Run(ctx, domain, session)"]
    SQLAttempt["getSubdomainsFromSQL()"]
    HTTPFallback["getSubdomainsFromHTTP()"]
    SQLSuccess{"SQL returned<br/>results?"}
    Results["results channel"]
    
    Run --> SQLAttempt
    SQLAttempt --> SQLSuccess
    SQLSuccess -->|"count > 0"| Results
    SQLSuccess -->|"count == 0"| HTTPFallback
    HTTPFallback --> Results
    
    style Run fill:#f9f9f9
    style SQLAttempt fill:#f9f9f9
    style HTTPFallback fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54]()

The `Run` method implements a fallback strategy:
1. Attempt PostgreSQL connection for fast, comprehensive results.
2. If SQL returns zero results (e.g., connection failed or no results found), fall back to HTTP API.
3. Return results via channel to the passive agent.

### PostgreSQL Database Access

#### Connection Details

The source connects directly to the crt.sh PostgreSQL database with read-only guest access:

```
Connection String: host=crt.sh user=guest dbname=certwatch sslmode=disable binary_parameters=yes
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:56-68]()

#### SQL Query Structure

The SQL query [pkg/subscraping/sources/crtsh/crtsh.go:77-102]() performs the following operations:

1. **Search for certificates** matching the target domain using full-text search.
2. **Extract identities** from certificates (SANs + CN).
3. **Filter by `NAME_VALUE ILIKE`** to ensure relevance.
4. **Apply optional limit** of 10,000 results (unless `-all` flag is set).

```mermaid
graph TD
    A[Start getSubdomainsFromSQL] --> B{Open PostgreSQL Connection};
    B --> C{Set Statement Timeout};
    C --> D{Check Context for "All" flag};
    D -- "All is false" --> E[Apply LIMIT 10000];
    D -- "All is true" --> F[No LIMIT];
    E --> G[Construct SQL Query];
    F --> G;
    G --> H{Execute Query: SELECT DISTINCT cai.NAME_VALUE FROM certificate_and_identities cai WHERE plainto_tsquery('certwatch', $1) @@ identities(cai.CERTIFICATE) AND cai.NAME_VALUE ILIKE ('%%' || $1 || '%%')};
    H --> I{Iterate Rows};
    I --> J{Extract and Process Subdomains};
    J --> K[Send to results channel];
    K --> I;
    I -- "No more rows or context done" --> L[Return count];
    
    style A fill:#f9f9f9
    style L fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:58-147]()

#### Result Processing

The SQL query returns newline-delimited subdomain lists in the `NAME_VALUE` field. The source processes these:

1. **Scan each row** from the result set.
2. **Split on newlines** using `strings.SplitSeq` to separate multiple SANs.
3. **Extract subdomains** using `session.Extractor.Extract()` to normalize and validate.
4. **Send to results channel** for deduplication by the passive agent.

```mermaid
flowchart LR
    Query["SQL Query Result"]
    Rows["rows.Next() loop"]
    Split["strings.SplitSeq(data, '\\n')"]
    Extract["session.Extractor.Extract()"]
    Validate{"subdomain != ''"}
    Channel["results channel"]
    
    Query --> Rows
    Rows --> Split
    Split --> Extract
    Extract --> Validate
    Validate -->|"valid"| Channel
    Validate -->|"invalid"| Extract
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:118-136]()

### HTTP API Fallback

When PostgreSQL access fails (network issues, database unavailable, or no results), the source falls back to the HTTP JSON API.

#### API Endpoint

```
URL: https://crt.sh/?q=%25.{domain}&output=json
Query Parameter: %25 is URL-encoded wildcard (%)
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:152-153]()

#### Response Structure

The API returns a JSON array of subdomain objects:

```go
type subdomain struct {
    ID        int    `json:"id"`
    NameValue string `json:"name_value"`
}
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:22-25]()

Each `NameValue` field may contain multiple newline-separated subdomains from the certificate's SANs.

#### Processing Logic

```mermaid
flowchart TD
    Request["session.SimpleGet(ctx, url)"]
    Decode["jsoniter.NewDecoder().Decode()"]
    Array["[]subdomain array"]
    Iterate["for each subdomain"]
    Split["strings.SplitSeq(NameValue, '\\n')"]
    Extract["session.Extractor.Extract()"]
    Send["results channel"]
    
    Request --> Decode
    Decode --> Array
    Array --> Iterate
    Iterate --> Split
    Split --> Extract
    Extract --> Send
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:150-189]()

The HTTP method mirrors the SQL processing pipeline: split on newlines, extract valid subdomains, send to channel.

---

## certspotter Source Implementation

The `certspotter` source is implemented in [pkg/subscraping/sources/certspotter/certspotter.go:1-180](). It queries the CertSpotter API to retrieve certificate issuances for a given domain.

### API Access and Pagination

The `certspotter` source uses an HTTP API and requires an API key. It supports pagination using an `after` parameter to retrieve all available results.

```mermaid
graph TD
    A[Start certspotter.Run] --> B{Pick Random API Key};
    B -- "No API Key" --> C[Skip Source];
    B -- "API Key Present" --> D[Make Initial API Request: /v1/issuances?domain=%s&include_subdomains=true&expand=dns_names];
    D --> E{Decode JSON Response};
    E --> F{Extract DNS Names};
    F --> G[Send Subdomains to Results Channel];
    G --> H{Check MaxResults Limit};
    H -- "Limit Reached" --> I[Return];
    H -- "Limit Not Reached" --> J{Check for more results (len(response) == 0)};
    J -- "More Results" --> K[Get 'id' from last result];
    K --> L[Make Paginated API Request: /v1/issuances?domain=%s&include_subdomains=true&expand=dns_names&after=%s];
    L --> E;
    J -- "No More Results" --> I;
    
    style A fill:#f9f9f9
    style I fill:#f9f9f9
    style C fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:29-146]()

The `certspotterObject` struct defines the expected JSON response structure:
```go
type certspotterObject struct {
	ID       string   `json:"id"`
	DNSNames []string `json:"dns_names"`
}
```

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:16-19]()

### Source Interface Implementation

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | `"certspotter"` | Identifies the source |
| `IsDefault()` | `true` | Enabled by default |
| `HasRecursiveSupport()` | `true` | Supports recursive enumeration |
| `NeedsKey()` | `true` | Requires an API key |
| `AddApiKeys(keys)` | Stores keys | Adds API keys for use |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:149-180]()

---

## crtname Source Implementation

The `crtname` source is implemented in [pkg/subscraping/sources/crtname/crtname.go:1-130](). It queries the crt.name API, which provides certificate transparency data.

### API Access

The `crtname` source uses an HTTP API. It supports an optional API key for potentially higher rate limits or access to more data.

```mermaid
graph TD
    A[Start crtname.Run] --> B[Construct API URL: https://crt.name/v1/search?apex=%s];
    B --> C{Check for API Keys};
    C -- "API Key Present" --> D[Add Authorization Header: Bearer <key>];
    C -- "No API Key" --> E[No Authorization Header];
    D --> F[Make API Request];
    E --> F;
    F --> G{Read Response Line by Line};
    G --> H{Trim and Filter Line};
    H -- "Valid Line" --> I[Extract Subdomains];
    I --> J[Send Subdomains to Results Channel];
    J --> K{Check MaxResults Limit};
    K -- "Limit Reached" --> L[Return];
    K -- "Limit Not Reached" --> G;
    G -- "End of Response" --> L;
    
    style A fill:#f9f9f9
    style L fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:27-87]()

The `fetch` method handles the API request, including adding the optional API key:
```go
func (s *Source) fetch(ctx context.Context, domain string, session *subscraping.Session, apiKeys []string) (*http.Response, error) {
	endpoint := searchURL + url.QueryEscape(domain)
	headers := map[string]string{"User-Agent": "subfinder"}
	if len(apiKeys) > 0 {
		headers["Authorization"] = "Bearer " + subscraping.PickRandom(apiKeys, s.Name())
	}
	return session.Get(ctx, endpoint, "", headers)
}
```

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:89-96]()

### Source Interface Implementation

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | `"crtname"` | Identifies the source |
| `IsDefault()` | `true` | Enabled by default |
| `HasRecursiveSupport()` | `false` | Does not support recursive enumeration |
| `NeedsKey()` | `false` | API key is optional, not required |
| `AddApiKeys(keys)` | Stores keys | Adds API keys for use |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/crtname/crtname.go:99-130]()

---

## Source Interface Implementation (General)

The `Source` structs for `crtsh`, `certspotter`, and `crtname` implement the `subscraping.Source` interface with the following characteristics:

### Source Type Implementation

```go
type Source struct {
    mu    sync.Mutex
    stats subscraping.Statistics
    // apiKeys []string (for certspotter, crtname)
}
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:28-32](), [pkg/subscraping/sources/certspotter/certspotter.go:22-26](), [pkg/subscraping/sources/crtname/crtname.go:20-24]()

### Interface Methods

| Method | Return Value | Behavior |
|--------|-------------|----------|
| `Name()` | Source name (e.g., `"crtsh"`) | Identifies the source in logs and output |
| `IsDefault()` | `true` | Enabled by default (runs without `-sources` flag) |
| `HasRecursiveSupport()` | `true` (crtsh, certspotter), `false` (crtname) | Indicates if the source supports the `-recursive` flag |
| `KeyRequirement()` | `NoKey` (crtsh), `RequiredKey` (certspotter), `OptionalKey` (crtname) | Specifies API key necessity |
| `NeedsKey()` | `false` (crtsh, crtname), `true` (certspotter) | Convenience method based on `KeyRequirement()` |
| `AddApiKeys(keys)` | Stores keys (certspotter, crtname), No-op (crtsh) | Adds API keys for use by the source |
| `Statistics()` | `{Errors, Results, TimeTaken}` | Reports performance metrics |

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:173-220](), [pkg/subscraping/sources/certspotter/certspotter.go:149-180](), [pkg/subscraping/sources/crtname/crtname.go:99-130]()

### Statistics Tracking

Each source tracks three metrics during execution:

```mermaid
graph LR
    Start["Run() starts"]
    Timer["time.Now()"]
    Errors["stats.Errors++<br/>on each error"]
    Results["stats.Results++<br/>on each subdomain"]
    End["defer calculates<br/>stats.TimeTaken"]
    Stats["Statistics() returns<br/>aggregated metrics"]
    
    Start --> Timer
    Timer --> Errors
    Timer --> Results
    Results --> End
    Errors --> End
    End --> Stats
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54](), [pkg/subscraping/sources/crtsh/crtsh.go:194-200](), [pkg/subscraping/sources/certspotter/certspotter.go:36-42](), [pkg/subscraping/sources/certspotter/certspotter.go:176-180](), [pkg/subscraping/sources/crtname/crtname.go:34-40](), [pkg/subscraping/sources/crtname/crtname.go:126-130]()

- **Errors:** Incremented on API request failures, JSON decoding errors, etc.
- **Results:** Incremented for each unique subdomain extracted.
- **TimeTaken:** Calculated using deferred function measuring total execution time.

---

## Context-Based Configuration

The `crtsh` source respects the `All` context argument to control result limits:

```mermaid
flowchart TD
    Context["Context Argument"]
    Check{"All == true?"}
    NoLimit["LIMIT clause<br/>empty string"]
    WithLimit["LIMIT clause<br/>'LIMIT 10000'"]
    Query["SQL query built<br/>with limit"]
    
    Context --> Check
    Check -->|"yes"| NoLimit
    Check -->|"no or not set"| WithLimit
    NoLimit --> Query
    WithLimit --> Query
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:91-94]()

When the `-all` flag is set, the context carries `All=true`, and the SQL query omits the `LIMIT 10000` clause, allowing retrieval of all matching certificates. This is useful for comprehensive enumeration but increases query time and memory usage.

Additionally, `certspotter` and `crtname` sources respect the `session.MaxResults` field, which can be set via CLI flags like `-max-results`. This limits the number of subdomains returned by a single source to prevent excessive API usage.

**Sources:** [pkg/subscraping/sources/certspotter/certspotter.go:53](), [pkg/subscraping/sources/certspotter/certspotter_test.go:125-147](), [pkg/subscraping/sources/crtname/crtname.go:54](), [pkg/subscraping/sources/crtname/crtname_test.go:131-144]()

---

## Error Handling and Reliability

All Certificate Transparency sources implement robust error handling:

1. **API Request Errors:** Network issues, invalid responses, etc., are caught and reported as `subscraping.Error`.
2. **JSON Decoding Errors:** Problems parsing the API response are reported.
3. **Context Cancellation:** The `context.Context` is checked periodically, allowing early termination if the user cancels the operation.

All errors are sent as `subscraping.Result` objects with `Type: subscraping.Error` to the passive agent for centralized error handling and logging.

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:63-65](), [pkg/subscraping/sources/crtsh/crtsh.go:105-107](), [pkg/subscraping/sources/crtsh/crtsh.go:154-156](), [pkg/subscraping/sources/certspotter/certspotter.go:61-63](), [pkg/subscraping/sources/certspotter/certspotter.go:69-71](), [pkg/subscraping/sources/crtname/crtname.go:45-47](), [pkg/subscraping/sources/crtname/crtname.go:80-83]()

---

## Integration with Passive Agent

Each Certificate Transparency source integrates with the passive agent through the standard `subscraping.Source` interface:

```mermaid
flowchart LR
    Agent["passive.Agent"]
    Session["subscraping.Session"]
    Source["CT Source (e.g., crtsh.Source)"]
    Channel["results chan"]
    Collector["Result Collector"]
    
    Agent -->|"provides"| Session
    Agent -->|"calls Run()"| Source
    Source -->|"uses HTTP client<br/>and Extractor"| Session
    Source -->|"sends results"| Channel
    Channel --> Collector
    
    style Agent fill:#f9f9f9
    style Source fill:#f9f9f9
```

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:35-54](), [pkg/subscraping/sources/certspotter/certspotter.go:29-43](), [pkg/subscraping/sources/crtname/crtname.go:27-41]()

The passive agent provides the `Session` object containing:
- HTTP client for API requests.
- Subdomain extractor for normalizing results.
- Rate limiter (used by `certspotter` and `crtname` if configured, `crtsh` does not have per-source rate limiting).

The source returns a channel immediately and performs enumeration asynchronously, allowing the agent to query multiple sources in parallel.

---

## Summary

Certificate Transparency sources provide a rich, passive subdomain enumeration method by querying public CT logs. The `crtsh`, `certspotter`, and `crtname` sources demonstrate robust implementations:

- **Dual access methods** for `crtsh` for reliability (PostgreSQL + HTTP).
- **Efficient query design** with configurable result limits.
- **Proper error handling** with fallback mechanisms.
- **Standard interface implementation** for seamless integration.
- **Flexible API key handling** (required, optional, or none).
- **Recursive support** for `crtsh` and `certspotter`.

This implementation pattern can be followed when adding additional CT log sources to expand subfinder's enumeration capabilities.

**Sources:** [pkg/subscraping/sources/crtsh/crtsh.go:1-201](), [pkg/subscraping/sources/certspotter/certspotter.go:1-180](), [pkg/subscraping/sources/crtname/crtname.go:1-130]()

---

# Page: Web Archive and Crawl Sources

# Web Archive and Crawl Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/internal/archive/decode.go](pkg/subscraping/internal/archive/decode.go)
- [pkg/subscraping/internal/archive/decode_test.go](pkg/subscraping/internal/archive/decode_test.go)
- [pkg/subscraping/sources/archive_test.go](pkg/subscraping/sources/archive_test.go)
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go](pkg/subscraping/sources/commoncrawl/commoncrawl.go)
- [pkg/subscraping/sources/domainsproject/domainsproject.go](pkg/subscraping/sources/domainsproject/domainsproject.go)
- [pkg/subscraping/sources/waybackarchive/waybackarchive.go](pkg/subscraping/sources/waybackarchive/waybackarchive.go)

</details>



This page details the `commoncrawl` and `waybackarchive` sources, which leverage web archives to discover subdomains. These sources query publicly available historical data to find mentions of a target domain. It also covers the internal `archive` package, which provides helpers for decoding URL-encoded data commonly found in archive responses.

## Common Crawl Source

The `commoncrawl` source [pkg/subscraping/sources/commoncrawl/commoncrawl.go]() queries the Common Crawl index to find subdomains. Common Crawl is a non-profit organization that crawls the web and provides its archives to the public.

### Implementation Details

The `commoncrawl.Source` struct [pkg/subscraping/sources/commoncrawl/commoncrawl.go:32-35]() implements the `subscraping.Source` interface.

```go
type Source struct {
	mu    sync.Mutex
	stats subscraping.Statistics
}
```

The `Run` method [pkg/subscraping/sources/commoncrawl/commoncrawl.go:38-96]() is the entry point for subdomain enumeration. It performs the following steps:
1.  Fetches the list of available Common Crawl indexes from `https://index.commoncrawl.org/collinfo.json` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:52-53]().
2.  Parses the JSON response into a slice of `indexResponse` structs [pkg/subscraping/sources/commoncrawl/commoncrawl.go:60-67](). Each `indexResponse` contains an `ID` and an `APIURL` for a specific Common Crawl index [pkg/subscraping/sources/commoncrawl/commoncrawl.go:26-29]().
3.  Identifies relevant indexes for the last `maxYearsBack` (currently 5 years) [pkg/subscraping/sources/commoncrawl/commoncrawl.go:71-85]().
4.  For each identified index, it calls `getSubdomains` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:87-91]() to query the index for subdomains.

The `getSubdomains` method [pkg/subscraping/sources/commoncrawl/commoncrawl.go:130-184]() makes HTTP GET requests to the Common Crawl CDX API (e.g., `https://index.commoncrawl.org/mock-index?url=*.example.com`) [pkg/subscraping/sources/commoncrawl/commoncrawl.go:141-141]().
The response body is a plain text list of URLs. Each line is processed:
1.  The line is decoded using `archive.DecodeLine` [pkg/subscraping/sources/commoncrawl/commoncrawl.go:161](). This helper handles URL-encoded characters.
2.  The `session.Extractor.Extract` method is used to extract potential subdomains from the decoded line [pkg/subscraping/sources/commoncrawl/commoncrawl.go:162]().
3.  Extracted subdomains are converted to lowercase and sent to the results channel [pkg/subscraping/sources/commoncrawl/commoncrawl.go:163-172]().

### Common Crawl Data Flow

```mermaid
graph TD
    A[Start commoncrawl.Run] --> B{Fetch indexURL: collinfo.json};
    B -- HTTP GET --> C[Common Crawl Index API];
    C -- JSON Response --> D{Parse indexResponse};
    D --> E{Filter indexes by year};
    E --> F{For each relevant index APIURL};
    F --> G[Call getSubdomains];
    G --> H{Construct searchURL: *.domain};
    H -- HTTP GET --> I[Common Crawl CDX API];
    I -- Plain Text Response --> J{Read line by line};
    J --> K[archive.DecodeLine];
    K --> L[session.Extractor.Extract];
    L -- Subdomains --> M[Results Channel];
    M --> N[End commoncrawl.Run];
```
Sources:
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go:38-96]()
- [pkg/subscraping/sources/commoncrawl/commoncrawl.go:130-184]()

## Wayback Archive Source

The `waybackarchive` source [pkg/subscraping/sources/waybackarchive/waybackarchive.go]() queries the Wayback Machine's CDX API to find subdomains.

### Implementation Details

The `waybackarchive.Source` struct [pkg/subscraping/sources/waybackarchive/waybackarchive.go:17-20]() implements the `subscraping.Source` interface.

```go
type Source struct {
	mu    sync.Mutex
	stats subscraping.Statistics
}
```

The `Run` method [pkg/subscraping/sources/waybackarchive/waybackarchive.go:23-73]() performs the following:
1.  Constructs a query URL for the Wayback Machine CDX API: `http://web.archive.org/cdx/search/cdx?url=*.%s/*&output=txt&fl=original&collapse=urlkey` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:37](). This query requests original URLs for the target domain and its subdomains, collapsing duplicate entries.
2.  Makes an HTTP GET request using `session.SimpleGet` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:37-38]().
3.  The response body is read line by line using a `bufio.Scanner` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:47]().
4.  Each line is decoded using `archive.DecodeLine` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:58]().
5.  Subdomains are extracted from the decoded line using `session.Extractor.Extract` [pkg/subscraping/sources/waybackarchive/waybackarchive.go:59]().
6.  Extracted subdomains are converted to lowercase and sent to the results channel [pkg/subscraping/sources/waybackarchive/waybackarchive.go:60-67]().

### Wayback Archive Data Flow

```mermaid
graph TD
    A[Start waybackarchive.Run] --> B{Construct searchURL: web.archive.org/cdx/search/cdx?url=*.domain/*};
    B -- HTTP GET --> C[Wayback Machine CDX API];
    C -- Plain Text Response --> D{Read line by line};
    D --> E[archive.DecodeLine];
    E --> F[session.Extractor.Extract];
    F -- Subdomains --> G[Results Channel];
    G --> H[End waybackarchive.Run];
```
Sources:
- [pkg/subscraping/sources/waybackarchive/waybackarchive.go:23-73]()

## Archive Decoding Helpers

The `pkg/subscraping/internal/archive` package [pkg/subscraping/internal/archive/decode.go:1-2]() provides utility functions for decoding URL-encoded strings, which are frequently encountered in responses from web archive services.

### `DecodeLine` Function

The `DecodeLine` function [pkg/subscraping/internal/archive/decode.go:11-34]() is the primary entry point for decoding. Its purpose is to handle multiple layers of URL encoding (up to three) and to sanitize any remaining ambiguous percent-encoded sequences that might not represent valid URL escapes but could be misinterpreted as part of a hostname.

The function iteratively calls `decodeLayer` up to three times [pkg/subscraping/internal/archive/decode.go:11-17](). This handles cases where a string might be double or triple URL-encoded. If a `decodeLayer` call doesn't change the string, further iterations are skipped.

After multi-layer decoding, `DecodeLine` checks for any remaining '%' characters [pkg/subscraping/internal/archive/decode.go:19](). If found, it iterates through the string, replacing any '%' followed by hostname-like characters with spaces [pkg/subscraping/internal/archive/decode.go:22-32](). This prevents malformed or ambiguous percent-encoded sequences from being treated as part of a hostname by the subdomain extractor.

### `decodeLayer` Function

The `decodeLayer` function [pkg/subscraping/internal/archive/decode.go:36-63]() performs a single pass of URL decoding. It handles two main types of encoding:
*   `+` characters are replaced with spaces [pkg/subscraping/internal/archive/decode.go:43]().
*   `%XX` sequences (where XX are hexadecimal digits) are decoded into their corresponding byte [pkg/subscraping/internal/archive/decode.go:44-49]().
    *   If the hexadecimal digits are invalid, the sequence is replaced with `%'` followed by `_` [pkg/subscraping/internal/archive/decode.go:50-55](). This marks it as a malformed escape that will be handled by the final ambiguity filter in `DecodeLine`.

### `unhex` Function

The `unhex` function [pkg/subscraping/internal/archive/decode.go:65-77]() is a helper for `decodeLayer`. It converts a hexadecimal character (0-9, a-f, A-F) into its integer value. It returns -1 for invalid hexadecimal characters.

### `hostnameByte` Function

The `hostnameByte` function [pkg/subscraping/internal/archive/decode.go:79-81]() checks if a given byte is a valid character within a hostname. This is used by `DecodeLine` to identify sequences that might be part of a hostname after decoding.

### Decoding Process

```mermaid
graph TD
    A[Input Line] --> B{strings.ContainsAny(line, "%+")?};
    B -- No --> C[Return Line];
    B -- Yes --> D[Iterate through line];
    D -- Character is '+' --> E[Append ' ' to buffer];
    D -- Character is '%XX' --> F{Valid Hex?};
    F -- Yes --> G[Append decoded byte];
    F -- No --> H[Append '%_' (malformed marker)];
    D -- Other Character --> I[Append character];
    D --> J{End of line?};
    J -- No --> D;
    J -- Yes --> K[Return decoded string (one layer)];
```
Sources:
- [pkg/subscraping/internal/archive/decode.go:11-34]()
- [pkg/subscraping/internal/archive/decode.go:36-63]()
- [pkg/subscraping/internal/archive/decode.go:65-77]()
- [pkg/subscraping/internal/archive/decode.go:79-81]()

### Test Cases

The `archive_test.go` [pkg/subscraping/sources/archive_test.go]() and `decode_test.go` [pkg/subscraping/internal/archive/decode_test.go]() files contain extensive tests for the archive sources and the decoding logic. These tests cover:
*   Preservation of hostname prefixes with varying encoding depths and casing [pkg/subscraping/sources/archive_test.go:21-55]().
*   Handling of mixed encoding types [pkg/subscraping/sources/archive_test.go:104-115]().
*   Preservation of literal percent signs in paths [pkg/subscraping/sources/archive_test.go:117-129]().
*   Rejection of ambiguous percent spans and synthesized escapes [pkg/subscraping/sources/archive_test.go:131-173]().
*   Specific `DecodeLine` function tests [pkg/subscraping/internal/archive/decode_test.go:5-21]().

These tests ensure the robust and correct extraction of subdomains from potentially complex and multi-encoded archive data.

Sources:
- [pkg/subscraping/sources/archive_test.go]()
- [pkg/subscraping/internal/archive/decode_test.go]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/passive/connection_linux_test.go](pkg/passive/connection_linux_test.go)
- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/subscraping/agent.go](pkg/subscraping/agent.go)
- [pkg/subscraping/agent_connection_test.go](pkg/subscraping/agent_connection_test.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)
- [pkg/subscraping/utils.go](pkg/subscraping/utils.go)

</details>



## Purpose and Scope

This document details SubFinder's Session Management system, which is responsible for handling HTTP requests to various subdomain enumeration sources, managing rate limiting, and extracting subdomains from responses. The Session component acts as a bridge between the Passive Agent and the individual Source implementations, providing a standardized way to make network requests while respecting rate limits and handling errors consistently.

For information about the Passive Agent that creates and manages sessions, see [Passive Agent](#3.1). For details on the Source implementations that use sessions, see [Source Implementations](#3.3).

## Session Component Overview

The Session component is a crucial part of SubFinder's architecture, providing a consistent interface for making HTTP requests to various subdomain enumeration sources while handling common concerns like rate limiting, proxy configuration, and error handling centrally.

```mermaid
classDiagram
    class Session {
        +Client *http.Client
        +MultiRateLimiter *ratelimit.MultiLimiter
        +RequestLimiter RequestLimiter
        +Extractor SubdomainExtractor
        +Timeout int
        +MaxResults int
        +MaxResponseBodySize int64
        +Get(ctx, getURL, cookies, headers) *http.Response
        +SimpleGet(ctx, getURL) *http.Response
        +Post(ctx, postURL, cookies, headers, body) *http.Response
        +SimplePost(ctx, postURL, contentType, body) *http.Response
        +HTTPRequest(ctx, method, requestURL, cookies, headers, body, basicAuth) *http.Response
        +DiscardHTTPResponse(response) void
        +Close() void
    }

    class Source {
        <<interface>>
        +Run(ctx, domain, session) chan Result
        +Name() string
        +IsDefault() bool
        +HasRecursiveSupport() bool
        +KeyRequirement() KeyRequirement
        +NeedsKey() bool
        +AddApiKeys([]string)
        +Statistics() Statistics
    }

    class PassiveAgent {
        -sources []Source
        +EnumerateSubdomainsWithCtx(ctx, domain, proxy, rateLimit, timeout, maxEnumTime) chan Result
    }

    class SubdomainExtractor {
        <<interface>>
        +Extract(text) []string
    }

    class MultiLimiter {
        +Take(key) error
        +Add(options) error
        +Stop() void
    }

    class RequestLimiter {
        <<interface>>
        +Wait(ctx, key) error
    }

    PassiveAgent --> Session : creates
    Source --> Session : uses
    Session --> MultiLimiter : contains
    Session --> RequestLimiter : contains (optional)
    Session --> SubdomainExtractor : contains
```
Sources: [pkg/subscraping/agent.go:45-85](), [pkg/subscraping/types.go:89-113]()

## Session Structure and Initialization

The Session structure contains three main components:

1.  **HTTP Client**: Configured with appropriate timeouts, TLS settings, and proxy configuration
2.  **MultiRateLimiter** or **RequestLimiter**: Controls request rates to prevent overwhelming external services
3.  **Subdomain Extractor**: Extracts subdomains from response text

Sessions are created through the `NewSession` function in the `subscraping` package:
[pkg/subscraping/agent.go:45-85]()

```mermaid
flowchart TD
    A["NewSession(domain, proxy, multiRateLimiter, timeout)"] --> B["Create Transport with\nTLS and timeout config"]
    B --> C{"Is proxy\nspecified?"}
    C -->|"Yes"| D["Configure proxy"]
    C -->|"No"| E["Create HTTP Client"]
    D --> E
    E --> F["Create Session object"]
    F --> G["Set MultiRateLimiter"]
    G --> H["Create SubdomainExtractor"]
    H --> I["Return Session"]
```
Sources: [pkg/subscraping/agent.go:45-85]()

When initializing a new Session, the following configurations are applied:

1.  A custom HTTP Transport is configured with:
    *   Maximum idle connections (100) [pkg/subscraping/agent.go:48]()
    *   TLS configuration with insecure skip verify enabled [pkg/subscraping/agent.go:51-53]()
    *   Custom dialer with timeout [pkg/subscraping/agent.go:55-57]()
2.  If a proxy is specified, it's configured in the Transport [pkg/subscraping/agent.go:60-68]()
3.  An HTTP Client is created with the custom Transport and timeout [pkg/subscraping/agent.go:70-73]()
4.  The `MultiRateLimiter` is attached to the Session [pkg/subscraping/agent.go:77-78]()
5.  A `SubdomainExtractor` specific to the target domain is created [pkg/subscraping/agent.go:81-82]()

Sources: [pkg/subscraping/agent.go:45-85]()

## HTTP Request Methods

The Session provides several methods for making HTTP requests, each catering to different needs:

| Method        | Purpose                                     | Parameters                                     |
|---------------|---------------------------------------------|------------------------------------------------|
| `Get`         | Full-featured GET request                   | Context, URL, cookies, headers                 |
| `SimpleGet`   | Simplified GET request                      | Context, URL                                   |
| `Post`        | Full-featured POST request                  | Context, URL, cookies, headers, body           |
| `SimplePost`  | Simplified POST request                     | Context, URL, content type, body               |
| `HTTPRequest` | Generic HTTP request (all others delegate to this) | Context, method, URL, cookies, headers, body, basic auth |

All these methods ultimately call the `HTTPRequest` method [pkg/subscraping/agent.go:108](), which:

1.  Creates a new HTTP request with the provided context [pkg/subscraping/agent.go:109]()
2.  Sets standard headers (User-Agent, Accept, etc.) [pkg/subscraping/agent.go:114-116]()
3.  Configures basic authentication if provided [pkg/subscraping/agent.go:118-120]()
4.  Sets cookies and custom headers [pkg/subscraping/agent.go:122-128]()
5.  Takes a rate limit token for the source [pkg/subscraping/agent.go:133-137]()
6.  Makes the request and handles errors [pkg/subscraping/agent.go:143-144]()

```mermaid
flowchart TD
    A["HTTPRequest(ctx, method, url, cookies, headers, body, basicAuth)"] --> B["Create request with context"]
    B --> C["Set standard headers\n(User-Agent, Accept, etc.)"]
    C --> D{"Basic Auth\nprovided?"}
    D -->|"Yes"| E["Set Basic Auth"]
    D -->|"No"| F{"Cookies\nprovided?"}
    E --> F
    F -->|"Yes"| G["Set Cookie header"]
    F -->|"No"| H["Set custom headers"]
    G --> H
    H --> I["Extract source name from context (CtxSourceArg)"]
    I --> J{"RequestLimiter set?"}
    J -->|"Yes"| K["RequestLimiter.Wait(ctx, sourceName)"]
    J -->|"No"| L["MultiRateLimiter.Take(sourceName)"]
    K --> M["Make HTTP request (httpRequestWrapper)"]
    L --> M
    M --> N["Check status code"]
    N -->|"200 OK"| O["Return response"]
    N -->|"Non-200"| P["Log debug info and return error"]
```
Sources: [pkg/subscraping/agent.go:87-144](), [pkg/subscraping/types.go:14-16]()

## Rate Limiting

Rate limiting is a critical aspect of subdomain enumeration, preventing sources from blocking the tool due to excessive requests. SubFinder uses a sophisticated multi-rate limiter system that allows different rate limits for each source.

The rate limiting process follows these steps:

1.  During Passive Agent initialization, a `MultiRateLimiter` is created.
2.  Each source gets its own rate limiter with custom settings.
3.  When making HTTP requests, the Session takes a token from the appropriate rate limiter [pkg/subscraping/agent.go:133-137]().
4.  If the rate limit is exceeded, the request is delayed until a token becomes available.

```mermaid
flowchart TD
    A["buildMultiRateLimiter(ctx, globalRateLimit, customRateLimit)"] --> B["For each source"]
    B --> C{"Custom rate limit\nfor source?"}
    C -->|"Yes"| D["Use custom rate limit"]
    C -->|"No"| E{"Global rate limit\nspecified?"}
    E -->|"Yes"| F["Use global rate limit"]
    E -->|"No"| G["Use unlimited rate"]
    D --> H["Add rate limiter for source"]
    F --> H
    G --> H
    H --> I{"More sources?"}
    I -->|"Yes"| B
    I -->|"No"| J["Return MultiRateLimiter"]
```
Sources: [pkg/subscraping/agent.go:133-137]()

Rate limiters can be configured in several ways:
*   Global rate limit applied to all sources
*   Custom rate limits for specific sources
*   Unlimited rate for sources without specified limits

Sources: [pkg/subscraping/agent.go:133-137]()

## Session Usage in Sources

Sources use the Session object to make HTTP requests and extract subdomains from responses. Each source implements the `Source` interface and receives a `Session` object when its `Run` method is called.
[pkg/subscraping/types.go:52]()

```mermaid
sequenceDiagram
    participant PA as "PassiveAgent"
    participant S as "Source"
    participant SE as "Session"
    participant RL as "MultiRateLimiter / RequestLimiter"
    participant EX as "SubdomainExtractor"
    
    PA->>SE: Create new Session (NewSession)
    PA->>+S: Run(ctx, domain, session)
    S->>+SE: SimpleGet(ctx, url) or HTTPRequest(...)
    SE->>+RL: Take(sourceName) or Wait(ctx, sourceName)
    RL-->>-SE: Token granted (or waits)
    SE->>SE: Make HTTP request (client.Do)
    SE-->>-S: HTTP Response
    S->>+SE: Extractor.Extract(responseText)
    SE->>EX: Process response text
    EX-->>S: Found subdomains
    S-->>-PA: Return Results via channel
    PA->>SE: Close()
    SE->>RL: Stop()
```
Sources: [pkg/subscraping/types.go:52](), [pkg/subscraping/agent.go:45-85](), [pkg/subscraping/agent.go:87-105](), [pkg/subscraping/agent.go:108-144](), [pkg/subscraping/agent.go:165-171]()

When a source uses the Session:

1.  It typically makes HTTP requests to its API endpoint.
2.  The Session handles rate limiting transparently.
3.  The source can use the Session's `Extractor` to find subdomains in responses.
4.  The source returns found subdomains through a channel to the Passive Agent.

Sources: [pkg/subscraping/types.go:52](), [pkg/subscraping/types.go:91](), [pkg/subscraping/agent.go:81-82]()

## Session Lifecycle

The Session has a defined lifecycle managed by the Passive Agent:

1.  **Creation**: When enumeration begins for a domain, a new Session is created [pkg/subscraping/agent.go:45]().
2.  **Usage**: Multiple sources use the Session concurrently during enumeration.
3.  **Cleanup**: After enumeration completes, the Session is closed.

The `Close` method ensures proper cleanup by:
*   Stopping the `MultiRateLimiter` [pkg/subscraping/agent.go:167-168]().
*   Closing idle connections in the HTTP client [pkg/subscraping/agent.go:170]().

This prevents resource leaks and ensures the system remains efficient during long-running operations.
The `TestSessionIdleConnectionLifecycle` test confirms that `session.Close()` releases idle connections.
[pkg/subscraping/agent_connection_test.go:114-139]()

Sources: [pkg/subscraping/agent.go:165-171](), [pkg/subscraping/agent_connection_test.go:114-139]()

## Error Handling and Response Management

The Session includes several mechanisms for error handling and response management:

1.  **HTTP Request Wrapper**: Checks status codes and logs detailed information for non-200 responses [pkg/subscraping/agent.go:184-192]().
2.  **Context Management**: All requests support context for timeout and cancellation [pkg/subscraping/agent.go:109]().
3.  **Response Discarding**: The `DiscardHTTPResponse` method ensures responses are properly closed and their bodies are read to completion, preventing connection leaks [pkg/subscraping/agent.go:147-162]().
4.  **Limited Response Body**: The `limitedResponseBody` and `LimitResponseBody` functions ensure that at most `MaxResponseBodySize` bytes are read from a response body, preventing OOM issues from malicious or oversized upstream responses [pkg/subscraping/agent.go:25-42](), [pkg/subscraping/agent.go:181]().

These mechanisms ensure that:
*   Failed requests don't crash the application.
*   Resources are properly released.
*   Debug information is available when needed.
*   Memory consumption is controlled when processing large responses.

Sources: [pkg/subscraping/agent.go:25-42](), [pkg/subscraping/agent.go:109](), [pkg/subscraping/agent.go:147-162](), [pkg/subscraping/agent.go:181](), [pkg/subscraping/agent.go:184-192]()

## Relation to Other Components

The Session component sits at the intersection of several SubFinder subsystems:

```mermaid
graph TD
    subgraph "Runner System"
        Runner["Runner"]
    end
    
    subgraph "Passive Enumeration"
        PassiveAgent["passive.Agent"]
        Source["subscraping.Source (40+)"]
        Session["subscraping.Session"]
        MultiLimiter["ratelimit.MultiLimiter"]
        RequestLimiter["subscraping.RequestLimiter"]
        Extractor["subscraping.SubdomainExtractor"]
    end
    
    Runner --> PassiveAgent
    PassiveAgent --> Session : creates (NewSession)
    PassiveAgent --> Source : manages
    Source --> Session : uses (Run method)
    Session --> MultiLimiter : contains
    Session --> RequestLimiter : contains (optional)
    Session --> Extractor : contains
```
Sources: [pkg/subscraping/agent.go:45-85](), [pkg/subscraping/types.go:52](), [pkg/subscraping/types.go:91](), [pkg/subscraping/types.go:97-100]()

---

# Page: Subdomain Extraction

# Subdomain Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/subscraping/extractor.go](pkg/subscraping/extractor.go)
- [pkg/subscraping/extractor_test.go](pkg/subscraping/extractor_test.go)
- [pkg/subscraping/utils.go](pkg/subscraping/utils.go)

</details>



This page details the subdomain extraction mechanism used by Subfinder. After a passive source queries an external API and receives a raw response, this component is responsible for identifying and extracting valid subdomains belonging to the target domain from that response. It uses regular expressions for efficient pattern matching and includes normalization steps and edge case handling to ensure accuracy.

## RegexSubdomainExtractor

The core component for subdomain extraction is the `RegexSubdomainExtractor` struct [pkg/subscraping/extractor.go:9-11](). This struct holds a compiled regular expression that is specifically tailored for the target domain.

### Initialization

A `RegexSubdomainExtractor` instance is created using the `NewSubdomainExtractor` function [pkg/subscraping/extractor.go:15-24](). This function takes the target domain as input and constructs a regular expression.

The regex pattern used is `(?i)[a-zA-Z0-9\*_.-]+\.` + `regexp.QuoteMeta(domain)` [pkg/subscraping/extractor.go:19]().
- `(?i)`: Makes the match case-insensitive.
- `[a-zA-Z0-9\*_.-]+`: Matches one or more characters that can be part of a subdomain label (alphanumeric, asterisk `*`, underscore `_`, hyphen `-`, or dot `.`). This broadly captures potential subdomain prefixes.
- `\.`: Matches a literal dot, separating the subdomain from the main domain.
- `regexp.QuoteMeta(domain)`: This is crucial. It escapes any special regular expression characters in the provided `domain` string. For example, if the domain is `example.com`, `QuoteMeta` will convert the `.` to `\.`, ensuring that the regex matches `example.com` literally and not `exampleXcom` (where `.` would match any character) [pkg/subscraping/extractor_test.go:54-57]().

```go
// pkg/subscraping/extractor.go
func NewSubdomainExtractor(domain string) (*RegexSubdomainExtractor, error) {
	// QuoteMeta escapes the domain so its dots (and any other metacharacters)
	// are matched literally. Without this, "example.com" also matches text like
	// "exampleXcom" because "." means "any character" in a regex.
	extractor, err := regexp.Compile(`(?i)[a-zA-Z0-9\*_.-]+\.` + regexp.QuoteMeta(domain))
	if err != nil {
		return nil, err
	}
	return &RegexSubdomainExtractor{extractor: extractor}, nil
}
```

Sources:
- [pkg/subscraping/extractor.go:15-24]()
- [pkg/subscraping/extractor_test.go:54-57]()

### Extraction Process

The `Extract` method [pkg/subscraping/extractor.go:26-43]() is responsible for finding all occurrences of subdomains within a given text.

1.  **Find All Matches**: It uses `re.extractor.FindAllStringIndex(text, -1)` to find all non-overlapping matches of the compiled regex in the input `text`. This returns a slice of `[start, end]` integer pairs representing the byte indices of each match [pkg/subscraping/extractor.go:28]().
2.  **Iterate and Validate**: For each potential match:
    *   **Apex Domain Check**: The `hostnameContinues` helper function is called [pkg/subscraping/extractor.go:34](). This is a critical step to prevent false positives where the matched string is only a prefix of a longer hostname belonging to a different apex domain (e.g., `foo.example.com` found within `foo.example.com.evil.org`) [pkg/subscraping/extractor_test.go:63-68](). If the hostname continues beyond the target domain, the match is skipped.
    *   **Normalization**: Valid matches are converted to lowercase using `strings.ToLower` [pkg/subscraping/extractor.go:40]().
    *   **String Cloning**: `strings.Clone` is used to create a new string for the subdomain. This prevents the extracted subdomain string from holding a reference to the entire (potentially large) input `text` backing array, which could lead to memory inefficiencies [pkg/subscraping/extractor.go:38-40]().
3.  **Return Results**: A slice of unique, normalized subdomain strings is returned.

```go
// pkg/subscraping/extractor.go
func (re *RegexSubdomainExtractor) Extract(text string) []string {
	indices := re.extractor.FindAllStringIndex(text, -1)
	matches := make([]string, 0, len(indices))
	for _, idx := range indices {
		// Skip matches that are only a prefix of a longer hostname, e.g.
		// "foo.example.com" found inside "foo.example.com.evil.org": these end at
		// the target domain but the host actually belongs to a different apex.
		if hostnameContinues(text, idx[1]) {
			continue
		}
		// Clone so the short subdomain doesn't keep the whole (potentially large)
		// text backing array alive: strings.ToLower returns the input unchanged
		// when it is already lowercase, which is the common case for hostnames.
		matches = append(matches, strings.Clone(strings.ToLower(text[idx[0]:idx[1]])))
	}
	return matches
}
```

Sources:
- [pkg/subscraping/extractor.go:26-43]()
- [pkg/subscraping/extractor_test.go:63-68]()

### Edge Case Handling: `hostnameContinues`

The `hostnameContinues` function [pkg/subscraping/extractor.go:49-61]() is crucial for filtering out invalid matches. Its purpose is to determine if a potential subdomain match is actually part of a larger, different domain.

**Diagram: `hostnameContinues` Logic**
```mermaid
graph TD
    A["Start hostnameContinues(text, end)"] --> B{{"end >= len(text)"}};
    B -- Yes --> C["Return false"];
    B -- No --> D["b = text[end]"];
    D --> E{{"isLabelByte(b)"}};
    E -- Yes --> F["Return true"];
    E -- No --> G{{"b == '.'"}};
    G -- Yes --> H{{"end+1 < len(text) AND isLabelStart(text[end+1])"}};
    H -- Yes --> I["Return true"];
    H -- No --> J["Return false"];
    G -- No --> J;
```
Sources:
- [pkg/subscraping/extractor.go:49-61]()

**Logic Breakdown:**
1.  **End of Text**: If `end` is at or beyond the end of the `text`, there's nothing more to check, so it returns `false` [pkg/subscraping/extractor.go:50-52]().
2.  **Next Character is a Label Byte**: If the character immediately following the match (`text[end]`) is a valid label byte (alphanumeric, hyphen, or underscore), it means the hostname continues, and thus the current match is invalid (e.g., `notexample.com` when looking for `example.com`) [pkg/subscraping/extractor.go:53-55]().
3.  **Next Character is a Dot**: If the character is a dot (`.`), it checks if there's another character after the dot (`end+1 < len(text)`) and if that character is a valid label start character (`isLabelStart(text[end+1])`). If both are true, it indicates that the hostname continues with another label (e.g., `.evil.org` in `foo.example.com.evil.org`), making the current match invalid [pkg/subscraping/extractor.go:57-59]().
    *   A single trailing dot (e.g., `host.example.com.`) is tolerated and does not cause the match to be rejected, as this is a valid FQDN form [pkg/subscraping/extractor.go:48](). The `hostnameContinues` function specifically checks for a *label* after the dot.
4.  **Otherwise**: If none of the above conditions are met, the hostname does not continue in a way that invalidates the match, and `false` is returned [pkg/subscraping/extractor.go:60]().

The `isLabelByte` [pkg/subscraping/extractor.go:63-65]() and `isLabelStart` [pkg/subscraping/extractor.go:67-69]() helper functions define what constitutes a valid character in a DNS label.

Sources:
- [pkg/subscraping/extractor.go:49-61]()
- [pkg/subscraping/extractor.go:63-65]()
- [pkg/subscraping/extractor.go:67-69]()

### Data Flow

The `RegexSubdomainExtractor` is instantiated once per target domain by the `subscraping.Session` object [pkg/subscraping/session.go](). Each passive source implementation then uses this shared extractor to process its raw API responses.

**Diagram: Subdomain Extraction Data Flow**
```mermaid
graph TD
    A["PassiveSource.Run()"] --> B["Fetch Raw API Response"];
    B --> C["subscraping.Session.Extractor"];
    C --> D["RegexSubdomainExtractor.Extract(rawText)"];
    D --> E{"hostnameContinues() Check"};
    E -- Valid Match --> F["Normalize (ToLower, Clone)"];
    E -- Invalid Match --> G["Discard"];
    F --> H["Add to Results List"];
    H --> I["Return []string (Subdomains)"];
    I --> J["PassiveSource Reports Results"];
```
Sources:
- [pkg/subscraping/extractor.go:26-43]()
- [pkg/subscraping/extractor.go:49-61]()
- [pkg/subscraping/session.go]() (conceptual usage)

### Test Cases

The `extractor_test.go` file [pkg/subscraping/extractor_test.go]() contains various test cases that validate the behavior of the `RegexSubdomainExtractor`, covering:
*   Simple and multi-level subdomains [pkg/subscraping/extractor_test.go:18-28]()
*   Case normalization [pkg/subscraping/extractor_test.go:33-35]()
*   Wildcard preservation [pkg/subscraping/extractor_test.go:36-39]()
*   Multiple subdomains in a single text blob [pkg/subscraping/extractor_test.go:41-45]()
*   Handling of trailing dots (FQDN form) [pkg/subscraping/extractor_test.go:48-51]()
*   Ensuring domain dots are literal (not regex wildcards) [pkg/subscraping/extractor_test.go:54-57]()
*   Rejecting subdomains that are prefixes of other apex domains [pkg/subscraping/extractor_test.go:63-68]()
*   Rejecting longer labels ending in the domain [pkg/subscraping/extractor_test.go:70-73]()

Sources:
- [pkg/subscraping/extractor_test.go:10-75]()

---

# Page: API Key Configuration

# API Key Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/runner/options.go](pkg/runner/options.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



## Purpose and Scope

This document describes how to configure API keys for subfinder's data sources. Many of subfinder's 46+ sources require authentication via API keys to access their services. This page covers the configuration file format, environment variable naming conventions, the key distribution mechanism, and provides a high-level overview of how keys are handled.

For information about general configuration options (resolvers, timeouts, output settings), see [Configuration System](#2.1). For details about how sources use these keys during enumeration, see [Source Implementations](#3.3).

---

## Overview

Subfinder supports two primary methods for providing API keys to sources:

1.  **`provider-config.yaml` file** - A YAML configuration file that maps source names to API key arrays.
2.  **Environment variables** - Individual environment variables following the pattern `{SOURCENAME}_API_KEY`.

The key distribution system reads from both sources and provides the keys to each data source implementation via the `subscraping.Source` interface.

Sources: [pkg/runner/config.go:1-56](), [pkg/passive/sources.go:177-184]()

---

## Configuration Architecture

The following diagram illustrates the high-level flow of API keys from configuration sources to individual source implementations within `subfinder`.

### API Key Configuration Flow
```mermaid
flowchart TD
    subgraph "Configuration Inputs"
        A[("`provider-config.yaml`")]
        B[("Environment Variables<br/>`{SOURCENAME}_API_KEY`")]
    end

    subgraph "Subfinder Core"
        C["`runner.Options.ProviderConfig`<br/>(Path to config file)"]
        D["`runner.UnmarshalFrom()`<br/>`pkg/runner/config.go:38-55`"]
        E["`passive.New()`<br/>`pkg/passive/sources.go:128-190`"]
        F["`subscraping.Source.AddApiKeys()`<br/>`pkg/subscraping/types.go:73`"]
    end

    subgraph "Source Implementations"
        G["Individual `subscraping.Source` instances<br/>(e.g., `github.Source`, `shodan.Source`)"]
        H["Internal `apiKeys []string` field"]
        I["`subscraping.PickRandom()`<br/>(Key selection for requests)"]
    end

    A -- "Path specified by -pc or env var" --> C
    C -- "Read file" --> D
    D -- "Injects keys into sources" --> F
    B -- "Read by `passive.New()`" --> E
    E -- "Injects keys into sources" --> F
    F -- "Stores keys" --> H
    H -- "Used by `Run()` method" --> I
    I -- "API Key for request" --> G
```
**Configuration Loading Flow**: The system first attempts to load keys from `provider-config.yaml` via `UnmarshalFrom()` [pkg/runner/config.go:38-55](), then supplements with environment variables in `passive.New()` [pkg/passive/sources.go:177-184](). Both methods call `AddApiKeys()` [pkg/subscraping/types.go:73]() on sources that require them.

Sources: [pkg/runner/config.go:15-55](), [pkg/passive/sources.go:177-184](), [pkg/subscraping/types.go:36-77]()

---

## Provider Configuration File

### File Location

The provider configuration file is typically located at:
-   Linux/macOS: `$HOME/.config/subfinder/provider-config.yaml`
-   Windows: `%USERPROFILE%\.config\subfinder\provider-config.yaml`

The default location is defined by `defaultProviderConfigLocation` [pkg/runner/options.go:29](). This location can be overridden using:
-   The `-pc` / `--provider-config` CLI flag [pkg/runner/options.go:94]()
-   The `SUBFINDER_PROVIDER_CONFIG` environment variable [pkg/runner/options.go:29]()

Sources: [pkg/runner/options.go:27-30]()

### File Format

The `provider-config.yaml` file uses a simple YAML structure mapping lowercase source names to arrays of API keys.

```yaml
alienvault: []
bevigil:
  - api_key_here
binaryedge: []
c99:
  - api_key_1
  - api_key_2
censys:
  - api_id:api_secret
chaos:
  - pdcp_api_key
facebook:
  - app_id:app_secret
github:
  - ghp_token1
  - ghp_token2
shodan:
  - shodan_api_key
virustotal:
  - vt_api_key
```

**Key Points**:
-   Source names must be lowercase.
-   Each source accepts an array of keys (for rotation/redundancy).
-   Empty arrays (`[]`) indicate the source requires keys but none are configured.
-   Some sources require composite credentials (e.g., `censys` uses `id:secret` format).

Sources: [pkg/runner/config.go:26-34]()

### Generating a Template

Subfinder can generate a template `provider-config.yaml` file containing all sources that require API keys. This is done by running `subfinder` with the `-lpc` flag (List Provider Config).

```bash
subfinder -lpc
```

This command creates a file with empty arrays for all sources where `KeyRequirement()` [pkg/subscraping/types.go:67]() indicates `RequiredKey` or `OptionalKey`, as implemented in `createProviderConfigYAML()` [pkg/runner/config.go:15-38]().

Sources: [pkg/runner/config.go:15-38](), [pkg/subscraping/types.go:67]()

---

## Key Loading and Distribution

### Provider Config Loading

The `UnmarshalFrom()` function [pkg/runner/config.go:38-53]() reads the `provider-config.yaml` file and distributes keys to sources.

### `UnmarshalFrom()` Key Loading Process
```mermaid
sequenceDiagram
    participant Runner as "runner.Runner"
    participant UnmarshalFrom as "UnmarshalFrom()<br/>`pkg/runner/config.go:38-53`"
    participant LoadProviderConfig as "loadProviderConfig()<br/>`pkg/runner/config.go:55-65`"
    participant FileUtil as "fileutil.SubstituteConfigFromEnvVars()<br/>`pkg/runner/config.go:56`"
    participant YAMLDecoder as "yaml.NewDecoder().Decode()"
    participant AllSources as "passive.AllSources"
    participant Source as "subscraping.Source"
    
    Runner->>UnmarshalFrom: Call `UnmarshalFrom(configFilePath)`
    UnmarshalFrom->>LoadProviderConfig: Call `loadProviderConfig(configFilePath)`
    LoadProviderConfig->>FileUtil: Read file and substitute environment variables
    FileUtil-->>LoadProviderConfig: `io.Reader` with substituted content
    LoadProviderConfig->>YAMLDecoder: Decode `io.Reader` into `sourceApiKeysMap`
    YAMLDecoder-->>LoadProviderConfig: `map[string][]string` (sourceName -> API keys)
    LoadProviderConfig-->>UnmarshalFrom: `sourceApiKeysMap`
    
    loop For each `source` in `passive.AllSources`
        UnmarshalFrom->>Source: `source.Name()`
        UnmarshalFrom->>Source: `source.AddApiKeys(apiKeys)` if keys exist for source
        Note over Source: Internal `apiKeys` field is populated
    end
```

**Environment Variable Substitution**: The `fileutil.SubstituteConfigFromEnvVars()` function [pkg/runner/config.go:56]() allows embedding environment variables in the YAML file using the syntax `${VARIABLE_NAME}`. This enables dynamic configuration of API keys within the YAML file.

Sources: [pkg/runner/config.go:38-65]()

### Environment Variable Loading

In addition to the `provider-config.yaml` file, `passive.New()` [pkg/passive/sources.go:128-190]() automatically checks for environment variables.

```go
// From pkg/passive/sources.go:177-184
for _, source := range sources {
    if source.NeedsKey() { // Deprecated: Use KeyRequirement()
        if apiKey := os.Getenv(fmt.Sprintf("%s_API_KEY", strings.ToUpper(source.Name()))); apiKey != "" {
            source.AddApiKeys([]string{apiKey})
        }
    }
}
```

**Environment Variable Format**: `{SOURCENAME}_API_KEY` where `SOURCENAME` is the uppercase source name.

Examples:
-   `GITHUB_API_KEY=ghp_token123`
-   `SHODAN_API_KEY=shodan_key456`
-   `VIRUSTOTAL_API_KEY=vt_key789`

**Priority**: Environment variables are loaded **after** `provider-config.yaml`, so they supplement (not replace) file-based configuration. If keys exist in both sources, all keys are added to the source's key pool.

Sources: [pkg/passive/sources.go:177-184]()

---

## Source-Level Key Handling

### The `Source` Interface

All sources implement the `subscraping.Source` interface [pkg/subscraping/types.go:48-77](), which defines the API key contract:

```go
// From pkg/subscraping/types.go:48-77
type Source interface {
	// ... other methods ...
	// KeyRequirement returns the API key requirement level for this source
	KeyRequirement() KeyRequirement

	// NeedsKey returns true if the source requires an API key.
	// Deprecated: Use KeyRequirement() instead for more granular control.
	NeedsKey() bool

	AddApiKeys([]string)
	// ... other methods ...
}
```

The `KeyRequirement()` method [pkg/subscraping/types.go:67]() provides granular control over whether a key is `NoKey`, `OptionalKey`, or `RequiredKey` [pkg/subscraping/types.go:39-45](). The `NeedsKey()` method [pkg/subscraping/types.go:71]() is deprecated in favor of `KeyRequirement()`. The `AddApiKeys()` method [pkg/subscraping/types.go:73]() is responsible for receiving and storing the provided API keys.

Sources: [pkg/subscraping/types.go:39-77]()

### Typical Source Implementation Pattern

Most sources follow this pattern for key handling:

### Source Key Handling
```mermaid
flowchart LR
    subgraph "Source Structure"
        A[/"`Source` struct"/]
        A -- "contains" --> B["`apiKeys []string`"]
    end

    subgraph "Interface Methods"
        C["`KeyRequirement()`<br/>(e.g., returns `RequiredKey`)"]
        D["`AddApiKeys(keys []string)`<br/>(populates `apiKeys` field)"]
    end

    subgraph "Runtime Usage"
        E["`Run()` method execution"]
        E -- "calls" --> F["`subscraping.PickRandom(s.apiKeys, s.Name())`"]
        F -- "returns" --> G{"API Key or empty string"}
        G -- "If empty" --> H["Source is skipped<br/>(e.g., `s.skipped = true`)"]
        G -- "If key exists" --> I["Use key in API request"]
    end

    C --> E
    D --> B
    B --> F
```

**Example from `robtex` source** [pkg/subscraping/sources/robtex/robtext.go:23-53]():
```go
type Source struct {
    apiKeys   []string  // Stores keys
    // ... other fields
}

func (s *Source) KeyRequirement() subscraping.KeyRequirement {
	return subscraping.RequiredKey
}

func (s *Source) AddApiKeys(keys []string) {
    s.apiKeys = keys
}

func (s *Source) Run(ctx context.Context, domain string, session *subscraping.Session) <-chan subscraping.Result {
    // ...
    randomApiKey := subscraping.PickRandom(s.apiKeys, s.Name())
    if randomApiKey == "" {
        s.skipped = true
        return results
    }
    // Use randomApiKey in API requests
}
```

**Key Rotation**: The `subscraping.PickRandom()` function randomly selects a key from the array, enabling simple round-robin distribution when multiple keys are configured.

Sources: [pkg/subscraping/sources/robtex/robtext.go:23-141](), [pkg/subscraping/sources/onyphe/onyphe.go:34-58](), [pkg/subscraping/sources/windvane/windvane.go:36-59]()

---

## Keyed vs Keyless Sources

For a detailed catalog of which sources require, optionally use, or need no API keys, referencing `KeyRequirement` labels and the authentication/no-authentication test suites, see [Keyed vs Keyless Sources](#4.2).

---

## Practical Examples

### Example 1: Basic Configuration File

```yaml
# ~/.config/subfinder/provider-config.yaml
github:
  - ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxx
shodan:
  - SHODAN_API_KEY_HERE
virustotal:
  - VT_API_KEY_HERE
censys:
  - censys_api_id:censys_api_secret
chaos:
  - pdcp_key_from_chaos_dashboard
```

Usage:
```bash
subfinder -d example.com -pc ~/.config/subfinder/provider-config.yaml
```

### Example 2: Using Environment Variables

```bash
export GITHUB_API_KEY=ghp_token123
export SHODAN_API_KEY=shodan_key456
export VIRUSTOTAL_API_KEY=vt_key789

subfinder -d example.com
# Keys are automatically loaded from environment variables
```

### Example 3: Multiple Keys for Load Distribution

```yaml
github:
  - ghp_token_account_1
  - ghp_token_account_2
  - ghp_token_account_3
shodan:
  - shodan_key_1
  - shodan_key_2
```

The `subscraping.PickRandom()` function will randomly select one key per execution, distributing load across multiple API accounts.

### Example 4: Mixed Configuration

```yaml
# provider-config.yaml with environment variable substitution
github:
  - ${GITHUB_TOKEN_1}
  - ${GITHUB_TOKEN_2}
shodan:
  - hardcoded_shodan_key
```

```bash
export GITHUB_TOKEN_1=ghp_first_token
export GITHUB_TOKEN_2=ghp_second_token

# Additional key via environment variable
export VIRUSTOTAL_API_KEY=vt_key

subfinder -d example.com -pc provider-config.yaml
# GitHub gets 2 keys from file substitution
# Shodan gets 1 key from file
# VirusTotal gets 1 key from environment variable
```

Sources: [pkg/runner/config.go:38-42](), [pkg/passive/sources.go:177-184]()

---

## Summary

The API key configuration system in subfinder provides flexible authentication management through:

1.  **Dual Configuration Sources**: YAML files and environment variables both contribute to the key pool.
2.  **Interface-Based Design**: The `subscraping.Source` interface defines `KeyRequirement()` and `AddApiKeys()` for consistent key handling.
3.  **Automatic Distribution**: Keys are automatically distributed to sources during initialization in `UnmarshalFrom()` [pkg/runner/config.go:38-53]() and `passive.New()` [pkg/passive/sources.go:177-184]().
4.  **Load Balancing**: Multiple keys per source enable simple rotation via `subscraping.PickRandom()`.
5.  **Graceful Degradation**: Sources without required keys are skipped rather than causing enumeration failure.

For more detailed information on the `provider-config.yaml` file, including its generation and environment variable substitution, see [Provider Config File](#4.1). For a comprehensive list and categorization of sources based on their API key requirements, see [Keyed vs Keyless Sources](#4.2).

---

# Page: Provider Config File

# 4.1. Provider Config File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/runner/config.go](pkg/runner/config.go)
- [pkg/runner/config_concurrency_test.go](pkg/runner/config_concurrency_test.go)
- [pkg/subscraping/types.go](pkg/subscraping/types.go)

</details>



The `provider-config.yaml` file is central to managing API keys for various subdomain enumeration sources within Subfinder. This page details its generation, how environment variables are substituted, and the mechanism by which API keys are injected into the `subscraping.Source` implementations.

### Provider Config File Generation

When Subfinder is run, if a `provider-config.yaml` file does not exist, it can be automatically generated. This generated file serves as a template, listing all sources that either `subscraping.RequiredKey` or `subscraping.OptionalKey` [pkg/subscraping/types.go:43-44](). For each such source, an empty list is provided, indicating where API keys should be placed.

The `createProviderConfigYAML` function [pkg/runner/config.go:16-38]() is responsible for this generation. It iterates through `passive.AllSources` [pkg/runner/config.go:29](), checks their `KeyRequirement()` [pkg/runner/config.go:30](), and populates a map (`sourcesRequiringApiKeysMap`) with source names as keys and empty string slices as values. This map is then marshaled into YAML format and written to the specified `configFilePath` [pkg/runner/config.go:37]().

```mermaid
graph TD
    A[Subfinder Execution] --> B{provider-config.yaml exists?};
    B -- No --> C[Call createProviderConfigYAML(configFilePath)];
    C --> D[Iterate passive.AllSources];
    D --> E{Source.KeyRequirement() == RequiredKey or OptionalKey?};
    E -- Yes --> F[Add source.Name() to map with empty key list];
    F --> D;
    D -- End Iteration --> G[Marshal map to YAML];
    G --> H[Write YAML to configFilePath];
    H --> I[provider-config.yaml created];
    B -- Yes --> J[Load existing provider-config.yaml];
```
**Diagram: Provider Config File Generation Flow**
Sources: [pkg/runner/config.go:16-38]()

### Environment Variable Substitution

Before the `provider-config.yaml` is parsed, Subfinder performs environment variable substitution. This allows users to define API keys as environment variables, preventing sensitive information from being hardcoded directly into the configuration file.

The `loadProviderConfig` function [pkg/runner/config.go:55-65]() is responsible for loading the configuration. It utilizes `fileutil.SubstituteConfigFromEnvVars(file)` [pkg/runner/config.go:56]() to read the file and replace any `${ENV_VAR_NAME}` or `$ENV_VAR_NAME` placeholders with their corresponding environment variable values. After substitution, the content is decoded from YAML into a `map[string][]string` [pkg/runner/config.go:61]().

### API Key Injection into Sources

Once the `provider-config.yaml` (with environment variables substituted) is loaded, the API keys are injected into the respective `subscraping.Source` implementations. This process is handled by the `UnmarshalFrom` function [pkg/runner/config.go:41-53]().

`UnmarshalFrom` first calls `loadProviderConfig` [pkg/runner/config.go:42]() to get the map of source names to API keys. It then iterates through `passive.AllSources` [pkg/runner/config.go:43](). For each source, it retrieves its name, and if API keys are present in the loaded map for that source, it calls the `source.AddApiKeys(apiKeys)` method [pkg/runner/config.go:48]().

The `AddApiKeys` method is part of the `subscraping.Source` interface [pkg/subscraping/types.go:73](), meaning every source implementation that requires API keys must implement this method to receive and store them.

```mermaid
graph TD
    A[Subfinder Initialization] --> B[Call UnmarshalFrom(providerConfigFile)];
    B --> C[Call loadProviderConfig(providerConfigFile)];
    C --> D[fileutil.SubstituteConfigFromEnvVars(providerConfigFile)];
    D --> E[Read file content with env var substitution];
    E --> F[yaml.NewDecoder().Decode(sourceApiKeysMap)];
    F --> G[Return sourceApiKeysMap];
    G --> H[Iterate passive.AllSources];
    H --> I{sourceName in sourceApiKeysMap?};
    I -- Yes --> J[Call source.AddApiKeys(apiKeys)];
    J --> H;
    H -- End Iteration --> K[API keys injected into sources];
```
**Diagram: API Key Injection Flow**
Sources: [pkg/runner/config.go:41-53](), [pkg/runner/config.go:55-65](), [pkg/subscraping/types.go:73]()

### Example `provider-config.yaml` Structure

A typical `provider-config.yaml` might look like this:

```yaml
# provider-config.yaml
shodan:
  - "YOUR_SHODAN_API_KEY_1"
  - "YOUR_SHODAN_API_KEY_2"
virustotal:
  - "YOUR_VIRUSTOTAL_API_KEY"
github:
  - "YOUR_GITHUB_TOKEN"
  - "${GITHUB_TOKEN_ENV}" # Example of environment variable substitution
```

In this example, `shodan`, `virustotal`, and `github` are source names. Each source can accept one or more API keys. The `github` source demonstrates how an API key can be pulled from an environment variable named `GITHUB_TOKEN_ENV`.

### `subscraping.Source` Interface and `AddApiKeys`

The `subscraping.Source` interface defines the contract for all passive subdomain sources [pkg/subscraping/types.go:48-77](). A crucial method for API key management is `AddApiKeys([]string)` [pkg/subscraping/types.go:73](). This method is called by the `runner.UnmarshalFrom` function to provide the source with the configured API keys.

For example, a custom `providerSource` used in tests demonstrates this:
```go
// pkg/runner/config_concurrency_test.go:15-31
type providerSource struct {
	delayedSource
	keys     []string
	observed []string
}

func (*providerSource) Name() string                               { return "testprovider" }
func (*providerSource) KeyRequirement() subscraping.KeyRequirement { return subscraping.RequiredKey }
func (*providerSource) NeedsKey() bool                             { return true }
func (s *providerSource) AddApiKeys(keys []string)                 { s.keys = slices.Clone(keys) }
func (s *providerSource) Run(_ context.Context, domain string, _ *subscraping.Session) <-chan subscraping.Result {
	results := make(chan subscraping.Result, 1)
	defer close(results)
	s.observed = append(s.observed, s.keys...)
	results <- subscraping.Result{Source: s.Name(), Value: "www." + domain}
	return results
}
```
In this test implementation, the `AddApiKeys` method simply clones the provided keys into the `s.keys` field [pkg/runner/config_concurrency_test.go:24](), making them available for use within the `Run` method [pkg/runner/config_concurrency_test.go:25-31](). This pattern is followed by all actual source implementations that require API keys.

Sources:
[pkg/subscraping/types.go:43-44]()
[pkg/runner/config.go:16-38]()
[pkg/runner/config.go:29]()
[pkg/runner/config.go:30]()
[pkg/runner/config.go:37]()
[pkg/runner/config.go:55-65]()
[pkg/runner/config.go:56]()
[pkg/runner/config.go:61]()
[pkg/runner/config.go:41-53]()
[pkg/runner/config.go:42]()
[pkg/runner/config.go:43]()
[pkg/runner/config.go:48]()
[pkg/subscraping/types.go:73]()
[pkg/subscraping/types.go:48-77]()
[pkg/runner/config_concurrency_test.go:15-31]()
[pkg/runner/config_concurrency_test.go:24]()
[pkg/runner/config_concurrency_test.go:25-31]()

---

# Page: Keyed vs Keyless Sources

# Keyed vs Keyless Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/main.go](examples/main.go)
- [pkg/passive/doc.go](pkg/passive/doc.go)
- [pkg/passive/sources_w_auth_test.go](pkg/passive/sources_w_auth_test.go)
- [pkg/passive/sources_wo_auth_test.go](pkg/passive/sources_wo_auth_test.go)
- [pkg/subscraping/sources/censys/censys.go](pkg/subscraping/sources/censys/censys.go)
- [pkg/subscraping/sources/censys/censys_test.go](pkg/subscraping/sources/censys/censys_test.go)
- [pkg/subscraping/sources/scanmalware/scanmalware.go](pkg/subscraping/sources/scanmalware/scanmalware.go)
- [pkg/subscraping/sources/scanmalware/scanmalware_test.go](pkg/subscraping/sources/scanmalware/scanmalware_test.go)

</details>



This page catalogs the subdomain enumeration sources within Subfinder based on their API key requirements. It details which sources require an API key, which can optionally use one, and which operate without any authentication. This classification is crucial for users configuring `provider-config.yaml` and for understanding the behavior of different sources during enumeration. We will reference the `KeyRequirement` enum and the dedicated test suites for sources with and without authentication.

## Source Key Requirements

Each passive source in Subfinder implements the `subscraping.Source` interface, which includes methods to declare its API key needs:
- `KeyRequirement() subscraping.KeyRequirement`: Returns an enum value indicating the key requirement.
- `NeedsKey() bool`: A convenience method that returns `true` if `KeyRequirement()` is `subscraping.RequiredKey`.

The `subscraping.KeyRequirement` enum defines three states:
- `NoKey`: The source does not require or use an API key.
- `OptionalKey`: The source can function without a key but gains additional capabilities (e.g., higher rate limits, more results) if a key is provided.
- `RequiredKey`: The source absolutely requires an API key to function. If no key is provided, the source will be skipped.

For example, the `censys` source explicitly declares its key requirement:
```go
// pkg/subscraping/sources/censys/censys.go
func (s *Source) KeyRequirement() subscraping.KeyRequirement {
	return subscraping.RequiredKey
}

func (s *Source) NeedsKey() bool {
	return s.KeyRequirement() == subscraping.RequiredKey
}
```
[pkg/subscraping/sources/censys/censys.go:212-218]()

If a source like `censys` does not have an API key configured, its `Run` method will detect this and set the `Skipped` flag in its statistics:
```go
// pkg/subscraping/sources/censys/censys.go
		randomApiKey := subscraping.PickRandom(apiKeys, s.Name())
		if randomApiKey.pat == "" {
			stats.Skipped = true
			return
		}
```
[pkg/subscraping/sources/censys/censys.go:101-105]()

Sources:
- [pkg/subscraping/sources/censys/censys.go:212-218]()
- [pkg/subscraping/sources/censys/censys.go:101-105]()

### Diagram: Source Key Requirement Flow

```mermaid
graph TD
    A["subscraping.Source Interface"] --> B{{"KeyRequirement()"}};
    B -- "Returns" --> C[("subscraping.KeyRequirement")];
    C -- "Possible Values" --> D1["NoKey"];
    C -- "Possible Values" --> D2["OptionalKey"];
    C -- "Possible Values" --> D3["RequiredKey"];
    D3 -- "If Key Missing" --> E["Source Skipped (stats.Skipped = true)"];
    D2 -- "If Key Missing" --> F["Source Runs (limited capacity)"];
    D2 -- "If Key Present" --> G["Source Runs (full capacity)"];
    D1 --> H["Source Runs (no key needed)"];
    B -- "Also Implements" --> I{{"NeedsKey()"}};
    I -- "Returns true if" --> D3;
```
Title: Source Key Requirement Logic
Sources:
- [pkg/subscraping/sources/censys/censys.go:212-218]()

## Keyless Sources

Keyless sources are those that do not require any API keys to operate. They typically scrape publicly available data or use APIs that do not enforce authentication. These sources are always active by default unless explicitly disabled by the user.

An example of a keyless source is `scanmalware`. Its `KeyRequirement` method returns `subscraping.NoKey`:
```go
// pkg/subscraping/sources/scanmalware/scanmalware.go
func (s *Source) KeyRequirement() subscraping.KeyRequirement {
	return subscraping.NoKey
}
```
[pkg/subscraping/sources/scanmalware/scanmalware.go:300-302]()

### Testing Keyless Sources

Subfinder includes a dedicated test suite to ensure that keyless sources function correctly without any API keys. This suite iterates through all registered sources, skips those that `NeedsKey()`, and then runs them against a test domain.

The `TestSourcesWithoutKeys` function in `pkg/passive/sources_wo_auth_test.go` performs this validation:
```go
// pkg/passive/sources_wo_auth_test.go
func TestSourcesWithoutKeys(t *testing.T) {
	// ...
	for _, source := range AllSources {
		if source.NeedsKey() || slices.Contains(ignoredSources, source.Name()) {
			continue
		}
		// ... run source ...
	}
	// ...
}
```
[pkg/passive/sources_wo_auth_test.go:21-88]()

This test ensures that sources marked as not needing a key can successfully find subdomains without any authentication configuration.

Sources:
- [pkg/subscraping/sources/scanmalware/scanmalware.go:300-302]()
- [pkg/passive/sources_wo_auth_test.go:21-88]()

## Keyed Sources

Keyed sources are those that require an API key to function. These sources typically interact with commercial APIs or services that require authentication for access. If an API key is not provided for a `RequiredKey` source, it will be skipped during enumeration.

The `censys` source is a prime example of a keyed source. It expects a Personal Access Token (PAT) and optionally an Organization ID:
```go
// pkg/subscraping/sources/censys/censys.go
type apiKey struct {
	pat   string
	orgID string
}

// AddApiKeys parses and adds API keys.
// Format: "PAT:ORG_ID" where ORG_ID is required for paid accounts.
// Example: "censys_xxx_token:12345678-91011-1213"
func (s *Source) AddApiKeys(keys []string) {
	apiKeys := subscraping.CreateApiKeys(keys, func(pat, orgID string) apiKey {
		return apiKey{pat: pat, orgID: orgID}
	})
	// Also support single PAT without org ID for free users
	for _, key := range keys {
		if !strings.Contains(key, ":") && key != "" {
			apiKeys = append(apiKeys, apiKey{pat: key, orgID: ""})
		}
	}
	s.mu.Lock()
	s.apiKeys = apiKeys
	s.mu.Unlock()
}
```
[pkg/subscraping/sources/censys/censys.go:37-40]()
[pkg/subscraping/sources/censys/censys.go:220-236]()

The `Run` method of `censys` retrieves a random API key from its configured list and uses it in the `Authorization` header:
```go
// pkg/subscraping/sources/censys/censys.go
		randomApiKey := subscraping.PickRandom(apiKeys, s.Name())
		if randomApiKey.pat == "" {
			stats.Skipped = true
			return
		}
		// ...
			headers := map[string]string{
				"Content-Type":  contentTypeJSON,
				"Authorization": authHeaderPrefix + randomApiKey.pat,
			}
			if randomApiKey.orgID != "" {
				headers[orgIDHeader] = randomApiKey.orgID
			}
```
[pkg/subscraping/sources/censys/censys.go:97-105]()
[pkg/subscraping/sources/censys/censys.go:138-145]()

### Testing Keyed Sources

Similarly, Subfinder has a test suite for sources that require API keys. The `TestSourcesWithKeys` function in `pkg/passive/sources_w_auth_test.go` ensures these sources work when keys are provided. This test relies on environment variables (e.g., `CENSYS_API_KEY`) to supply the necessary credentials.

```go
// pkg/passive/sources_w_auth_test.go
func TestSourcesWithKeys(t *testing.T) {
	// ...
	for _, source := range AllSources {
		if !source.NeedsKey() {
			continue
		}

		var apiKey string
		// ... logic to get API key from environment variable ...
		if apiKey == "" {
			fmt.Printf("Skipping %s as no API key is provided\n", source.Name())
			continue
		}
		source.AddApiKeys([]string{apiKey})
		// ... run source ...
	}
	// ...
}
```
[pkg/passive/sources_w_auth_test.go:21-82]()

This test validates that sources requiring keys can successfully enumerate subdomains when properly configured with credentials.

Sources:
- [pkg/subscraping/sources/censys/censys.go:37-40]()
- [pkg/subscraping/sources/censys/censys.go:220-236]()
- [pkg/subscraping/sources/censys/censys.go:97-105]()
- [pkg/subscraping/sources/censys/censys.go:138-145]()
- [pkg/passive/sources_w_auth_test.go:21-82]()

### Diagram: API Key Integration for a Keyed Source (Censys)

```mermaid
graph TD
    A["User Configuration (provider-config.yaml / Env Vars)"] --> B["runner.Options.ProviderConfig"];
    B --> C["runner.NewRunner()"];
    C --> D["passive.Agent Initialization"];
    D --> E["Source.AddApiKeys() (e.g., censys.Source.AddApiKeys)"];
    E -- "Stores" --> F["censys.Source.apiKeys []apiKey"];
    
    subgraph Enumeration Flow
        G["censys.Source.Run(ctx, domain, session)"] --> H{"PickRandom(apiKeys)"};
        H -- "Selected Key" --> I["apiKey{pat, orgID}"];
        I -- "If pat is empty" --> J["stats.Skipped = true; Return"];
        I -- "If pat exists" --> K["Construct HTTP Request Headers"];
        K --> L["Authorization: Bearer <PAT>"];
        K --> M["X-Organization-ID: <ORG_ID> (if present)"];
        L & M --> N["session.HTTPRequest()"];
        N --> O["Censys Platform API"];
    end
```
Title: Censys API Key Integration
Sources:
- [pkg/subscraping/sources/censys/censys.go:220-236]()
- [pkg/subscraping/sources/censys/censys.go:97-105]()
- [pkg/subscraping/sources/censys/censys.go:138-145]()
- [pkg/subscraping/sources/censys/censys.go:37-40]()
- [examples/main.go:20]()

## Summary Table of Key Requirements

The following table summarizes the key requirements for a selection of sources. This list is illustrative; for a complete and up-to-date list, refer to the source code of each implementation.

| Source Name | Key Requirement | `NeedsKey()` | Example API Key Format |
| :---------- | :-------------- | :----------- | :--------------------- |
| `censys`    | `RequiredKey`   | `true`       | `PAT:ORG_ID` or `PAT`  |
| `shodan`    | `RequiredKey`   | `true`       | `YOUR_SHODAN_API_KEY`  |
| `github`    | `OptionalKey`   | `false`      | `YOUR_GITHUB_TOKEN`    |
| `gitlab`    | `OptionalKey`   | `false`      | `YOUR_GITLAB_TOKEN`    |
| `scanmalware` | `NoKey`         | `false`      | N/A                    |
| `crtsh`     | `NoKey`         | `false`      | N/A                    |
| `waybackarchive` | `NoKey`      | `false`      | N/A                    |

Sources:
- [pkg/subscraping/sources/censys/censys.go:212-218]()
- [pkg/subscraping/sources/scanmalware/scanmalware.go:300-302]()

---

# Page: Active Resolution

# Active Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/doc.go](pkg/resolve/doc.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)

</details>



## Purpose and Scope

This document describes subfinder's **active resolution** system, which performs DNS resolution and wildcard elimination on discovered subdomains. Active resolution is an optional feature enabled with the `-nW` or `-active` flag that validates passive enumeration results by querying DNS servers directly.

**Scope**: This page covers the resolution pool architecture, wildcard detection mechanisms, DNS resolution workflows, and configuration options. For information about passive subdomain discovery (which precedes active resolution), see [Passive Subdomain Enumeration](#3). For output format options that work with active resolution (e.g., `-oI` for IP addresses), see [Output Formats](#6.1).

---

## Overview

Active resolution transforms subfinder from a passive discovery tool into a validation system that confirms subdomain existence through DNS queries. Unlike passive enumeration which collects subdomains from external sources without probing targets, active resolution directly queries DNS infrastructure to:

1. **Validate existence**: Confirm that discovered subdomains actually resolve
2. **Eliminate wildcards**: Filter out false positives from wildcard DNS records
3. **Collect IP addresses**: Optionally gather resolved IP addresses for output

The active resolution mode operates as a pipeline stage that sits between passive enumeration and output formatting.

**Key Characteristics**:
- **Optional**: Disabled by default; requires explicit `-nW` or `-active` flag
- **Concurrent**: Uses configurable thread pool (default 10 goroutines via `-t`)
- **Filterable**: Supports custom DNS resolvers via `-r` or `-rL` flags
- **Smart**: Detects and eliminates wildcard patterns automatically

Sources: [README.md:42-43](), [README.md:78-98]()

---

## Active Resolution Architecture

The active resolution system is built around the `resolve.ResolutionPool` component, which manages concurrent DNS resolution tasks with wildcard detection.

### System Components

```mermaid
graph TB
    subgraph "Enumeration Context"
        Passive["Passive Results<br/>passiveResults channel"]
        UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry"]
    end
    
    subgraph "Resolution Pool"
        Pool["resolve.ResolutionPool"]
        Tasks["Tasks Channel<br/>chan resolve.HostEntry"]
        Results["Results Channel<br/>chan resolve.Result"]
        Workers["Worker Goroutines<br/>r.options.Threads (default 10)"]
        Wildcards["Wildcard Detector<br/>InitWildcards()"]
    end
    
    subgraph "DNS Infrastructure"
        Resolver["resolve.Resolver<br/>DNS Client"]
        CustomResolvers["Custom Resolvers<br/>-r or -rL flags"]
        SystemResolvers["System Resolvers<br/>Default fallback"]
    end
    
    subgraph "Output Processing"
        FoundResults["foundResults map<br/>map[string]resolve.Result"]
        OutputWriter["OutputWriter<br/>Format results"]
    end
    
    Passive -->|"if RemoveWildcard"| UniqueMap
    UniqueMap -->|"subdomain"| Tasks
    Tasks --> Pool
    Pool --> Workers
    Workers --> Resolver
    
    CustomResolvers -.->|"configured"| Resolver
    SystemResolvers -.->|"default"| Resolver
    
    Pool -->|"InitWildcards()"| Wildcards
    Wildcards -.->|"wildcard patterns"| Workers
    
    Workers -->|"validated results"| Results
    Results --> FoundResults
    FoundResults --> OutputWriter
    
    style Pool fill:#e1f5ff,stroke:#333,stroke-width:3px
    style Wildcards fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Workers fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Component Responsibilities**:

| Component | File/Symbol | Purpose |
|-----------|-------------|---------|
| **ResolutionPool** | `resolve.ResolutionPool` | Manages concurrent DNS resolution with wildcard filtering |
| **Tasks Channel** | `resolutionPool.Tasks` | Buffered channel receiving subdomains for resolution |
| **Results Channel** | `resolutionPool.Results` | Buffered channel emitting validated results |
| **Worker Goroutines** | Controlled by `r.options.Threads` | Concurrent DNS query executors |
| **Wildcard Detector** | `InitWildcards(domain)` | Identifies wildcard DNS patterns per domain |
| **Resolver Client** | `resolve.Resolver` | DNS query execution engine |

Sources: [pkg/resolve/resolve.go:17-26](), [pkg/resolve/resolve.go:56-89]()

---

## Resolution Pool Initialization

The resolution pool is conditionally created when the `RemoveWildcard` option (mapped to `-nW`/`-active` flag) is enabled.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Options as "r.options"
    participant ResolverClient as "r.resolverClient"
    participant Pool as "ResolutionPool"
    participant Wildcard as "Wildcard Detector"
    
    Runner->>Options: Check RemoveWildcard flag
    alt RemoveWildcard == true
        Runner->>ResolverClient: NewResolutionPool(threads, removeWildcard)
        ResolverClient-->>Runner: resolutionPool
        Runner->>Pool: InitWildcards(domain)
        Pool->>Wildcard: Analyze DNS patterns
        Wildcard->>Pool: Return wildcard patterns
        alt InitWildcards error
            Pool-->>Runner: error
            Runner->>Runner: Log warning, continue
        end
        Pool-->>Runner: Ready for tasks
    else RemoveWildcard == false
        Runner->>Runner: Skip resolution pool
    end
```

**Initialization Code Flow**:

1. **Conditional Creation**: Check if `r.options.RemoveWildcard` is true
2. **Pool Instantiation**: Call `r.resolverClient.NewResolutionPool(r.options.Threads, r.options.RemoveWildcard)` [pkg/resolve/resolve.go:56-89]()
3. **Wildcard Analysis**: Execute `resolutionPool.InitWildcards(domain)` [pkg/resolve/resolve.go:92-112]()
4. **Error Handling**: Log warning if wildcard initialization fails but continue enumeration

The `NewResolutionPool` constructor accepts:
- **Threads**: Number of concurrent resolution goroutines (from `-t` flag, default 10)
- **RemoveWildcard**: Boolean flag to enable wildcard filtering

Sources: [pkg/resolve/resolve.go:56-89](), [pkg/resolve/resolve.go:92-112](), [README.md:78]()

---

## Wildcard Detection and Elimination

Wildcard DNS records are a common false positive source in subdomain enumeration. A wildcard record (e.g., `*.example.com`) causes all non-existent subdomains to resolve, creating noise in results.

### Wildcard Detection Process

The `InitWildcards(domain)` method analyzes the target domain to identify wildcard patterns **before** processing discovered subdomains.

```mermaid
flowchart TD
    Start["InitWildcards(domain)"] --> Generate["Generate random<br/>non-existent subdomains"]
    Generate --> Query["Query DNS for<br/>random subdomains"]
    Query --> Check{"Do they resolve?"}
    Check -->|"All fail"| NoWildcard["No wildcard detected<br/>Return nil"]
    Check -->|"Resolves"| ExtractIPs["Extract resolved IPs"]
    ExtractIPs --> StorePattern["Store wildcard patterns<br/>(IP addresses, patterns)"]
    StorePattern --> Return["Return wildcard info"]
    
    style Check fill:#fff4e1,stroke:#333,stroke-width:2px
    style StorePattern fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Detection Logic**:
1. **Random Subdomain Generation**: Create several random, non-existent subdomain names (e.g., `xyzabc123.example.com`) using `xid.New().String()` [pkg/resolve/resolve.go:94]()
2. **DNS Query**: Attempt to resolve these random subdomains using `r.lookup()` [pkg/resolve/resolve.go:96]()
3. **Pattern Analysis**: If random subdomains resolve, extract their IP addresses
4. **Wildcard Storage**: Store the wildcard IP patterns in `r.wildcardIPs` for filtering [pkg/resolve/resolve.go:107]()

For details, see [Wildcard Elimination](#5.2).

Sources: [pkg/resolve/resolve.go:92-112]()

### Wildcard Elimination in Resolution

Once wildcard patterns are identified, the resolution pool filters results during the validation phase.

```mermaid
flowchart LR
    Input["Discovered Subdomain<br/>from passive sources"] --> Tasks["Add to<br/>Tasks Channel"]
    Tasks --> Worker["Resolution Worker"]
    Worker --> DNSQuery["Perform DNS Query"]
    DNSQuery --> CheckResolve{"Resolves?"}
    CheckResolve -->|"No"| Skip["Skip subdomain"]
    CheckResolve -->|"Yes"| GetIP["Extract IP address"]
    GetIP --> CheckWildcard{"Matches wildcard<br/>pattern?"}
    CheckWildcard -->|"Yes"| Skip
    CheckWildcard -->|"No"| Valid["Add to Results Channel<br/>resolve.Result type Subdomain"]
    
    style CheckWildcard fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Valid fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Filtering Criteria**:
- Subdomains that resolve to wildcard IPs stored in `r.wildcardIPs` are discarded [pkg/resolve/resolve.go:203-208]()
- Only subdomains with unique, non-wildcard IPs are emitted to the `Results` channel [pkg/resolve/resolve.go:211]()
- Unresolvable subdomains are silently dropped

For details, see [Wildcard Elimination](#5.2).

Sources: [pkg/resolve/resolve.go:189-212]()

---

## DNS Resolution Workflow

The active resolution workflow operates as a producer-consumer pattern with channels connecting the enumeration stage to the resolution workers.

### Resolution Pipeline

```mermaid
sequenceDiagram
    participant Passive as "Passive Enumeration<br/>Goroutine"
    participant UniqueMap as "uniqueMap"
    participant Tasks as "Tasks Channel"
    participant Worker as "Resolution Worker<br/>(1 of N threads)"
    participant Resolver as "DNS Resolver"
    participant Results as "Results Channel"
    participant Output as "foundResults Map"
    
    loop For each passive result
        Passive->>Passive: Validate & filter subdomain
        Passive->>UniqueMap: Add to uniqueMap[subdomain]
        alt RemoveWildcard == true
            Passive->>Tasks: Send resolve.HostEntry
        end
    end
    
    Passive->>Tasks: close(Tasks) when done
    
    par Worker Pool (N goroutines)
        loop Until Tasks closed
            Worker->>Tasks: Read HostEntry
            Worker->>Resolver: Query DNS for Host
            Resolver-->>Worker: DNS Response
            Worker->>Worker: Check wildcard patterns
            alt Valid result
                Worker->>Results: Send resolve.Result
            end
        end
    end
    
    Worker->>Results: close(Results) when all done
    
    loop Until Results closed
        Output->>Results: Read resolve.Result
        alt Type == Subdomain
            Output->>Output: Store in foundResults[Host]
        else Type == Error
            Output->>Output: Log warning
        end
    end
```

### Data Structures

The resolution system uses strongly-typed data structures for communication:

**resolve.HostEntry** (Input to resolution):
- `Domain` (string)
- `Host` (string)
- `Source` (string)
- `WildcardCertificate` (bool)

**resolve.Result** (Output from resolution):
- `Type` (enum): `resolve.Subdomain` or `resolve.Error` [pkg/resolve/resolve.go:50-51]()
- `Host` (string)
- `IP` (string)
- `Error` (error)
- `Source` (string)
- `WildcardCertificate` (bool)

For details, see [Resolution Pool and DNS Client](#5.1).

Sources: [pkg/resolve/resolve.go:28-44]()

---

## Resolution Pool Concurrency Model

The resolution pool implements a worker pool pattern for efficient concurrent DNS queries.

### Concurrency Architecture

```mermaid
graph TB
    subgraph "Producer (Single Goroutine)"
        PassiveLoop["Passive Result<br/>Processing Loop"]
    end
    
    subgraph "Task Channel (Buffered)"
        TaskChan["Tasks Channel<br/>chan resolve.HostEntry"]
    end
    
    subgraph "Worker Pool (N Goroutines)"
        W1["Worker 1"]
        W2["Worker 2"]
        W3["Worker 3"]
        WN["Worker N<br/>(r.options.Threads)"]
    end
    
    subgraph "Result Channel (Buffered)"
        ResultChan["Results Channel<br/>chan resolve.Result"]
    end
    
    subgraph "Consumer (Main Thread)"
        ResultLoop["Result Collection<br/>Loop"]
    end
    
    PassiveLoop -->|"send"| TaskChan
    TaskChan -->|"receive"| W1
    TaskChan -->|"receive"| W2
    TaskChan -->|"receive"| W3
    TaskChan -->|"receive"| WN
    
    W1 -->|"send"| ResultChan
    W2 -->|"send"| ResultChan
    W3 -->|"send"| ResultChan
    WN -->|"send"| ResultChan
    
    ResultChan -->|"receive"| ResultLoop
    
    style W1 fill:#fff4e1,stroke:#333,stroke-width:2px
    style W2 fill:#fff4e1,stroke:#333,stroke-width:2px
    style W3 fill:#fff4e1,stroke:#333,stroke-width:2px
    style WN fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Concurrency Parameters**:
- **Thread Count**: Controlled by `-t` flag, default 10 [README.md:78]()
- **Channel Buffering**: `Tasks` and `Results` channels are buffered [pkg/resolve/resolve.go:66-67]()
- **Goroutine Lifecycle**: Workers are spawned by `NewResolutionPoolWithCtx` [pkg/resolve/resolve.go:77-79]() and terminate when `Tasks` channel is closed.

**Thread Safety**:
- Multiple resolution workers read from shared `Tasks` channel (thread-safe by design)
- Single consumer reads from `Results` channel (main thread)

For details, see [Resolution Pool and DNS Client](#5.1).

Sources: [pkg/resolve/resolve.go:60-89]()

---

## Configuration Options

Active resolution behavior is controlled through multiple CLI flags and configuration options.

### Command-Line Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `-nW` / `-active` | Boolean | `false` | Enable active subdomain resolution and wildcard elimination |
| `-t` | Integer | `10` | Number of concurrent goroutines for DNS resolution |
| `-r` | String Array | System resolvers | Comma-separated list of custom DNS resolvers (e.g., `8.8.8.8,1.1.1.1`) |
| `-rL` / `-rlist` | String | - | File path containing list of DNS resolvers (one per line) |
| `-oI` / `-ip` | Boolean | `false` | Include resolved IP addresses in output (requires `-active`) |

### Configuration Workflow

```mermaid
flowchart TD
    Start["Parse CLI Flags"] --> CheckActive{"'-nW' or '-active'<br/>flag present?"}
    CheckActive -->|"No"| PassiveOnly["Passive Mode Only<br/>RemoveWildcard = false"]
    CheckActive -->|"Yes"| SetActive["Set RemoveWildcard = true"]
    
    SetActive --> CheckThreads{"'-t' flag<br/>specified?"}
    CheckThreads -->|"No"| DefaultThreads["options.Threads = 10"]
    CheckThreads -->|"Yes"| CustomThreads["options.Threads = flag value"]
    
    DefaultThreads --> CheckResolvers{"'-r' or '-rL'<br/>flag specified?"}
    CustomThreads --> CheckResolvers
    
    CheckResolvers -->|"No"| SystemResolvers["Use system DNS resolvers"]
    CheckResolvers -->|"Yes"| CustomResolvers["Load custom resolvers"]
    
    SystemResolvers --> CreatePool["NewResolutionPool called"]
    CustomResolvers --> CreatePool
    
    PassiveOnly --> SkipPool["Resolution pool not created"]
    
    style SetActive fill:#e1ffe1,stroke:#333,stroke-width:2px
    style CreatePool fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Option Mapping**:
- The `-nW` or `-active` flag sets `r.options.RemoveWildcard = true`
- Thread count from `-t` flag populates `r.options.Threads`
- Custom resolvers are loaded during `Runner` initialization by `initializeResolver()` [pkg/runner/initialize.go:42-75]() and passed to the `resolve.Resolver` client [pkg/runner/initialize.go:67-69]()
- IP output flag `-oI` sets `r.options.HostIP = true`

Sources: [README.md:96-98](), [README.md:78](), [README.md:89](), [pkg/runner/initialize.go:42-75]()

---

## Integration with Enumeration Pipeline

Active resolution operates as a conditional stage within the broader enumeration pipeline.

### Pipeline Flow with Active Resolution

```mermaid
flowchart LR
    subgraph "Input Stage"
        Domain["Input Domain"]
    end
    
    subgraph "Passive Stage"
        PassiveAgent["passive.Agent<br/>EnumerateSubdomains()"]
        PassiveResults["passiveResults<br/>channel"]
    end
    
    subgraph "Collection Stage"
        ProcessLoop["Result Processing<br/>Goroutine"]
        UniqueMap["uniqueMap<br/>Deduplication"]
        SourceMap["sourceMap<br/>Source Tracking"]
    end
    
    subgraph "Active Resolution Stage (Optional)"
        Decision{"RemoveWildcard?"}
        ResolutionPool["resolve.ResolutionPool"]
        FoundResults["foundResults Map"]
    end
    
    subgraph "Output Stage"
        OutputWriter["OutputWriter"]
        OutputFiles["Output Files/STDOUT"]
    end
    
    Domain --> PassiveAgent
    PassiveAgent --> PassiveResults
    PassiveResults --> ProcessLoop
    ProcessLoop --> UniqueMap
    ProcessLoop --> SourceMap
    ProcessLoop --> Decision
    
    Decision -->|"No"| OutputWriter
    Decision -->|"Yes"| ResolutionPool
    ResolutionPool --> FoundResults
    FoundResults --> OutputWriter
    
    OutputWriter --> OutputFiles
    
    style Decision fill:#fff4e1,stroke:#333,stroke-width:2px
    style ResolutionPool fill:#e1f5ff,stroke:#333,stroke-width:3px
```

### Conditional Logic

The enumeration code contains multiple conditional branches based on `r.options.RemoveWildcard`:

**During Enumeration**:
- If `RemoveWildcard` is false: Invoke `ResultCallback` immediately, skip resolution
- If `RemoveWildcard` is true: Skip callback, send subdomain to `resolutionPool.Tasks`

**During Output**:
- If `HostIP` is true (requires active mode): Call `OutputWriter.WriteHostIP()` [pkg/runner/outputter.go:79]() with resolved IPs
- If `RemoveWildcard` is true: Call `OutputWriter.WriteHostNoWildcard()` [pkg/runner/outputter.go:133]() with validated subdomains
- Otherwise: Call `OutputWriter.WriteHost()` [pkg/runner/outputter.go:143]() or `OutputWriter.WriteSourceHost()` [pkg/runner/outputter.go:191]() with unvalidated subdomains

**Result Count**:
- If `RemoveWildcard` is true: Count from `foundResults` map (validated results)
- Otherwise: Count from `uniqueMap` (all discovered results)

Sources: [pkg/runner/outputter.go:79-245]()

---

## Error Handling and Logging

The active resolution system implements robust error handling to prevent resolution failures from halting enumeration.

### Error Types

**Wildcard Initialization Errors**:
```
Could not get wildcards for domain %s: %s
```
- Logged as warning, enumeration continues
- Resolution pool still created but may have incomplete wildcard data

**DNS Resolution Errors**:
- Errors during `r.DNSClient.Lookup()` are captured in `resolve.Result.Error` [pkg/resolve/resolve.go:191]()
- Individual resolution failures don't affect other subdomains

**Output Write Errors**:
- Errors from `bufwriter.WriteString()` or `encoder.Encode()` are returned [pkg/runner/outputter.go:101-106](), [pkg/runner/outputter.go:126]()
- Indicates file I/O or formatting issues

### Logging Behavior

The resolution system provides verbose output through the `gologger` package:

**Verbose Mode**:
- Each discovered subdomain is logged with its source: `gologger.Verbose().Label(result.Source).Msg(subdomain)`
- Helps track which sources contribute to active results

**Summary Statistics**:
- Final count of validated subdomains: `Found %d subdomains for %s in %s`
- Count reflects `len(foundResults)` when active mode is enabled

Sources: [pkg/resolve/resolve.go:191](), [pkg/runner/outputter.go:101-106](), [pkg/runner/outputter.go:126]()

---

## Performance Considerations

Active resolution introduces additional latency compared to passive-only enumeration, but several design choices optimize performance.

### Performance Characteristics

| Aspect | Impact | Mitigation |
|--------|--------|------------|
| **DNS Query Latency** | Each subdomain requires 1+ DNS queries (~50-200ms per query) | Concurrent workers (configurable via `-t`, default 10) |
| **Network I/O** | DNS queries subject to network conditions | Parallel execution reduces wall-clock time |
| **Wildcard Detection** | Upfront cost of 3-5 random DNS queries per domain | Amortized across all discovered subdomains |
| **Memory Usage** | `foundResults` map stores validated results | Minimal; only validated subdomains retained |
| **Channel Buffering** | Unbuffered channels could cause blocking | `Tasks` and `Results` channels are buffered [pkg/resolve/resolve.go:66-67]() |

### Optimization Tips

**Increase Worker Count**:
```bash
subfinder -d example.com -active -t 50
```
- Default 10 workers may be too conservative for fast networks
- Increase to 20-100 for high-throughput scenarios

**Use Fast DNS Resolvers**:
```bash
subfinder -d example.com -active -r 1.1.1.1,8.8.8.8,8.8.4.4
```
- Public DNS resolvers (Cloudflare, Google) often faster than local ISP resolvers
- Multiple resolvers provide redundancy

**Custom Resolver List**:
```bash
subfinder -d example.com -active -rL resolvers.txt
```
- Use curated lists of high-performance public resolvers
- Load balance across many resolvers for maximum throughput

Sources: [README.md:78](), [README.md:94-95](), [pkg/resolve/resolve.go:66-67]()

---

## Usage Examples

### Basic Active Resolution

Enable wildcard elimination without IP collection:
```bash
subfinder -d example.com -active
```

This will:
1. Perform passive enumeration across all default sources
2. Create resolution pool with 10 workers
3. Validate each discovered subdomain via DNS
4. Filter out wildcard responses
5. Output only validated subdomains

### Active Resolution with IP Addresses

Include resolved IP addresses in output:
```bash
subfinder -d example.com -active -oI -o results.txt
```

Output format (plain text):
```
api.example.com,192.0.2.10,crtsh
www.example.com,192.0.2.20,github
mail.example.com,192.0.2.30,bufferoverrun
```
Sources: [pkg/runner/outputter.go:93-99]()

### Active Resolution with Custom Resolvers

Use specific DNS servers for resolution:
```bash
subfinder -d example.com -active -r 1.1.1.1,8.8.8.8 -t 20
```

This configuration:
- Uses Cloudflare (1.1.1.1) and Google (8.8.8.8) DNS
- Runs 20 concurrent resolution workers
- Validates all discovered subdomains

### JSON Output with Active Resolution

Combine active mode with JSON formatting:
```bash
subfinder -d example.com -active -oI -oJ -o results.json
```

Expected JSON structure:
```json
{"host":"api.example.com","ip":"192.0.2.10","input":"example.com","source":"crtsh","wildcard_certificate":false}
{"host":"www.example.com","ip":"192.0.2.20","input":"example.com","source":"github","wildcard_certificate":false}
```
Sources: [pkg/runner/outputter.go:116-123]()

Sources: [README.md:96-98](), [README.md:89](), [README.md:94-95](), [README.md:86-89]()

---

## Relationship to Other Systems

Active resolution integrates with multiple subfinder subsystems:

**Passive Enumeration** [Passive Subdomain Enumeration](#3):
- Provides input subdomains for validation
- Results from `passive.Agent.EnumerateSubdomains()` are filtered through resolution

**Output Formatting** [Output Formats](#6.1):
- Active mode enables IP output via `-oI` flag
- Results passed to `OutputWriter.WriteHostIP()` [pkg/runner/outputter.go:79]() or `WriteHostNoWildcard()` [pkg/runner/outputter.go:133]()

**Configuration System** [Configuration System](#2.1):
- Resolver configuration loaded from `config.yaml`
- API keys not required for active resolution (uses DNS, not external APIs)

**Enumeration Pipeline** [Enumeration Pipeline](#2.3):
- Active resolution is the optional validation stage between collection and output
- Conditionally inserted based on `RemoveWildcard` flag

Sources: [pkg/runner/outputter.go:79](), [pkg/runner/outputter.go:133]()

---

# Page: Resolution Pool and DNS Client

# Resolution Pool and DNS Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/passive/workers_test.go](pkg/passive/workers_test.go)
- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/concurrency_test.go](pkg/resolve/concurrency_test.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/concurrency_active_test.go](pkg/runner/concurrency_active_test.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)

</details>



This page details Subfinder's active resolution capabilities, focusing on the `resolve.Resolver` struct, the concurrent `ResolutionPool`, how resolver lists are configured, and the underlying DNS client wrapper. Active resolution is an optional step in Subfinder's enumeration pipeline, enabled by the `-active` or `-nW` flags, which performs DNS lookups on discovered subdomains to verify their existence and identify wildcard entries.

## Resolver Configuration

The `Runner` initializes the DNS resolver client during its setup phase. This involves loading a list of DNS servers and configuring the `dnsx` client.

### Resolver List Loading
Subfinder uses a list of DNS resolvers for active resolution. This list can be customized by the user or defaults to a predefined set.
The `initializeResolver` function in `runner/initialize.go` is responsible for setting up the resolver client [pkg/runner/initialize.go:42-75]().

```go
// initializeResolver creates the resolver used to resolve the found subdomains
func (r *Runner) initializeResolver() error {
	var resolvers []string

	// If the file has been provided, read resolvers from the file
	if r.options.ResolverList != "" {
		var err error
		resolvers, err = loadFromFile(r.options.ResolverList)
		if err != nil {
			return err
		}
	}

	if len(r.options.Resolvers) > 0 {
		resolvers = append(resolvers, r.options.Resolvers...)
	} else {
		resolvers = append(resolvers, resolve.DefaultResolvers...)
	}

	// Add default 53 UDP port if missing
	for i, resolver := range resolvers {
		if !strings.Contains(resolver, ":") {
			resolvers[i] = net.JoinHostPort(resolver, "53")
		}
	}

	r.resolverClient = resolve.New()
	var err error
	r.resolverClient.DNSClient, err = dnsx.New(dnsx.Options{BaseResolvers: resolvers, MaxRetries: 5})
	if err != nil {
		return nil
	}

	return nil
}
```
The resolver list is constructed in the following order of precedence:
1.  **User-provided file**: If `r.options.ResolverList` is specified, resolvers are loaded from this file [pkg/runner/initialize.go:46-52]().
2.  **User-provided CLI flags**: Resolvers specified via `r.options.Resolvers` are appended [pkg/runner/initialize.go:54-56]().
3.  **Default resolvers**: If no user-provided resolvers are given, `resolve.DefaultResolvers` are used [pkg/runner/initialize.go:56-58]().

Each resolver address is then ensured to have the default DNS port (53) appended if missing [pkg/runner/initialize.go:61-65]().

### Default Resolvers
Subfinder includes a list of well-known public DNS resolvers that are used by default.
```go
// DefaultResolvers contains the default list of resolvers known to be good
var DefaultResolvers = []string{
	"1.1.1.1:53",        // Cloudflare primary
	"1.0.0.1:53",        // Cloudflare secondary
	"8.8.8.8:53",        // Google primary
	"8.8.4.4:53",        // Google secondary
	"9.9.9.9:53",        // Quad9 Primary
	"9.9.9.10:53",       // Quad9 Secondary
	"77.88.8.8:53",      // Yandex Primary
	"77.88.8.1:53",      // Yandex Secondary
	"208.67.222.222:53", // OpenDNS Primary
	"208.67.220.220:53", // OpenDNS Secondary
}
```
Sources:
* [pkg/runner/initialize.go:42-75]()
* [pkg/resolve/client.go:9-21]()

## DNS Client Wrapper (`resolve.Resolver`)

The `resolve.Resolver` struct acts as a wrapper around the `dnsx.DNSX` client, providing additional functionality like concurrency limits.

```go
// Resolver is a struct for resolving DNS names
type Resolver struct {
	DNSClient   *dnsx.DNSX
	Resolvers   []string
	lookupSlots chan struct{}
}
```
The `DNSClient` field holds an instance of `dnsx.DNSX`, which is a robust DNS client library capable of handling various DNS record types and retries. The `lookupSlots` channel is used to enforce a global concurrency limit on DNS lookups across all resolution pools [pkg/resolve/client.go:23-27]().

### Concurrency Limiting
The `WithConcurrencyLimit` method creates a new `Resolver` instance that shares the same `DNSClient` but enforces a global concurrency limit on DNS lookups using a buffered channel `lookupSlots` [pkg/resolve/client.go:31-41](). This ensures that the total number of concurrent DNS queries across all resolution pools does not exceed a specified limit.

The `acquire` method attempts to acquire a slot from `lookupSlots` before performing a DNS lookup [pkg/resolve/client.go:60-75](). If the channel is full, it blocks until a slot becomes available or the context is canceled. The `lookup` method then performs the actual DNS query using `r.DNSClient.Lookup(host)` and releases the slot afterward [pkg/resolve/client.go:43-58]().

### Diagram: Resolver and DNSX Client Interaction
```mermaid
graph TD
    subgraph "Subfinder Application"
        R[runner.Runner] --> IR[initializeResolver()]
        IR --> RN[resolve.New()]
        IR --> DN[dnsx.New()]
        RN --> Res{resolve.Resolver}
        DN --> Res.DNSClient[dnsx.DNSX Client]
    end

    subgraph "DNS Resolution Flow"
        Res --> WCL[WithConcurrencyLimit()]
        WCL --> BRes{Bounded resolve.Resolver}
        BRes --> Acquire[acquire(ctx)]
        Acquire -- "Acquire slot from lookupSlots" --> BRes.lookupSlots[chan struct{}]
        Acquire --> Lookup[lookup(ctx, host)]
        Lookup --> BRes.DNSClient
        BRes.DNSClient --> "DNS Servers"
        Lookup -- "Release slot to lookupSlots" --> BRes.lookupSlots
    end

    style Res fill:#f9f,stroke:#333,stroke-width:2px
    style BRes fill:#f9f,stroke:#333,stroke-width:2px
    style BRes.DNSClient fill:#ccf,stroke:#333,stroke-width:2px
    style BRes.lookupSlots fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
* [pkg/resolve/client.go:23-27]()
* [pkg/resolve/client.go:31-41]()
* [pkg/resolve/client.go:43-58]()
* [pkg/resolve/client.go:60-75]()
* [pkg/runner/initialize.go:67-69]()

## Concurrent Resolution Pool (`resolve.ResolutionPool`)

The `ResolutionPool` manages the concurrent resolution of host entries. It is designed to handle a large number of subdomains efficiently, optionally performing wildcard elimination.

```go
// ResolutionPool is a pool of resolvers created for resolving subdomains
// for a given host.
type ResolutionPool struct {
	*Resolver
	Tasks          chan HostEntry
	Results        chan Result
	wg             *sync.WaitGroup
	removeWildcard bool
	ctx            context.Context

	wildcardIPs map[string]struct{}
}
```
Key components of `ResolutionPool`:
*   `Resolver`: An embedded `resolve.Resolver` instance used for performing DNS lookups [pkg/resolve/resolve.go:18]().
*   `Tasks`: A channel of `HostEntry` structs, representing subdomains to be resolved [pkg/resolve/resolve.go:19]().
*   `Results`: A channel of `Result` structs, where resolved subdomain information is sent [pkg/resolve/resolve.go:20]().
*   `wg`: A `sync.WaitGroup` to track the completion of worker goroutines [pkg/resolve/resolve.go:21]().
*   `removeWildcard`: A boolean flag indicating whether wildcard subdomain elimination should be performed [pkg/resolve/resolve.go:22]().
*   `ctx`: A `context.Context` for cancellation [pkg/resolve/resolve.go:23]().
*   `wildcardIPs`: A map storing IP addresses identified as wildcard IPs for the target domain [pkg/resolve/resolve.go:25]().

### HostEntry and Result Structs
`HostEntry` represents a subdomain discovered by a source, ready for resolution:
```go
// HostEntry defines a host with the source
type HostEntry struct {
	Domain              string
	Host                string
	Source              string
	WildcardCertificate bool
}
```
`Result` encapsulates the outcome of a DNS resolution:
```go
// Result contains the result for a host resolution
type Result struct {
	Type                ResultType
	Host                string
	IP                  string
	Error               error
	Source              string
	WildcardCertificate bool
}
```
`ResultType` indicates whether the result is a `Subdomain` or an `Error` [pkg/resolve/resolve.go:47-53]().

### Pool Initialization and Worker Dispatch
The `NewResolutionPoolWithCtx` function creates and initializes a new `ResolutionPool` [pkg/resolve/resolve.go:60-89](). It launches worker goroutines that continuously read from the `Tasks` channel, resolve the host entries, and send results to the `Results` channel.

If the `Resolver` has a `lookupSlots` channel (meaning a global concurrency limit is set), `dispatch` is used to manage workers [pkg/resolve/resolve.go:74-76](). Otherwise, `resolveWorker` goroutines are launched directly [pkg/resolve/resolve.go:77-80]().

The `dispatch` function is crucial for managing concurrency when a global limit is applied. It reserves a slot from the global `lookupSlots` before starting a worker goroutine for each task, ensuring that the total number of active DNS lookups respects the configured limit [pkg/resolve/resolve.go:134-175]().

### Wildcard Initialization
The `InitWildcards` method is called to identify and store IP addresses associated with wildcard subdomains for a given domain [pkg/resolve/resolve.go:91-112](). It generates random subdomains (e.g., `xid.New().String() + "." + domain`) and performs DNS lookups. Any IP addresses returned for these random subdomains are considered wildcard IPs and are stored in the `wildcardIPs` map. This map is later used to filter out wildcard subdomains during resolution.

### Resolution Process (`resolveTask`)
The `resolveTask` function is executed by each worker goroutine [pkg/resolve/resolve.go:177-213]().
1.  **Context Check**: It first checks if the context has been canceled [pkg/resolve/resolve.go:178-180]().
2.  **Wildcard Removal Disabled**: If `removeWildcard` is `false`, the host is immediately sent to the `Results` channel without DNS lookup [pkg/resolve/resolve.go:182-185]().
3.  **DNS Lookup**: Otherwise, it performs a DNS lookup for the `task.Host` using `r.DNSClient.Lookup(task.Host)` [pkg/resolve/resolve.go:189]().
4.  **Error Handling**: If an error occurs during lookup, an `Error` result is sent [pkg/resolve/resolve.go:190-194]().
5.  **Wildcard Filtering**: If `removeWildcard` is `true`, it iterates through the resolved IPs. If any resolved IP matches an IP in `r.wildcardIPs`, the subdomain is skipped [pkg/resolve/resolve.go:201-208]().
6.  **Result Sending**: If the subdomain is not a wildcard, a `Subdomain` result containing the host and its first resolved IP is sent to the `Results` channel [pkg/resolve/resolve.go:210-212]().

### Diagram: Resolution Pool Data Flow
```mermaid
graph TD
    subgraph "Resolution Pool"
        RP[resolve.ResolutionPool] --> T[Tasks chan HostEntry]
        RP --> R[Results chan Result]
        RP --> WG[sync.WaitGroup]
        RP --> Ctx[context.Context]
        RP --> WI[wildcardIPs map[string]struct{}]
        RP --> Res{resolve.Resolver}
    end

    subgraph "Initialization"
        NewRP[NewResolutionPoolWithCtx()] --> RP
        NewRP --> InitW[InitWildcards(domain)]
        InitW --> Res.lookup[resolve.Resolver.lookup()]
        Res.lookup --> WI
    end

    subgraph "Worker Flow"
        T -- "HostEntry" --> W1[resolveWorker()]
        T -- "HostEntry" --> W2[resolveWorker()]
        T -- "..." --> WN[resolveWorker()]

        W1 --> RT1[resolveTask(HostEntry)]
        W2 --> RT2[resolveTask(HostEntry)]
        WN --> RTN[resolveTask(HostEntry)]

        RT1 --> CheckWildcard[Check removeWildcard flag]
        RT2 --> CheckWildcard
        RTN --> CheckWildcard

        CheckWildcard -- "false" --> SendResultNoLookup[sendResult(Subdomain)]
        CheckWildcard -- "true" --> Res.lookup
        Res.lookup --> FilterWildcard[Filter against wildcardIPs]
        FilterWildcard -- "Not Wildcard" --> SendResult[sendResult(Subdomain)]
        FilterWildcard -- "Is Wildcard" --> Skip[Skip]

        SendResultNoLookup --> R
        SendResult --> R
        Res.lookup -- "Error" --> SendErrorResult[sendResult(Error)]
        SendErrorResult --> R
    end

    style RP fill:#f9f,stroke:#333,stroke-width:2px
    style Res fill:#ccf,stroke:#333,stroke-width:2px
    style T fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
    style WI fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
* [pkg/resolve/resolve.go:17-26]()
* [pkg/resolve/resolve.go:29-34]()
* [pkg/resolve/resolve.go:37-44]()
* [pkg/resolve/resolve.go:47-53]()
* [pkg/resolve/resolve.go:60-89]()
* [pkg/resolve/resolve.go:91-112]()
* [pkg/resolve/resolve.go:134-175]()
* [pkg/resolve/resolve.go:177-213]()

---

# Page: Wildcard Elimination

# Wildcard Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/resolve/doc.go](pkg/resolve/doc.go)
- [pkg/runner/enumerate.go](pkg/runner/enumerate.go)

</details>



This page explains how Subfinder identifies and filters out wildcard DNS entries during subdomain enumeration. Wildcard elimination is crucial for obtaining accurate results, as many domains use wildcard DNS records (e.g., `*.example.com`) to catch requests for non-existent subdomains, which can lead to a large number of false positives if not handled.

## Wildcard Initialization

When the `RemoveWildcard` option is enabled (via the `-nW` or `-active` flags), Subfinder initializes a `ResolutionPool` to handle DNS resolution and wildcard detection. This pool is responsible for determining if a given subdomain is a true subdomain or merely a result of a wildcard DNS entry.

The `InitWildcards` method of the `ResolutionPool` is called for each target domain to discover its wildcard DNS records. This process typically involves querying for several random, non-existent subdomains (e.g., `randomstring1.domain.com`, `randomstring2.domain.com`). If these random subdomains resolve to an IP address, it indicates the presence of a wildcard DNS record. The IP addresses returned by these queries are then stored as known wildcard IPs for that domain.

```mermaid
graph TD
    A[Runner.EnumerateSingleDomainWithCtx] --> B{options.RemoveWildcard enabled?};
    B -- Yes --> C[resolutionPool := resolverClient.NewResolutionPoolWithCtx];
    C --> D[resolutionPool.InitWildcards(domain)];
    D -- Error --> E[Log Warning: "Could not get wildcards"];
    D -- Success --> F[Wildcard IPs stored];
    B -- No --> G[Skip wildcard initialization];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Wildcard Initialization Flow**

Sources:
- [pkg/runner/enumerate.go:45-52]()
- [pkg/resolve/doc.go:1-3]()

## Filtering Wildcard DNS Responses

During the passive enumeration phase, subdomains are collected from various sources. If `RemoveWildcard` is enabled, these collected subdomains are then passed to the `ResolutionPool` for active resolution and wildcard filtering.

The `ResolutionPool` resolves each candidate subdomain. After resolution, it compares the resolved IP addresses against the previously identified wildcard IPs for the target domain. If a subdomain resolves to an IP address that matches a known wildcard IP, it is considered a wildcard entry and is discarded. Only subdomains that resolve to unique IP addresses (not associated with wildcards) are considered legitimate and are passed on as results.

This filtering process ensures that the final output contains only valid, non-wildcard subdomains, significantly reducing noise and improving the accuracy of the enumeration.

```mermaid
graph TD
    A[PassiveResults Channel] --> B{Subdomain received};
    B --> C{Is options.RemoveWildcard enabled?};
    C -- Yes --> D[resolutionPool.Tasks <- HostEntry];
    C -- No --> E[Process without wildcard filtering];

    D --> F[ResolutionPool];
    F --> G[Resolve Subdomain DNS];
    G --> H{Resolved IP matches known Wildcard IP?};
    H -- Yes --> I[Discard Subdomain (Wildcard)];
    H -- No --> J[Add to foundResults (Legitimate Subdomain)];

    J --> K[resolutionPool.Results Channel];
    K --> L[Runner processes results];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Wildcard Filtering Data Flow**

The core logic for sending subdomains to the resolution pool for wildcard elimination is found in `runner.EnumerateSingleDomainWithCtx` [pkg/runner/enumerate.go:123-128](). The `resolutionPool.Tasks` channel is used to send `HostEntry` objects for resolution. The results are then received from the `resolutionPool.Results` channel [pkg/runner/enumerate.go:145-159]().

Sources:
- [pkg/runner/enumerate.go:123-128]()
- [pkg/runner/enumerate.go:145-159]()
- [pkg/resolve/doc.go:1-3]()

---

# Page: Output and Filtering

# Output and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)

</details>



This document provides an overview of subfinder's output customization and result filtering capabilities. It explains how discovered subdomains can be filtered during enumeration and how results are formatted before being written to output destinations.

For detailed documentation on specific output format options (JSON, IP inclusion, source collection), see [Output Formats](#6.1). For in-depth coverage of pattern-based filtering and matching capabilities, see [Filtering and Matching](#6.2).

## Purpose and Scope

Subfinder provides two primary mechanisms for controlling enumeration results:

1.  **Filtering**: Controls which subdomains are included or excluded during enumeration based on patterns
2.  **Output Formatting**: Controls how results are structured and where they are written

These mechanisms operate at different stages of the enumeration pipeline, with filtering occurring during subdomain discovery and output formatting occurring after deduplication and optional resolution.

## Output and Filtering Pipeline

The following diagram illustrates how filtering and output formatting integrate into subfinder's enumeration workflow:

```mermaid
flowchart TB
    PassiveResults["Passive Results<br/>subscraping.Result"]
    Filter["filterAndMatchSubdomain()<br/>Match/Filter Logic"]
    UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry"]
    SourceMap["sourceMap<br/>map[string]map[string]struct{}"]
    OptionalResolution{"RemoveWildcard?"}
    ResolutionPool["resolve.ResolutionPool<br/>DNS Resolution"]
    FoundResults["foundResults<br/>map[string]resolve.Result"]
    
    OutputWriter["OutputWriter<br/>runner.NewOutputWriter()"]
    FormatChoice{"Output Format?"}
    WriteHostIP["WriteHostIP()<br/>-oI flag"]
    WriteHostNoWildcard["WriteHostNoWildcard()<br/>-nW flag"]
    WriteSourceHost["WriteSourceHost()<br/>-cs flag"]
    WriteHost["WriteHost()<br/>default"]
    
    OutputDest["Output Destinations<br/>io.Writer[]<br/>stdout, file, directory"]
    
    PassiveResults --> Filter
    Filter -->|"pass"| UniqueMap
    Filter -->|"pass"| SourceMap
    Filter -->|"reject"| Skip["Skipped<br/>skippedCounts"]
    
    UniqueMap --> OptionalResolution
    OptionalResolution -->|"Yes"| ResolutionPool
    OptionalResolution -->|"No"| OutputWriter
    ResolutionPool --> FoundResults
    FoundResults --> OutputWriter
    
    OutputWriter --> FormatChoice
    FormatChoice -->|"HostIP=true"| WriteHostIP
    FormatChoice -->|"RemoveWildcard=true"| WriteHostNoWildcard
    FormatChoice -->|"CaptureSources=true"| WriteSourceHost
    FormatChoice -->|"default"| WriteHost
    
    WriteHostIP --> OutputDest
    WriteHostNoWildcard --> OutputDest
    WriteSourceHost --> OutputDest
    WriteHost --> OutputDest
```

**Diagram: Output and Filtering Pipeline** - Shows the flow from passive results through filtering, optional resolution, and output formatting stages. Filtering occurs early to reject unwanted subdomains, while output formatting determines the final structure and destination of results.

Sources: [pkg/runner/outputter.go:78-245]()

## Filtering Stage

Subdomain filtering occurs during the passive enumeration phase, as each subdomain is discovered from external sources. The `filterAndMatchSubdomain` function applies two types of regex-based filters:

| Filter Type | Flag | Behavior |
|-------------|------|----------|
| **Filter** | `-f`, `-filter` | Excludes subdomains matching the pattern (blacklist) |
| **Match** | `-m`, `-match` | Includes only subdomains matching the pattern (whitelist) |

### Filter Processing Logic

The filtering logic operates with the following precedence:

```mermaid
flowchart TD
    Start["Subdomain Input"]
    HasFilter{"filterRegexes<br/>exists?"}
    FilterMatch{"Matches<br/>filter pattern?"}
    Reject["Return false<br/>Subdomain rejected"]
    
    HasMatch{"matchRegexes<br/>exists?"}
    MatchCheck{"Matches<br/>match pattern?"}
    Accept["Return true<br/>Subdomain accepted"]
    
    Start --> HasFilter
    HasFilter -->|"Yes"| FilterMatch
    HasFilter -->|"No"| HasMatch
    FilterMatch -->|"Yes"| Reject
    FilterMatch -->|"No"| HasMatch
    
    HasMatch -->|"Yes"| MatchCheck
    HasMatch -->|"No"| Reject
    MatchCheck -->|"Yes"| Accept
    MatchCheck -->|"No"| Reject
```

**Diagram: Filtering Decision Logic** - Filter regexes take precedence and immediately reject matching subdomains. If no filters reject the subdomain, match regexes (if present) determine acceptance. Without match regexes, all non-filtered subdomains are accepted.

The implementation is found in the `filterAndMatchSubdomain` function.

Sources: [pkg/runner/outputter.go:78-245]()

## Output Formatting Stage

After filtering and optional resolution, the `OutputWriter` component formats results based on configuration flags. The output format is determined by a combination of boolean flags. The `runner.OutputWriter` struct [pkg/runner/outputter.go:17-19]() handles the various output formats.

### Output Format Decision Tree

```mermaid
flowchart TD
    Start["OutputWriter<br/>NewOutputWriter(JSON)"]
    CheckHostIP{"options.HostIP<br/>(-oI flag)?"}
    CheckWildcard{"options.RemoveWildcard<br/>(-nW flag)?"}
    CheckSources{"options.CaptureSources<br/>(-cs flag)?"}
    
    WriteHostIP["WriteHostIP()<br/>domain + IP + host"]
    WriteHostNoWildcard["WriteHostNoWildcard()<br/>domain + host<br/>from foundResults"]
    WriteSourceHost["WriteSourceHost()<br/>domain + host + sources"]
    WriteHost["WriteHost()<br/>domain + host<br/>from uniqueMap"]
    
    Start --> CheckHostIP
    CheckHostIP -->|"true"| WriteHostIP
    CheckHostIP -->|"false"| CheckWildcard
    CheckWildcard -->|"true"| WriteHostNoWildcard
    CheckWildcard -->|"false"| CheckSources
    CheckSources -->|"true"| WriteSourceHost
    CheckSources -->|"false"| WriteHost
```

**Diagram: Output Format Selection** - The `OutputWriter` selects an appropriate write method based on flag configuration. Priority: HostIP → RemoveWildcard → CaptureSources → Default.

Sources: [pkg/runner/outputter.go:78-245]()

### Output Method Comparison

The `OutputWriter` struct provides methods for writing different output formats:

| Method | Conditions | Input Data | Output Fields |
|--------|------------|------------|---------------|
| `WriteHostIP` | `-oI` flag set | `map[string]resolve.Result` | Host, IP, Input, Source, WildcardCertificate |
| `WriteHostNoWildcard` | `-nW` flag set, no `-oI` | `map[string]resolve.Result` | Host, Input, Source, WildcardCertificate |
| `WriteSourceHost` | `-cs` flag set, passive mode | `map[string]map[string]struct{}` | Host, Input, Sources |
| `WriteHost` | Default (passive mode) | `map[string]resolve.HostEntry` | Host, Input, Source, WildcardCertificate |

The output format (plain text vs JSON) is controlled by the `JSON` field of the `OutputWriter` struct [pkg/runner/outputter.go:18](), which is set based on the `-oJ` flag. The `NewOutputWriter` function [pkg/runner/outputter.go:44-46]() initializes this.

Sources: [pkg/runner/outputter.go:17-46](), [pkg/runner/outputter.go:78-245]()

## Data Structures for Output

The enumeration process maintains multiple data structures that serve different output scenarios:

```mermaid
graph TB
    subgraph "Enumeration Phase"
        PassiveResult["subscraping.Result<br/>{Type, Source, Value, Error}"]
        
        UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry<br/>Key: subdomain<br/>Value: {Domain, Host, Source}"]
        
        SourceMap["sourceMap<br/>map[string]map[string]struct{}<br/>Key: subdomain<br/>Value: set of source names"]
        
        SkippedCounts["skippedCounts<br/>map[string]int<br/>Key: source name<br/>Value: skip count"]
    end
    
    subgraph "Resolution Phase (Optional)"
        ResolutionTask["resolve.HostEntry<br/>{Domain, Host, Source}"]
        
        ResolutionResult["resolve.Result<br/>{Type, Host, IP, Source, Error}"]
        
        FoundResults["foundResults<br/>map[string]resolve.Result<br/>Key: host<br/>Value: resolved result"]
    end
    
    PassiveResult -->|"filtered"| UniqueMap
    PassiveResult -->|"track sources"| SourceMap
    PassiveResult -->|"duplicates"| SkippedCounts
    
    UniqueMap -->|"RemoveWildcard=true"| ResolutionTask
    ResolutionTask -->|"resolves"| ResolutionResult
    ResolutionResult -->|"store"| FoundResults
```

**Diagram: Output Data Structures** - Shows the key maps that store enumeration results. `uniqueMap` and `sourceMap` are used for passive-only output, while `foundResults` is populated when active resolution is enabled.

Sources: [pkg/resolve/resolve.go:28-34](), [pkg/resolve/resolve.go:36-44]()

### Data Structure Usage

| Structure | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `resolve.HostEntry` | `struct` | Defines a host with its source | Used in `ResolutionPool` tasks [pkg/resolve/resolve.go:29-34]() |
| `resolve.Result` | `struct` | Contains the result for a host resolution | Used in `ResolutionPool` results [pkg/resolve/resolve.go:36-44]() |
| `jsonSourceResult` | `struct` | JSON output format for host and source | `writeJSONHost` [pkg/runner/outputter.go:176-188]() |
| `jsonSourceIPResult` | `struct` | JSON output format for host, IP, and source | `writeJSONHostIP` [pkg/runner/outputter.go:113-130]() |
| `jsonSourcesResult` | `struct` | JSON output format for host and multiple sources | `writeSourceJSONHost` [pkg/runner/outputter.go:201-221]() |

The `skippedCounts` map is used to adjust source statistics to exclude subdomains that were filtered out or duplicated.

Sources: [pkg/resolve/resolve.go:28-44](), [pkg/runner/outputter.go:21-41]()

## Output Destinations

Results are written to one or more `io.Writer` destinations. The `OutputWriter` methods, such as `WriteHostIP` [pkg/runner/outputter.go:78-87](), `WriteHostNoWildcard` [pkg/runner/outputter.go:132-140](), `WriteSourceHost` [pkg/runner/outputter.go:190-198](), and `WriteHost` [pkg/runner/outputter.go:143-151](), take an `io.Writer` as an argument.

Common destinations include:

-   **stdout**: Default output for CLI usage
-   **File**: Single file specified with `-o` flag
-   **Directory**: Per-domain files when using `-oD` with `-dL`

The `createFile` method [pkg/runner/outputter.go:48-75]() handles creating and opening files for output, supporting appending to existing files.

Sources: [pkg/runner/outputter.go:48-75](), [pkg/runner/outputter.go:78-245]()

## Key Components Reference

| Component | Location | Purpose |
|-----------|----------|---------|
| `OutputWriter` | [pkg/runner/outputter.go:17-19]() | Struct to manage output formatting |
| `NewOutputWriter()` | [pkg/runner/outputter.go:44-46]() | Creates a new `OutputWriter` instance |
| `WriteHostIP()` | [pkg/runner/outputter.go:78-87]() | Writes host and IP results |
| `WriteHostNoWildcard()` | [pkg/runner/outputter.go:132-140]() | Writes host results without wildcards |
| `WriteHost()` | [pkg/runner/outputter.go:143-151]() | Writes host results |
| `WriteSourceHost()` | [pkg/runner/outputter.go:190-198]() | Writes host results with source attribution |
| `jsonSourceIPResult` | [pkg/runner/outputter.go:28-34]() | JSON structure for host and IP output |
| `jsonSourceResult` | [pkg/runner/outputter.go:21-26]() | JSON structure for host output |
| `jsonSourcesResult` | [pkg/runner/outputter.go:37-41]() | JSON structure for host and multiple sources output |
| `ResolutionPool` | [pkg/resolve/resolve.go:15-26]() | Manages concurrent DNS resolution tasks |
| `HostEntry` | [pkg/resolve/resolve.go:29-34]() | Defines a host with its source for resolution tasks |
| `Result` | [pkg/resolve/resolve.go:36-44]() | Contains the result of a host resolution |

Sources: [pkg/runner/outputter.go:17-46](), [pkg/runner/outputter.go:78-245](), [pkg/resolve/resolve.go:15-44]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/resolve/client.go](pkg/resolve/client.go)
- [pkg/resolve/resolve.go](pkg/resolve/resolve.go)
- [pkg/runner/enumerate.go](pkg/runner/enumerate.go)
- [pkg/runner/initialize.go](pkg/runner/initialize.go)
- [pkg/runner/outputter.go](pkg/runner/outputter.go)

</details>



## Purpose and Scope

This page documents subfinder's output customization capabilities, including format options, destination configuration, and how different flags affect the structure and content of enumeration results. For information about filtering and matching results before output, see [Filtering and Matching](#6.2). For details about DNS resolution that affects IP output, see [Active Resolution](#5).

---

## Output Destinations

Subfinder provides flexible options for where enumeration results are written. Results can be directed to standard output, a single file, or multiple files in a directory structure.

### Destination Configuration

| Flag | Parameter | Description | Compatibility |
|------|-----------|-------------|---------------|
| (none) | - | Write to STDOUT | Default behavior |
| `-o, -output` | file path | Write results to specified file | Single domain or piped input |
| `-oD, -output-dir` | directory path | Write separate files per domain | Requires `-dL` flag (domain list) |

Sources: [pkg/runner/enumerate.go:185-194]()

### Output Directory Structure

When using `-oD` with a domain list (`-dL`), subfinder creates one output file per domain in the specified directory. Each file is named after the domain being enumerated:

```
output-directory/
├── example.com.txt
├── target.org.txt
└── domain.net.txt
```

If JSON output is enabled (`-oJ`), the file extension will be `.json` instead of `.txt` [pkg/runner/enumerate.go:189-193]().

Sources: [pkg/runner/enumerate.go:187-193]()

---

## Output Format Options

Subfinder supports multiple output formats that control the structure and content of results. The format is determined by combining various flags, with the base format being either plain text or JSON.

### Format Flags

| Flag | Description | Dependencies | Applies To |
|------|-------------|--------------|------------|
| `-oJ, -json` | Output in JSONL (JSON Lines) format | None | All modes |
| `-oI, -ip` | Include resolved IP addresses | Requires `-active` or `-nW` flag | Active resolution only |
| `-cs, -collect-sources` | Include source attribution | None | All modes |

Sources: [pkg/runner/outputter.go:18-41]()

### Plain Text Format (Default)

The default output format prints one subdomain per line without additional metadata:

```
api.example.com
www.example.com
mail.example.com
cdn.example.com
```

This format is ideal for piping results to other tools or for simple text processing.
The `writePlainHost` function is responsible for this output [pkg/runner/outputter.go:153-171]().

Sources: [pkg/runner/outputter.go:153-171]()

### JSON Lines Format (`-oJ`)

When the `-oJ` flag is enabled, results are output in JSONL format (one JSON object per line). The structure varies based on additional flags. The `OutputWriter.JSON` field controls this behavior [pkg/runner/outputter.go:18]().

**Basic JSON output** (without `-cs`):
This format is handled by `writeJSONHost` [pkg/runner/outputter.go:173-188]().
```json
{"host":"api.example.com","input":"example.com","source":"crtsh","wildcard_certificate":false}
{"host":"www.example.com","input":"example.com","source":"certspotter","wildcard_certificate":false}
```
The `jsonSourceResult` struct defines the fields for this output [pkg/runner/outputter.go:21-26]().

**JSON output with sources** (`-oJ -cs`):
This format is handled by `writeSourceJSONHost` [pkg/runner/outputter.go:201-221]().
```json
{"host":"api.example.com","input":"example.com","sources":["crtsh","github","virustotal"],"wildcard_certificate":false}
{"host":"www.example.com","input":"example.com","sources":["crtsh","certspotter"],"wildcard_certificate":false}
```
The `jsonSourcesResult` struct defines the fields for this output [pkg/runner/outputter.go:36-41]().

Sources: [pkg/runner/outputter.go:21-26,36-41,173-188,201-221]()

### IP Address Inclusion (`-oI`)

The `-oI` flag adds resolved IP addresses to the output. This flag requires active DNS resolution to be enabled via `-active` or `-nW` flags. The `WriteHostIP` method handles this [pkg/runner/outputter.go:79-87]().

**Plain text with IPs:**
This format is handled by `writePlainHostIP` [pkg/runner/outputter.go:89-111]().
```
api.example.com,192.0.2.10,crtsh
www.example.com,192.0.2.11,certspotter
```

**JSON with IPs:**
This format is handled by `writeJSONHostIP` [pkg/runner/outputter.go:113-130]().
```json
{"host":"api.example.com","ip":"192.0.2.10","input":"example.com","source":"crtsh","wildcard_certificate":false}
{"host":"www.example.com","ip":"192.0.2.11","input":"example.com","source":"certspotter","wildcard_certificate":false}
```
The `jsonSourceIPResult` struct defines the fields for this output [pkg/runner/outputter.go:28-34]().

Sources: [pkg/runner/outputter.go:28-34,79-87,89-111,113-130]()

---

## Output Decision Flow

The following diagram illustrates how subfinder determines which output format to use based on the combination of flags:

```mermaid
flowchart TD
    Start["Start Output<br/>Writer Selection"]
    
    CheckHostIP{"options.HostIP<br/>(-oI flag)"}
    CheckRemoveWildcard{"options.RemoveWildcard<br/>(-nW flag)"}
    CheckCaptureSources{"options.CaptureSources<br/>(-cs flag)"}
    
    WriteHostIP["OutputWriter.WriteHostIP()<br/>(IPs included)"]
    WriteHostNoWildcard["OutputWriter.WriteHostNoWildcard()<br/>(Active-only subdomains)"]
    WriteSourceHost["OutputWriter.WriteSourceHost()<br/>(Source attribution)"]
    WriteHost["OutputWriter.WriteHost()<br/>(Plain subdomain list)"]
    
    Start --> CheckHostIP
    CheckHostIP -->|Yes| WriteHostIP
    CheckHostIP -->|No| CheckRemoveWildcard
    CheckRemoveWildcard -->|Yes| WriteHostNoWildcard
    CheckRemoveWildcard -->|No| CheckCaptureSources
    CheckCaptureSources -->|Yes| WriteSourceHost
    CheckCaptureSources -->|No| WriteHost
    
    WriteHostIP --> End["Write to<br/>io.Writer(s)"]
    WriteHostNoWildcard --> End
    WriteSourceHost --> End
    WriteHost --> End
```

Sources: [pkg/runner/enumerate.go:200-214]()

---

## OutputWriter Implementation

The `OutputWriter` struct in the `runner` package handles formatting and writing results. It abstracts the complexity of different output formats into a clean interface.

### OutputWriter Structure

```mermaid
classDiagram
    class OutputWriter {
        +JSON bool
        +NewOutputWriter(json bool) *OutputWriter
        +WriteHost(input string, results map[string]resolve.HostEntry, writer io.Writer) error
        +WriteHostNoWildcard(input string, results map[string]resolve.Result, writer io.Writer) error
        +WriteHostIP(input string, results map[string]resolve.Result, writer io.Writer) error
        +WriteSourceHost(input string, sourceMap map[string]map[string]struct{}, writer io.Writer) error
        -createFile(filename string, appendToFile bool) (*os.File, error)
    }
    
    class Runner {
        +options Options
        +EnumerateSingleDomainWithCtx(ctx context.Context, domain string, writers []io.Writer) (map[string]map[string]struct{}, error)
    }
    
    class Options {
        +JSON bool
        +HostIP bool
        +CaptureSources bool
        +RemoveWildcard bool
        +OutputFile string
        +OutputDirectory string
    }
    
    class resolve.HostEntry {
        +Domain string
        +Host string
        +Source string
        +WildcardCertificate bool
    }

    class resolve.Result {
        +Type ResultType
        +Host string
        +IP string
        +Error error
        +Source string
        +WildcardCertificate bool
    }
    
    Runner --> OutputWriter : "creates and uses"
    Runner --> Options : "configures with"
    OutputWriter ..> resolve.HostEntry : "writes"
    OutputWriter ..> resolve.Result : "writes"
    OutputWriter ..> Options : "configured by"
```

Sources: [pkg/runner/outputter.go:17-46,78-87,132-140,142-151,190-199](), [pkg/runner/enumerate.go:180]()

---

## Format Combinations and Use Cases

Different flag combinations serve specific enumeration scenarios:

### Common Usage Patterns

| Use Case | Command Flags | Output Format |
|----------|---------------|---------------|
| Quick enumeration to file | `-d example.com -o results.txt` | Plain text |
| JSON for automation | `-d example.com -oJ -o results.json` | JSONL |
| Track source attribution | `-d example.com -oJ -cs -o results.json` | JSONL with sources array |
| Active validation with IPs | `-d example.com -active -oI -o results.txt` | Plain text with IPs |
| Full JSON with sources + IPs | `-d example.com -active -oJ -cs -oI -o results.json` | JSONL with sources and IPs |
| Batch processing | `-dL domains.txt -oD output/` | Directory with per-domain files |

Sources: [pkg/runner/enumerate.go:185-194]()

---

## Data Structures During Output

The following diagram shows the data structures that flow through the enumeration pipeline to the output writer:

```mermaid
flowchart LR
    subgraph "Passive Enumeration & Deduplication"
        PassiveResults["passiveResults<br/>chan subscraping.Result"]
        UniqueMap["uniqueMap<br/>map[string]resolve.HostEntry"]
        SourceMap["sourceMap<br/>map[string]map[string]struct{}"]
    end
    
    subgraph "Active Resolution (Optional)"
        ResolutionPool["resolutionPool.Results<br/>chan resolve.Result"]
        FoundResults["foundResults<br/>map[string]resolve.Result"]
    end
    
    subgraph "Output Decision Logic (runner.EnumerateSingleDomainWithCtx)"
        CheckHostIP{"options.HostIP"}
        CheckRemoveWildcard{"options.RemoveWildcard"}
        CheckCaptureSources{"options.CaptureSources"}
    end
    
    subgraph "OutputWriter Methods"
        WriteHostIP["OutputWriter.WriteHostIP(input, foundResults, writer)"]
        WriteHostNoWildcard["OutputWriter.WriteHostNoWildcard(input, foundResults, writer)"]
        WriteSourceHost["OutputWriter.WriteSourceHost(input, sourceMap, writer)"]
        WriteHost["OutputWriter.WriteHost(input, uniqueMap, writer)"]
    end
    
    PassiveResults --> UniqueMap
    PassiveResults --> SourceMap
    ResolutionPool --> FoundResults
    
    UniqueMap --"used if no active resolution"--> CheckCaptureSources
    FoundResults --"used if active resolution"--> CheckHostIP
    SourceMap --> CheckCaptureSources
    
    CheckHostIP -->|Yes| WriteHostIP
    CheckHostIP -->|No| CheckRemoveWildcard
    
    CheckRemoveWildcard -->|Yes| WriteHostNoWildcard
    CheckRemoveWildcard -->|No| CheckCaptureSources
    
    CheckCaptureSources -->|Yes| WriteSourceHost
    CheckCaptureSources -->|No| WriteHost
```

Sources: [pkg/runner/enumerate.go:58-63,142-159,200-214](), [pkg/resolve/resolve.go:29-34,37-44]()

---

## Output Writer Selection Logic

The core enumeration function determines which output method to call based on the configuration options:

### Decision Tree Implementation

The logic in [pkg/runner/enumerate.go:200-214]() follows this precedence:

1.  **HostIP mode** (`r.options.HostIP == true`): Calls `outputWriter.WriteHostIP()` [pkg/runner/enumerate.go:201]().
    *   Requires active resolution (`-active` or `-nW`) to populate `foundResults`.
    *   Uses the `foundResults` map from the resolution pool.

2.  **Active wildcard removal** (`r.options.RemoveWildcard == true`): Calls `outputWriter.WriteHostNoWildcard()` [pkg/runner/enumerate.go:204]().
    *   Uses the `foundResults` map containing only validated subdomains after wildcard elimination.

3.  **Source collection** (`r.options.CaptureSources == true`): Calls `outputWriter.WriteSourceHost()` [pkg/runner/enumerate.go:207]().
    *   Uses the `sourceMap` to track which sources found each subdomain.

4.  **Default mode**: Calls `outputWriter.WriteHost()` [pkg/runner/enumerate.go:210]().
    *   Uses the `uniqueMap` containing deduplicated subdomains.

Sources: [pkg/runner/enumerate.go:200-214]()

---

## Multiple Writer Support

Subfinder's output system supports writing to multiple destinations simultaneously through the `io.Writer` interface. The enumeration function accepts a slice of writers:

```mermaid
flowchart LR
    EnumerateFunc["Runner.EnumerateSingleDomainWithCtx()<br/>writers []io.Writer"]
    
    subgraph "Output Loop"
        IterateWriters["for _, writer := range writers"]
        CallOutputWriter["outputWriter.WriteX(..., writer)"]
    end
    
    subgraph "Possible Destinations"
        File1["File Writer<br/>*os.File"]
        File2["Directory Writer<br/>*os.File per domain"]
        Stdout["STDOUT<br/>os.Stdout"]
        Custom["Custom Writer<br/>e.g., bytes.Buffer"]
    end
    
    EnumerateFunc --> IterateWriters
    IterateWriters --> CallOutputWriter
    
    CallOutputWriter -.->|writer 1| File1
    CallOutputWriter -.->|writer 2| File2
    CallOutputWriter -.->|writer 3| Stdout
    CallOutputWriter -.->|writer N| Custom
```

This design allows the same results to be written to multiple destinations (e.g., both a file and STDOUT) or enables library users to capture output programmatically. The `writers` slice is passed directly to the `EnumerateSingleDomainWithCtx` function [pkg/runner/enumerate.go:39]().

Sources: [pkg/runner/enumerate.go:39,213]()

---

## Silent Mode and Verbose Output

Additional flags control the verbosity of output to STDOUT:

| Flag | Effect | Output Behavior |
|------|--------|-----------------|
| `-silent` | Suppress informational messages | Only subdomains to STDOUT |
| `-v` | Enable verbose logging | Show source attribution per subdomain |
| `-nc, -no-color` | Disable colored output | Plain text without ANSI codes |

The `-silent` flag is particularly useful for pipeline integration, as it removes all metadata and progress indicators, outputting only the discovered subdomains. Verbose logging is handled by `gologger.Verbose()` calls [pkg/runner/enumerate.go:94]().

Sources: [pkg/runner/enumerate.go:94]()

---

## Error Handling in Output

The output writer methods return errors that are handled in the enumeration function. If any writer fails, the error is logged and the enumeration returns early:

```go
	for _, writer := range writers {
		var err error
		if r.options.HostIP {
			err = outputWriter.WriteHostIP(domain, foundResults, writer)
		} else if r.options.RemoveWildcard {
			err = outputWriter.WriteHostNoWildcard(domain, foundResults, writer)
		} else if r.options.CaptureSources {
			err = outputWriter.WriteSourceHost(domain, sourceMap, writer)
		} else {
			err = outputWriter.WriteHost(domain, uniqueMap, writer)
		}
		if err != nil {
			gologger.Error().Msgf("Could not write results for %s: %s\n", domain, err)
			return nil, err
		}
	}
```
[pkg/runner/enumerate.go:200-214]()

This ensures that output failures (e.g., disk full, permission denied) are properly propagated to the caller rather than silently failing.

Sources: [pkg/runner/enumerate.go:200-214]()

---

## Summary Statistics Output

After writing results, subfinder always outputs summary statistics to STDOUT (unless in silent mode):

```
[INF] Found 127 subdomains for example.com in 2 minutes 15 seconds
```

When the `-stats` flag is enabled, detailed per-source statistics are also displayed, showing the number of results and errors from each source. This is handled by the `printStats` function [pkg/runner/enumerate.go:220-291]().

Sources: [pkg/runner/enumerate.go:220-291]()

---

# Page: Filtering and Matching

# Filtering and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [pkg/runner/concurrency_test.go](pkg/runner/concurrency_test.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)
- [pkg/runner/util.go](pkg/runner/util.go)
- [pkg/runner/util_test.go](pkg/runner/util_test.go)
- [pkg/subscraping/sources/shodanct/shodanct.go](pkg/subscraping/sources/shodanct/shodanct.go)

</details>



## Purpose and Scope

This document explains subfinder's filtering and matching capabilities that allow users to include or exclude specific subdomains from enumeration results based on patterns. This covers the `-m` (match), `-f` (filter), and `-ei` (exclude IP) flags and their implementation in the enumeration pipeline.

For information about output formats and destinations, see [Output Formats](#6.1). For the complete enumeration pipeline, see [Enumeration Pipeline](#2.3).

---

## Overview of Filtering Mechanisms

Subfinder provides three mechanisms for controlling which results are included in the final output:

| Flag | Purpose | Type | Behavior |
|------|---------|------|----------|
| `-f, -filter` | Exclude matching subdomains | Blacklist | Removes subdomains matching specified patterns |
| `-m, -match` | Include only matching subdomains | Whitelist | Includes only subdomains matching specified patterns |
| `-ei, -exclude-ip` | Exclude IP addresses | Blacklist | Removes entries that are IP addresses instead of domain names |

These filters are applied during the enumeration process before results are written to output, allowing real-time filtering as subdomains are discovered from passive sources.

**Sources:** [README.md:71-98]()

---

## Filter Flag Implementation

### Purpose and Behavior

The `-f` or `-filter` flag implements a **blacklist** mechanism that excludes subdomains matching specified patterns. Filters are evaluated as regular expressions, allowing flexible pattern matching beyond simple string matching.

### Input Formats

The filter flag accepts patterns in two formats:

1. **Comma-separated patterns**: `-f "staging,dev,test"`
2. **File containing patterns**: `-f /path/to/filter-patterns.txt` (one pattern per line)

### Regex Compilation

Filter patterns are compiled into regular expressions during the initialization of the `Runner` struct. The `compileFilters` method [pkg/runner/runner.go:49]() is called by `NewRunner` [pkg/runner/runner.go:46-51]() to process the `MatchRegex` and `FilterRegex` options. These compiled regexes are stored in `runner.filterRegexes` [pkg/runner/runner.go:40]() and `runner.matchRegexes` [pkg/runner/runner.go:39]().

The `compileFilters` method [pkg/runner/runner.go:220-250]() handles both direct regex strings and file paths for patterns. If a pattern starts with `@`, it's treated as a file path, and patterns are loaded line by line. Each pattern is then compiled using `regexp.Compile`. If compilation fails, an error is returned.

```go
// compileFilters compiles the regexes for filtering and matching
func (r *Runner) compileFilters() error {
	for _, pattern := range r.options.MatchRegex {
		if strings.HasPrefix(pattern, "@") {
			// Load patterns from file
			patterns, err := loadFromFile(strings.TrimPrefix(pattern, "@"))
			if err != nil {
				return fmt.Errorf("failed to load match-regex file %s: %w", pattern, err)
			}
			for _, p := range patterns {
				re, err := regexp.Compile(p)
				if err != nil {
					return fmt.Errorf("invalid match-regex %q: %w", p, err)
				}
				r.matchRegexes = append(r.matchRegexes, re)
			}
		} else {
			re, err := regexp.Compile(pattern)
			if err != nil {
				return fmt.Errorf("invalid match-regex %q: %w", pattern, err)
			}
			r.matchRegexes = append(r.matchRegexes, re)
		}
	}
	// ... similar logic for FilterRegex
	return nil
}
```

### Application in Enumeration Pipeline

The filter logic is applied within the `filterAndMatchSubdomain` method [pkg/runner/runner.go:252-276](), which is called for each discovered subdomain.

```go
func (r *Runner) filterAndMatchSubdomain(subdomain string) bool {
	// If there are filter regexes, check if the subdomain matches any of them.
	// If it matches, it should be excluded.
	for _, filter := range r.filterRegexes {
		if filter.MatchString(subdomain) {
			return false
		}
	}
	// ... (match logic follows)
	return true
}
```

**Filters are evaluated first** before match patterns. If any filter pattern matches, the subdomain is immediately excluded regardless of match patterns.

**Sources:**
- [pkg/runner/runner.go:39-40]()
- [pkg/runner/runner.go:49-51]()
- [pkg/runner/runner.go:220-250]()
- [pkg/runner/runner.go:252-276]()
- [pkg/runner/filter_test.go:51-52]()

---

## Match Flag Implementation

### Purpose and Behavior

The `-m` or `-match` flag implements a **whitelist** mechanism that includes only subdomains matching specified patterns. Like filters, matches are evaluated as regular expressions.

### Input Formats

The match flag accepts the same input formats as filters:

1. **Comma-separated patterns**: `-m "api,admin,staging"`
2. **File containing patterns**: `-m /path/to/match-patterns.txt`

### Whitelist Logic

The match logic in `filterAndMatchSubdomain` [pkg/runner/runner.go:260-276]() follows these rules:

1. **If no match patterns are specified** (`r.matchRegexes` is empty): All subdomains pass (return `true`). This is the default behavior if no `-m` flag is used.
2. **If match patterns exist**: Only subdomains matching at least one pattern are included.
3. **If match patterns exist but none match**: The subdomain is excluded (return `false`).

```go
func (r *Runner) filterAndMatchSubdomain(subdomain string) bool {
	// ... (filter logic)

	// If there are match regexes, check if the subdomain matches any of them.
	// If it matches, it should be included. If no match regexes are provided,
	// all subdomains pass this stage.
	if len(r.matchRegexes) > 0 {
		for _, match := range r.matchRegexes {
			if match.MatchString(subdomain) {
				return true
			}
		}
		return false // No match regex matched, so exclude
	}
	return true // No match regexes provided, so include by default
}
```

### Interaction with Filters

Filters take precedence over matches. The evaluation order is:

1. **Filter evaluation**: If any filter matches, return `false` immediately.
2. **Match evaluation**: If filters don't match, evaluate match patterns.
3. **Default behavior**: If no match patterns are specified, include all.

This means you cannot use matches to override filters—a subdomain matching both a filter and a match pattern will be excluded.

**Sources:**
- [pkg/runner/runner.go:39]()
- [pkg/runner/runner.go:260-276]()
- [pkg/runner/filter_test.go:51-52]()

---

## IP Exclusion Flag

### Purpose

The `-ei` or `-exclude-ip` flag removes entries that are IP addresses rather than domain names from the input domain list. This is useful when processing mixed input containing both domains and IPs, ensuring only valid domain names are enumerated.

### Behavior

This flag operates on the **input domain list**, not on the discovered subdomains. It filters the domains passed via:
- `-d` flag (single domain)
- `-dL` flag (domain list file)
- STDIN input

The IP exclusion logic is applied during the input processing phase in `EnumerateMultipleDomainsWithCtx` [pkg/runner/runner.go:216-217](). A regular expression `ip := regexp.MustCompile(`^([0-9\.]+$)`)` is used to detect IPv4 addresses. If `r.options.ExcludeIP` is true and the input line matches the IP regex, it is skipped.

```go
// pkg/runner/runner.go
// ...
	scanner := bufio.NewScanner(reader)
	ip := regexp.MustCompile(`^([0-9\.]+$)`) // Only matches IPv4 for now
// ...
	for scanner.Scan() {
		domain := scanner.Text()
		if r.options.ExcludeIP && ip.MatchString(domain) {
			continue scan
		}
// ...
```

**Sources:**
- [pkg/runner/runner.go:216-217]()
- [README.md:98]()

---

## Filter and Match Decision Flow

```mermaid
flowchart TD
    Start["Subdomain Discovered<br/>from Source"]
    Normalize["Normalize Subdomain<br/>(lowercase, trim trailing dot)"]
    ValidateSuffix["Validate Suffix<br/>ends with .domain"]
    CheckFilter{"runner.filterRegexes<br/>defined?"}
    ApplyFilter["Test against<br/>each filter regex"]
    FilterMatch{"Any filter<br/>matches?"}
    Exclude1["Exclude subdomain<br/>return false"]
    CheckMatch{"runner.matchRegexes<br/>defined?"}
    ApplyMatch["Test against<br/>each match regex"]
    MatchFound{"Any match<br/>matches?"}
    Include["Include subdomain<br/>return true"]
    Exclude2["Exclude subdomain<br/>return false"]
    
    Start --> Normalize
    Normalize --> ValidateSuffix
    ValidateSuffix -->|Invalid| Exclude1
    ValidateSuffix -->|Valid| CheckFilter
    CheckFilter -->|Yes| ApplyFilter
    CheckFilter -->|No| CheckMatch
    ApplyFilter --> FilterMatch
    FilterMatch -->|Yes| Exclude1
    FilterMatch -->|No| CheckMatch
    CheckMatch -->|No| Include
    CheckMatch -->|Yes| ApplyMatch
    ApplyMatch --> MatchFound
    MatchFound -->|Yes| Include
    MatchFound -->|No| Exclude2
    
    style Start fill:#f9f9f9
    style Include fill:#e8f5e9
    style Exclude1 fill:#ffebee
    style Exclude2 fill:#ffebee
```

**Diagram: Filter and Match Evaluation Logic**

This diagram shows the complete decision flow in `filterAndMatchSubdomain` [pkg/runner/runner.go:252-276]() for determining whether a discovered subdomain should be included in results.

**Sources:** [pkg/runner/runner.go:252-276]()

---

## Pattern Syntax and Examples

### Regex Pattern Matching

Both filter and match patterns are compiled as Go regular expressions using the `regexp` package. This provides full regex syntax support:

| Pattern Type | Example | Matches |
|--------------|---------|---------|
| Literal string | `staging` | staging.example.com, api-staging.example.com |
| Prefix match | `^dev` | dev.example.com, dev-api.example.com |
| Suffix match | `prod$` | api-prod.example.com |
| Wildcard | `test.*api` | test-web-api.example.com, test1api.example.com |
| Character class | `[0-9]+` | server1.example.com, api-2.example.com |
| Alternation | `(dev\|staging)` | dev.example.com, staging.example.com |

### Common Use Cases

**Exclude development/testing environments:**
```bash
subfinder -d example.com -f "dev,test,staging,qa"
```

**Include only production subdomains:**
```bash
subfinder -d example.com -m "^prod,^api,^www"
```

**Exclude numbered subdomains (load balancers):**
```bash
subfinder -d example.com -f "^[0-9]+"
```

**Match specific service types:**
```bash
subfinder -d example.com -m "api.*,.*-service,admin.*"
```

### File-Based Patterns

Pattern files contain one pattern per line:

**filter-patterns.txt:**
```
^internal
^vpn
^dev[0-9]*
staging
test
```

Usage:
```bash
subfinder -d example.com -f filter-patterns.txt
```

**Sources:** [README.md:71-74]()

---

## Integration with Enumeration Pipeline

### Application Timing

The filtering and matching logic is applied during the passive enumeration phase within the `EnumerateSingleDomainWithCtx` method [pkg/runner/enumerate.go:36](). Specifically, after a subdomain is extracted from a source and normalized, `r.filterAndMatchSubdomain(subdomain)` is called [pkg/runner/enumerate.go:77]() to decide if it should be further processed.

```go
// Simplified flow within EnumerateSingleDomainWithCtx
for result := range results {
    // ...
    subdomain := normalizeSubdomain(result.Value) // Normalization
    // ...
    if matchSubdomain := r.filterAndMatchSubdomain(subdomain); matchSubdomain {
        // Subdomain passed filters, proceed to deduplication, resolution, and output
    } else {
        // Subdomain filtered out, update skipped counts
    }
}
```

### Performance Characteristics

```mermaid
flowchart LR
    Source["Passive Source<br/>returns result"]
    Channel["passiveResults<br/>channel"]
    Goroutine["Processing<br/>Goroutine"]
    Normalize["normalizeSubdomain<br/>(lowercase, trim dot)"]
    Validate["Suffix Validation<br/>HasSuffix check"]
    FilterMatch["filterAndMatchSubdomain<br/>regex evaluation"]
    Dedupe["Deduplication<br/>uniqueMap check"]
    Output["Output<br/>Writer"]
    
    Source --> Channel
    Channel --> Goroutine
    Goroutine --> Normalize
    Normalize --> Validate
    Validate --> FilterMatch
    FilterMatch -->|include| Dedupe
    FilterMatch -->|exclude| Goroutine
    Dedupe --> Output
    
    style FilterMatch fill:#fff3e0
    style Dedupe fill:#e8f5e9
```

**Diagram: Filter/Match Position in Enumeration Pipeline**

Filtering occurs **after normalization and suffix validation** but **before deduplication** and **before DNS resolution** (if active). This ensures:
- Invalid subdomains are rejected early.
- Regex evaluation happens only once per discovered subdomain (not per source).
- Excluded subdomains don't consume resources in later pipeline stages.

**Sources:**
- [pkg/runner/enumerate.go:36]()
- [pkg/runner/enumerate.go:77]()

---

## Code Entity Reference

### Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `compileFilters` | [pkg/runner/runner.go:220-250]() | Compiles regex patterns from `MatchRegex` and `FilterRegex` options. |
| `filterAndMatchSubdomain` | [pkg/runner/runner.go:252-276]() | Main filtering logic that evaluates filter and match patterns for a given subdomain. |
| `NewRunner` | [pkg/runner/runner.go:46]() | Initializes the `Runner` and calls `compileFilters`. |
| `EnumerateSingleDomainWithCtx` | [pkg/runner/enumerate.go:36]() | Enumeration orchestrator that calls `filterAndMatchSubdomain`. |
| `normalizeSubdomain` | [pkg/runner/util.go:49-51]() | Normalizes subdomains (lowercase, trim trailing dot) before filtering. |

### Key Data Structures

| Field | Type | Location | Purpose |
|-------|------|----------|---------|
| `matchRegexes` | `[]*regexp.Regexp` | `runner.Runner` [pkg/runner/runner.go:39]() | Compiled match patterns for inclusion. |
| `filterRegexes` | `[]*regexp.Regexp` | `runner.Runner` [pkg/runner/runner.go:40]() | Compiled filter patterns for exclusion. |
| `ExcludeIP` | `bool` | `runner.Options` | Flag to exclude IP addresses from input. |

### String Normalization

Before filtering, subdomains undergo normalization via `normalizeSubdomain` [pkg/runner/util.go:49-51]():

```go
// normalizeSubdomain normalizes a subdomain reported by a source. Sources
// reporting hosts verbatim keep the FQDN trailing dot or mixed case, which
// the domain suffix check in the enumerator would otherwise reject.
func normalizeSubdomain(s string) string {
	return strings.TrimSuffix(strings.ToLower(s), ".")
}
```

This ensures that pattern matching is case-insensitive and handles trailing dots consistently.

**Sources:**
- [pkg/runner/util.go:49-51]()
- [pkg/runner/enumerate.go:69]()

---

## Statistics Impact

Filtered subdomains affect source statistics reported when the `-statistics` flag is used. The `skippedCounts` map [pkg/runner/enumerate.go:61]() tracks how many results were filtered per source, and these counts are subtracted from the final statistics in [pkg/runner/enumerate.go:179-184]():

```go
for source, count := range skippedCounts {
    if stat, ok := statistics[source]; ok {
        stat.Results -= count
        statistics[source] = stat
    }
}
```

This ensures statistics reflect only the subdomains that passed filtering, not all discovered subdomains.

**Sources:** [pkg/runner/enumerate.go:173-186]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/runner/stats.go](pkg/runner/stats.go)

</details>



This document provides an overview of how subfinder is built from source, containerized for distribution, and automatically deployed through CI/CD pipelines. It covers the build process, multi-stage Docker containerization, GitHub Actions workflows for testing and releases, and the various deployment artifacts produced.

For detailed information about Docker containerization, see [Docker Build Process](#7.1). For comprehensive CI/CD workflow documentation, see [CI/CD Pipeline](#7.2). For details on the testing infrastructure, see [Testing Infrastructure](#7.3). For information on contributing and project metadata, see [Contributing and Project Meta](#7.4).

## Build Process Overview

Subfinder can be built from source using standard Go tooling. The build process compiles the main executable from the `cmd/subfinder` package and produces a single statically-linked binary.

### Local Build

The standard Go build command compiles subfinder:

```bash
go build ./cmd/subfinder
```

This produces a `subfinder` executable in the current directory. The build process:
1. Downloads dependencies via `go mod tidy` [.goreleaser.yml:5]()
2. Compiles the main package at `cmd/subfinder/main.go` [.goreleaser.yml:27]()
3. Links all dependencies into a single binary
4. Outputs to `.gitignore`-excluded paths: `cmd/subfinder/subfinder`, `v2/cmd/subfinder/subfinder`, or `v2/subfinder` [.gitignore:2-6]()

### Build Environments

The project supports builds across multiple operating systems and architectures, as configured in `.goreleaser.yml` [.goreleaser.yml:10-18]():

| Platform | `goos` | `goarch` | Support Level |
|----------|--------|----------|---------------|
| Linux    | `linux`  | `amd64`, `386`, `arm`, `arm64` | Primary |
| macOS    | `darwin` | `amd64`, `arm64` | Primary |
| Windows  | `windows`| `amd64`, `386` | Primary |

**Sources:** [.goreleaser.yml:10-18](), [.gitignore:1-11]()

## Docker Containerization Strategy

Subfinder uses a **multi-stage Docker build** to create minimal container images. This approach separates the build environment from the runtime environment, significantly reducing final image size.

```mermaid
graph TB
    subgraph BuildStage["GoReleaser Build (Internal)"]
        GoModTidy["go mod tidy"]
        Compile["go build -o subfinder cmd/subfinder/main.go"]
        Binary["subfinder binary"]
    end
    
    subgraph RuntimeStage["Dockerfile: alpine:latest"]
        BaseImage[alpine:latest]
        LabelMetadata["LABEL org.opencontainers.image.*"]
        InstallDeps["RUN apk add bind-tools ca-certificates"]
        CopyBinary["COPY $TARGETPLATFORM/subfinder /usr/local/bin/"]
        Entrypoint["ENTRYPOINT [\"subfinder\"]"]
    end
    
    GoModTidy --> Compile
    Compile --> Binary
    Binary -.->|"provided by GoReleaser"| CopyBinary
    
    BaseImage --> LabelMetadata
    LabelMetadata --> InstallDeps
    InstallDeps --> CopyBinary
    CopyBinary --> Entrypoint
```

**Diagram: Docker Image Build Flow**

The `Dockerfile` defines the runtime environment [Dockerfile:1-15]():

1.  **Base Image**: `alpine:latest` is used for a minimal footprint [Dockerfile:1]().
2.  **Metadata**: Open Container Initiative (OCI) labels are applied for image description and authorship [Dockerfile:3-7]().
3.  **Dependencies**: `bind-tools` (for DNS utilities) and `ca-certificates` are installed [Dockerfile:9-10]().
4.  **Binary Copy**: The pre-compiled `subfinder` binary (provided by GoReleaser for specific `TARGETPLATFORM`) is copied into `/usr/local/bin/` [Dockerfile:12-13]().
5.  **Entrypoint**: The container is configured to run `subfinder` directly [Dockerfile:15]().

This process, orchestrated by GoReleaser, produces a minimal container with only essential runtime dependencies.

**Sources:** [Dockerfile:1-15](), [.goreleaser.yml:37-57]()

## Continuous Integration Pipeline

The CI/CD system uses GitHub Actions to automate testing, building, and releasing. The pipeline ensures code quality before any deployment occurs. For detailed information, see [CI/CD Pipeline](#7.2).

```mermaid
graph LR
    subgraph Triggers["Trigger Events"]
        PullRequest["Pull Request<br/>*.go, *.mod files"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
        GitTag["Git tag push<br/>v*"]
    end
    
    subgraph BuildTest["build-test.yml"]
        LintJob["Lint Job<br/>golangci-lint"]
        BuildMatrix["Build Matrix<br/>ubuntu/windows/macOS"]
        UnitTests["Unit Tests<br/>with API keys"]
        RaceDetection["Race Detection<br/>go build -race"]
        ExampleRun["Example Execution"]
    end
    
    subgraph Release["release.yml"]
        Checkout["Checkout code"]
        GoSetup["Setup Go"]
        DockerLogin["Login to DockerHub"]
        GoReleaserAction["Create release on GitHub<br/>(GoReleaser)"]
    end
    
    subgraph Artifacts["Deployment Artifacts"]
        GitHubRelease["GitHub Release<br/>multi-platform binaries"]
        DockerHub["DockerHub Images<br/>multi-arch"]
    end
    
    PullRequest --> BuildTest
    ManualDispatch --> BuildTest
    BuildTest --> Release
    GitTag --> Release
    
    Release --> GitHubRelease
    Release --> DockerHub
```

**Diagram: High-Level CI/CD Pipeline**

### Build and Test Workflow

The `build-test.yml` workflow handles linting, building, and testing across various platforms. This workflow ensures code quality and functional correctness. For details, see [CI/CD Pipeline](#7.2) and [Testing Infrastructure](#7.3).

### Release Process

The release pipeline is triggered by Git tags matching the pattern `v*` or via manual workflow dispatch [.github/workflows/release.yml:4-7](). This workflow uses GoReleaser to automate the creation of GitHub releases, multi-platform binaries, and Docker images.

```mermaid
graph TD
    TagPush["Git Tag Push<br/>v2.x.x"]
    ManualTrigger["Manual Workflow Dispatch"]
    
    subgraph ReleaseJob["release job: ubuntu-latest-16-cores"]
        CheckoutFull["actions/checkout@v6<br/>fetch-depth: 0"]
        SetupGo["projectdiscovery/actions/setup/go@v1"]
        DockerLogin["docker/login-action@v4<br/>DockerHub credentials"]
        GoReleaserAction["projectdiscovery/actions/goreleaser@v1<br/>release: true"]
    end
    
    subgraph Secrets["Environment Secrets"]
        GitHubToken["GITHUB_TOKEN<br/>Release creation"]
        DockerUsername["DOCKER_USERNAME"]
        DockerToken["DOCKER_TOKEN"]
        SlackWebhook["RELEASE_SLACK_WEBHOOK<br/>Notifications"]
        DiscordID["DISCORD_WEBHOOK_ID"]
        DiscordToken["DISCORD_WEBHOOK_TOKEN"]
    end
    
    subgraph Outputs["Release Outputs"]
        GitHubReleasePage["GitHub Release Page<br/>Changelog + Binaries"]
        MultiPlatformBins["Platform-Specific Binaries<br/>linux/windows/darwin<br/>amd64/arm64/arm"]
        Checksums["Checksums File<br/>SHA256 hashes"]
        DockerHubImages["DockerHub Images<br/>projectdiscovery/subfinder"]
    end
    
    TagPush --> CheckoutFull
    ManualTrigger --> CheckoutFull
    CheckoutFull --> SetupGo
    SetupGo --> DockerLogin
    DockerLogin --> GoReleaserAction
    
    GitHubToken -.->|"auth"| GoReleaserAction
    DockerUsername -.->|"auth"| DockerLogin
    DockerToken -.->|"auth"| DockerLogin
    SlackWebhook -.->|"notify"| GoReleaserAction
    DiscordID -.->|"notify"| GoReleaserAction
    DiscordToken -.->|"notify"| GoReleaserAction
    
    GoReleaserAction --> GitHubReleasePage
    GoReleaserAction --> MultiPlatformBins
    GoReleaserAction --> Checksums
    GoReleaserAction --> DockerHubImages
```

**Diagram: Release Workflow Details**

The `release.yml` workflow [.github/workflows/release.yml:1-34]() performs the following steps:
1.  **Checkout Code**: Fetches the full Git history using `actions/checkout@v6` [].github/workflows/release.yml:13-16]().
2.  **Setup Go**: Configures the Go environment using `projectdiscovery/actions/setup/go@v1` [.github/workflows/release.yml:18]().
3.  **Docker Login**: Authenticates with DockerHub using provided secrets [.github/workflows/release.yml:20-24]().
4.  **Create Release**: Executes GoReleaser to build binaries, create GitHub releases, and publish Docker images [.github/workflows/release.yml:26-34](). This step also handles notifications to Slack and Discord.

**Sources:** [.github/workflows/release.yml:1-34](), [.goreleaser.yml:37-67]()

## Deployment Artifacts

The release process produces multiple deployment artifacts for different consumption methods:

### GitHub Release Binaries

GoReleaser generates pre-compiled binaries for various platforms and architectures, as defined in `.goreleaser.yml` [.goreleaser.yml:10-18](). These are packaged into zip archives [.goreleaser.yml:29-32]().
-   **Naming**: `subfinder_<version>_<os>_<arch>.zip` [.goreleaser.yml:32]()
-   **Checksums**: SHA256 checksums are generated for all artifacts [.goreleaser.yml:34-35]().

### Docker Images

Docker images are built and pushed to DockerHub under the `projectdiscovery/subfinder` repository [.goreleaser.yml:38-39]().
-   **Tags**: `latest`, `v<major>`, `v<major>.<minor>`, and the full Git tag `{{ .Tag }}` are applied [.goreleaser.yml:40-43]().
-   **Platforms**: Images are built for `linux/amd64`, `linux/arm64`, and `linux/arm/v6` [.goreleaser.yml:50-52]().
-   **Labels**: OCI image labels are applied, including creation date, version, and commit hash [.goreleaser.yml:45-49]().

### Distribution Channels

| Artifact Type | Location | Update Frequency |
|---------------|----------|------------------|
| Source Code   | GitHub repository | Every commit |
| Binary Releases | GitHub Releases | Tagged versions |
| Docker Images | DockerHub | Tagged versions + latest |
| Go Module     | pkg.go.dev | Automatic via proxy |

**Sources:** [Dockerfile:10-15](), [.github/workflows/release.yml:26-34](), [.goreleaser.yml:10-57]()

## Build Requirements

### Local Development Build

Minimum requirements for building from source:

| Component | Requirement |
|-----------|-------------|
| Go Version | 1.26.0 or later [go.mod:3]() |
| OS | Linux, macOS, or Windows |
| RAM | 2GB minimum (4GB recommended) |
| Disk Space | 500MB for dependencies and build |

### Docker Build

Docker build requirements (handled by GitHub Actions for releases):
-   Docker Engine 18.09+ (for multi-stage builds)
-   BuildKit support (for efficient layer caching)
-   1GB RAM for build container
-   Network access for `go mod tidy`

### CI/CD Requirements

GitHub Actions runner specifications:
-   **Build/Test**: Standard runners (ubuntu/windows/macOS-latest)
-   **Release**: 16-core runner (`ubuntu-latest-16-cores`) for faster multi-platform compilation [.github/workflows/release.yml:11]()

**Sources:** [go.mod:3](), [.github/workflows/release.yml:11](), [Dockerfile:1-15]()

---

# Page: Docker Build Process

# Docker Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)

</details>



## Overview

SubFinder uses a multi-stage Docker build process defined in [Dockerfile:1-15]() to create a minimal container image. The build compiles the subfinder binary in a Go build environment, then copies only the binary and runtime dependencies into a lightweight Alpine Linux image. This approach minimizes the final image size while ensuring all necessary DNS tools and CA certificates are available for subdomain enumeration.

The Docker image is automatically built and published to DockerHub via the `.github/workflows/release.yml` workflow after each release.

## Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Build Stage: GoReleaser"
        GoModTidy["go mod tidy"]
        GoBuild["go build -o subfinder<br/>cmd/subfinder/main.go"]
        BuildBinary["subfinder<br/>Compiled binary"]
    end
    
    subgraph "Release Stage: final image"
        ReleaseBase["alpine:latest<br/>Minimal base"]
        RuntimeDeps["apk add bind-tools ca-certificates<br/>DNS & SSL tools"]
        BinaryCopy["COPY $TARGETPLATFORM/subfinder<br/>/usr/local/bin/"]
        Entrypoint["ENTRYPOINT subfinder"]
        FinalImage["projectdiscovery/subfinder:latest<br/>Minimal Alpine Image"]
    end
    
    GoModTidy --> GoBuild
    GoBuild --> BuildBinary
    
    BuildBinary -.->|"Provided by GoReleaser"| BinaryCopy
    ReleaseBase --> RuntimeDeps
    RuntimeDeps --> BinaryCopy
    BinaryCopy --> Entrypoint
    Entrypoint --> FinalImage
```

**Multi-Stage Build Pattern**: The `Dockerfile` itself is simpler because GoReleaser handles the compilation of multi-architecture binaries. The `Dockerfile` then takes these pre-compiled binaries and places them into a minimal Alpine image. This pattern ensures that the final image is small and contains only the necessary runtime components.

Sources: [Dockerfile:1-15](), [.goreleaser.yml:7-28]()

## Dockerfile Structure

The SubFinder [Dockerfile:1-15]() is designed to be used with GoReleaser's multi-architecture build capabilities. It focuses solely on creating the final runtime image.

| Instruction | Purpose | Code Reference |
|-------------|---------|----------------|
| `FROM alpine:latest` | Minimal Alpine Linux base (~5 MB) | [Dockerfile:1]() |
| `LABEL org.opencontainers.image.authors="ProjectDiscovery"` | OCI image metadata | [Dockerfile:3]() |
| `LABEL org.opencontainers.image.description="Fast passive subdomain enumeration tool."` | OCI image metadata | [Dockerfile:4]() |
| `LABEL org.opencontainers.image.licenses="MIT"` | OCI image metadata | [Dockerfile:5]() |
| `LABEL org.opencontainers.image.title="subfinder"` | OCI image metadata | [Dockerfile:6]() |
| `LABEL org.opencontainers.image.url="https://github.com/projectdiscovery/subfinder"` | OCI image metadata | [Dockerfile:7]() |
| `RUN apk upgrade --no-cache` | Apply latest security patches | [Dockerfile:9]() |
| `RUN apk add --no-cache bind-tools ca-certificates` | Install DNS utilities (`dig`, `nslookup`) and root CA certificates | [Dockerfile:10]() |
| `ARG TARGETPLATFORM` | Argument to specify target platform for binary copy | [Dockerfile:12]() |
| `COPY $TARGETPLATFORM/subfinder /usr/local/bin/` | Copy the pre-compiled binary for the specific platform | [Dockerfile:13]() |
| `ENTRYPOINT ["subfinder"]` | Set container entrypoint to subfinder command | [Dockerfile:15]() |

**Runtime Dependencies**:
- `bind-tools`: Provides DNS query tools that subfinder may invoke for active resolution mode (see page 5)
- `ca-certificates`: Enables HTTPS connections to 46+ external APIs (GitHub, Shodan, VirusTotal, etc.)

The final image contains only the subfinder binary and essential runtime dependencies, reducing the attack surface and image size.

Sources: [Dockerfile:1-15]()

## Image Size Comparison

The GoReleaser and Dockerfile combination provides significant size reduction:

| Stage/Approach | Size | Contents | Security Impact |
|----------------|------|----------|-----------------|
| GoReleaser Build | N/A (host build) | Go toolchain, source code, go modules, binary | Build environment, not part of image |
| Final Docker Image | ~20-30 MB | subfinder binary, bind-tools, ca-certificates | Minimal attack surface |
| Hypothetical single-stage | ~300-400 MB | All build dependencies in runtime | Unnecessary exposure |

**Benefits**:
- **Distribution**: Smaller images download and deploy faster
- **Startup**: Less data to load into memory at container start
- **Security**: Build tools (gcc, go compiler) are not present in the runtime image and cannot be exploited

Sources: [Dockerfile:1-15]()

## Build Process Flow (GoReleaser Integration)

```mermaid
sequenceDiagram
    participant User
    participant GitHubActions as "GitHub Actions (release.yml)"
    participant GoReleaser as "GoReleaser (.goreleaser.yml)"
    participant Docker as "Docker Engine"
    participant AlpineBase as "alpine:latest Stage"
    participant FinalImage as "projectdiscovery/subfinder"

    User->>GitHubActions: Push tag vX.Y.Z
    GitHubActions->>GoReleaser: Run GoReleaser
    GoReleaser->>GoReleaser: go mod tidy
    GoReleaser->>GoReleaser: Build binaries for linux/amd64, linux/arm64, linux/arm/v6
    Note over GoReleaser: Binaries created in dist/
    GoReleaser->>Docker: Build Docker images (dockers_v2 section)
    Docker->>AlpineBase: FROM alpine:latest
    AlpineBase->>AlpineBase: RUN apk add bind-tools ca-certificates
    Docker->>AlpineBase: COPY $TARGETPLATFORM/subfinder /usr/local/bin/
    AlpineBase->>FinalImage: Set ENTRYPOINT ["subfinder"]
    FinalImage->>Docker: Image ready for platform
    Docker->>GoReleaser: Image built
    GoReleaser->>GitHubActions: Push images to DockerHub
    GitHubActions->>User: Release complete
```

**GoReleaser Role**: GoReleaser orchestrates the entire build process, including compiling binaries for various architectures and then instructing Docker to build the final images using the `Dockerfile`. The `dockers_v2` section in [.goreleaser.yml:37-57]() defines how Docker images are built and tagged.

Sources: [Dockerfile:1-15](), [.goreleaser.yml:37-57](), [.github/workflows/release.yml:26-33]()

## Building the Image Locally (GoReleaser approach)

While `docker build -t subfinder .` can be used for a single architecture if the binary is pre-compiled and placed in a `linux/amd64` (or other platform) directory, the intended multi-architecture build is managed by GoReleaser.

To simulate the GoReleaser build locally (requires GoReleaser installed):

```bash
# Build binaries and Docker images locally (without publishing)
goreleaser --snapshot --skip-publish --rm-dist
```

This command will:
1. Compile binaries for all defined architectures in [.goreleaser.yml:10-18]().
2. Create a `dist` directory containing these binaries.
3. Build Docker images using the `Dockerfile` for each specified platform in [.goreleaser.yml:50-52](), copying the respective binary from the `dist` directory.

**Build Context**: The `COPY $TARGETPLATFORM/subfinder` instruction in [Dockerfile:13]() expects the binary to be available in a directory named after the target platform (e.g., `linux/amd64/subfinder`). GoReleaser handles placing these binaries correctly before invoking Docker.

Sources: [Dockerfile:1-15](), [.goreleaser.yml:7-28](), [.goreleaser.yml:50-52]()

## Running SubFinder in Docker

The [Dockerfile:15]() `ENTRYPOINT` directive configures the container to execute `subfinder` directly:

```bash
# Basic usage - enumerate single domain
docker run -it projectdiscovery/subfinder -d example.com

# Volume mount for persistent configuration
docker run -it \
  -v $HOME/.config/subfinder:/root/.config/subfinder \
  projectdiscovery/subfinder -d example.com

# Volume mount for provider API keys
docker run -it \
  -v $HOME/.config/subfinder:/root/.config/subfinder \
  projectdiscovery/subfinder -d example.com
```

**Argument Passing**: Arguments after the image name are passed directly to the subfinder binary due to `ENTRYPOINT ["subfinder"]`. See page 1.2 for CLI flag documentation.

**Configuration Files**: Mount `~/.config/subfinder/` to persist:
- `config.yaml`: General settings (see page 2.1)
- `provider-config.yaml`: API keys (see page 4)

Sources: [Dockerfile:15]()

## Automated Docker Publishing

SubFinder uses GitHub Actions and GoReleaser to automatically build and publish multi-architecture Docker images to DockerHub. The workflow is defined in [.github/workflows/release.yml:1-34]().

### Workflow Trigger

```mermaid
graph LR
    PushTag["Push Git Tag<br/>(e.g., v2.6.3)"]
    WorkflowDispatch["Manual Trigger<br/>(workflow_dispatch)"]
    ReleaseJob["release job<br/>(release.yml)"]
    GoReleaserAction["projectdiscovery/actions/goreleaser@v1"]
    DockerHub["DockerHub<br/>projectdiscovery/subfinder"]
    
    PushTag --> ReleaseJob
    WorkflowDispatch --> ReleaseJob
    ReleaseJob --> GoReleaserAction
    GoReleaserAction --> DockerHub
```

**Workflow Trigger**: The `release` job is triggered on a `push` event to a tag matching `v*` or manually via `workflow_dispatch` [.github/workflows/release.yml:3-8]().

Sources: [.github/workflows/release.yml:3-8]()

### Multi-Architecture Build (GoReleaser)

GoReleaser, configured via [.goreleaser.yml:37-57](), handles the multi-architecture Docker image build.

| Architecture | Platform Identifier | Use Case |
|--------------|---------------------|----------|
| x86_64 | `linux/amd64` | Standard Linux servers, cloud instances |
| ARM 64-bit | `linux/arm64` | AWS Graviton, Apple M1/M2, modern ARM servers |
| ARM 32-bit | `linux/arm/v6` | Raspberry Pi, embedded systems |

**GoReleaser Docker Configuration** [.goreleaser.yml:37-57]():
```yaml
dockers_v2:
  - images:
      - projectdiscovery/subfinder
    tags:
      - '{{ .Tag }}'
      - 'v{{ .Major }}.{{ .Minor }}'
      - 'v{{ .Major }}'
      - latest
    labels:
      # ... OCI labels ...
    platforms:
      - linux/amd64
      - linux/arm64
      - linux/arm/v6
    disable: '{{ and .IsSnapshot (isEnvSet "CI") }}'
```

The `platforms` key in `.goreleaser.yml` explicitly lists the target architectures. GoReleaser uses Docker Buildx to build and push these multi-architecture images. The `disable` field prevents Docker image builds for CI snapshots, ensuring they only occur on official releases.

Sources: [.goreleaser.yml:37-57]()

### Image Tagging Strategy

GoReleaser applies multiple tags to the Docker images as defined in [.goreleaser.yml:40-44]():

1. **Full Tag**: `projectdiscovery/subfinder:v2.6.3` - Immutable reference to specific release.
2. **Minor Tag**: `projectdiscovery/subfinder:v2.6` - Points to the latest patch release within a minor version.
3. **Major Tag**: `projectdiscovery/subfinder:v2` - Points to the latest release within a major version.
4. **Latest Tag**: `projectdiscovery/subfinder:latest` - Always points to the most recent release.

Sources: [.goreleaser.yml:40-44]()

### Workflow Steps

```mermaid
sequenceDiagram
    participant Workflow as "release.yml"
    participant DockerHub as "DockerHub Registry"
    participant GoReleaser as "GoReleaser"
    
    Workflow->>DockerHub: Login (docker/login-action)
    Workflow->>GoReleaser: Run GoReleaser action
    GoReleaser->>GoReleaser: Build binaries (all platforms)
    GoReleaser->>GoReleaser: Build Docker images (using Dockerfile)
    GoReleaser->>DockerHub: Push multi-arch images with tags
```

**Build Infrastructure**: The workflow runs on `ubuntu-latest-16-cores` [.github/workflows/release.yml:11]() to provide sufficient resources for the GoReleaser build process, including multi-architecture Docker image creation.

Sources: [.github/workflows/release.yml:10-34]()

## Docker Build Artifacts

When working with SubFinder's Docker build, the following artifacts are notable:

| Artifact | Description | Location |
|----------|-------------|----------|
| Source Code | Complete codebase | Used by GoReleaser on build host |
| Go Modules | Dependency packages | Downloaded by GoReleaser on build host |
| SubFinder Binary | Compiled executable | `/usr/local/bin/subfinder` in final image |
| Build Tools | Compilation tools | Present only on GoReleaser build host |

The `.gitignore` file indicates that built binaries are not committed to the repository, reinforcing the practice of building them during the GoReleaser/Docker build process.

Sources: [Dockerfile:1-15](), [.gitignore:1-11]()

## Container Security Considerations

The GoReleaser-driven Docker build approach enhances security in several ways:

1. **Reduced attack surface**: The final image contains only the necessary runtime components, eliminating build tools that could be exploited.
2. **Up-to-date base**: Using `alpine:latest` ensures the base image is current, and `apk upgrade` applies the latest security patches [Dockerfile:9]().
3. **Explicit dependency installation**: Only required packages (`bind-tools`, `ca-certificates`) are installed [Dockerfile:10]().
4. **OCI Labels**: Standard Open Container Initiative labels are included [Dockerfile:3-7](), providing useful metadata for image scanning and management.

These practices align with container security best practices and help maintain a secure runtime environment for SubFinder.

Sources: [Dockerfile:3-7](), [Dockerfile:9-10]()

## Conclusion

The Docker build process for SubFinder, orchestrated by GoReleaser, creates efficient, minimal, and secure multi-architecture container images. By leveraging GoReleaser for compilation and a simple `Dockerfile` for packaging, the resulting images contain only the necessary components for running SubFinder while excluding all build-time dependencies and source code. This approach optimizes both the size and security of the container without compromising functionality.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/release.yml](.github/release.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/compat-checks.yml](.github/workflows/compat-checks.yml)
- [.github/workflows/dep-auto-merge.yml](.github/workflows/dep-auto-merge.yml)
- [.github/workflows/release-test.yml](.github/workflows/release-test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.goreleaser.yml](.goreleaser.yml)
- [Dockerfile](Dockerfile)

</details>



## Purpose and Scope

This document describes subfinder's continuous integration and continuous deployment (CI/CD) infrastructure, implemented using GitHub Actions. The pipeline automates code quality checks, multi-platform builds, comprehensive testing with API key integration, and automated releases to GitHub and DockerHub.

For information about the Docker build process and containerization strategy, see [Docker Build Process](#7.1). For details on programmatic library usage, see [Using as a Library](#8).

## Overview

Subfinder's CI/CD system consists of three primary components:

1. **Build-Test Workflow**: Validates code quality, builds on multiple platforms, and executes tests with live API credentials
2. **Release Workflow**: Automates binary compilation and GitHub release creation using GoReleaser
3. **Dependency Management**: Automated weekly dependency updates via Dependabot

```mermaid
graph TB
    subgraph "Development Flow"
        DevBranch["dev branch"]
        PR["Pull Request"]
        CodeChange["Code Change<br/>*.go or *.mod"]
    end
    
    subgraph "Build-Test Workflow"
        Trigger1["Trigger: PR paths<br/>**.go, **.mod"]
        LintJob["Job: lint<br/>golangci-lint"]
        BuildJob["Job: build<br/>Matrix: 3 OS"]
        TestJob["Tests<br/>23 API Keys"]
        RaceJob["Race Detection<br/>go build -race"]
        ExampleJob["Example Test<br/>go run examples"]
    end
    
    subgraph "Release Workflow"
        Trigger2["Trigger: tag push<br/>v*"]
        ReleaseJob["Job: release<br/>ubuntu-latest-16-cores"]
        GoReleaser["goreleaser/goreleaser-action@v1"]
        GitHubRelease["GitHub Release"]
        DockerHub["DockerHub Publish"]
        Notifications["Slack + Discord"]
    end
    
    subgraph "Dependency Management"
        Dependabot["Dependabot<br/>Weekly Schedule"]
        DepPR["Dependency Update PR"]
        TargetBranch["Target: dev branch"]
    end
    
    CodeChange --> PR
    PR --> Trigger1
    Trigger1 --> LintJob
    LintJob --> BuildJob
    BuildJob --> TestJob
    TestJob --> RaceJob
    RaceJob --> ExampleJob
    
    DevBranch --> Trigger2
    Trigger2 --> ReleaseJob
    ReleaseJob --> GoReleaser
    GoReleaser --> GitHubRelease
    GoReleaser --> DockerHub
    GoReleaser --> Notifications
    
    Dependabot --> DepPR
    DepPR --> TargetBranch
    TargetBranch --> Trigger1
```

**Workflow Interaction Flow**

Sources: [.github/workflows/build-test.yml:1-75](), [.github/workflows/release.yml:1-34](), [.github/dependabot.yml:1-48]()

## Build-Test Workflow

The build-test workflow is defined in `.github/workflows/build-test.yml` and validates all code changes before merging.

### Trigger Configuration

The workflow activates on:
- Pull requests modifying Go source files (`**.go`) or module files (`**.mod`)
- Manual workflow dispatch with optional `-short` flag

```mermaid
graph LR
    subgraph "Trigger Events"
        PREvent["pull_request event"]
        PathFilter["paths filter"]
        ManualDispatch["workflow_dispatch"]
        ShortFlag["input: short<br/>type: boolean"]
    end
    
    subgraph "Conditions"
        BotCheck["Condition:<br/>!endsWith(github.actor, '[bot]')"]
    end
    
    PREvent --> PathFilter
    PathFilter --> BotCheck
    ManualDispatch --> ShortFlag
    ShortFlag --> BotCheck
```

**Trigger Configuration**

Sources: [.github/workflows/build-test.yml:3-15]()

### Lint Job

The `lint` job enforces code quality standards using `golangci-lint`.

| Configuration | Value |
|--------------|-------|
| Job Name | `lint` |
| Runner | `ubuntu-latest` |
| Condition | `!endsWith(github.actor, '[bot]')` |
| Linter | `projectdiscovery/actions/golangci-lint/v2@v1` |

**Key Steps:**
1. Checkout code using `actions/checkout@v6` [github/workflows/build-test.yml:22]()
2. Setup Go using `projectdiscovery/actions/setup/go@v1` [github/workflows/build-test.yml:23]()
3. Execute `golangci-lint` [github/workflows/build-test.yml:24]()

Sources: [.github/workflows/build-test.yml:18-25]()

### Build Job

The `build` job validates compilation across three operating systems using a matrix strategy.

```mermaid
graph TB
    subgraph "Matrix Strategy"
        Matrix["strategy.matrix"]
        Ubuntu["os: ubuntu-latest"]
        Windows["os: windows-latest"]
        MacOS["os: macOS-latest"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v6"]
        SetupGo["projectdiscovery/actions/setup/go@v1"]
        BuildAll["go build ./..."]
        RunTests["go test ./... -v"]
        RaceTest["go build -race ./..."]
        ExampleRun["go run .<br/>working-directory: examples"]
    end
    
    subgraph "Dependencies"
        LintDep["needs: [lint]"]
    end
    
    Matrix --> Ubuntu
    Matrix --> Windows
    Matrix --> MacOS
    
    LintDep --> Checkout
    Checkout --> SetupGo
    SetupGo --> BuildAll
    BuildAll --> RunTests
    RunTests --> RaceTest
    RaceTest --> ExampleRun
```

**Multi-OS Build Matrix**

Sources: [.github/workflows/build-test.yml:28-36]()

### Test Execution with API Keys

The test suite executes with 23 API keys injected as environment variables, enabling live integration testing against external sources.

| API Key Environment Variable | Source Service |
|------------------------------|----------------|
| `BEVIGIL_API_KEY` | BeVigil |
| `BINARYEDGE_API_KEY` | BinaryEdge |
| `BUFFEROVER_API_KEY` | BufferOver |
| `C99_API_KEY` | C99 |
| `CENSYS_API_KEY` | Censys |
| `CERTSPOTTER_API_KEY` | CertSpotter |
| `CHAOS_API_KEY` | Chaos (ProjectDiscovery) |
| `CHINAZ_API_KEY` | ChinaZ |
| `DNSDB_API_KEY` | DNSDB |
| `DNSREPO_API_KEY` | DNSRepo |
| `FOFA_API_KEY` | FOFA |
| `FULLHUNT_API_KEY` | FullHunt |
| `GITHUB_API_KEY` | GitHub |
| `INTELX_API_KEY` | Intelligence X |
| `LEAKIX_API_KEY` | LeakIX |
| `QUAKE_API_KEY` | Quake |
| `ROBTEX_API_KEY` | Robtex |
| `SECURITYTRAILS_API_KEY` | SecurityTrails |
| `SHODAN_API_KEY` | Shodan |
| `THREATBOOK_API_KEY` | ThreatBook |
| `URLSCAN_API_KEY` | URLScan |
| `VIRUSTOTAL_API_KEY` | VirusTotal |
| `WHOISXMLAPI_API_KEY` | WhoisXML API |
| `ZOOMEYEAPI_API_KEY` | ZoomEye |

**Test Retry Configuration:**
- Action: `nick-fields/retry@v3` [github/workflows/build-test.yml:64]()
- Timeout: 360 seconds [github/workflows/build-test.yml:66]()
- Max Attempts: 3 [github/workflows/build-test.yml:67]()
- Command: `go test ./... -v` (with optional `-short` flag) [github/workflows/build-test.yml:68]()

Sources: [.github/workflows/build-test.yml:38-69]()

### Race Condition Detection

The workflow includes race condition detection using Go's built-in race detector:

```
go build -race ./...
```

This compiles all packages with race detection instrumentation to identify data races during concurrent operations.

Sources: [.github/workflows/build-test.yml:71-71]()

### Example Validation

The workflow validates the SDK example code by executing it:

```
go run .
```

This runs in the `examples/` directory to ensure library usage documentation remains functional.

Sources: [.github/workflows/build-test.yml:74-75]()

## Release Workflow

The release workflow automates binary compilation, packaging, and distribution using GoReleaser.

```mermaid
graph TB
    subgraph "Trigger"
        TagPush["Push event:<br/>tags: v*"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "Release Job"
        Runner["runs-on:<br/>ubuntu-latest-16-cores"]
        Checkout["actions/checkout@v6<br/>fetch-depth: 0"]
        SetupGo["projectdiscovery/actions/setup/go@v1"]
        LoginDocker["docker/login-action@v4"]
        GoReleaserAction["projectdiscovery/actions/goreleaser@v1"]
        ReleaseArgs["with: release: true"]
    end
    
    subgraph "Environment Variables"
        GitHubToken["GITHUB_TOKEN<br/>secrets.GITHUB_TOKEN"]
        SlackWebhook["SLACK_WEBHOOK<br/>secrets.RELEASE_SLACK_WEBHOOK"]
        DiscordID["DISCORD_WEBHOOK_ID<br/>secrets.DISCORD_WEBHOOK_ID"]
        DiscordToken["DISCORD_WEBHOOK_TOKEN<br/>secrets.DISCORD_WEBHOOK_TOKEN"]
        DockerUsername["DOCKER_USERNAME<br/>secrets.DOCKER_USERNAME"]
        DockerToken["DOCKER_TOKEN<br/>secrets.DOCKER_TOKEN"]
    end
    
    subgraph "Artifacts"
        GitHubRelease["GitHub Release<br/>Multi-platform binaries"]
        DockerHubImages["DockerHub Images<br/>projectdiscovery/subfinder"]
        Notifications["Slack + Discord<br/>Release announcements"]
    end
    
    TagPush --> Runner
    ManualTrigger --> Runner
    Runner --> Checkout
    Checkout --> SetupGo
    SetupGo --> LoginDocker
    LoginDocker --> GoReleaserAction
    GoReleaserAction --> ReleaseArgs
    
    GitHubToken --> GoReleaserAction
    SlackWebhook --> GoReleaserAction
    DiscordID --> GoReleaserAction
    DiscordToken --> GoReleaserAction
    DockerUsername --> LoginDocker
    DockerToken --> LoginDocker
    
    GoReleaserAction --> GitHubRelease
    GoReleaserAction --> DockerHubImages
    GoReleaserAction --> Notifications
```

**Release Workflow Architecture**

Sources: [.github/workflows/release.yml:1-34]()

### Release Job Configuration

| Configuration | Value |
|--------------|-------|
| Workflow Name | `🎉 Release` |
| Runner | `ubuntu-latest-16-cores` [github/workflows/release.yml:11]()
| Trigger Pattern | `v*` tags [github/workflows/release.yml:5]()
| GoReleaser Action | `projectdiscovery/actions/goreleaser@v1` [github/workflows/release.yml:27]()
| Checkout Depth | `0` (full history) [github/workflows/release.yml:16]()

The workflow performs a full repository checkout with `fetch-depth: 0` [github/workflows/release.yml:16]() to enable GoReleaser to access complete git history for changelog generation. It also logs into DockerHub using provided secrets [github/workflows/release.yml:20-24]() before running GoReleaser.

**GoReleaser Command:**
The `projectdiscovery/actions/goreleaser@v1` action is configured with `release: true` [github/workflows/release.yml:28](), which triggers the full release process including binary builds, GitHub release creation, and Docker image publishing as defined in `.goreleaser.yml`.

Sources: [.github/workflows/release.yml:10-32]()

### DockerHub Publishing

The `release` workflow includes a step to log in to DockerHub [github/workflows/release.yml:20-24]() before GoReleaser runs. GoReleaser then handles the multi-architecture Docker image build and push to `projectdiscovery/subfinder` as configured in `.goreleaser.yml` [goreleaser.yml:37-56]().

The `Dockerfile` [Dockerfile:1-15]() defines the base image (`alpine:latest`), labels, and entrypoint for the Docker image.

Sources: [.github/workflows/release.yml:20-24](), [goreleaser.yml:37-56](), [Dockerfile:1-15]()

### Release Notifications

The workflow sends release announcements to multiple channels:

1. **Slack**: Via `SLACK_WEBHOOK` secret [github/workflows/release.yml:30]()
2. **Discord**: Via `DISCORD_WEBHOOK_ID` and `DISCORD_WEBHOOK_TOKEN` secrets [github/workflows/release.yml:31-32]()

These notifications are handled by GoReleaser's built-in announcement features, configured in `.goreleaser.yml` [goreleaser.yml:58-68]().

Sources: [.github/workflows/release.yml:28-32](), [goreleaser.yml:58-68]()

## Dependabot Configuration

Dependabot automates dependency updates for Go modules targeting the `dev` branch.

```mermaid
graph TB
    subgraph "Dependabot Configuration"
        ConfigFile[".github/dependabot.yml"]
        Ecosystem["package-ecosystem: gomod"]
        Directory["directory: /"]
        Schedule["schedule.interval: weekly"]
        TargetBranch["target-branch: dev"]
    end
    
    subgraph "Update Policy"
        AllowList["allow:<br/>github.com/projectdiscovery/*"]
        Grouping["groups.modules:<br/>patterns: [github.com/projectdiscovery/*]"]
        CommitPrefix["commit-message.prefix: chore"]
        Labels["labels:<br/>Type: Maintenance"]
    end
    
    subgraph "Update Flow"
        WeeklyCheck["Weekly Dependency Check"]
        GroupedPR["Single Grouped PR<br/>for all PD dependencies"]
        DevBranch["Merged to dev branch"]
        BuildTest["Triggers build-test workflow"]
    end
    
    ConfigFile --> Ecosystem
    ConfigFile --> Directory
    ConfigFile --> Schedule
    ConfigFile --> TargetBranch
    
    AllowList --> Grouping
    Grouping --> CommitPrefix
    CommitPrefix --> Labels
    
    Schedule --> WeeklyCheck
    WeeklyCheck --> GroupedPR
    GroupedPR --> DevBranch
    DevBranch --> BuildTest
```

**Dependabot Update Strategy**

Sources: [.github/dependabot.yml:1-48]()

### Dependency Update Policy

| Configuration | Value |
|--------------|-------|
| Package Ecosystem | `gomod` [github/dependabot.yml:10]()
| Directory | `/` [github/dependabot.yml:11]()
| Schedule | Weekly [github/dependabot.yml:13]()
| Target Branch | `dev` [github/dependabot.yml:15]()
| Commit Prefix | `chore` [github/dependabot.yml:17]()
| Label | `Type: Maintenance` [github/dependabot.yml:23]()

**Allow List:**
- Pattern: `github.com/projectdiscovery/*` [github/dependabot.yml:19]()
- Behavior: Only ProjectDiscovery dependencies are automatically updated

**Grouping Strategy:**
All ProjectDiscovery dependencies are grouped into a single pull request to minimize review overhead [github/dependabot.yml:21-22]().

Sources: [.github/dependabot.yml:10-24]()

### Disabled Ecosystems

The configuration includes commented-out sections for:
- GitHub Actions updates [github/dependabot.yml:26-37]()
- Docker image updates [github/dependabot.yml:39-49]()

These are currently disabled but available for future activation.

Sources: [.github/dependabot.yml:26-48]()

## CodeQL Analysis

The `codeql-analysis.yml` workflow performs static code analysis using GitHub's CodeQL.

```mermaid
graph TD
    subgraph "CodeQL Workflow"
        Trigger["Trigger: workflow_dispatch, pull_request (paths: **.go, **.mod)"]
        Permissions["Permissions: actions:read, contents:read, security-events:write"]
        Job["Job: analyze"]
        Runner["runs-on: ubuntu-latest"]
        Strategy["Strategy: matrix (language: go)"]
        Checkout["Step: Checkout repository (actions/checkout@v6)"]
        InitCodeQL["Step: Initialize CodeQL (github/codeql-action/init@v4)"]
        Autobuild["Step: Autobuild (github/codeql-action/autobuild@v4)"]
        Analyze["Step: Perform CodeQL Analysis (github/codeql-action/analyze@v4)"]
    end

    Trigger --> Job
    Permissions --> Job
    Job --> Runner
    Job --> Strategy
    Runner --> Checkout
    Checkout --> InitCodeQL
    InitCodeQL --> Autobuild
    Autobuild --> Analyze
```

**CodeQL Analysis Workflow**

Sources: [.github/workflows/codeql-analysis.yml:1-40]()

### Trigger and Permissions

The workflow is triggered on manual dispatch or pull requests affecting Go files (`**.go`, `**.mod`) [github/workflows/codeql-analysis.yml:4-9](). It requires specific permissions for actions, contents, and writing security events [github/workflows/codeql-analysis.yml:11-14]().

### Analysis Steps

1. **Checkout repository**: Uses `actions/checkout@v6` [github/workflows/codeql-analysis.yml:27]() to get the code.
2. **Initialize CodeQL**: Uses `github/codeql-action/init@v4` [github/workflows/codeql-analysis.yml:32]() to set up the CodeQL environment for Go.
3. **Autobuild**: Uses `github/codeql-action/autobuild@v4` [github/workflows/codeql-analysis.yml:36]() to automatically build the Go project, allowing CodeQL to analyze the compiled code.
4. **Perform CodeQL Analysis**: Uses `github/codeql-action/analyze@v4` [github/workflows/codeql-analysis.yml:40]() to run the analysis and upload the results as security alerts.

Sources: [.github/workflows/codeql-analysis.yml:1-40]()

## Dependabot Auto-Merge

The `dep-auto-merge.yml` workflow automatically merges Dependabot pull requests to the `dev` branch.

```mermaid
graph TD
    subgraph "Dependabot Auto-Merge Workflow"
        Trigger["Trigger: pull_request (branches: dev), workflow_dispatch"]
        Permissions["Permissions: pull-requests:write, issues:write, repository-projects:write"]
        Job["Job: automerge"]
        Runner["runs-on: ubuntu-latest"]
        Condition["if: github.actor == 'dependabot[bot]'"]
        Checkout["Step: actions/checkout@v6 (with secrets.DEPENDABOT_PAT)"]
        AutoMergeAction["Step: ahmadnassri/action-dependabot-auto-merge@v2"]
        AutoMergeConfig["with: github-token: secrets.DEPENDABOT_PAT, target: all"]
    end

    Trigger --> Job
    Permissions --> Job
    Job --> Runner
    Job --> Condition
    Runner --> Checkout
    Checkout --> AutoMergeAction
    AutoMergeAction --> AutoMergeConfig
```

**Dependabot Auto-Merge Workflow**

Sources: [.github/workflows/dep-auto-merge.yml:1-26]()

### Trigger and Permissions

This workflow is triggered on pull requests to the `dev` branch or manual dispatch [github/workflows/dep-auto-merge.yml:4-7](). It requires `write` permissions for pull requests, issues, and repository projects [github/workflows/dep-auto-merge.yml:9-13]().

### Auto-Merge Logic

The `automerge` job runs only if the pull request actor is `dependabot[bot]` [github/workflows/dep-auto-merge.yml:16](). It checks out the code using a `DEPENDABOT_PAT` [github/workflows/dep-auto-merge.yml:19-21]() and then uses `ahmadnassri/action-dependabot-auto-merge@v2` [github/workflows/dep-auto-merge.yml:23]() to merge all Dependabot PRs [github/workflows/dep-auto-merge.yml:25]().

Sources: [.github/workflows/dep-auto-merge.yml:1-26]()

## Release Notes Configuration

The `.github/release.yml` file configures automatic release note generation.

| Category | Label |
|----------|-------|
| 🎉 New Features | `Type: Enhancement` |
| 🐞 Bug Fixes | `Type: Bug` |
| 🔨 Maintenance | `Type: Maintenance` |
| Other Changes | `*` (catch-all) |

**Exclusions:**
- Author: `dependabot` (automated dependency updates excluded from changelog) [github/release.yml:3-5]()

Sources: [.github/release.yml:1-17]()

## Workflow Dependencies and Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PR as Pull Request
    participant Lint as Lint Job
    participant Build as Build Job (3x OS)
    participant CodeQL as CodeQL Analysis
    participant Tag as Git Tag
    participant Release as Release Job
    participant GH as GitHub Release
    participant Docker as DockerHub
    
    Dev->>PR: Push code changes (*.go, *.mod)
    PR->>Lint: Trigger build-test workflow
    Lint->>Lint: golangci-lint
    Lint->>Build: needs: [lint]
    
    par Build on Ubuntu, Windows, macOS
        Build->>Build: go build ./...
        Build->>Build: go test ./... -v (23 API keys)
        Build->>Build: go build -race ./...
        Build->>Build: go run examples/
    end
    
    PR->>CodeQL: Trigger CodeQL analysis
    CodeQL->>CodeQL: Initialize, Autobuild, Analyze
    
    Dev->>Tag: Create version tag (v2.x.x)
    Tag->>Release: Trigger release workflow
    Release->>Release: Login to DockerHub
    Release->>Release: goreleaser (build, release, docker push)
    Release->>GH: Publish multi-platform binaries
    Release->>Docker: Publish multi-arch images
    GH->>Dev: Slack + Discord notifications
```

**Complete CI/CD Execution Sequence**

## Testing Infrastructure

The CI/CD pipeline includes comprehensive testing mechanisms:

### Test Retry Logic

The `nick-fields/retry@v3` action wraps test execution:
- **Timeout**: 360 seconds per attempt [github/workflows/build-test.yml:66]()
- **Max Attempts**: 3 [github/workflows/build-test.yml:67]()
- **Purpose**: Handles transient API failures from external sources

This retry mechanism is critical given subfinder's dependence on 46+ external APIs that may experience temporary outages.

Sources: [.github/workflows/build-test.yml:64-67]()

### Short Test Mode

Manual workflow dispatch supports a `short` input parameter:
- **Type**: Boolean [github/workflows/build-test.yml:13]()
- **Default**: `false` [github/workflows/build-test.yml:14]()
- **Effect**: When `true`, passes `-short` flag to `go test` [github/workflows/build-test.yml:68]()

This enables faster validation during development without executing time-consuming integration tests.

Sources: [.github/workflows/build-test.yml:10-14](), [.github/workflows/build-test.yml:68]()

## Security Considerations

### API Key Management

All 23 API keys are stored as GitHub Secrets and injected as environment variables during test execution [github/workflows/build-test.yml:39-63](). This approach:
- Prevents credential exposure in logs
- Enables live integration testing
- Validates source implementations against production APIs

### Bot Detection

The lint job includes a condition to skip execution for bot users:
```
if: "${{ !endsWith(github.actor, '[bot]') }}"
```
[github/workflows/build-test.yml:19]()

This prevents unnecessary workflow runs for automated dependency updates.

Sources: [.github/workflows/build-test.yml:19]()

## Summary

Subfinder's CI/CD pipeline provides:

1.  **Multi-platform validation**: Tests on Ubuntu, Windows, and macOS
2.  **Live API testing**: Validates 23 sources with production credentials
3.  **Race detection**: Identifies concurrency issues during builds
4.  **Automated releases**: GoReleaser generates binaries and Docker images, and sends announcements
5.  **Dependency management**: Weekly updates limited to ProjectDiscovery packages with auto-merge
6.  **Code quality**: Static analysis with CodeQL
7.  **Retry resilience**: Handles transient external API failures

The pipeline ensures robust code quality, comprehensive testing, and streamlined deployment to both GitHub Releases and DockerHub.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/passive/sources_test.go](pkg/passive/sources_test.go)
- [pkg/passive/sources_wo_auth_test.go](pkg/passive/sources_wo_auth_test.go)
- [pkg/passive/workers_test.go](pkg/passive/workers_test.go)
- [pkg/resolve/concurrency_test.go](pkg/resolve/concurrency_test.go)
- [pkg/runner/banners.go](pkg/runner/banners.go)
- [pkg/runner/concurrency_active_test.go](pkg/runner/concurrency_active_test.go)
- [pkg/subscraping/sources/scanmalware/scanmalware.go](pkg/subscraping/sources/scanmalware/scanmalware.go)
- [pkg/subscraping/sources/scanmalware/scanmalware_test.go](pkg/subscraping/sources/scanmalware/scanmalware_test.go)
- [pkg/subscraping/sources/submd/submd.go](pkg/subscraping/sources/submd/submd.go)
- [pkg/subscraping/sources/thc/thc.go](pkg/subscraping/sources/thc/thc.go)
- [pkg/subscraping/sources/virustotal/virustotal_test.go](pkg/subscraping/sources/virustotal/virustotal_test.go)
- [pkg/testutils/integration.go](pkg/testutils/integration.go)

</details>



This page details the testing infrastructure within the `subfinder` codebase. It covers various test suites designed to ensure the correctness, reliability, and performance of the tool. The tests range from source categorization and API key handling to concurrency, race condition detection, and integration testing.

## Source Categorization Tests

The `TestSourceCategorization` function in `pkg/passive/sources_test.go` verifies that sources are correctly categorized as default, recursive, or all sources. This test ensures that the `IsDefault()` and `HasRecursiveSupport()` methods of each `subscraping.Source` implementation return the expected values, and that `AllSources` and `NameSourceMap` contain the correct set of source names.

The test iterates through all registered sources, checks their properties, and compares the collected lists against predefined expected lists (`expectedDefaultSources`, `expectedDefaultRecursiveSources`, `expectedAllSources`).

Sources:
* [pkg/passive/sources_test.go:141-158]()

## No-Auth and With-Auth Source Tests

`subfinder` includes dedicated test suites for sources that do not require API keys (`pkg/passive/sources_wo_auth_test.go`) and those that do. These tests ensure that sources function correctly under different authentication scenarios.

### No-Auth Source Tests

The `TestSourcesWithoutKeys` function in `pkg/passive/sources_wo_auth_test.go` focuses on sources that do not require API keys. It iterates through `AllSources` [pkg/passive/sources_wo_auth_test.go:51]() and skips any source that `NeedsKey()` [pkg/passive/sources_wo_auth_test.go:52]() or is explicitly ignored due to flakiness or known issues [pkg/passive/sources_wo_auth_test.go:26-41](). For each remaining source, it performs a subdomain enumeration for a test domain (e.g., "hackerone.com") and asserts that at least one result is returned and that the results are valid subdomains of the target.

This test uses a `MultiLimiter` [pkg/passive/sources_wo_auth_test.go:51-56]() to simulate rate limiting and a `subscraping.Session` [pkg/passive/sources_wo_auth_test.go:58]() to manage HTTP requests.

Sources:
* [pkg/passive/sources_wo_auth_test.go:21-88]()

### With-Auth Source Tests

While a dedicated `sources_with_auth_test.go` file is not provided, individual source implementations that require API keys often include their own tests to verify key handling and API interaction. For example, the `virustotal` source includes `TestVirustotalSource_NoApiKey` [pkg/subscraping/sources/virustotal/virustotal_test.go:78-97]() to ensure it returns no results without a key, and `TestVirustotalSource_FollowsCursorWhenUnlimited` [pkg/subscraping/sources/virustotal/virustotal_test.go:99-124]() to test API key usage with pagination.

Sources:
* [pkg/subscraping/sources/virustotal/virustotal_test.go:78-97]()
* [pkg/subscraping/sources/virustotal/virustotal_test.go:99-124]()

## Concurrency and Race Tests

`subfinder` employs concurrency extensively, especially in its enumeration and resolution phases. Several tests are designed to ensure correct concurrent behavior and detect race conditions.

### Passive Worker Concurrency

The `TestNewWithProviderConfigIsolation` function in `pkg/passive/workers_test.go` verifies that `subscraping.Source` instances are not shared between different `Agent` configurations, even when they use the same underlying source type. This is crucial for ensuring that API keys and other source-specific configurations remain isolated. The test sets up two `Agent` instances with different API keys for the "shodan" source and asserts that requests made by each agent use their respective keys concurrently.

```mermaid
graph TD
    A[TestNewWithProviderConfigIsolation] --> B{Agent 1 Configuration}
    A --> C{Agent 2 Configuration}
    B --> D[Shodan Source 1 (first-key)]
    C --> E[Shodan Source 2 (second-key)]
    D -- Run(domain, session) --> F[HTTP Request 1 (key=first-key)]
    E -- Run(domain, session) --> G[HTTP Request 2 (key=second-key)]
    F -- Concurrent --> H[HTTP Transport]
    G -- Concurrent --> H
    H --> I[Verify observed keys]
```
**Diagram: Passive Source Configuration Isolation Test Flow**

Sources:
* [pkg/passive/workers_test.go:16-89]()

### Active Resolution Concurrency

The `pkg/runner/concurrency_active_test.go` and `pkg/resolve/concurrency_test.go` files contain tests specifically for the active resolution component.

`TestEnumerateMultipleDomainsActive` in `pkg/runner/concurrency_active_test.go` tests the concurrent enumeration of multiple domains with active resolution enabled. It uses a custom `activeTestResolver` [pkg/runner/concurrency_active_test.go:19-38]() to simulate DNS responses and monitors the number of active DNS queries to ensure that the concurrency limits are respected.

`TestSharedLookupLimit` in `pkg/resolve/concurrency_test.go` specifically checks that the `Resolver`'s shared concurrency limit is enforced across multiple `ResolutionPool` instances. It uses a mock DNS server to track the peak number of concurrent DNS requests.

```mermaid
graph TD
    A[TestEnumerateMultipleDomainsActive] --> B{Runner.EnumerateMultipleDomainsWithCtx}
    B --> C[Input Domains]
    B --> D[Passive Source (delayedSource)]
    B --> E[Resolver (activeTestResolver)]
    D -- Subdomains --> F[Resolution Pool]
    E -- DNS Queries --> G[Mock DNS Server]
    F -- Resolve HostEntries --> G
    G -- DNS Responses --> F
    F -- Resolved HostEntries --> H[Result Callback]
    H --> I[Verify Concurrency & Output]
```
**Diagram: Active Enumeration Concurrency Test Flow**

Sources:
* [pkg/runner/concurrency_active_test.go:40-105]()
* [pkg/resolve/concurrency_test.go:84-155]()

### Cancellation and Shutdown Tests

Tests like `TestEnumerateMultipleDomainsActiveCancellation` [pkg/runner/concurrency_active_test.go:107-143]() and `TestCanceledLookupWait` [pkg/resolve/concurrency_test.go:60-82]() ensure that the system gracefully handles context cancellation, stopping ongoing operations and releasing resources promptly. `TestCancellationReleasesBlockedResult` [pkg/resolve/concurrency_test.go:172-190]() specifically checks that a blocked result channel does not prevent pool shutdown upon cancellation.

Sources:
* [pkg/runner/concurrency_active_test.go:107-143]()
* [pkg/resolve/concurrency_test.go:60-82]()
* [pkg/resolve/concurrency_test.go:172-190]()

## Integration Test Utilities

The `pkg/testutils` package provides utilities to facilitate integration testing. The `RunSubfinderAndGetResults` function [pkg/testutils/integration.go:10-37]() allows executing the `subfinder` binary as a subprocess and capturing its output. This is useful for end-to-end tests that simulate command-line usage.

The `TestCase` interface [pkg/testutils/integration.go:40-42]() is defined for structuring individual integration test cases.

Sources:
* [pkg/testutils/integration.go:10-37]()
* [pkg/testutils/integration.go:40-42]()

## Per-Source Tests

Many individual source implementations include their own unit tests to verify their specific logic, API interactions, and data parsing. These tests are typically located alongside the source code (e.g., `pkg/subscraping/sources/virustotal/virustotal_test.go`, `pkg/subscraping/sources/scanmalware/scanmalware_test.go`).

These tests often involve:
*   **Mocking HTTP responses:** Using `httptest.NewServer` or custom `http.RoundTripper` implementations to simulate API server behavior without making actual network requests. See `newTestSession` in [pkg/subscraping/sources/virustotal/virustotal_test.go:33-50]() and `roundTripFunc` in [pkg/subscraping/sources/scanmalware/scanmalware_test.go:17-20]().
*   **Verifying subdomain extraction:** Ensuring that the `subscraping.Extractor` correctly identifies subdomains from raw API responses.
*   **Testing pagination and rate limiting:** Confirming that sources handle paginated API responses and respect rate limits. For example, `TestVirustotalSource_FollowsCursorWhenUnlimited` [pkg/subscraping/sources/virustotal/virustotal_test.go:99-124]() and `TestVirustotalSource_MaxResultsCapsPagination` [pkg/subscraping/sources/virustotal/virustotal_test.go:126-149]().
*   **Checking error handling:** Validating that sources correctly report API errors, network issues, or parsing failures. See `TestVirustotalSource_RateLimitedReturnsActionableError` [pkg/subscraping/sources/virustotal/virustotal_test.go:175-191]().
*   **Concurrency within a source:** Some sources, like `scanmalware`, have internal concurrency. `TestSourceConcurrentRuns` [pkg/subscraping/sources/scanmalware/scanmalware_test.go:40-108]() and `TestSourceConcurrentStartsAndStatistics` [pkg/subscraping/sources/scanmalware/scanmalware_test.go:110-141]() verify this behavior and the correctness of statistics.

Sources:
* [pkg/subscraping/sources/virustotal/virustotal_test.go:33-50]()
* [pkg/subscraping/sources/scanmalware/scanmalware_test.go:17-20]()
* [pkg/subscraping/sources/virustotal/virustotal_test.go:99-124]()
* [pkg/subscraping/sources/virustotal/virustotal_test.go:126-149]()
* [pkg/subscraping/sources/virustotal/virustotal_test.go:175-191]()
* [pkg/subscraping/sources/scanmalware/scanmalware_test.go:40-108]()
* [pkg/subscraping/sources/scanmalware/scanmalware_test.go:110-141]()

---

# Page: Contributing and Project Meta

# Contributing and Project Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/issue-report.md](.github/ISSUE_TEMPLATE/issue-report.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [DISCLAIMER.md](DISCLAIMER.md)
- [LICENSE.md](LICENSE.md)
- [THANKS.md](THANKS.md)
- [pkg/subscraping/sources/concurrency_test.go](pkg/subscraping/sources/concurrency_test.go)
- [pkg/subscraping/sources/subdomaincenter/subdomaincenter.go](pkg/subscraping/sources/subdomaincenter/subdomaincenter.go)

</details>



This page outlines the guidelines and resources for contributing to the `subfinder` project, including issue and pull request templates, legal disclaimers, licensing information, project credits, and an overview of the `Makefile`. It aims to provide contributors with the necessary information to effectively engage with the project.

## Disclaimer

`subfinder` is designed as a research and internal work tool. Users are responsible for adhering to the terms of service of the various third-party APIs it leverages [DISCLAIMER.md:3-13](). The project creators and contributors are not liable for any damages or losses resulting from the tool's use, including unlawful or illegal activities, legal infringements, or malicious acts [DISCLAIMER.md:16-24](). For any questions, contact `contact@projectdiscovery.io` [DISCLAIMER.md:28]().

Sources:
- [DISCLAIMER.md]()

## License

`subfinder` is distributed under the MIT License [LICENSE.md:1-21](). This permissive license allows for free use, modification, distribution, and sale of the software, provided the original copyright notice and permission notice are included in all copies or substantial portions of the Software [LICENSE.md:12-13](). The software is provided "as is," without warranty of any kind [LICENSE.md:15-17]().

Sources:
- [LICENSE.md]()

## Contributing Guidelines

Contributions to `subfinder` are welcome and encouraged. The project uses GitHub's issue and pull request templates to streamline the contribution process.

### Issue Templates

The project provides several issue templates to guide users in reporting bugs, requesting features, or asking questions:

*   **Bug report**: Used for reporting bugs encountered in `subfinder` [bug_report.md:1-21](). It requires a clear description of the bug, the `subfinder` version, the command used to reproduce it, and optional screenshots [bug_report.md:10-20]().
*   **Feature request**: Used for proposing new features or enhancements [feature_request.md:1-19](). Contributors are asked to provide a detailed description of the feature and its use case [feature_request.md:15-18]().
*   **Issue report**: A general template for reporting issues, similar to a bug report, but with a focus on current vs. expected behavior and steps to reproduce [issue-report.md:1-36]().
*   **Config.yml**: This configuration file for GitHub issues disables blank issues and provides contact links for questions, ideas, and Discord discussions [config.yml:1-14]().

#### Issue Reporting Workflow

The following diagram illustrates the typical workflow for reporting an issue:

```mermaid
graph TD
    A[User Encounters Problem] --> B{Is it a Bug, Feature Request, or General Issue?};
    B -- "Bug" --> C[Fill out bug_report.md];
    B -- "Feature Request" --> D[Fill out feature_request.md];
    B -- "General Issue" --> E[Fill out issue-report.md];
    C --> F[Provide Subfinder Version];
    D --> G[Describe Use Case];
    E --> H[Describe Current/Expected Behavior];
    F --> I[Provide Reproduction Steps];
    G --> J[Submit Issue];
    H --> I;
    I --> J;
    J --> K[Maintainers Review Issue];
```
**Diagram 1: Issue Reporting Workflow**

Sources:
- [.github/ISSUE_TEMPLATE/bug_report.md]()
- [.github/ISSUE_TEMPLATE/feature_request.md]()
- [.github/ISSUE_TEMPLATE/issue-report.md]()
- [.github/ISSUE_TEMPLATE/config.yml]()

### Pull Request Template

The pull request template (`PULL_REQUEST_TEMPLATE.md`) guides contributors in submitting code changes [PULL_REQUEST_TEMPLATE.md:1-16](). It requires a description of the proposed changes, proof of testing, and a checklist to ensure all necessary steps are followed before merging [PULL_REQUEST_TEMPLATE.md:1-16](). Key checklist items include:
*   Pull request created against the `dev` branch [PULL_REQUEST_TEMPLATE.md:13]().
*   All checks (lint, tests) passed [PULL_REQUEST_TEMPLATE.md:14]().
*   Tests added for fixes or features [PULL_REQUEST_TEMPLATE.md:15]().
*   Necessary documentation added [PULL_REQUEST_TEMPLATE.md:16]().

#### Pull Request Workflow

```mermaid
graph TD
    A[Contributor Develops Feature/Fix] --> B[Create New Branch from 'dev'];
    B --> C[Implement Changes];
    C --> D[Write Tests];
    D --> E[Run Local Tests & Linting];
    E -- "Pass" --> F[Fill out PULL_REQUEST_TEMPLATE.md];
    E -- "Fail" --> C;
    F --> G[Submit Pull Request];
    G --> H[CI/CD Pipeline Runs Checks];
    H -- "Pass" --> I[Maintainer Review];
    H -- "Fail" --> C;
    I -- "Approved" --> J[Merge to 'dev' branch];
    I -- "Changes Requested" --> C;
```
**Diagram 2: Pull Request Workflow**

Sources:
- [.github/PULL_REQUEST_TEMPLATE.md]()

## Credits

The `subfinder` project acknowledges the significant contributions of many individuals [THANKS.md:1-5](). Special thanks are extended to:
*   All contributors listed on the [CONTRIBUTORS](https://github.com/projectdiscovery/subfinder/graphs/contributors) page [THANKS.md:5]().
*   `@vzamanillo` for adding multiple features and overall project improvements [THANKS.md:9]().
*   `@infosec-au` for donating to the project [THANKS.md:10]().
*   `@codingo` for initial work, project management, and extensive contributions [THANKS.md:11]().
*   `@picatz` for improving project structure and new ideas [THANKS.md:12]().

Sources:
- [THANKS.md]()

## Makefile

The `subfinder` project utilizes a `Makefile` to automate common development tasks such as building, testing, and cleaning the project. While the `Makefile` content is not provided in the prompt, its typical role in a Go project like `subfinder` would include:

*   **`make build`**: Compiles the `subfinder` executable.
*   **`make test`**: Runs all unit and integration tests. This often involves invoking `go test -v ./...` and potentially setting up test environments. For example, concurrency tests for sources are defined in `pkg/subscraping/sources/concurrency_test.go` [pkg/subscraping/sources/concurrency_test.go:80-114]().
*   **`make clean`**: Removes compiled binaries and other temporary files.
*   **`make install`**: Installs the `subfinder` binary to a system-wide location (e.g., `$GOPATH/bin`).
*   **`make lint`**: Runs linters to ensure code quality and style consistency.
*   **`make release`**: Automates the process of creating release binaries, potentially using tools like GoReleaser.

The `Makefile` serves as a central script for developers to interact with the project's build and test infrastructure, ensuring consistency and ease of use across different development environments.

Sources:
- [pkg/subscraping/sources/concurrency_test.go:80-114]()
- [pkg/subscraping/sources/subdomaincenter/subdomaincenter.go:1-186]() (Implicitly, as a source file that would be built and tested by a Makefile)

---

# Page: Using as a Library

# Using as a Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/main.go](examples/main.go)
- [pkg/passive/doc.go](pkg/passive/doc.go)
- [pkg/passive/sources_w_auth_test.go](pkg/passive/sources_w_auth_test.go)
- [pkg/runner/doc.go](pkg/runner/doc.go)

</details>



## Purpose and Scope

This document explains how to integrate subfinder programmatically into Go applications as a library (SDK). It covers creating and configuring the enumeration engine, running subdomain discovery, and handling results through callbacks or output writers. For information about CLI usage, see [Quick Start](#1.2). For details about the enumeration pipeline internals, see [Enumeration Pipeline](#2.3).

---

## SDK Architecture Overview

When using subfinder as a library, applications interact with the `runner` package to orchestrate subdomain enumeration. The following diagram shows the core components and their relationships:

```mermaid
graph TB
    subgraph "Application Code"
        UserApp["User Application"]
    end
    
    subgraph "SDK Entry Points"
        Options["runner.Options<br/>Configuration Struct"]
        NewRunner["runner.NewRunner()<br/>Initialization Function"]
        Runner["runner.Runner<br/>Enumeration Engine"]
    end
    
    subgraph "Enumeration Methods"
        RunEnum["RunEnumeration()"]
        EnumSingle["EnumerateSingleDomain()"]
        EnumMulti["EnumerateMultipleDomains()"]
    end
    
    subgraph "Result Handling"
        Callback["OnResultCallback<br/>func(*resolve.HostEntry)"]
        OutputWriter["io.Writer<br/>File/Buffer Output"]
    end
    
    subgraph "Internal Components"
        PassiveAgent["passive.Agent"]
        Resolver["resolve.Resolver"]
        RateLimit["CustomRateLimit"]
    end
    
    UserApp -->|"1. Create & Configure"| Options
    Options -->|"2. Initialize"| NewRunner
    NewRunner -->|"Creates"| Runner
    Runner -->|"Initializes"| PassiveAgent
    Runner -->|"Initializes"| Resolver
    Runner -->|"Initializes"| RateLimit
    
    Runner -->|"3. Execute"| RunEnum
    Runner -->|"3. Execute"| EnumSingle
    Runner -->|"3. Execute"| EnumMulti
    
    RunEnum -->|"Results via"| Callback
    EnumSingle -->|"Results via"| Callback
    EnumMulti -->|"Results via"| OutputWriter
    
    Callback -.->|"4. Process"| UserApp
    OutputWriter -.->|"4. Process"| UserApp
```

**Sources:** [pkg/runner/doc.go:1-3](), [pkg/passive/doc.go:1-3]()

---

## Basic Usage Pattern

The typical workflow for using subfinder as a library follows this sequence:

```mermaid
sequenceDiagram
    participant App as Application
    participant Opts as runner.Options
    participant Runner as runner.Runner
    participant Agent as passive.Agent
    participant Results as Result Channel
    
    App->>Opts: Create Options struct
    App->>Opts: Set domain, sources, callbacks
    App->>Runner: NewRunner(options)
    Runner->>Agent: Initialize passive sources
    Runner->>Runner: Initialize DNS resolver
    Runner->>Runner: Initialize rate limiters
    Runner-->>App: Return runner instance
    
    App->>Runner: RunEnumeration() or EnumerateSingleDomain()
    Runner->>Agent: Query passive sources
    Agent->>Results: Send subdomains
    Results->>App: Callback for each subdomain
    Runner-->>App: Return error/nil
```

**Sources:** [pkg/runner/doc.go:1-3](), [pkg/passive/doc.go:1-3]()

---

## Creating and Configuring Options

The `runner.Options` struct controls all aspects of subdomain enumeration. Unlike CLI usage where options are parsed from flags, library users must populate this struct programmatically.

### Core Options Structure

```mermaid
graph LR
    subgraph "runner.Options Structure"
        Options["Options struct"]
        
        subgraph "Input Configuration"
            Domain["Domain []string<br/>Target domains"]
            DomainsFile["DomainsFile string<br/>File with domains"]
        end
        
        subgraph "Source Selection"
            Sources["Sources []string<br/>Specific sources"]
            ExcludeSources["ExcludeSources []string<br/>Sources to exclude"]
            All["All bool<br/>Use all sources"]
            OnlyRecursive["OnlyRecursive bool<br/>Recursive sources only"]
        end
        
        subgraph "Output Configuration"
            Output["Output io.Writer<br/>Output destination"]
            OutputFile["OutputFile string<br/>File path"]
            JSON["JSON bool<br/>JSON format"]
            ResultCallback["ResultCallback<br/>OnResultCallback"]
        end
        
        subgraph "Performance"
            RateLimit["RateLimit int<br/>Global rate limit"]
            RateLimits["RateLimits map<br/>Per-source limits"]
            Timeout["Timeout int<br/>Source timeout"]
            Threads["Threads int<br/>Resolver threads"]
        end
        
        subgraph "Resolution"
            RemoveWildcard["RemoveWildcard bool<br/>Active resolution"]
            Resolvers["Resolvers []string<br/>DNS servers"]
            HostIP["HostIP bool<br/>Include IPs"]
        end
        
        Options --> Domain
        Options --> Sources
        Options --> Output
        Options --> RateLimit
        Options --> RemoveWildcard
    end
```

**Sources:** [examples/main.go:13-22]()

### Key Configuration Fields

The following table lists essential fields when using subfinder as a library:

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `Threads` | `int` | Thread controls the number of threads to use for active enumerations | `10` |
| `Timeout` | `int` | Timeout is the seconds to wait for sources to respond | `30` |
| `MaxEnumerationTime` | `int` | MaxEnumerationTime is the maximum amount of time in mins to wait for enumeration | `10` |
| `ResultCallback` | `OnResultCallback` | Callback function executed after each unique subdomain is found | `nil` |
| `ProviderConfig` | `string` | Path to provider-config.yaml with API keys | Auto-detected |

**Sources:** [examples/main.go:13-22]()

### Result Callback Type

The `OnResultCallback` function type is defined as:

```
type OnResultCallback func(s *resolve.HostEntry)
```

This callback receives each discovered subdomain wrapped in a `resolve.HostEntry` struct. The callback is invoked synchronously during enumeration.

**Sources:** [examples/main.go:17-19]()

---

## Initializing the Runner

The `runner.NewRunner()` function creates and initializes the enumeration engine. This process loads API keys, initializes passive sources, configures the DNS resolver, and sets up rate limiting.

### Initialization Flow

```mermaid
flowchart TD
    Start["NewRunner(options)"] --> ConfigOutput["Configure Output<br/>options.ConfigureOutput()"]
    ConfigOutput --> CheckProvider{"Provider config<br/>file exists?"}
    
    CheckProvider -->|"Yes"| LoadProvided["Load from<br/>options.ProviderConfig"]
    CheckProvider -->|"No"| LoadDefault["Load from<br/>defaultProviderConfigLocation"]
    
    LoadProvided --> InitPassive["Initialize Passive Engine<br/>runner.initializePassiveEngine()"]
    LoadDefault --> InitPassive
    
    InitPassive --> CreateAgent["Create passive.Agent<br/>with selected sources"]
    CreateAgent --> InitResolver["Initialize DNS Resolver<br/>runner.initializeResolver()"]
    
    InitResolver --> LoadResolvers{"Custom resolvers<br/>specified?"}
    LoadResolvers -->|"Yes"| UseCustom["Load from options.Resolvers<br/>or options.ResolverList"]
    LoadResolvers -->|"No"| UseDefault["Use resolve.DefaultResolvers"]
    
    UseCustom --> CreateDNS["Create dnsx.New() client<br/>with resolvers"]
    UseDefault --> CreateDNS
    
    CreateDNS --> InitRateLimit["Initialize Rate Limiters<br/>Custom per-source limits"]
    InitRateLimit --> ParseLimits["Parse options.RateLimits map<br/>Set CustomRateLimit.Custom"]
    
    ParseLimits --> ReturnRunner["Return Runner instance"]
    ReturnRunner --> End["Ready for enumeration"]
```

**Sources:** [examples/main.go:27-30]()

### Initialization Code Entities

The initialization process involves these key functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `NewRunner(subfinderOpts)` | [examples/main.go:27]() | Main initialization entry point |

**Sources:** [examples/main.go:27-30]()

---

## Running Enumeration

The `runner.Runner` provides multiple methods for executing subdomain enumeration depending on your input source and requirements.

### Enumeration Methods

```mermaid
graph TB
    subgraph "Runner Enumeration Methods"
        Runner["runner.Runner instance"]
        
        subgraph "Primary Methods"
            RunEnum["RunEnumeration()<br/>Wrapper with default context"]
            RunEnumCtx["RunEnumerationWithCtx(ctx)<br/>Uses configured domains/files"]
        end
        
        subgraph "Domain-Specific Methods"
            EnumSingle["EnumerateSingleDomain(domain, writers)<br/>Single domain enumeration"]
            EnumSingleCtx["EnumerateSingleDomainWithCtx(ctx, domain, writers)<br/>With context"]
        end
        
        subgraph "Multiple Domain Methods"
            EnumMulti["EnumerateMultipleDomains(reader, writers)<br/>Read domains from io.Reader"]
            EnumMultiCtx["EnumerateMultipleDomainsWithCtx(ctx, reader, writers)<br/>With context"]
        end
        
        Runner --> RunEnum
        Runner --> EnumSingle
        Runner --> EnumMulti
        
        RunEnum -.->|"Calls"| RunEnumCtx
        EnumSingle -.->|"Calls"| EnumSingleCtx
        EnumMulti -.->|"Calls"| EnumMultiCtx
        
        RunEnumCtx --> DecideInput{"Input source?"}
        DecideInput -->|"options.Domain"| EnumMultiCtx
        DecideInput -->|"options.DomainsFile"| EnumMultiCtx
        DecideInput -->|"options.Stdin"| EnumMultiCtx
        
        EnumMultiCtx -.->|"For each domain"| EnumSingleCtx
    end
```

**Sources:** [examples/main.go:35-47]()

### Method Descriptions

| Method | Signature | Use Case |
|--------|-----------|----------|
| `EnumerateSingleDomainWithCtx(ctx, domain, writers)` | `(context.Context, string, []io.Writer) (map[string]map[string]struct{}, error)` | Enumerate a single domain with context and output writers |
| `EnumerateMultipleDomainsWithCtx(ctx, reader, writers)` | `(context.Context, io.Reader, []io.Writer) error` | Read domains from reader (one per line), write to writers with context |

**Sources:** [examples/main.go:35-47]()

### Execution Flow for Single Domain

The `EnumerateSingleDomainWithCtx` method is used to perform subdomain enumeration on a single target domain. It takes a `context.Context` for cancellation, the `domain` string, and a slice of `io.Writer` to direct the output. It returns a `sourceMap` which is a map of discovered subdomains to their sources, and an error if the enumeration fails.

**Sources:** [examples/main.go:35-38]()

---

## Handling Results

Subfinder provides two primary mechanisms for receiving enumeration results when used as a library: callback functions and output writers.

### Result Handling Mechanisms

```mermaid
graph TB
    subgraph "Result Flow"
        Source["Source queries<br/>passive.Agent"]
        Channel["Result channels<br/>subscraping.Result"]
        
        subgraph "Processing Options"
            Callback["OnResultCallback<br/>options.ResultCallback"]
            Writers["io.Writer slice<br/>writers parameter"]
        end
        
        subgraph "Callback Path"
            HostEntry["resolve.HostEntry<br/>Subdomain + metadata"]
            UserFunc["User callback function"]
        end
        
        subgraph "Writer Path"
            OutputWriter["runner.OutputWriter"]
            Format{"JSON output?"}
            JSONWrite["Write JSON line"]
            TextWrite["Write plain text line"]
            Destination["File / Buffer / Stdout"]
        end
    end
    
    Source --> Channel
    Channel --> Callback
    Channel --> Writers
    
    Callback --> HostEntry
    HostEntry --> UserFunc
    
    Writers --> OutputWriter
    OutputWriter --> Format
    Format -->|"Yes"| JSONWrite
    Format -->|"No"| TextWrite
    JSONWrite --> Destination
    TextWrite --> Destination
```

**Sources:** [examples/main.go:17-19](), [examples/main.go:35-38](), [examples/main.go:52-59]()

### Using Callbacks

To receive results via callback, set `options.ResultCallback` to a function matching the `OnResultCallback` signature. This function will be executed after each unique subdomain is found.

```go
subfinderOpts := &runner.Options{
    // ... other options
    ResultCallback: func(s *resolve.HostEntry) {
        // callback function executed after each unique subdomain is found
        log.Printf("Found subdomain: %s from source: %s", s.Host, s.Source)
    },
}
```

**Sources:** [examples/main.go:17-19]()

### Using Output Writers

For `EnumerateSingleDomainWithCtx` and `EnumerateMultipleDomainsWithCtx`, pass an `[]io.Writer` slice to direct the output. The results can also be accessed via the `sourceMap` returned by `EnumerateSingleDomainWithCtx`.

```go
output := &bytes.Buffer{}
var sourceMap map[string]map[string]struct{}
if sourceMap, err = subfinder.EnumerateSingleDomainWithCtx(context.Background(), "hackerone.com", []io.Writer{output}); err != nil {
    log.Fatalf("failed to enumerate single domain: %v", err)
}

// print the output from the buffer
log.Println(output.String())

// Or use sourceMap to access the results in your application
for subdomain, sources := range sourceMap {
    sourcesList := make([]string, 0, len(sources))
    for source := range sources {
        sourcesList = append(sourcesList, source)
    }
    log.Printf("%s %s (%d)\n", subdomain, sourcesList, len(sources))
}
```

**Sources:** [examples/main.go:35-38](), [examples/main.go:50](), [examples/main.go:52-59]()

---

## Minimal Working Example

The following example demonstrates the minimal code required to use subfinder as a library:

### Example: Basic Enumeration

```go
package main

import (
	"bytes"
	"context"
	"io"
	"log"

	"github.com/projectdiscovery/subfinder/v2/pkg/runner"
)

func main() {
	subfinderOpts := &runner.Options{
		Threads:            10, // Thread controls the number of threads to use for active enumerations
		Timeout:            30, // Timeout is the seconds to wait for sources to respond
		MaxEnumerationTime: 10, // MaxEnumerationTime is the maximum amount of time in mins to wait for enumeration
		// ResultCallback: func(s *resolve.HostEntry) {
		// callback function executed after each unique subdomain is found
		// },
		// ProviderConfig: "your_provider_config.yaml",
		// and other config related options
	}

	// disable timestamps in logs / configure logger
	log.SetFlags(0)

	subfinder, err := runner.NewRunner(subfinderOpts)
	if err != nil {
		log.Fatalf("failed to create subfinder runner: %v", err)
	}

	output := &bytes.Buffer{}
	var sourceMap map[string]map[string]struct{}
	// To run subdomain enumeration on a single domain
	if sourceMap, err = subfinder.EnumerateSingleDomainWithCtx(context.Background(), "hackerone.com", []io.Writer{output}); err != nil {
		log.Fatalf("failed to enumerate single domain: %v", err)
	}

	// To run subdomain enumeration on a list of domains from file/reader
	// file, err := os.Open("domains.txt")
	// if err != nil {
	// 	log.Fatalf("failed to open domains file: %v", err)
	// }
	// defer file.Close()
	// if err = subfinder.EnumerateMultipleDomainsWithCtx(context.Background(), file, []io.Writer{output}); err != nil {
	// 	log.Fatalf("failed to enumerate subdomains from file: %v", err)
	// }

	// print the output
	log.Println(output.String())

	// Or use sourceMap to access the results in your application
	for subdomain, sources := range sourceMap {
		sourcesList := make([]string, 0, len(sources))
		for source := range sources {
			sourcesList = append(sourcesList, source)
		}
		log.Printf("%s %s (%d)\n", subdomain, sourcesList, len(sources))
	}
}
```

**Sources:** [examples/main.go:1-60]()

---

## Advanced Configuration

### Custom Source Selection

The `pkg/passive` package contains all available sources. You can select specific sources or exclude them. For details, see [Custom Sources and Callbacks](#8.2).

**Sources:** [pkg/passive/doc.go:1-3]()

### Rate Limiting Configuration

The `ratelimit.MultiLimiter` is used to manage rate limits for sources. You can configure per-source rate limits.

**Sources:** [pkg/passive/sources_w_auth_test.go:33-38]()

### API Key Configuration

API keys are loaded from environment variables or a provider configuration file. For details, see [API Key Configuration](#4).

```go
// Example of setting API key via environment variable for a source
apiKey := os.Getenv(fmt.Sprintf("%s_API_KEY", strings.ToUpper(source.Name())))
if apiKey == "" {
    fmt.Printf("Skipping %s as no API key is provided\n", source.Name())
    continue
}
source.AddApiKeys([]string{apiKey})
```

**Sources:** [pkg/passive/sources_w_auth_test.go:51-61]()

### Active DNS Resolution

The `runner` package implements the mechanism to drive the subdomain enumeration process, which can include active DNS resolution. For details, see [Active Resolution](#5).

**Sources:** [pkg/runner/doc.go:1-3]()

---

## Error Handling and Statistics

Enumeration methods return errors for fatal issues and statistics for operational metrics.

### Error Return Values

All enumeration methods return an `error` value:

```go
subfinder, err := runner.NewRunner(subfinderOpts)
if err != nil {
    log.Fatalf("failed to create subfinder runner: %v", err)
}
```

**Sources:** [examples/main.go:27-30]()

### Statistics Structure

The `EnumerateSingleDomainWithCtx` method returns a `sourceMap` which can be used to access results and implicitly, statistics about which sources found which subdomains.

```go
var sourceMap map[string]map[string]struct{}
if sourceMap, err = subfinder.EnumerateSingleDomainWithCtx(context.Background(), "hackerone.com", []io.Writer{output}); err != nil {
    log.Fatalf("failed to enumerate single domain: %v", err)
}

for subdomain, sources := range sourceMap {
    sourcesList := make([]string, 0, len(sources))
    for source := range sources {
        sourcesList = append(sourcesList, source)
    }
    log.Printf("%s %s (%d)\n", subdomain, sourcesList, len(sources))
}
```

**Sources:** [examples/main.go:35-38](), [examples/main.go:52-59]()

---

## Integration Patterns

### Pattern 1: Batch Processing

Process multiple domains from a file or reader:

```go
// To run subdomain enumeration on a list of domains from file/reader
// file, err := os.Open("domains.txt")
// if err != nil {
// 	log.Fatalf("failed to open domains file: %v", err)
// }
// defer file.Close()
// if err = subfinder.EnumerateMultipleDomainsWithCtx(context.Background(), file, []io.Writer{output}); err != nil {
// 	log.Fatalf("failed to enumerate subdomains from file: %v", err)
// }
```

**Sources:** [examples/main.go:40-47]()

### Pattern 2: Real-Time Processing

Use callbacks for immediate processing. For details, see [SDK Initialization and Examples](#8.1).

**Sources:** [examples/main.go:17-19]()

### Pattern 3: Microservice Integration

Expose subfinder via HTTP API. For details, see [SDK Initialization and Examples](#8.1).

**Sources:** [examples/main.go:1-60]()

---

## Thread Safety Considerations

When using subfinder as a library in concurrent scenarios:

1.  **Runner instances are NOT thread-safe**: Create separate `runner.Runner` instances for each goroutine.
2.  **Options can be reused**: The `runner.Options` struct can be safely shared across goroutines if not modified.
3.  **Callbacks must be thread-safe**: If using `ResultCallback`, ensure your callback function handles concurrent invocations.
4.  **Writer concurrency**: Multiple goroutines writing to the same `io.Writer` requires external synchronization.

### Safe Concurrent Usage

The `runner` package is designed to drive the subdomain enumeration process, which includes managing concurrency.

**Sources:** [pkg/runner/doc.go:1-3]()

---

# Page: SDK Initialization and Examples

# 8.1. SDK Initialization and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [cmd/subfinder/main.go](cmd/subfinder/main.go)
- [examples/main.go](examples/main.go)
- [pkg/passive/doc.go](pkg/passive/doc.go)
- [pkg/passive/sources_w_auth_test.go](pkg/passive/sources_w_auth_test.go)
- [pkg/runner/filter_test.go](pkg/runner/filter_test.go)
- [pkg/runner/runner.go](pkg/runner/runner.go)

</details>



This page provides a guide on how to integrate and use `subfinder` as a Go library (SDK). It covers the programmatic construction of `Options`, the initialization of the `Runner`, executing subdomain enumeration for a single domain using `EnumerateSingleDomainWithCtx`, and consuming the results. The examples provided are based on `examples/main.go` [examples/main.go:1-60]().

## Purpose and Scope

The `subfinder` library allows developers to embed its powerful passive subdomain enumeration capabilities directly into their Go applications. This page focuses on the fundamental steps required to get started: configuring the enumeration process via the `Options` struct, creating a `Runner` instance, and initiating the enumeration for a single target domain. It also demonstrates how to process the results, either as a raw string output or as a structured map of subdomains and their discovery sources.

## Programmatic Options Configuration

The core of configuring `subfinder` programmatically lies in the `runner.Options` struct. This struct encapsulates all the configurable parameters that control the enumeration process, similar to command-line flags.

```go
subfinderOpts := &runner.Options{
	Threads:            10, // Thread controls the number of threads to use for active enumerations
	Timeout:            30, // Timeout is the seconds to wait for sources to respond
	MaxEnumerationTime: 10, // MaxEnumerationTime is the maximum amount of time in mins to wait for enumeration
	// ResultCallback: func(s *resolve.HostEntry) {
	// callback function executed after each unique subdomain is found
	// },
	// ProviderConfig: "your_provider_config.yaml",
	// and other config related options
}
```
[examples/main.go:13-22]()

Here's a breakdown of some key options:

*   `Threads`: An integer specifying the number of concurrent workers to use during active enumeration. For passive enumeration, SDK callers can leave this unset, and it will default to `1` [pkg/runner/runner.go:140-144]().
*   `Timeout`: The maximum duration in seconds to wait for individual sources to respond.
*   `MaxEnumerationTime`: The maximum total time in minutes allowed for the entire enumeration process.
*   `ResultCallback`: A function that can be registered to receive each unique subdomain as it is found. This provides a real-time processing hook.
*   `ProviderConfig`: Path to a YAML file containing API keys for various subdomain sources. If not specified, `subfinder` will attempt to load from a default location [pkg/runner/runner.go:55-63]().

### Options and Runner Relationship

The `runner.Options` struct is passed to `runner.NewRunner` [pkg/runner/runner.go:46](). It's important to note that `NewRunner` retains a reference to the `Options` object passed to it, rather than creating a copy [pkg/runner/filter_test.go:21-30](). This allows SDK callers to modify options after `NewRunner` has been called, and these changes will be reflected in the `Runner`'s behavior.

Sources:
*   [examples/main.go:13-22]()
*   [pkg/runner/runner.go:46]()
*   [pkg/runner/runner.go:140-144]()
*   [pkg/runner/runner.go:55-63]()
*   [pkg/runner/filter_test.go:21-30]()

## Initializing the Runner

The `runner.NewRunner` function is responsible for setting up the `subfinder` enumeration engine based on the provided `Options`.

```go
subfinder, err := runner.NewRunner(subfinderOpts)
if err != nil {
	log.Fatalf("failed to create subfinder runner: %v", err)
}
```
[examples/main.go:27-30]()

The `NewRunner` function performs several critical initialization steps:
1.  **Output Configuration**: Configures the output streams based on the `Options` [pkg/runner/runner.go:48]().
2.  **Filter Compilation**: Compiles any regular expressions provided in `MatchRegex` or `FilterRegex` options for filtering results [pkg/runner/runner.go:49-51]().
3.  **Provider Key Loading**: Loads API keys from the `ProviderConfig` file or the default location [pkg/runner/runner.go:53-63]().
4.  **Passive Engine Initialization**: Initializes the `passive.Agent` which manages the various subdomain sources [pkg/runner/runner.go:66]().
5.  **Resolver Initialization**: Sets up the DNS resolver client, which is used for active resolution and wildcard elimination [pkg/runner/runner.go:69-72]().
6.  **Rate Limiter Configuration**: Configures custom rate limits for sources if specified in the `Options` [pkg/runner/runner.go:75-91]().

### Runner Initialization Flow

```mermaid
graph TD
    A[Start] --> B{NewRunner(options)};
    B --> C[ConfigureOutput()];
    C --> D[CompileFilters()];
    D --> E{Load Provider Keys};
    E --> F[Initialize Passive Engine];
    F --> G[Initialize Resolver];
    G --> H[Configure Custom Rate Limits];
    H --> I[Return Runner Instance];
```
**Diagram: Runner Initialization Flow**

Sources:
*   [examples/main.go:27-30]()
*   [pkg/runner/runner.go:48]()
*   [pkg/runner/runner.go:49-51]()
*   [pkg/runner/runner.go:53-63]()
*   [pkg/runner/runner.go:66]()
*   [pkg/runner/runner.go:69-72]()
*   [pkg/runner/runner.go:75-91]()

## Enumerating a Single Domain

Once the `Runner` is initialized, you can start the subdomain enumeration process. For a single domain, the `EnumerateSingleDomainWithCtx` method is used.

```go
output := &bytes.Buffer{}
var sourceMap map[string]map[string]struct{}
// To run subdomain enumeration on a single domain
if sourceMap, err = subfinder.EnumerateSingleDomainWithCtx(context.Background(), "hackerone.com", []io.Writer{output}); err != nil {
	log.Fatalf("failed to enumerate single domain: %v", err)
}
```
[examples/main.go:33-37]()

This method takes three arguments:
*   `ctx context.Context`: A Go context for cancellation and carrying request-scoped values.
*   `domain string`: The target domain for which to find subdomains.
*   `writers []io.Writer`: A slice of `io.Writer` interfaces where the raw subdomain output will be written. In the example, a `bytes.Buffer` is used to capture the output in memory.

The `EnumerateSingleDomainWithCtx` method returns a `map[string]map[string]struct{}` which provides a structured view of the results, mapping each discovered subdomain to the sources that reported it. It also returns an error if the enumeration fails.

### Data Flow for Single Domain Enumeration

```mermaid
graph TD
    A[Application] --> B{EnumerateSingleDomainWithCtx(ctx, "hackerone.com", writers)};
    B --> C[Runner.passiveAgent.Enumerate(ctx, domain, session, limiter)];
    C --> D{Passive Sources (e.g., crt.sh, VirusTotal)};
    D --> E[Subdomain Results];
    E --> F{Apply Filters (Match/Filter Regex)};
    F --> G{Deduplicate Results};
    G --> H{Optional: Active Resolution/Wildcard Elimination};
    H --> I{Write to io.Writer (e.g., bytes.Buffer)};
    H --> J{Populate sourceMap (subdomain -> sources)};
    I --> K[Output Buffer];
    J --> L[sourceMap Variable];
    K & L --> M[Application (Consume Results)];
```
**Diagram: Single Domain Enumeration Data Flow**

Sources:
*   [examples/main.go:33-37]()
*   [pkg/runner/runner.go:207]() (indirectly, as `EnumerateSingleDomainWithCtx` is called by `EnumerateMultipleDomainsWithCtx` for each domain)

## Consuming Results

The results of the enumeration can be consumed in two primary ways:

### 1. Raw Output from `io.Writer`

The `io.Writer` provided to `EnumerateSingleDomainWithCtx` will receive the subdomains as plain text, one per line.

```go
// print the output
log.Println(output.String())
```
[examples/main.go:50]()

This is useful for direct logging or piping the output to other tools.

### 2. Structured `sourceMap`

The `sourceMap` returned by `EnumerateSingleDomainWithCtx` provides a more structured way to access the results. It's a `map[string]map[string]struct{}` where:
*   The outer map's keys are the discovered subdomains (`string`).
*   The inner map's keys are the names of the sources that reported that specific subdomain (`string`). The `struct{}` value is a placeholder, indicating presence.

```go
// Or use sourceMap to access the results in your application
for subdomain, sources := range sourceMap {
	sourcesList := make([]string, 0, len(sources))
	for source := range sources {
		sourcesList = append(sourcesList, source)
	}
	log.Printf("%s %s (%d)\n", subdomain, sourcesList, len(sources))
}
```
[examples/main.go:53-59]()

This allows for programmatic inspection of which sources contributed to the discovery of each subdomain, enabling more advanced logic within the consuming application.

Sources:
*   [examples/main.go:50]()
*   [examples/main.go:53-59]()

---

# Page: Custom Sources and Callbacks

# Custom Sources and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/passive/custom_sources_test.go](pkg/passive/custom_sources_test.go)
- [pkg/passive/limiter.go](pkg/passive/limiter.go)
- [pkg/passive/limiter_test.go](pkg/passive/limiter_test.go)
- [pkg/passive/sources.go](pkg/passive/sources.go)
- [pkg/runner/enumerate.go](pkg/runner/enumerate.go)
- [pkg/subscraping/sources/urlscan/urlscan.go](pkg/subscraping/sources/urlscan/urlscan.go)

</details>



This page details how to extend `subfinder`'s functionality by registering custom `subscraping.Source` implementations and how to utilize the `ResultCallback` hook for real-time processing of discovered subdomains. It covers the `subscraping.Source` interface, the `serializedSource` wrapper for custom sources, and the `ResultCallback` mechanism within the `Runner`.

## Registering Custom Sources

`subfinder` allows users to register their own data sources for subdomain enumeration. This is achieved by implementing the `subscraping.Source` interface and registering it with the `passive` package.

The `subscraping.Source` interface defines the contract for any source that can provide subdomains. Key methods include:
- `Name() string`: Returns the unique name of the source.
- `Run(ctx context.Context, domain string, session *Session) <-chan Result`: The core method that performs the subdomain enumeration for a given domain and returns results via a channel.
- `IsDefault() bool`: Indicates if the source is enabled by default.
- `HasRecursiveSupport() bool`: Indicates if the source supports recursive enumeration.
- `KeyRequirement() KeyRequirement`: Specifies if the source requires an API key (`RequiredKey`, `OptionalKey`, `NoKey`).
- `NeedsKey() bool`: A convenience method derived from `KeyRequirement()`.
- `AddApiKeys(keys []string)`: Allows API keys to be injected into the source.
- `Statistics() Statistics`: Returns statistics about the source's execution.

An example implementation of a custom source can be seen in `pkg/passive/custom_sources_test.go` with the `registeredSource` struct [pkg/passive/custom_sources_test.go:12-30]().

```go
type registeredSource struct {
	name    string
	keys    []string
	started chan string
	release chan struct{}
	active  atomic.Int32
	maximum atomic.Int32
	stats   subscraping.Statistics
}

func (s *registeredSource) Name() string              { return s.name }
func (s *registeredSource) IsDefault() bool           { return true }
func (s *registeredSource) HasRecursiveSupport() bool { return true }
func (s *registeredSource) NeedsKey() bool            { return true }
func (s *registeredSource) KeyRequirement() subscraping.KeyRequirement {
	return subscraping.RequiredKey
}
func (s *registeredSource) AddApiKeys(keys []string)           { s.keys = keys }
func (s *registeredSource) Statistics() subscraping.Statistics { return s.stats }
func (s *registeredSource) Run(_ context.Context, domain string, _ *subscraping.Session) <-chan subscraping.Result {
	results := make(chan subscraping.Result)
	active := s.active.Add(1)
	if active > s.maximum.Load() {
		s.maximum.Store(active)
	}
	s.started <- domain
	go func() {
		defer close(results)
		defer s.active.Add(-1)
		<-s.release
		s.stats = subscraping.Statistics{Results: len(domain)}
		results <- subscraping.Result{Value: domain + ":" + s.keys[0]}
	}()
	return results
}
```

To register a custom source, you typically add it to the `passive.NameSourceMap` [pkg/passive/sources.go:138]() or `passive.AllSources` [pkg/passive/sources.go:71](). The `init()` function in `pkg/passive/sources.go` populates `NameSourceMap` with all built-in sources [pkg/passive/sources.go:143-147](). When `NewWithProviderConfig` is called, it checks `NameSourceMap` for available sources.

### `serializedSource` Wrapper

When a custom source is registered and used, `subfinder` wraps it in a `serializedSource` [pkg/passive/limiter.go:44](). This wrapper ensures that custom sources, especially those that might directly access the `Session.MultiRateLimiter` [pkg/passive/custom_sources_test.go:176](), are properly managed within the rate-limiting framework. The `serializedSource` ensures that these custom sources are executed sequentially, preventing potential concurrency issues or unintended rate limit bypasses.

The `RateLimiter` in `pkg/passive/limiter.go` distinguishes between built-in sources and `serializedSource` instances [pkg/passive/limiter.go:44-60](). For `serializedSource` instances, it uses a `ratelimit.MultiLimiter` (`limiter.legacy`) [pkg/passive/limiter.go:20-21, 51-58]() to manage their rate limits, maintaining compatibility with older custom source implementations that might rely on the legacy `Session.MultiRateLimiter` [pkg/passive/custom_sources_test.go:176-183]().

#### Custom Source Registration and Execution Flow

```mermaid
graph TD
    A[User defines custom Source] --> B{Implements subscraping.Source interface};
    B --> C[Registers Source in passive.NameSourceMap];
    C --> D[passive.NewWithProviderConfig];
    D --> E{Is Source a serializedSource?};
    E -- Yes --> F[Wrap in serializedSource];
    E -- No --> G[Use original Source];
    F --> H[RateLimiter uses legacy MultiLimiter for serializedSource];
    G --> I[RateLimiter uses fixed-window budget for built-in Source];
    H & I --> J[Agent.EnumerateSubdomainsWithCtx];
    J --> K[Source.Run method called];
    K --> L[Subdomains emitted via channel];
```
Sources:
- `pkg/passive/custom_sources_test.go:12-30`
- `pkg/passive/sources.go:138`
- `pkg/passive/sources.go:143-147`
- `pkg/passive/limiter.go:20-21`
- `pkg/passive/limiter.go:44`
- `pkg/passive/limiter.go:44-60`
- `pkg/passive/limiter.go:51-58`
- `pkg/passive/custom_sources_test.go:176`
- `pkg/passive/custom_sources_test.go:176-183`

## ResultCallback Hook

The `ResultCallback` is a powerful hook that allows external code to process subdomains as they are discovered, before any further processing (like wildcard elimination or output formatting) by `subfinder`. This is particularly useful when integrating `subfinder` as a library and needing real-time access to raw subdomain findings.

The `ResultCallback` is a field within the `Options` struct [pkg/runner/runner.go:100](). It is a function of type `func(*resolve.HostEntry)` [pkg/runner/runner.go:100]().

```go
// Options contains the configuration options for the client
type Options struct {
    // ... other options ...
    ResultCallback func(*resolve.HostEntry)
}
```

When `EnumerateSingleDomainWithCtx` is called [pkg/runner/enumerate.go:39](), the `ResultCallback` is invoked for each unique subdomain found by passive sources, provided that wildcard removal is not enabled [pkg/runner/enumerate.go:115-117](). If wildcard removal is enabled, the callback is invoked after resolution and wildcard filtering [pkg/runner/enumerate.go:153-155]().

### Data Flow with `ResultCallback`

```mermaid
graph TD
    A[Runner.EnumerateSingleDomainWithCtx] --> B[passiveAgent.EnumerateSubdomainsWithCtx];
    B --> C[Subdomain Result Channel];
    C --> D{Goroutine processing results};
    D --> E{Is subdomain unique?};
    E -- Yes --> F{Is options.RemoveWildcard enabled?};
    F -- No --> G[Call options.ResultCallback with HostEntry];
    F -- Yes --> H[Send HostEntry to resolutionPool.Tasks];
    H --> I[resolutionPool.Results Channel];
    I --> J{Goroutine processing resolved results};
    J --> K[Call options.ResultCallback with HostEntry];
    G & K --> L[Further processing: output, filtering];
```
Sources:
- `pkg/runner/enumerate.go:39`
- `pkg/runner/enumerate.go:115-117`
- `pkg/runner/enumerate.go:153-155`
- `pkg/runner/runner.go:100`

This callback provides a flexible way to integrate `subfinder`'s output into custom workflows or applications, allowing for immediate action upon subdomain discovery.

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/runner/options.go](pkg/runner/options.go)

</details>



This document covers advanced usage scenarios and techniques for SubFinder, going beyond basic command-line invocation to optimize your subdomain enumeration processes. It focuses on features that help customize, filter, and enhance your enumeration results for more targeted and efficient reconnaissance workflows.

For basic installation and setup instructions, see [Installation](#1.1). For information about using SubFinder as a library in your Go projects, refer to [Building and Deployment](#7).

## Source Management

SubFinder offers powerful options to select, filter, and combine various passive enumeration sources according to your specific needs.

### Source Selection Options

SubFinder provides multiple ways to customize which sources to use for subdomain enumeration:

| Flag | Description |
|------|-------------|
| `-s, -sources` | Specify comma-separated sources to use (e.g., `-s crtsh,github`) |
| `-es, -exclude-sources` | Exclude specific sources (e.g., `-es alienvault,zoomeyeapi`) |
| `-recursive` | Use only sources that support recursive subdomain discovery |
| `-all` | Use all available sources (slower but more comprehensive) |
| `-ls, -list-sources` | List all available sources |

Sources marked with an asterisk (*) in the `-ls` output require API keys to function.

Sources: [README.md:66-70]()

### Source Selection Process

The following diagram illustrates how SubFinder selects and filters sources for enumeration:

```mermaid
flowchart TD
    Start["Start Selection"] --> SourceOptions{"Source Options"}
    
    SourceOptions -->|"-all"| UseAllSources["Use All Sources\n(AllSources array)"]
    SourceOptions -->|"-s specified"| SelectedSources["Use Specified Sources"]
    SourceOptions -->|"no options"| DefaultSources["Use Default Sources\n(IsDefault() == true)"]
    
    UseAllSources --> ExclusionFilter
    SelectedSources --> ExclusionFilter
    DefaultSources --> ExclusionFilter
    
    ExclusionFilter{"Apply Exclusions\n(-es flag)"} --> RecursiveFilter
    
    RecursiveFilter{"Apply Recursive Filter\n(-recursive flag)"}
    RecursiveFilter -->|"Yes"| RecursiveOnly["Keep sources with\nHasRecursiveSupport() == true"]
    RecursiveFilter -->|"No"| KeepAll["Keep All Selected Sources"]
    
    RecursiveOnly --> FinalSources["Final Source Selection"]
    KeepAll --> FinalSources
```

Sources: [pkg/runner/options.go:102-106]()

### Source Categories

SubFinder's passive enumeration sources are divided into several categories:

| Category | Description | Example Sources |
|----------|-------------|-----------------|
| Certificate Sources | Find subdomains from SSL/TLS certificates | crtsh, certspotter |
| Search Sources | Use search engines and services | github, securitytrails |
| Archive Sources | Historical web data archives | waybackarchive, commoncrawl |
| DNS Sources | DNS data aggregators | hackertarget, dnsdumpster |
| API Sources | Services requiring API keys | binaryedge, shodan, censys |

With over 40 implemented sources, you can tailor your enumeration approach based on your requirements.

## Rate Limiting

SubFinder provides robust rate-limiting capabilities to manage the frequency of requests made to passive sources. This prevents API abuse and ensures stable operation. For a detailed explanation of global and per-source rate limiting, default limits, and the underlying multi-limiter mechanism, see [Rate Limiting](#9.1).

Sources: [README.md:77-79](), [pkg/runner/options.go:63-64]()

## Advanced Filtering

SubFinder provides powerful options to filter and match subdomains, allowing you to focus on specific results.

### Match and Filter Options

| Flag | Description |
|------|-------------|
| `-m, -match` | Only include subdomains matching specified patterns |
| `-f, -filter` | Exclude subdomains matching specified patterns |

Both flags accept either comma-separated values or files containing patterns.

```mermaid
flowchart LR
    Subdomain["Discovered\nSubdomain"] --> FilterCheck{"Check Filters\n(-f flag)"}
    
    FilterCheck -->|"Matches filter pattern"| Exclude["Exclude\nSubdomain"]
    FilterCheck -->|"No match with filters"| MatchCheck{"Check Matches\n(-m flag)"}
    
    MatchCheck -->|"Match patterns specified\nand subdomain matches"| Include["Include\nSubdomain"]
    MatchCheck -->|"Match patterns specified\nbut subdomain doesn't match"| Exclude
    MatchCheck -->|"No match patterns\nspecified"| Include
```

These patterns are compiled as regular expressions, allowing for powerful pattern matching capabilities.

Sources: [README.md:71-76](), [pkg/runner/options.go:65-69]()

### Filtering Examples

1. Match only development subdomains:
   ```
   subfinder -d example.com -m dev,staging,test
   ```

2. Filter out wildcard subdomains:
   ```
   subfinder -d example.com -f "*.s3.amazonaws.com"
   ```

3. Use a file with subdomain patterns to match:
   ```
   subfinder -d example.com -m subdomains-to-match.txt
   ```

4. Combine match and filter for precise targeting:
   ```
   subfinder -d example.com -m api -f test,staging
   ```

## Working with Wildcards

Many domains implement wildcard DNS records that return an IP address for any subdomain. SubFinder provides functionality to handle wildcard domains.

### Wildcard Detection and Removal

The `-nW, -active` flag activates wildcard detection and removal, displaying only verified subdomains that resolve to unique IP addresses. This process works as follows:

```mermaid
sequenceDiagram
    participant Runner
    participant PassiveAgent
    participant ResolutionPool
    participant Sources
    
    Runner->>PassiveAgent: EnumerateSubdomainsWithCtx()
    PassiveAgent->>Sources: Query all sources
    Sources-->>PassiveAgent: Return discovered subdomains
    PassiveAgent-->>Runner: Return results
    
    Note over Runner: When -nW flag is used
    
    Runner->>ResolutionPool: InitWildcards(domain)
    ResolutionPool->>ResolutionPool: Detect wildcard pattern
    
    loop For each subdomain
        Runner->>ResolutionPool: Send subdomain for resolution
        ResolutionPool->>ResolutionPool: Resolve subdomain
        ResolutionPool->>ResolutionPool: Compare with wildcard pattern
        ResolutionPool-->>Runner: Return if not a wildcard match
    end
```

This process effectively filters out wildcard-generated subdomains, giving you cleaner results.

Sources: [README.md:98]()

## Output Customization

SubFinder provides multiple output options to integrate with your workflow:

### Output Flags

| Flag | Description |
|------|-------------|
| `-o, -output` | Write results to specified file |
| `-oJ, -json` | Output in JSONL (JSON Lines) format |
| `-oD, -output-dir` | Directory to write results when using domain list (`-dL`) |
| `-cs, -collect-sources` | Include all sources in JSON output (shows which sources found each subdomain) |
| `-oI, -ip` | Include host IP in output (only with `-nW` flag) |
| `-silent` | Show only subdomains in output (no banners or additional info) |

Sources: [README.md:87-92](), [README.md:104]()

### Output Examples

1. JSON output with source information:
   ```
   subfinder -d example.com -oJ -cs -o results.jsonl
   ```

2. Output to a directory when scanning multiple domains:
   ```
   subfinder -dL domains.txt -oD ./results/
   ```

3. Minimal output showing only subdomains:
   ```
   subfinder -d example.com -silent
   ```

## Performance Optimization

SubFinder offers several flags to optimize its performance based on your environment and requirements. These flags control concurrency, timeouts, and resource usage.

| Flag | Description |
|------|-------------|
| `-timeout` | Seconds to wait before timing out (default 30) |
| `-max-time` | Minutes to wait for enumeration results (default 10) |
| `-rsr, -response-size-read` | Max response body size to read in bytes from passive sources (0 = unlimited) |
| `-mr, -max-results` | Limit the number of results per source (0 = unlimited; honored by paginating sources) |

Sources: [README.md:111-114](), [README.md:101](), [pkg/runner/options.go:49-50](), [pkg/runner/options.go:74-81]()

The enumeration process flow can be optimized based on your time constraints and resource availability:

```mermaid
flowchart TD
    Start["Start Enumeration"] --> SourceSetup["Configure Sources"]
    
    SourceSetup --> ParallelExecution["Execute Sources in Parallel\nWith Goroutines"]
    
    ParallelExecution --> Throttling{"Apply Rate\nLimits"}
    Throttling -->|"Enforce limits"| ManagedExecution["Managed Request\nExecution"]
    
    ManagedExecution --> TimeCheck{"Check Timeout\n(-timeout, -max-time)"}
    TimeCheck -->|"Timeout reached"| ForceStop["Force Stop\nEnumeration"]
    TimeCheck -->|"Within time limit"| Continue["Continue\nEnumeration"]
    
    Continue --> Results["Process\nResults"]
    ForceStop --> PartialResults["Process\nPartial Results"]
    
    Results --> End["End Enumeration"]
    PartialResults --> End
```

### Optimization Strategies

1. **Time-constrained reconnaissance**: Use `-max-time` to limit the total enumeration time
   ```
   subfinder -d example.com -max-time 5
   ```

2. **Resource-constrained environments**: Limit response body size to prevent excessive memory usage.
   ```
   subfinder -d example.com -rsr 1048576 # Limit to 1MB
   ```

3. **Reduced API quotas**: Use `-max-results` to stop paginating sources early.
   ```
   subfinder -d example.com -max-results 100
   ```

## Using with Proxy and Network Configurations

SubFinder supports proxying requests and custom resolver configuration:

| Flag | Description |
|------|-------------|
| `-proxy` | HTTP proxy to use with subfinder |
| `-r` | Comma separated list of resolvers to use |
| `-rL, -rlist` | File containing list of resolvers to use |

Sources: [README.md:99-100](), [README.md:96-97]()

### Network Configuration Example

1. Using with Burp Suite proxy:
   ```
   subfinder -d example.com -proxy http://127.0.0.1:8080
   ```

2. Using custom resolvers:
   ```
   subfinder -d example.com -r 8.8.8.8,1.1.1.1
   ```

3. Using a resolvers list file with active scanning:
   ```
   subfinder -d example.com -rL resolvers.txt -nW
   ```

## Statistics and Debugging

SubFinder provides options to output statistics and control verbosity for debugging and monitoring purposes. For a detailed explanation of the `-stats` output, per-source `Statistics` struct, skipped sources, and verbose/silent modes, see [Statistics and Debugging](#9.2).

Sources: [pkg/runner/options.go:47]()

## Integration with Other Tools

SubFinder is designed to work well with other tools in reconnaissance workflows. Here are some common integration patterns:

### Unix Pipeline Integration

```bash
# Find subdomains and pipe to httpx to check for HTTP services
subfinder -d example.com -silent | httpx -silent

# Find subdomains and check for vulnerabilities
subfinder -d example.com -silent | nuclei -t cves/

# Combine multiple domains and find unique subdomains
cat domains.txt | subfinder -silent | sort -u > all-subdomains.txt
```

### Custom Workflow Integration

SubFinder can be used with rate limits and domain filtering in larger workflows:

```bash
# Run with custom rate limits on specific sources for multiple domains
subfinder -dL large-scope.txt -rls "securitytrails=1/s,shodan=1/s" -oD ./results/

# Find subdomains matching specific patterns in production environments
subfinder -d example.com -m api,gateway,prod -o apis.txt
```

## Conclusion

This advanced usage guide provides techniques to maximize SubFinder's capabilities for your subdomain enumeration needs. By leveraging source filtering, rate limiting, output customization, and performance optimization, you can create efficient and targeted reconnaissance workflows.

For further details on using SubFinder as a library in your own Go applications, see [Building and Deployment](#7).

---

# Page: Rate Limiting

# Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pkg/passive/custom_sources_test.go](pkg/passive/custom_sources_test.go)
- [pkg/passive/drain_test.go](pkg/passive/drain_test.go)
- [pkg/passive/limiter.go](pkg/passive/limiter.go)
- [pkg/passive/limiter_test.go](pkg/passive/limiter_test.go)
- [pkg/passive/passive.go](pkg/passive/passive.go)
- [pkg/passive/ratelimit_test.go](pkg/passive/ratelimit_test.go)
- [pkg/runner/options.go](pkg/runner/options.go)

</details>



Subfinder incorporates robust rate-limiting mechanisms to prevent abuse of external API services and ensure stable operation. This page details the global and per-source rate limiting options, their default behaviors, and the underlying implementation of the multi-limiter and passive limiter.

## Purpose and Scope

Rate limiting in Subfinder serves two primary purposes:
1.  **Preventing API Abuse**: Many passive subdomain sources rely on external APIs that have strict rate limits. Subfinder's rate-limiting features ensure that requests to these APIs stay within acceptable bounds, preventing IP bans or service interruptions.
2.  **Resource Management**: By controlling the request rate, Subfinder can manage its own resource consumption and prevent overwhelming the network or the target services.

This section covers the command-line flags for configuring rate limits, the default rate-limiting behavior, and the internal components responsible for enforcing these limits.

## Configuration

Subfinder provides two main command-line flags for configuring rate limits:

*   **Global Rate Limit (`-rl`)**: This flag sets a maximum number of HTTP requests per second that Subfinder will send across all sources.
    ```yaml
    RATE-LIMIT:
      -rl, -rate-limit int  maximum number of http requests to send per second
    ```
    [README.md:77-77]()
*   **Per-Source Rate Limits (`-rls`)**: This flag allows specifying individual rate limits for specific sources in a `key=value` format. This overrides the global rate limit for the specified sources.
    ```yaml
    RATE-LIMIT:
      -rls value            maximum number of http requests to send per second for providers in key=value format (-rls "hackertarget=10/s,shodan=15/s")
    ```
    [README.md:78-78]()

The `Options` struct in `pkg/runner/options.go` stores these configurations:
*   `RateLimit` (int): Corresponds to the global `-rl` flag. [pkg/runner/options.go:63-63]()
*   `RateLimits` (goflags.RateLimitMap): Stores the per-source rate limits from the `-rls` flag. [pkg/runner/options.go:64-64]()

Sources:
* [README.md:77-78]()
* [pkg/runner/options.go:63-64]()

## Default Rate Limits

By default, if no global or per-source rate limits are specified, Subfinder attempts to operate without explicit rate limiting, meaning sources will send requests as fast as possible. However, many sources have internal rate limits or retry mechanisms to handle API-specific constraints.

When a global rate limit (`-rl`) is set, it applies to all sources that do not have a specific override via `-rls`. If a source has a per-source limit (`-rls`), that limit takes precedence over the global one.

The `resolveSourceRateLimit` function determines the effective rate limit for a given source:
```go
func resolveSourceRateLimit(globalRateLimit int, rateLimit *subscraping.CustomRateLimit, sourceName string) (uint, time.Duration) {
	duration := time.Second // default: requests per second

	sourceLower := strings.ToLower(sourceName)
	if sourceRL, ok := rateLimit.Custom.Get(sourceLower); ok {
		rl := sourceRateLimitOrDefault(uint(max(globalRateLimit, 0)), sourceRL)
		// Use per-source duration from -rls if set (e.g. "2/m" → time.Minute)
		if d, ok := rateLimit.CustomDuration.Get(sourceLower); ok && d > 0 {
			duration = d
		}
		return rl, duration
	}

	// No per-source limit: fall back to global -rl
	if globalRateLimit > 0 {
		return uint(globalRateLimit), duration
	}

	return 0, duration
}
```
[pkg/passive/passive.go:169-191]()

This function prioritizes per-source custom limits over the global `-rl` limit. If neither is set, the source is considered unlimited (rate limit of 0). The duration for the rate limit defaults to `time.Second` unless specified in the `-rls` flag (e.g., `hackertarget=2/m` would set the duration to `time.Minute`). [pkg/passive/passive.go:173-181]()

Sources:
* [pkg/passive/passive.go:169-191]()
* [pkg/passive/passive.go:173-181]()
* [pkg/passive/ratelimit_test.go:34-44]()
* [pkg/passive/ratelimit_test.go:46-53]()
* [pkg/passive/ratelimit_test.go:55-61]()
* [pkg/passive/ratelimit_test.go:70-79]()
* [pkg/passive/ratelimit_test.go:124-135]()
* [pkg/passive/ratelimit_test.go:137-147]()

## Multi-Limiter (`ratelimit.MultiLimiter`)

The `ratelimit.MultiLimiter` is a core component for managing rate limits across multiple sources. It allows defining separate rate limits for different "keys" (in Subfinder's case, source names).

### Initialization

During the enumeration process, if a `subscraping.RequestLimiter` is not explicitly provided, the `Agent` builds a `MultiLimiter` by calling `buildMultiRateLimiter`. [pkg/passive/passive.go:74-82]() This function iterates through all active sources and, for each source, determines its effective rate limit and duration using `resolveSourceRateLimit`. [pkg/passive/passive.go:151-152]()

```mermaid
graph TD
    A[Agent.EnumerateSubdomainsWithCtx] --> B{Is enumerateOptions.rateLimiter set?};
    B -- No --> C{Is enumerateOptions.rateLimiter nil?};
    C -- Yes --> D[Agent.buildMultiRateLimiter];
    D --> E{For each Source in Agent.sources};
    E --> F[resolveSourceRateLimit(globalRateLimit, customRateLimit, source.Name)];
    F --> G{If rate limit > 0};
    G -- Yes --> H[addRateLimiter(multiRateLimiter, source.Name, rateLimit, duration)];
    G -- No --> I[addRateLimiter(multiRateLimiter, source.Name, math.MaxUint32, time.Millisecond)];
    H --> J[Return multiRateLimiter];
    I --> J;
    B -- Yes --> K[Use existing enumerateOptions.rateLimiter];
    K --> L[Create subscraping.Session with limiter];
    J --> L;
```
**Diagram: Multi-Limiter Initialization Flow**

The `addRateLimiter` function (not shown in the provided code snippet but implied by its usage) is responsible for adding or updating a rate limiter for a specific source within the `MultiLimiter`. If a source has a rate limit of 0 (meaning unlimited), it's assigned `math.MaxUint32` requests per `time.Millisecond` to effectively bypass limiting. [pkg/passive/passive.go:156-157]()

Sources:
* [pkg/passive/passive.go:74-82]()
* [pkg/passive/passive.go:151-152]()
* [pkg/passive/passive.go:156-157]()
* [pkg/passive/ratelimit_test.go:83-90]()
* [pkg/passive/ratelimit_test.go:92-99]()
* [pkg/passive/ratelimit_test.go:101-112]()
* [pkg/passive/ratelimit_test.go:114-122]()

### Usage

Once initialized, the `MultiLimiter` is passed to the `subscraping.Session`. [pkg/passive/passive.go:89]() Each source, when making an HTTP request, calls `session.MultiRateLimiter.Take(source.Name())` to acquire a token. This call blocks if the rate limit for that specific source has been reached, ensuring compliance.

Sources:
* [pkg/passive/passive.go:89]()

## Passive Limiter (`passive.RateLimiter`)

For scenarios involving multiple domains or when Subfinder is used as a library, a more sophisticated `passive.RateLimiter` is employed. This `RateLimiter` is designed to share provider budgets across a batch of domains and handle both built-in sources and custom adapters.

### Structure

The `passive.RateLimiter` struct contains:
*   `sources`: A map of source names to `sourceBudget` structs, managing the fixed-window rate limits for built-in sources. [pkg/passive/limiter.go:20-20]()
*   `legacy`: A `*ratelimit.MultiLimiter` instance used for custom adapters that might directly access the `Session.MultiRateLimiter`. [pkg/passive/limiter.go:21-21]()
*   `legacySources`: A map indicating which sources are handled by the `legacy` limiter. [pkg/passive/limiter.go:22-22]()
*   `stop`: A function to stop the `legacy` limiter. [pkg/passive/limiter.go:23-23]()

The `sourceBudget` struct tracks the `limit`, `remaining` requests, `period`, and `start` time for a fixed-window rate limit. [pkg/passive/limiter.go:26-30]()

### Initialization (`NewRateLimiter`)

The `Agent.NewRateLimiter` function creates a new `passive.RateLimiter`. [pkg/passive/limiter.go:34-76]()
1.  It initializes `sources` and `legacySources` maps.
2.  For each source, it resolves the effective rate limit and period using `resolveSourceRateLimit`.
3.  If the source is a `serializedSource` (a wrapper for custom adapters), it's added to the `legacy` `MultiLimiter` and marked in `legacySources`. This ensures custom adapters can continue to use the `Session.MultiRateLimiter` directly. [pkg/passive/limiter.go:44-60]()
4.  For other (built-in) sources, if a rate limit is defined, a `sourceBudget` is created and stored in the `sources` map. [pkg/passive/limiter.go:62-69]()
5.  If a `legacy` limiter was created, a `context.AfterFunc` is set up to stop it when the context is done. [pkg/passive/limiter.go:71-73]()

```mermaid
graph TD
    A[Agent.NewRateLimiter(ctx, globalRateLimit, customRateLimit)] --> B{Initialize passive.RateLimiter};
    B --> C{For each Source in Agent.sources};
    C --> D[resolveSourceRateLimit(globalRateLimit, customRateLimit, source.Name)];
    D --> E{Is Source a serializedSource (custom adapter)?};
    E -- Yes --> F[Add Source to legacy ratelimit.MultiLimiter];
    F --> G[Mark Source in legacySources map];
    E -- No --> H{Is rate limit > 0?};
    H -- Yes --> I[Create sourceBudget for Source];
    I --> J[Store sourceBudget in passive.RateLimiter.sources map];
    H -- No --> K[No budget for this source];
    J --> C;
    G --> C;
    K --> C;
    C --> L{If legacy MultiLimiter exists};
    L -- Yes --> M[Set context.AfterFunc to stop legacy limiter];
    M --> N[Return passive.RateLimiter];
    L -- No --> N;
```
**Diagram: Passive Limiter Initialization Flow**

### Waiting for a Token (`Wait`)

The `RateLimiter.Wait` method is called by sources to acquire a token before making a request. [pkg/passive/limiter.go:93-148]()
1.  It first checks if the context is canceled. [pkg/passive/limiter.go:95-97]()
2.  If the source is a `legacySource`, it calls `l.legacy.Take(source)`, which is a blocking call to the `ratelimit.MultiLimiter`. [pkg/passive/limiter.go:98-103]()
3.  For built-in sources, it uses a fixed-window algorithm:
    *   It acquires a lock on the `sourceBudget`. [pkg/passive/limiter.go:119-120]()
    *   It checks if the current time window has elapsed. If so, it resets the `remaining` requests and updates the `start` time. [pkg/passive/limiter.go:121-128]()
    *   If `remaining` requests are available, it decrements the count and returns. [pkg/passive/limiter.go:130-135]()
    *   If no requests are remaining, it calculates the `delay` until the next window, unlocks, and waits using a `time.NewTimer`. It also checks for context cancellation during this wait. [pkg/passive/limiter.go:137-147]()

This design allows for efficient, cancellable rate limiting for built-in sources while maintaining compatibility with custom adapters that might rely on the older `MultiLimiter` interface.

Sources:
* [pkg/passive/limiter.go:20-23]()
* [pkg/passive/limiter.go:26-30]()
* [pkg/passive/limiter.go:34-76]()
* [pkg/passive/limiter.go:44-60]()
* [pkg/passive/limiter.go:62-69]()
* [pkg/passive/limiter.go:71-73]()
* [pkg/passive/limiter.go:93-148]()
* [pkg/passive/limiter.go:95-97]()
* [pkg/passive/limiter.go:98-103]()
* [pkg/passive/limiter.go:119-120]()
* [pkg/passive/limiter.go:121-128]()
* [pkg/passive/limiter.go:130-135]()
* [pkg/passive/limiter.go:137-147]()
* [pkg/passive/limiter_test.go:21-50]()
* [pkg/passive/limiter_test.go:52-88]()
* [pkg/passive/limiter_test.go:90-103]()
* [pkg/passive/limiter_test.go:122-142]()

### Closing the Limiter (`Close`)

The `RateLimiter.Close` method is responsible for releasing resources, specifically stopping the `legacy` `MultiLimiter` if it was initialized. [pkg/passive/limiter.go:79-89]() This ensures that any goroutines associated with the `legacy` limiter are properly terminated.

Sources:
* [pkg/passive/limiter.go:79-89]()

---

# Page: Statistics and Debugging

# Statistics and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/passive/sources_test.go](pkg/passive/sources_test.go)
- [pkg/runner/banners.go](pkg/runner/banners.go)
- [pkg/runner/stats.go](pkg/runner/stats.go)
- [pkg/subscraping/sources/submd/submd.go](pkg/subscraping/sources/submd/submd.go)
- [pkg/subscraping/sources/thc/thc.go](pkg/subscraping/sources/thc/thc.go)

</details>



This page details the various mechanisms within `subfinder` for understanding its operational statistics and controlling its output for debugging purposes. It covers the `-stats` flag output, the `subscraping.Statistics` struct, how skipped sources are reported, the impact of verbose and silent modes, and the behavior of banner display and update checks.

## Statistics Output (`-stats` flag)

When the `-stats` flag is enabled, `subfinder` provides a summary of its execution, broken down by each passive source used. This output is generated by the `printStatistics` function [pkg/runner/stats.go:14-41]().

The statistics table includes:
*   **Source**: The name of the passive subdomain enumeration source.
*   **Duration**: The time taken by the source to complete its queries.
*   **Results**: The number of subdomains found by that source.
*   **Requests**: The number of HTTP requests made by the source.
*   **Errors**: The number of errors encountered by the source.

Additionally, if any sources were configured to be used but were skipped (e.g., due to missing API keys or other configuration issues), they are listed separately.

### Statistics Data Flow

The `Runner` orchestrator collects statistics from the `passiveAgent` [pkg/runner/stats.go:43-45](). Each `subscraping.Source` implementation is responsible for maintaining its own `subscraping.Statistics` struct and exposing it via a `Statistics()` method.

```mermaid
graph TD
    A[Runner] --> B{GetStatistics()};
    B --> C[passiveAgent.GetStatistics()];
    C --> D{Iterate over active sources};
    D --> E[Source.Statistics()];
    E --> F[Collect all source statistics];
    F --> G[Return map[string]subscraping.Statistics];
    G --> H[printStatistics(stats)];
    H --> I[Display formatted statistics];
```
**Diagram 1: Statistics Data Flow**

Sources:
* [pkg/runner/stats.go:14-41]()
* [pkg/runner/stats.go:43-45]()

## Per-Source Statistics (`subscraping.Statistics` struct)

Each passive source implementation in `subfinder` maintains a `subscraping.Statistics` struct to track its operational metrics. This struct is typically embedded within the source's main struct and protected by a mutex for concurrent access.

Example from `submd` source:
```go
type Source struct {
	mu      sync.Mutex
	stats   subscraping.Statistics
	apiKeys []string
}
```
[pkg/subscraping/sources/submd/submd.go:15-19]()

The `subscraping.Statistics` struct contains the following fields:
*   `TimeTaken`: The duration of the source's execution.
*   `Results`: Count of subdomains found.
*   `Requests`: Count of API requests made.
*   `Errors`: Count of errors encountered.
*   `Skipped`: A boolean indicating if the source was skipped.

These fields are updated during the `Run` method of each source. For instance, in the `submd` source, `stats.Requests` is incremented before making an HTTP request [pkg/subscraping/sources/submd/submd.go:37](), `stats.Results` is incremented when a subdomain is found [pkg/subscraping/sources/submd/submd.go:75](), and `stats.Errors` is incremented on error [pkg/subscraping/sources/submd/submd.go:85](). The `TimeTaken` is calculated at the end of the `Run` function using a `defer` statement [pkg/subscraping/sources/submd/submd.go:29-35]().

```mermaid
classDiagram
    class Source {
        -mu sync.Mutex
        -stats Statistics
        +Run(ctx, domain, session) <-chan Result
        +Statistics() Statistics
    }
    class Statistics {
        +TimeTaken time.Duration
        +Results int
        +Requests int
        +Errors int
        +Skipped bool
    }
    Source "1" *-- "1" Statistics : has
```
**Diagram 2: Source and Statistics Relationship**

Sources:
* [pkg/subscraping/sources/submd/submd.go:15-19]()
* [pkg/subscraping/sources/submd/submd.go:29-35]()
* [pkg/subscraping/sources/submd/submd.go:37]()
* [pkg/subscraping/sources/submd/submd.go:75]()
* [pkg/subscraping/sources/submd/submd.go:85]()
* [pkg/subscraping/sources/thc/thc.go:25-27]()

## Skipped Sources

Sources can be skipped for various reasons, such as:
*   Missing API keys for sources that require them.
*   Explicit exclusion by the user via command-line flags.
*   Internal errors during initialization.

When a source is skipped, its `Skipped` field in the `subscraping.Statistics` struct is set to `true`. The `printStatistics` function then identifies these sources and lists them under a separate "The following sources were included but skipped..." section [pkg/runner/stats.go:36-40](). This provides clear feedback to the user about why certain configured sources did not contribute to the enumeration.

Sources:
* [pkg/runner/stats.go:36-40]()

## Verbose and Silent Modes

`subfinder` offers different output verbosity levels:

*   **Default Mode**: Prints found subdomains to standard output.
*   **Verbose Mode (`-v`)**: In addition to subdomains, `subfinder` prints informational messages, warnings, and errors to standard error. This is useful for debugging issues or understanding the tool's internal operations. The `gologger` library is used for logging, which respects the verbose flag.
*   **Silent Mode (`-silent`)**: Suppresses all output except for the found subdomains. Banners, informational messages, and statistics are not printed. This mode is useful when `subfinder` is used as part of a larger script or pipeline where only the raw subdomain list is desired.

The `gologger` library, a dependency of `subfinder` [go.mod:13](), manages these output levels.

Sources:
* [go.mod:13]()

## Banner and Update Checks

`subfinder` displays an ASCII art banner and checks for new versions by default.

### Banner Display

The `showBanner` function [pkg/runner/banners.go:23-26]() is responsible for printing the `subfinder` banner to the console. This banner includes the tool's name and the projectdiscovery.io website. The banner is typically shown at the start of execution unless silent mode is enabled.

```go
const banner = `
               __    _____           __         
   _______  __/ /_  / __(_)___  ____/ /__  _____
  / ___/ / / / __ \/ /_/ / __ \/ __  / _ \/ ___/
 (__  ) /_/ / /_/ / __/ / / / / /_/ /  __/ /    
/____/\__,_/_.___/_/ /_/_/ /_/\__,_/\___/_/
`
```
[pkg/runner/banners.go:8-14]()

### Update Checks

`subfinder` automatically checks for new versions upon startup. If a newer version is available, a notification is displayed to the user. This functionality is provided by the `projectdiscovery/utils/update` library [go.mod:5]().

The `GetUpdateCallback` function [pkg/runner/banners.go:29-34]() returns a function that first displays the banner and then initiates the update check using `updateutils.GetUpdateToolCallback("subfinder", version)()`. This ensures users are informed about the latest improvements and bug fixes.

Sources:
* [go.mod:5]()
* [pkg/runner/banners.go:8-14]()
* [pkg/runner/banners.go:23-26]()
* [pkg/runner/banners.go:29-34]()

---

# Page: Glossary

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