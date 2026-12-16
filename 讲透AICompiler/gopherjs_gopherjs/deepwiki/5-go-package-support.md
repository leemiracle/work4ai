<!-- source: DeepWiki mcp.deepwiki.com · repo gopherjs/gopherjs · page 5 Go Package Support · fetched 2026-11-17 -->

# Go Package Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/version_check.go](compiler/version_check.go)
- [doc/packages.md](doc/packages.md)

</details>



This page documents the compatibility status of Go standard library packages when used with GopherJS. It provides a comprehensive overview of which packages are fully supported, partially supported, or not supported at all, along with specific limitations where applicable. For information about runtime implementation details, see [Runtime System](#4), and for details about specific core package implementations, see [Core Package Implementations](#5.2).

## Support Status Overview

GopherJS aims to provide support for as much of the Go standard library as possible. However, due to the fundamental differences between Go's runtime environment and JavaScript environments (browsers and Node.js), some packages have limitations or cannot be supported at all.

```mermaid
flowchart TD
    subgraph "Go Standard Library"
        FullSupport["Fully Supported Packages"]
        PartialSupport["Partially Supported Packages"]
        NoSupport["Unsupported Packages"]
    end
    
    subgraph "Environment Constraints"
        Browser["Browser Environment"]
        NodeJS["Node.js Environment"]
        JSAPIs["JavaScript APIs"]
        SecurityModel["Security Sandbox"]
    end
    
    subgraph "GopherJS Implementation"
        Native["Native JavaScript Implementations"]
        Polyfills["Polyfills"]
        Emulation["Emulated Functionality"]
    end
    
    FullSupport --> Native
    PartialSupport --> Emulation
    PartialSupport --> NodeJS
    NoSupport --- SecurityModel
    Emulation --> JSAPIs
    NodeJS --- Polyfills
    Browser --- SecurityModel
```

Sources: [doc/packages.md:1-167]()

## Support Status Categories

GopherJS classifies package support into three categories:

| Status | Symbol | Meaning |
|--------|--------|---------|
| **Fully Supported** | ✅ yes | The package works completely and passes all tests |
| **Partially Supported** | ☑️ partially | The package works with specific limitations documented in comments |
| **Not Supported** | ❌ no | The package cannot be used with GopherJS |

The support status is continuously tested through GitHub Actions CI, which compiles all supported packages and runs their tests against each commit.

Sources: [doc/packages.md:3-5](), [doc/packages.md:7-8]()

## Runtime Environment Considerations

Support for certain packages depends on the JavaScript runtime environment:

```mermaid
graph TD
    subgraph "Runtime Environment"
        Browser["Browser"]
        NodeJS["Node.js"]
    end
    
    subgraph "Environment-Specific Support"
        OS["os package"]
        Syscall["syscall package"]
        Exec["os/exec package"]
        Signal["os/signal package"]
        User["os/user package"]
        Net["net package"]
    end
    
    Browser --> Limited["Limited API Access"]
    NodeJS --> ExtendedAPI["Extended API Access"]
    
    Limited --> PartialNet["net\n(localhost only)"]
    Limited --> HTTPClient["net/http\n(client only)"]
    
    ExtendedAPI --> OS
    ExtendedAPI --> Syscall
    ExtendedAPI --> Exec
    ExtendedAPI --> Signal
    ExtendedAPI --> User
    ExtendedAPI --> FullerNet["net\n(expanded capabilities)"]
    
    style OS fill:#f5f5f5
    style Syscall fill:#f5f5f5
    style Exec fill:#f5f5f5
    style Signal fill:#f5f5f5
    style User fill:#f5f5f5
    style Net fill:#f5f5f5
    style Browser fill:#f5f5f5
    style NodeJS fill:#f5f5f5
    style Limited fill:#f5f5f5
    style ExtendedAPI fill:#f5f5f5
    style PartialNet fill:#f5f5f5
    style HTTPClient fill:#f5f5f5
    style FullerNet fill:#f5f5f5
```

Sources: [doc/packages.md:116-133](), [doc/packages.md:152]()

## Go Version Compatibility

GopherJS is built to work with specific versions of Go. The current version of GopherJS targets Go 1.19.x.

```mermaid
flowchart LR
    subgraph "Version Checking System"
        VC["CheckGoVersion()"]
        GRV["goRootVersion()"]
        GR["GoRelease()"]
    end
    
    subgraph "Inputs"
        GOROOT["GOROOT Path"]
        ENV["GOPHERJS_SKIP_VERSION_CHECK\nEnvironment Variable"]
    end
    
    subgraph "Outputs"
        Compatible["Compatible\n(Continue Compilation)"]
        Incompatible["Incompatible\n(Error Message)"]
    end
    
    GOROOT --> GRV
    GRV --> VC
    ENV -->|"true"| SkipCheck["Skip Check"]
    SkipCheck --> Compatible
    
    VC -->|"Version matches Go 1.19.x"| Compatible
    VC -->|"Version doesn't match"| Incompatible
    
    GOROOT --> GR
    GR -->|"Fallback"| Version["Current Version:\ngo1.19.13"]
```

Sources: [compiler/version_check.go:1-79]()

## Standard Library Support Status

The following table summarizes the support status of major Go standard library packages:

| Package Category | Fully Supported | Partially Supported | Not Supported |
|------------------|-----------------|---------------------|---------------|
| Core Libraries | bytes, errors, fmt, io, strings, time | runtime | unsafe |
| Data Processing | encoding/json, encoding/xml, encoding/csv | - | - |
| Cryptography | crypto, crypto/aes, crypto/sha256 | - | crypto/tls |
| Networking | net/url | net, net/http | - |
| Operating System | path, filepath | os, os/exec, syscall | - |
| Concurrency | context, sync, sync/atomic | - | - |
| Reflection | reflect | - | - |
| Testing | testing/iotest, testing/fstest | testing | - |

For a complete and detailed list of all packages and their support status, refer to the [doc/packages.md]() file in the GopherJS repository.

Sources: [doc/packages.md:7-167]()

## Notable Package Limitations

### Networking (net, net/http)

The `net` package is partially supported, with the following limitations:
- Network is simulated, only localhost connections work
- HTTP client is emulated via Fetch/XMLHttpRequest APIs
- Node.js requires polyfills for some functionality

### Operating System (os, syscall)

OS and syscall packages:
- Only supported in Node.js environment
- Browser security sandbox prevents most system operations

### Runtime

The `runtime` package has limitations:
- `SetMutexProfileFraction`, `SetFinalizer`, and `ReadMemStats` are unsupported
- Profiling packages (`runtime/pprof`, `runtime/trace`) are not supported

### Time

The `time` package supports only UTC and Local time zones.

Sources: [doc/packages.md:116-129](), [doc/packages.md:130-133](), [doc/packages.md:140-146](), [doc/packages.md:162]()

## Unsupported Packages

Some packages cannot be supported due to fundamental platform limitations:

1. **unsafe** - JavaScript has no concept of direct memory manipulation
2. **embed** - Not yet implemented (see [GitHub issue #997](https://github.com/gopherjs/gopherjs/issues/997))
3. **runtime/cgo** - JavaScript cannot call native code directly
4. **plugin** - Dynamic loading not supported in JavaScript
5. **crypto/tls** - Lower-level TLS implementation not supported (browser APIs handle TLS)

Sources: [doc/packages.md:56](), [doc/packages.md:142](), [doc/packages.md:167](), [doc/packages.md:136](), [doc/packages.md:43]()

## Implementation Approaches

GopherJS uses different approaches to implement Go standard library packages in JavaScript:

```mermaid
graph TD
    subgraph "Implementation Strategies"
        Pure["Pure JavaScript\nReimplementation"]
        Native["Native API\nWrapping"]
        Partial["Partial\nImplementation"]
        Polyfill["Polyfill\nEnhancement"]
    end
    
    subgraph "Package Examples"
        Fmt["fmt"]
        Crypto["crypto"]
        NetHTTP["net/http"]
        OS["os"]
        Time["time"]
        Math["math"]
    end
    
    Pure --> Fmt
    Pure --> Math
    Pure --> Crypto
    
    Native --> NetHTTP
    Native --> Time
    
    Partial --> OS
    
    Polyfill -->|"Node.js"| OS
    
    style Pure fill:#f5f5f5
    style Native fill:#f5f5f5
    style Partial fill:#f5f5f5
    style Polyfill fill:#f5f5f5
    style Fmt fill:#f5f5f5
    style Crypto fill:#f5f5f5
    style NetHTTP fill:#f5f5f5
    style OS fill:#f5f5f5
    style Time fill:#f5f5f5
    style Math fill:#f5f5f5
```

Sources: [doc/packages.md:116-167]()

## Continuous Package Support Testing

GopherJS ensures package compatibility through continuous integration testing:

1. Every commit is automatically tested with GitHub Actions CI
2. Supported packages are compiled with GopherJS
3. Package tests are run to validate functionality
4. Test results determine package support status
5. Status is documented in the packages.md file

This continuous testing helps maintain an accurate and up-to-date record of which packages work with GopherJS.

Sources: [doc/packages.md:3-5]()

## Future Package Support

Package support is continuously evolving as GopherJS is updated for newer Go versions. When a new Go version is released:

1. GopherJS needs to be updated to support new language features
2. Standard library changes need to be examined for compatibility
3. New packages may be added to the supported list
4. Package implementation approaches may change based on JavaScript API evolution

The current GopherJS version (1.19.0-beta1) targets Go 1.19.13, so packages and features introduced in later Go versions are not yet supported.

Sources: [compiler/version_check.go:14-18]()

---

