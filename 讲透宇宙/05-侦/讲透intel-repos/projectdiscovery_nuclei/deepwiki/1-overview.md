<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_ES.md](README_ES.md)
- [README_ID.md](README_ID.md)
- [README_JP.md](README_JP.md)
- [README_KR.md](README_KR.md)
- [README_PT-BR.md](README_PT-BR.md)
- [README_TR.md](README_TR.md)
- [cmd/nuclei/main.go](cmd/nuclei/main.go)
- [internal/runner/options.go](internal/runner/options.go)
- [internal/runner/runner.go](internal/runner/runner.go)
- [internal/tests/integration/fuzz_test.go](internal/tests/integration/fuzz_test.go)
- [internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml](internal/tests/integration/testdata/fuzz/fuzz-raw-http-input.yaml)
- [pkg/input/README.md](pkg/input/README.md)
- [pkg/output/output.go](pkg/output/output.go)
- [pkg/types/types.go](pkg/types/types.go)

</details>



Nuclei is a modern, high-performance vulnerability scanner that leverages simple YAML-based templates to design custom vulnerability detection scenarios. It is built to mimic real-world conditions while maintaining a focus on zero false positives and ultra-fast parallel processing.

**Scope**: This page provides a high-level introduction to Nuclei's architecture and purpose. For detailed technical information, refer to the following child pages:
- [Installation and Quick Start](#1.1) — Guide for installing via releases, Docker, or source, and running your first scans.
- [Command-Line Interface](#1.2) — Complete documentation of all CLI flags and configuration categories.

---

## System Architecture

Nuclei follows a modular architecture designed for extensibility across multiple protocols and integration environments. The system is designed around a core `Runner` that coordinates between target input, template loading, and protocol execution.

### High-Level Component Interaction
The following diagram illustrates how the core components coordinate from an entry point (CLI/SDK) down to the protocol execution and output.

**Nuclei Core Architecture**
```mermaid
graph TB
    subgraph "EntryPoints [cmd/nuclei/main.go]"
        CLI["CLI Application<br/>'types.Options'"]
        SDK["Go SDK<br/>'NucleiEngine'"]
    end
    
    subgraph "Orchestration [internal/runner]"
        Runner["'runner.Runner' struct<br/>Main Orchestrator"]
    end
    
    subgraph "TemplateSystem [pkg/catalog/loader]"
        Loader["'loader.Store' struct<br/>Template Management"]
        Parser["'parser.Parser' interface<br/>YAML to Compiled"]
        Catalog["'catalog.Catalog' interface<br/>Disk/Remote Access"]
    end
    
    subgraph "Execution [pkg/protocols]"
        ExecOpts["'protocols.ExecutorOptions' struct<br/>Dependency Container"]
        Executer["'protocols.Executer' interface<br/>Protocol Logic"]
    end

    CLI --> Runner
    SDK --> Runner
    
    Runner --> Loader
    Loader --> Catalog
    Loader --> Parser
    
    Runner --> ExecOpts
    ExecOpts --> Executer
    
    Executer --> Output["'output.Writer' interface<br/>pkg/output/output.go"]
```
**Sources**: [cmd/nuclei/main.go:57-183](), [pkg/catalog/loader/loader.go:78-108](), [pkg/protocols/protocols.go:48-58](), [pkg/protocols/protocols.go:67-152]()

---

## Core Components

### 1. The Runner
The `Runner` is the central orchestrator defined in `internal/runner`. It handles the initialization of the `Options` struct, configures global state (like the `interactsh` client for OAST), and manages the lifecycle of a scan. It bridges the gap between the user's CLI input and the actual engine execution.
**Sources**: [internal/runner/runner.go:82-111](), [internal/runner/runner.go:114-173](), [cmd/nuclei/main.go:177-180]()

### 2. Template System (Loader & Parser)
Nuclei uses a sophisticated template loading pipeline. The `Store` struct manages the collection of templates, utilizing a `metadataIndex` for fast filtering by tags, severity, or protocol without parsing every file on disk. The `Parser` handles YAML validation and compilation into executable units.
**Sources**: [pkg/catalog/loader/loader.go:78-108](), [pkg/catalog/loader/loader.go:174-175](), [DESIGN.md:5-18]()

### 3. Protocol Handlers
Nuclei supports a diverse range of protocols. Each protocol (e.g., `HTTP`, `DNS`, `TCP`, `JavaScript`) implements a standard `Request` and `Executer` interface, allowing the engine to execute checks uniformly.
- **HTTP**: Supports complex request building, raw requests, and fuzzing. [DESIGN.md:85]()
- **DNS**: Handles multiple record types (A, CNAME, TXT, etc.) with recursion control. [DESIGN.md:86]()
- **JavaScript/Code**: Allows for complex logic using the `goja` runtime or external code snippets via `gozero`. [README.md:37]()
- **Headless**: Provides browser automation for DOM-based vulnerability detection. [internal/runner/runner.go:92]()
**Sources**: [README.md:37](), [pkg/protocols/protocols.go:48-58](), [DESIGN.md:44-88]()

### 4. ExecutorOptions (Dependency Injection)
To maintain a clean separation of concerns, Nuclei uses `ExecutorOptions`. This struct acts as a dependency container, passing shared state like the `RateLimiter`, `Output` writer, `Interactsh` client, and `Catalog` to each protocol executor.
**Sources**: [pkg/protocols/protocols.go:67-152](), [DESIGN.md:89-106]()

---

## Purpose and Key Features

Nuclei is designed for security researchers, bug hunters, and system administrators who require a fast and highly customizable tool for:
- **Vulnerability Research**: Quickly turning a PoC into a shareable YAML template.
- **Regression Testing**: Ensuring previously patched vulnerabilities do not reappear. [README.md:36]()
- **Large Scale Scanning**: Utilizing optimized connection pools and parallel processing to scan thousands of targets. [README.md:35]()
- **CI/CD Integration**: Automating security checks within development pipelines. [README.md:36]()

### Feature Matrix
| Feature | Description |
| :--- | :--- |
| **Multi-Protocol** | HTTP, DNS, TCP (Network), SSL, Whois, WebSocket, JavaScript, and Headless. [README.md:37]() |
| **OAST Support** | Integrated `interactsh` for detecting out-of-band interactions. [internal/runner/runner.go:85]() |
| **Fuzzing/DAST** | Advanced parameter fuzzing and dynamic application security testing. [internal/runner/runner.go:109-110]() |
| **Output Formats** | Supports JSON, JSONL, Markdown, and SARIF for integration. [pkg/output/output.go:160-200]() |

**Sources**: [README.md:30-39](), [pkg/output/output.go:159-200](), [pkg/protocols/protocols.go:97-98]()

---

## Next Steps

For more detailed information on getting started or configuring the tool, please see:
- [Installation and Quick Start](#1.1): How to get Nuclei running on your system.
- [Command-Line Interface](#1.2): Detailed breakdown of flags for filtering, output, and performance tuning.

---

