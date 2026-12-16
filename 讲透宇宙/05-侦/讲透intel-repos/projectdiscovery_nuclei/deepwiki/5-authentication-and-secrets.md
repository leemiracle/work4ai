<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 5 Authentication and Secrets · fetched 2026-11-19 -->

# Authentication and Secrets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/runner/lazy.go](internal/runner/lazy.go)
- [internal/runner/lazy_test.go](internal/runner/lazy_test.go)
- [pkg/authprovider/authx/dynamic.go](pkg/authprovider/authx/dynamic.go)
- [pkg/authprovider/authx/dynamic_test.go](pkg/authprovider/authx/dynamic_test.go)
- [pkg/authprovider/file.go](pkg/authprovider/file.go)
- [pkg/authprovider/file_test.go](pkg/authprovider/file_test.go)
- [pkg/authprovider/interface.go](pkg/authprovider/interface.go)
- [pkg/authprovider/multi.go](pkg/authprovider/multi.go)
- [pkg/protocols/common/automaticscan/automaticscan.go](pkg/protocols/common/automaticscan/automaticscan.go)
- [pkg/protocols/common/automaticscan/util.go](pkg/protocols/common/automaticscan/util.go)
- [pkg/templates/types/cluster_mappings.go](pkg/templates/types/cluster_mappings.go)

</details>



## Purpose and Scope

This document describes Nuclei's authentication and secrets management system, which enables templates to access credentials and perform dynamic authentication. The system supports both static secrets loaded from files and dynamic authentication via executable templates.

**Key capabilities:**
- Loading credentials from secrets files (YAML/JSON format) via `FileAuthProvider` [pkg/authprovider/file.go:16-21]().
- Dynamic authentication through authentication templates using the `authx` package [pkg/authprovider/authx/dynamic.go:32-43]().
- Thread-safe lazy credential fetching to execute auth templates only when needed [pkg/authprovider/authx/dynamic.go:17-22]().
- Integration with protocol handlers via `ExecutorOptions` [pkg/protocols/common/automaticscan/automaticscan.go:46]().
- Support for complex authentication flows where one template extracts values (e.g., tokens) for use in subsequent requests [internal/runner/lazy_test.go:49-63]().

