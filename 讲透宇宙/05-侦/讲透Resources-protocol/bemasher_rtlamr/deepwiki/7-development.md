<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 7 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.travis.yml](.travis.yml)
- [go.mod](go.mod)

</details>



This document provides an overview of the rtlamr development environment, including the codebase structure, dependencies, and development workflow. It serves as an entry point for developers who want to contribute to or understand the rtlamr project.

For detailed build instructions and dependency management, see [Building and Dependencies](#7.1). For testing procedures and continuous integration, see [Testing and CI](#7.2). For deployment and containerization, see [Docker and Deployment](#7.3).

## Development Environment Overview

rtlamr is a Go project that uses standard Go tooling and follows Go module conventions. The project is structured as a single module with multiple internal packages that implement the protocol parsing and signal processing functionality.

The codebase follows a plugin-based architecture where protocol parsers register themselves during package initialization, allowing for easy extension with new smart meter protocols.

## Module Structure and Dependencies

**Go Module Dependency Graph**

```mermaid
graph TD
    MAIN["github.com/bemasher/rtlamr<br/>Main Module"]
    
    subgraph "External Dependencies"
        RTLTCP["github.com/bemasher/rtltcp<br/>v0.0.0-20151011062038-3aed81c166c5"]
        ERRORS["github.com/pkg/errors<br/>v0.8.1"]
        LOGRUS["github.com/sirupsen/logrus<br/>v1.9.3"]
        XERRORS["golang.org/x/xerrors<br/>v0.0.0-20191011141410-1b5146add898"]
    end
    
    subgraph "Internal Packages"
        PROTOCOL["protocol/<br/>Core Signal Processing"]
        PARSERS["Protocol Parsers"]
        
        subgraph "Parser Implementations"
            SCM["scm/<br/>Standard Consumption"]
            SCMPLUS["scmplus/<br/>Enhanced SCM"]
            IDM["idm/<br/>Interval Data"]
            R900["r900/<br/>Neptune Water"]
            NETIDM["netidm/<br/>NetIDM Protocol"]
            R900BCD["r900bcd/<br/>BCD Format"]
        end
        
        FLAGS["flags.go<br/>CLI Configuration"]
        MAIN_GO["main.go<br/>Application Entry"]
    end
    
    MAIN --> RTLTCP
    MAIN --> ERRORS
    MAIN --> LOGRUS
    MAIN --> XERRORS
    
    MAIN_GO --> PROTOCOL
    MAIN_GO --> FLAGS
    PROTOCOL --> PARSERS
    
    PARSERS --> SCM
    PARSERS --> SCMPLUS
    PARSERS --> IDM
    PARSERS --> R900
    PARSERS --> NETIDM
    PARSERS --> R900BCD
    
    SCM --> ERRORS
    IDM --> ERRORS
    R900 --> ERRORS
```

**Sources:** [go.mod:1-10]()

## Development Workflow and Code Organization

**Parser Registration and Development Flow**

```mermaid
flowchart TD
    subgraph "Development Phase"
        DEV_NEW["Developer Creates<br/>New Parser Package"]
        IMPL_IFACE["Implement protocol.Parser<br/>Interface"]
        ADD_INIT["Add init() Function<br/>with RegisterParser"]
    end
    
    subgraph "Build Phase"
        GO_BUILD["go build<br/>Compiles All Packages"]
        INIT_EXEC["Package init() Functions<br/>Execute During Startup"]
        REG_MAP["protocol.parsers map<br/>Populated with Parsers"]
    end
    
    subgraph "Runtime Phase"
        MAIN_RECV["main.NewReceiver()<br/>Creates Receiver Instance"]
        NEW_PARSER["protocol.NewParser()<br/>Instantiates Requested Parsers"]
        DECODE_LOOP["protocol.Decoder<br/>Runs Parser.Parse() Concurrently"]
    end
    
    subgraph "Code Entities"
        PARSER_IFACE["protocol.Parser Interface<br/>Parse([]byte) []Message"]
        REG_FUNC["protocol.RegisterParser<br/>(name, constructor)"]
        PARSERS_MAP["parsers map[string]NewParserFunc<br/>Global Registry"]
        NEW_PARSER_FUNC["protocol.NewParser<br/>(name string) Parser"]
    end
    
    DEV_NEW --> IMPL_IFACE
    IMPL_IFACE --> ADD_INIT
    ADD_INIT --> GO_BUILD
    
    GO_BUILD --> INIT_EXEC
    INIT_EXEC --> REG_MAP
    REG_MAP --> MAIN_RECV
    
    MAIN_RECV --> NEW_PARSER
    NEW_PARSER --> DECODE_LOOP
    
    ADD_INIT -.-> REG_FUNC
    REG_FUNC -.-> PARSERS_MAP
    NEW_PARSER -.-> NEW_PARSER_FUNC
    IMPL_IFACE -.-> PARSER_IFACE
```

**Sources:** Based on system architecture diagrams showing parser registration flow

## Build Configuration

The project uses Go modules for dependency management and currently targets Go 1.18+ for development. The build process is automated via GitHub Actions and Travis CI across a wide range of Go versions.

| Component | Description | Source File |
|-----------|-------------|-------------|
| Module Definition | `github.com/bemasher/rtlamr` | [go.mod:1]() |
| Go Version | `go 1.18` current requirement | [go.mod:3]() |
| Dependencies | 4 primary external dependencies | [go.mod:5-10]() |
| CI Testing | Matrix testing from Go 1.16 to 1.25 | [.github/workflows/go.yml:16-28]() |
| Legacy CI | Travis CI testing for Go 1.7 to 1.13 | [.travis.yml:4-11]() |

## Key Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `rtltcp` | `3aed81c166c5` | RTL-SDR TCP client for RF data acquisition |
| `errors` | `v0.8.1` | Enhanced error handling with stack traces |
| `logrus` | `v1.9.3` | Structured logging throughout the application |
| `xerrors` | `1b5146add898` | Extended error interfaces and formatting |

**Sources:** [go.mod:6-10]()

For comprehensive information about setting up the development environment, managing dependencies, and building the project, see [Building and Dependencies](#7.1). For details about the testing framework and continuous integration pipeline, see [Testing and CI](#7.2). For Docker-specific development and deployment, see [Docker and Deployment](#7.3).

---

