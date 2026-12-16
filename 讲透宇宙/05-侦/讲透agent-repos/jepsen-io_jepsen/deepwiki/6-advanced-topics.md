<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 6 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [antithesis/.gitignore](antithesis/.gitignore)
- [antithesis/CHANGELOG.md](antithesis/CHANGELOG.md)
- [antithesis/LICENSE](antithesis/LICENSE)
- [antithesis/README.md](antithesis/README.md)
- [antithesis/doc/intro.md](antithesis/doc/intro.md)
- [antithesis/project.clj](antithesis/project.clj)
- [antithesis/src/jepsen/antithesis.clj](antithesis/src/jepsen/antithesis.clj)
- [antithesis/src/jepsen/antithesis/Random.java](antithesis/src/jepsen/antithesis/Random.java)
- [antithesis/test/jepsen/antithesis_test.clj](antithesis/test/jepsen/antithesis_test.clj)
- [docker/control/bashrc](docker/control/bashrc)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [jepsen/src/jepsen/cli.clj](jepsen/src/jepsen/cli.clj)
- [jepsen/src/jepsen/os/ubuntu.clj](jepsen/src/jepsen/os/ubuntu.clj)
- [jepsen/src/jepsen/store/FileOffsetOutputStream.java](jepsen/src/jepsen/store/FileOffsetOutputStream.java)
- [jepsen/src/jepsen/store/format.clj](jepsen/src/jepsen/store/format.clj)
- [jepsen/src/jepsen/store/fressian.clj](jepsen/src/jepsen/store/fressian.clj)
- [jepsen/test/jepsen/cli_test.clj](jepsen/test/jepsen/cli_test.clj)
- [jepsen/test/jepsen/store/format_test.clj](jepsen/test/jepsen/store/format_test.clj)

</details>



This document provides an overview of advanced Jepsen features designed for specialized use cases and development workflows. These topics extend beyond the core testing framework to address specific challenges in test data persistence, integration with external platforms, and development environment setup.

The three main advanced topics covered are:

