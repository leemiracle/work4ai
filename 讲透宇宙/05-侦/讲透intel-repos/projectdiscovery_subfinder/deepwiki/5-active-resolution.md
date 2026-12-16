<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 5 Active Resolution · fetched 2026-11-19 -->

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