For details on the underlying interfaces and file loading, see [Auth Provider System](#5.1). For details on dynamic strategies and lazy fetching, see [Dynamic Authentication Strategies](#5.2).

---

## Architecture Overview

The authentication system is initialized within the `Runner` and injected into the `ExecutorOptions` used by all protocol executors.

Title: Authentication System Initialization Flow
```mermaid
graph TB
    subgraph "Configuration Layer"
        CLI["CLI Options<br/>-sf / --secrets-file"]
        TypesOpts["types.Options<br/>pkg/types/types.go"]
        SecretsFiles["Secrets Files<br/>(YAML/JSON)"]
    end
    
    subgraph "Runner Initialization"
        Runner["Runner.New()<br/>internal/runner/runner.go"]
        AuthTmplStore["Auth Template Store<br/>GetAuthTmplStore()"]
        LazyFetch["LazyFetchSecret<br/>GetLazyAuthFetchCallback()"]
    end
    
    subgraph "Auth Provider System"
        AuthProvider["AuthProvider Interface<br/>pkg/authprovider"]
        FileAuthProvider["FileAuthProvider<br/>pkg/authprovider"]
        MultiAuthProvider["MultiAuthProvider<br/>pkg/authprovider"]
    end
    
    subgraph "Executor Integration"
        ExecutorOpts["ExecutorOptions<br/>pkg/protocols/protocols.go"]
        Protocols["Protocol Handlers<br/>HTTP/DNS/Network/Code"]
    end
    
    CLI --> TypesOpts
    SecretsFiles --> TypesOpts
    
    TypesOpts --> Runner
    Runner --> AuthTmplStore
    AuthTmplStore --> LazyFetch
    
    LazyFetch --> AuthProvider
    Runner --> AuthProvider
    
    AuthProvider --> ExecutorOpts
    ExecutorOpts --> Protocols
    
    style AuthProvider fill:#f9f9f9
    style ExecutorOpts fill:#f9f9f9
```
**Sources:** [internal/runner/lazy.go:31-65](), [pkg/authprovider/interface.go:49-59](), [pkg/protocols/common/automaticscan/automaticscan.go:46-54]()

---

## Core Components

### AuthProvider Interface
The `AuthProvider` is the central abstraction for authentication. It manages secrets and provides credentials to templates via `LookupAddr`, `LookupURL`, and `LookupURLX` methods [pkg/authprovider/interface.go:22-38]().

### Secrets Files
Secrets files contain static and dynamic credentials. They are processed by `FileAuthProvider`, which maps secrets to specific domains or regex patterns [pkg/authprovider/file.go:57-90]().

### Dynamic Authentication (authx)
The `authx` package provides logic for dynamic credential retrieval. A `Dynamic` struct defines the template path and variables required to generate a secret [pkg/authprovider/authx/dynamic.go:32-43](). It uses a `fetchState` to ensure that even under high concurrency, the authentication template is executed exactly once [pkg/authprovider/authx/dynamic_test.go:190-226]().

Title: Code Entity Space - Auth System
```mermaid
classDiagram
    class ExecutorOptions {
        +AuthProvider AuthProvider
        +Options *types.Options
    }
    class AuthProvider {
        <<interface>>
        +LookupAddr(addr string) []AuthStrategy
        +PreFetchSecrets() error
        +GetTemplatePaths() []string
    }
    class Dynamic {
        +TemplatePath string
        +Variables []KV
        +Extracted map[string]interface{}
        +Fetch(isFatal bool) error
    }
    class AuthStrategy {
        <<interface>>
        +Apply(req *http.Request)
    }
    class FileAuthProvider {
        +Path string
        +domains map[string][]AuthStrategy
        +compiled map[*regexp.Regexp][]AuthStrategy
    }

    ExecutorOptions --> AuthProvider : uses
    Dynamic --> AuthStrategy : generates
    FileAuthProvider ..|> AuthProvider : implements
    MultiAuthProvider ..|> AuthProvider : implements
```
**Sources:** [pkg/authprovider/interface.go:22-38](), [pkg/authprovider/authx/dynamic.go:32-43](), [pkg/authprovider/file.go:16-21]()

---

## Lazy Fetch Mechanism

Nuclei implements a thread-safe "lazy" fetching strategy for secrets using `sync.Once` inside a `fetchState` struct [pkg/authprovider/authx/dynamic.go:17-22]().

1. **Detection**: An executor identifies a missing required secret for a target during request preparation.
2. **Trigger**: The `AuthProvider` invokes `Fetch()` on a `Dynamic` secret [pkg/authprovider/authx/dynamic.go:214-222]().
3. **Execution**: The `GetLazyAuthFetchCallback` executes the specified auth template using a specialized `loader.Store` [internal/runner/lazy.go:31-65](), [internal/runner/lazy.go:137-140]().
4. **Extraction**: Values are captured from `OperatorsResult.DynamicValues` (picking the longest match) and `OperatorsResult.Extracts` [internal/runner/lazy.go:118-133]().
5. **Injection**: Extracted values are applied to the secret's headers, cookies, or query parameters using a `replacer` [pkg/authprovider/authx/dynamic.go:131-190]().

For details, see [Dynamic Authentication Strategies](#5.2).

---

## Protocol Integration

Authentication is integrated into the protocol execution flow via `ExecutorOptions`. 

| Feature | Implementation |
|----------|------------------|
| **Multi-Provider** | `MultiAuthProvider` wraps multiple sources and returns the first matching strategy [pkg/authprovider/multi.go:13-20](). |
| **Address Lookup** | Normalizes `host:port` (stripping 80/443) to match defined secrets [pkg/authprovider/file.go:128-150](). |
| **Pre-Fetching** | `PreFetchSecrets()` allows resolving all dynamic secrets before starting the main scan [pkg/authprovider/interface.go:37](). |
| **Automatic Scanning** | `automaticscan.Service` uses `ExecutorOptions` to maintain state across target fingerprinting [pkg/protocols/common/automaticscan/automaticscan.go:53-65](). |

**Sources:** [pkg/authprovider/multi.go:13-29](), [pkg/authprovider/file.go:128-150](), [pkg/protocols/common/automaticscan/automaticscan.go:44-65]()

---

## Child Pages

- [Auth Provider System](#5.1) — Detailed documentation of the `AuthProvider` interface, `FileAuthProvider`, `MultiAuthProvider`, and address-based lookup strategies.
- [Dynamic Authentication Strategies](#5.2) — Deep dive into the `authx` package, pre-fetch modes, template-based secret retrieval, and the `LazyFetchSecret` implementation.

**Sources:** [pkg/authprovider/interface.go:1-59](), [pkg/authprovider/authx/dynamic.go:1-222](), [internal/runner/lazy.go:1-151]()

---