- **Custom Storage Format**: Jepsen's `.jepsen` file format for efficient, incremental test persistence ([Storage Format](#6.1))
- **Antithesis Integration**: Running Jepsen tests within the Antithesis deterministic simulation platform ([Antithesis Integration](#6.2))
- **Docker Development Environment**: Containerized setup for developing and running Jepsen tests ([Docker Development Environment](#6.3))

These features are optional and independent—you can use standard Jepsen testing without any of them. However, they solve real problems: the storage format enables crash recovery and faster analysis, Antithesis integration provides deterministic bug finding, and Docker simplifies the development setup process.

For information about running standard Jepsen tests, see [Core Test Execution](#2).

---

## Storage Format Overview

Jepsen originally serialized tests as single Fressian files, but this approach had limitations: no incremental writes, no lazy loading, and poor recovery from crashes. The custom `.jepsen` file format addresses these issues with a block-based architecture.

### Key Design Goals

| Goal | Solution |
|------|----------|
| Incremental writes | Block-based format with index updates |
| Crash recovery | Checkpoints at `save-0!`, `save-1!`, `save-2!` |
| Lazy history loading | `BigVector` blocks with chunked storage |
| Fast metadata access | `PartialMap` for quick `:valid?` checks |
| Parallel analysis | Chunked history enables concurrent processing |

The format is implemented in [jepsen/src/jepsen/store/format.clj:1-2700]() and uses five block types:

- **Block Index** (type 1): Maps block IDs to file offsets
- **Fressian** (type 2): Serialized data with `BlockRef` pointers
- **PartialMap** (type 3): Split maps for fast field access
- **FressianStream** (type 4): Multiple Fressian values in sequence
- **BigVector** (type 5): Chunked large vectors for history

### File Structure Diagram

```mermaid
graph LR
    Header["File Header<br/>JEPSEN magic<br/>version: 1<br/>index offset"]
    Index["Block Index<br/>root ID<br/>block ID → offset map"]
    Test["Test Block<br/>Fressian<br/>{:name, :history, :results}"]
    History["History Block<br/>BigVector<br/>chunk pointers"]
    Chunk1["History Chunk 1<br/>FressianStream<br/>ops 0-16383"]
    Chunk2["History Chunk 2<br/>FressianStream<br/>ops 16384-32767"]
    Results1["Results PartialMap<br/>{:valid? false}"]
    Results2["Results PartialMap<br/>{:more-data}"]
    
    Header -->|"points to"| Index
    Index -->|"root block"| Test
    Test -->|"BlockRef"| History
    Test -->|"BlockRef"| Results1
    History -->|"chunk 1"| Chunk1
    History -->|"chunk 2"| Chunk2
    Results1 -->|"rest ptr"| Results2
```

**Sources**: [jepsen/src/jepsen/store/format.clj:36-226](), [jepsen/src/jepsen/store/format.clj:267-376]()

### Incremental Write Pattern

The format supports incremental writes through three checkpoint functions:

```mermaid
sequenceDiagram
    participant Test as "Test Execution"
    participant Format as "jepsen.store.format"
    participant File as ".jepsen File"
    
    Note over Test,File: Checkpoint 0: Initial State
    Test->>Format: write-initial-test!
    Format->>File: Write empty history BigVector
    Format->>File: Write test Fressian block
    Format->>File: Write block index (root → test)
    
    Note over Test,File: During Execution: History
    loop Every N operations
        Test->>Format: append-to-big-vector-block!
        Format->>File: Write FressianStream chunk
        Format->>File: Update BigVector block
        Format->>File: Update block index
    end
    
    Note over Test,File: Checkpoint 1: Run Complete
    Test->>Format: write-test-with-history!
    Format->>File: Write updated test block
    Format->>File: Update block index
    
    Note over Test,File: Checkpoint 2: Analysis Complete
    Test->>Format: write-test-with-results!
    Format->>File: Write PartialMap (:valid?)
    Format->>File: Write PartialMap (rest)
    Format->>File: Write final test block
    Format->>File: Update block index
```

**Sources**: [jepsen/src/jepsen/store/format.clj:182-226](), [jepsen/test/jepsen/store/format_test.clj:337-387]()

This checkpoint system ensures that if Jepsen crashes during execution or analysis, the most recent checkpoint can be recovered.

**Sources**: [jepsen/src/jepsen/store/format.clj:1-266](), [jepsen/test/jepsen/store/format_test.clj:1-388]()

---

## Antithesis Integration Overview

Antithesis is a deterministic simulation platform that explores many execution paths of distributed systems. The `jepsen.antithesis` namespace provides integration hooks for running Jepsen tests within Antithesis environments.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| RNG Replacement | Use Antithesis entropy source | `with-rng` macro, `Random.java` |
| Lifecycle Hooks | Signal test phases to Antithesis | `setup-complete!`, `event!` |
| Assertions | Validate properties during execution | `assert-always`, `assert-sometimes` |
| Client Wrapper | Auto-instrument invocations | `client` wrapper |
| Checker Wrapper | Assert validity of results | `checker`, `checker+` |
| Test Wrapper | Disable SSH/OS/DB in simulation | `test` wrapper |

### Integration Architecture

```mermaid
graph TB
    subgraph "Jepsen Test"
        Main["Main Entry Point<br/>(with-rng ...)"]
        TestMap["Test Map<br/>(test test-map)"]
        Client["Client<br/>(client impl)"]
        Checker["Checker<br/>(checker+ c)"]
        Gen["Generator"]
    end
    
    subgraph "Antithesis SDK"
        ARNG["com.antithesis.sdk.Random<br/>getRandom()<br/>randomChoice()"]
        Lifecycle["com.antithesis.sdk.Lifecycle<br/>setupComplete()<br/>sendEvent()"]
        Assert["com.antithesis.sdk.Assert<br/>always()<br/>sometimes()"]
    end
    
    subgraph "Jepsen Antithesis Layer"
        JRandom["jepsen.antithesis.Random<br/>implements RandomGenerator"]
        WrapRNG["with-rng macro<br/>replaces jepsen.random/rng"]
        WrapClient["Client wrapper<br/>calls setup-complete!"]
        WrapChecker["AlwaysChecker<br/>calls assert-always"]
    end
    
    Main --> WrapRNG
    WrapRNG --> JRandom
    JRandom --> ARNG
    
    TestMap -->|"disables :os :db :ssh"| TestMap
    
    Client --> WrapClient
    WrapClient --> Lifecycle
    WrapClient -->|"per-operation"| Assert
    
    Checker --> WrapChecker
    WrapChecker --> Assert
    
    Gen -->|"reads from"| JRandom
```

**Sources**: [antithesis/src/jepsen/antithesis.clj:1-445](), [antithesis/src/jepsen/antithesis/Random.java:1-39]()

### Deterministic Randomness

Antithesis requires deterministic execution, so `jepsen.antithesis/with-rng` replaces Jepsen's standard RNG:

```mermaid
graph LR
    subgraph "Normal Jepsen"
        JRNG["jepsen.random/rng<br/>java.util.Random"]
        JLong["jepsen.random/long<br/>nextLong()"]
        JDouble["jepsen.random/double<br/>nextDouble()"]
    end
    
    subgraph "Antithesis Jepsen"
        ARNG["jepsen.antithesis.Random<br/>Antithesis SDK"]
        AChoice["randomChoice()<br/>for small ranges"]
        ARand["getRandom()<br/>for large ranges"]
    end
    
    JRNG --> JLong
    JRNG --> JDouble
    
    ARNG --> AChoice
    ARNG --> ARand
    
    JLong -.replaces.-> AChoice
    JDouble -.replaces.-> ARand
```

The replacement strategy in [antithesis/src/jepsen/antithesis.clj:123-183]() optimizes for Antithesis by:

- Using `randomChoice()` for small ranges (< 16 options) to hint meaningful choices
- Using `getRandom()` for large ranges to maintain entropy quality
- Converting booleans to choices when probability is near 0% or 100%

**Sources**: [antithesis/src/jepsen/antithesis.clj:122-183](), [antithesis/src/jepsen/antithesis/Random.java:1-39]()

### Assertion Strategy

The integration provides five assertion types, implemented in [antithesis/src/jepsen/antithesis.clj:204-236]():

| Macro | Meaning | Use Case |
|-------|---------|----------|
| `assert-always` | True every time, called at least once | Core invariants |
| `assert-always-or-unreachable` | True every time, optional | Conditional invariants |
| `assert-sometimes` | True at least once | Progress properties |
| `assert-reachable` | Called at least once | Code coverage |
| `assert-unreachable` | Never called | Safety properties |

The `checker+` function in [antithesis/src/jepsen/antithesis.clj:319-383]() recursively wraps all checkers in a tree with `assert-always` calls, automatically instrumenting complex checker compositions.

**Sources**: [antithesis/src/jepsen/antithesis.clj:1-445](), [antithesis/README.md:1-113]()

---

## Docker Development Environment Overview

Jepsen provides a Docker-based development environment that simplifies setup by containerizing the control node and database nodes. This is particularly useful for development and CI/CD workflows.

### Container Architecture

```mermaid
graph TB
    subgraph "Host Machine"
        JepsenRoot["$JEPSEN_ROOT<br/>Git repository"]
    end
    
    subgraph "Docker Network"
        Control["control container<br/>SSH client<br/>Jepsen tests<br/>lein"]
        N1["n1 container<br/>DB node<br/>SSH server"]
        N2["n2 container<br/>DB node<br/>SSH server"]
        N3["n3 container<br/>DB node<br/>SSH server"]
        N4["n4 container<br/>DB node<br/>SSH server"]
        N5["n5 container<br/>DB node<br/>SSH server"]
    end
    
    JepsenRoot -.mount.-> Control
    Control -->|SSH| N1
    Control -->|SSH| N2
    Control -->|SSH| N3
    Control -->|SSH| N4
    Control -->|SSH| N5
```

**Sources**: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:1-18]()

### Usage Pattern

The Docker environment mounts the host's Jepsen repository into the control container at `/jepsen`, allowing live code editing:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Host as "Host Machine"
    participant Control as "control container"
    participant Nodes as "n1-n5 containers"
    
    Dev->>Host: docker-compose up
    Host->>Control: Start with /jepsen mount
    Host->>Nodes: Start DB nodes
    Control->>Control: ssh-agent loads keys
    
    Dev->>Host: Edit code in $JEPSEN_ROOT
    Note over Host,Control: Changes visible immediately
    
    Dev->>Control: docker exec -it control bash
    Control->>Control: cd /jepsen/some-test
    Control->>Control: lein run test --concurrency 10
    Control->>Nodes: SSH to setup/run/teardown
    Nodes-->>Control: Test results
```

**Sources**: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:4-15]()

The control container's `.bashrc` in [docker/control/bashrc:1-18]() automatically:
- Starts SSH agent and loads keys
- Changes to `/jepsen` directory
- Displays usage instructions

This environment is independent of the Antithesis integration—it's purely for development convenience and doesn't affect how tests run.

**Sources**: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:1-18]()

---

## Summary

These advanced topics are independent features that extend Jepsen's capabilities:

- The **custom storage format** ([Storage Format](#6.1)) enables efficient persistence and recovery through its block-based design with incremental checkpointing
- The **Antithesis integration** ([Antithesis Integration](#6.2)) allows running Jepsen tests in deterministic simulation environments through RNG replacement and assertion instrumentation  
- The **Docker environment** ([Docker Development Environment](#6.3)) simplifies development with containerized nodes and live code mounting

Each feature can be adopted independently based on your needs. Most users will start with standard Jepsen testing and adopt these features as requirements emerge.

---

