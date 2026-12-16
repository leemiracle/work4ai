<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/alternatives.md](docs/alternatives.md)
- [docs/api/python/host_objects.md](docs/api/python/host_objects.md)
- [docs/host-functions.md](docs/host-functions.md)
- [docs/img/startup-latency.svg](docs/img/startup-latency.svg)
- [docs/index.md](docs/index.md)
- [docs/quickstart/python.md](docs/quickstart/python.md)
- [docs/type-checking.md](docs/type-checking.md)
- [scripts/startup_latency_chart.py](scripts/startup_latency_chart.py)
- [scripts/startup_performance.py](scripts/startup_performance.py)

</details>



This page provides a high-level overview of practical guides for installing and using Monty across language ecosystems (Python, JavaScript, and CLI). Monty executes untrusted Python code in isolated subprocess workers, achieving millisecond-level startup latencies [README.md:20-24]().

For deep technical details on individual ecosystems, refer to the child pages linked below:
- **[Installation](#2.1)** — Installing Monty bindings across ecosystems and building the runtime binary [README.md:32-38]().
- **[Python Quick Start](#2.2)** — Basic usage patterns for `pydantic-monty`, pools, and sessions [docs/quickstart/python.md:35-58]().
- **[JavaScript Quick Start](#2.3)** — Usage patterns for `@pydantic/monty` in Node, browser workers, and WASM [README.md:96]().
- **[CLI Quick Start](#2.4)** — Using the `monty` command-line tool for scripts and REPL execution [docs/quickstart/python.md:33]().

Sources: [README.md:20-38](), [docs/quickstart/python.md:33-58]()

## Ecosystem Architecture Overview

The following diagram illustrates how high-level language bindings bridge natural language execution concepts down to the underlying Rust runtime binary and worker protocols.

Title: "Monty Ecosystem Architecture"
```mermaid
graph TB
    subgraph "Language Ecosystems"
        PyClient["pydantic-monty<br/>(docs/quickstart/python.md)"]
        JsClient["@pydantic/monty<br/>(docs/quickstart/javascript.md)"]
        CliTool["monty CLI<br/>(docs/cli.md)"]
    end
    
    subgraph "Core Communication"
        Proto["monty-proto<br/>(crates/monty-proto)"]
    end
    
    subgraph "Execution Target"
        Runtime["monty-runtime worker<br/>(crates/monty-runtime)"]
    end

    PyClient --> Proto
    JsClient --> Proto
    CliTool --> Proto
    Proto --> Runtime
```
Sources: [README.md:32-38](), [docs/quickstart/python.md:18-24]()

## 2.1. Installation

Monty is distributed across multiple package registries depending on the target language ecosystem. Python users install via PyPI [README.md:11](), JavaScript users via npm [README.md:12](), and Rust developers via crates.io [README.md:13](). Each package coordinates with the underlying runtime binary (`monty-runtime`) to manage isolated worker subprocesses [docs/quickstart/python.md:18-24]().

For complete build prerequisites, environment variables like `MONTY_BIN`, and source compilation instructions, see [Installation](#2.1).

Sources: [README.md:11-13](), [docs/quickstart/python.md:18-31]()

## 2.2. Python Quick Start

The `pydantic-monty` package provides `Monty` and `AsyncMonty` pool managers [docs/quickstart/python.md:35-40](). Checkouts yield isolated REPL sessions supporting eager `inputs`, lazy `external_lookup` for host functions, and resource constraints [docs/quickstart/python.md:46-60]().

Title: "Python Execution Mapping"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        PoolConcept["Worker Pool"]
        SessionConcept["REPL Session"]
        ExecutionConcept["One-Shot Run"]
    end

    subgraph "Python Code Entities"
        MontyClass["Monty() / AsyncMonty()"]
        CheckoutMethod["pool.checkout()"]
        FeedRunMethod["session.feed_run()"]
    end

    PoolConcept --> MontyClass
    SessionConcept --> CheckoutMethod
    ExecutionConcept --> FeedRunMethod
```
Sources: [docs/quickstart/python.md:35-60](), [docs/host-functions.md:11-30]()

For step-by-step examples, advanced asynchronous session usage, and error handling, see [Python Quick Start](#2.2).

Sources: [docs/quickstart/python.md:1-171]()

## 2.3. JavaScript Quick Start

The `@pydantic/monty` package exposes equivalent pool and session primitives for TypeScript and JavaScript applications across Node.js, browser worker threads, and WebAssembly (WASM) targets [README.md:12](). 

For code snippets, asynchronous resource management using `await using`, and target-specific setup guides, see [JavaScript Quick Start](#2.3).

Sources: [README.md:12](), [docs/quickstart/python.md:171]()

## 2.4. CLI Quick Start

The `monty` command-line interface and runtime binary [docs/quickstart/python.md:18-33]() provide direct terminal access to the interpreter for executing files, launching interactive REPL sessions, and running background subprocess workers.

For CLI flags, interactive debugging commands, and configuration options, see [CLI Quick Start](#2.4).

Sources: [docs/quickstart/python.md:18-33]()

---

