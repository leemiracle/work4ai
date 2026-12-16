<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/subfinder · page 8 Using as a Library · fetched 2026-11-19 -->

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

