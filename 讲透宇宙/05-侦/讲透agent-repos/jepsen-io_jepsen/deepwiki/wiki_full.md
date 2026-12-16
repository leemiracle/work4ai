# Page: Introduction to Jepsen

# Introduction to Jepsen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/whats-here.md](doc/whats-here.md)
- [jepsen/project.clj](jepsen/project.clj)
- [jepsen/src/jepsen/client.clj](jepsen/src/jepsen/client.clj)
- [jepsen/src/jepsen/core.clj](jepsen/src/jepsen/core.clj)
- [jepsen/src/jepsen/store.clj](jepsen/src/jepsen/store.clj)
- [jepsen/src/jepsen/tests.clj](jepsen/src/jepsen/tests.clj)
- [jepsen/src/jepsen/util.clj](jepsen/src/jepsen/util.clj)
- [jepsen/src/jepsen/web.clj](jepsen/src/jepsen/web.clj)
- [jepsen/test/jepsen/core_test.clj](jepsen/test/jepsen/core_test.clj)
- [jepsen/test/jepsen/store_test.clj](jepsen/test/jepsen/store_test.clj)
- [jepsen/test/jepsen/util_test.clj](jepsen/test/jepsen/util_test.clj)

</details>



## Purpose and Scope

This document provides a high-level overview of the Jepsen distributed systems testing framework. It explains what Jepsen is, how tests are structured, and the fundamental abstractions used to orchestrate testing, fault injection, and correctness verification. 

For detailed information about specific subsystems, see:
- System architecture and component interactions: [System Architecture](#1.1)
- Installation and first test: [Getting Started](#1.2)
- Test execution details: [Core Test Execution](#2)
- Remote node management: [Remote Execution and System Management](#3)

**Sources:** [README.md:1-47](), [jepsen/project.clj:1-5](), [jepsen/src/jepsen/core.clj:1-14]()

---

## What is Jepsen?

Jepsen is a Clojure library for testing the safety and liveness properties of distributed systems. It orchestrates concurrent operations against a distributed database or coordination service while injecting faults, then analyzes the recorded history of operations to detect consistency violations, data loss, and other anomalies.

A Jepsen test consists of:
- **Setup code** to install and configure the system under test
- **A workload** defining what operations to perform (reads, writes, transactions, etc.)
- **Fault injection** to introduce failures (network partitions, process crashes, clock skew)
- **Correctness analysis** to validate that the observed behavior satisfies claimed guarantees

Tests are written as Clojure programs using the Jepsen library, executed from a control node, and produce detailed reports including operation histories, analysis results, and performance graphs.

**Sources:** [README.md:5-13](), [jepsen/project.clj:2](), [jepsen/src/jepsen/core.clj:1-14]()

---

## High-Level Architecture

### Deployment Model

```mermaid
graph TB
    subgraph ControlNode["Control Node (runs test)"]
        TestProcess["jepsen.core/run!<br/>Test Orchestrator"]
        CLI["jepsen.cli/-main<br/>Command Line"]
        WebUI["jepsen.web/serve!<br/>Web Interface"]
    end
    
    subgraph DBNodes["DB Nodes (n1, n2, n3, n4, n5)"]
        Node1["n1<br/>System Under Test"]
        Node2["n2<br/>System Under Test"]
        Node3["n3<br/>System Under Test"]
        Node4["n4<br/>System Under Test"]
        Node5["n5<br/>System Under Test"]
    end
    
    subgraph Storage["Persistent Storage"]
        StoreDir["store/<test-name>/<timestamp>/<br/>test.jepsen<br/>history.txt<br/>results.edn<br/>jepsen.log"]
    end
    
    CLI --> TestProcess
    WebUI --> StoreDir
    TestProcess --> StoreDir
    
    TestProcess -->|"SSH (jepsen.control)"| Node1
    TestProcess -->|"SSH"| Node2
    TestProcess -->|"SSH"| Node3
    TestProcess -->|"SSH"| Node4
    TestProcess -->|"SSH"| Node5
```

**Architecture: Jepsen Deployment Model**

Jepsen runs on a **control node** (typically your laptop or a dedicated test machine) and connects to multiple **DB nodes** via SSH. The control node executes the test using `jepsen.core/run!`, which sets up the distributed system, runs concurrent operations, injects faults, and analyzes results. All test data is persisted to the `store/` directory.

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Control Node | Orchestrates test execution | [jepsen/src/jepsen/core.clj]() |
| DB Nodes | Run the system under test | Accessed via [jepsen/src/jepsen/control.clj]() |
| Storage | Persists test artifacts | [jepsen/src/jepsen/store.clj]() |
| CLI | Command-line interface | [jepsen/src/jepsen/cli.clj]() |
| Web UI | Browse test results | [jepsen/src/jepsen/web.clj]() |

**Sources:** [README.md:18-36](), [jepsen/src/jepsen/core.clj:1-14](), [jepsen/src/jepsen/store.clj:33-63]()

---

## Core Abstractions

Jepsen is built around five primary protocols that define the lifecycle and behavior of distributed systems testing:

### Test Components Protocol Map

```mermaid
graph LR
    subgraph Protocols["Core Protocols"]
        OSProtocol["jepsen.os/OS<br/>setup!/teardown!"]
        DBProtocol["jepsen.db/DB<br/>setup!/teardown!<br/>kill!/start!"]
        ClientProtocol["jepsen.client/Client<br/>open!/close!<br/>setup!/teardown!<br/>invoke!"]
        NemesisProtocol["jepsen.nemesis/Nemesis<br/>setup!/teardown!<br/>invoke!"]
        CheckerProtocol["jepsen.checker/Checker<br/>check"]
    end
    
    subgraph TestMap["Test Map Structure"]
        TestCore[":os<br/>:db<br/>:client<br/>:nemesis<br/>:generator<br/>:checker<br/>:nodes<br/>:ssh"]
    end
    
    TestCore --> OSProtocol
    TestCore --> DBProtocol
    TestCore --> ClientProtocol
    TestCore --> NemesisProtocol
    TestCore --> CheckerProtocol
```

**Diagram: Core Protocol Structure**

| Protocol | Purpose | Key Methods | File |
|----------|---------|-------------|------|
| `jepsen.os/OS` | Configure operating system | `setup!`, `teardown!` | [jepsen/src/jepsen/os.clj]() |
| `jepsen.db/DB` | Manage database lifecycle | `setup!`, `teardown!`, `kill!`, `start!` | [jepsen/src/jepsen/db.clj]() |
| `jepsen.client/Client` | Execute operations | `open!`, `close!`, `invoke!` | [jepsen/src/jepsen/client.clj:9-31]() |
| `jepsen.nemesis/Nemesis` | Inject faults | `setup!`, `teardown!`, `invoke!` | [jepsen/src/jepsen/nemesis.clj]() |
| `jepsen.checker/Checker` | Validate correctness | `check` | [jepsen/src/jepsen/checker.clj]() |

A test is represented as a Clojure map containing implementations of these protocols along with configuration:

```clojure
{:name      "my-test"
 :nodes     ["n1" "n2" "n3" "n4" "n5"]
 :os        os-implementation
 :db        db-implementation
 :client    client-implementation
 :nemesis   nemesis-implementation
 :generator operation-generator
 :checker   checker-implementation
 :ssh       {:username "root" ...}}
```

**Sources:** [jepsen/src/jepsen/core.clj:334-399](), [jepsen/src/jepsen/client.clj:9-31](), [jepsen/src/jepsen/tests.clj:11-24]()

---

## Test Execution Lifecycle

### Test Phases and Entry Points

```mermaid
sequenceDiagram
    participant User
    participant CoreRun as "jepsen.core/run!"
    participant PrepareTest as "prepare-test"
    participant WithLogging as "with-logging"
    participant WithSessions as "with-sessions"
    participant WithOS as "with-os"
    participant WithDB as "with-db"
    participant RunCase as "run-case!"
    participant Analyze as "analyze!"
    participant Store as "jepsen.store"
    
    User->>CoreRun: Execute test map
    CoreRun->>PrepareTest: Add :start-time, :concurrency, :barrier
    PrepareTest->>WithLogging: start-logging!
    WithLogging->>Store: Open store handle
    Store->>Store: save-0! (initial state)
    Store->>WithSessions: Open SSH sessions
    WithSessions->>WithOS: os/setup! on all nodes
    WithOS->>WithDB: db/setup! on all nodes
    WithDB->>RunCase: Execute generator & clients
    
    Note over RunCase: Workers execute operations<br/>concurrently, build history
    
    RunCase->>Store: save-1! (test + history)
    Store->>Analyze: checker/check-safe
    Analyze->>Store: save-2! (test + results)
    Store->>CoreRun: Return completed test
    CoreRun->>User: {:valid? true/false/unknown ...}
```

**Diagram: Test Execution Sequence**

The test lifecycle progresses through three major phases:

### 1. Preparation Phase

`jepsen.core/prepare-test` adds runtime state to the test map:
- `:start-time` - timestamp for organizing results
- `:concurrency` - number of worker threads (defaults to node count)
- `:barrier` - `CyclicBarrier` for synchronizing setup across nodes

**Sources:** [jepsen/src/jepsen/core.clj:313-331]()

### 2. Setup and Execution Phase

`jepsen.core/run!` orchestrates setup through nested macros:

1. **`with-logging`** - Configures logging to `store/<test>/<time>/jepsen.log`
2. **`with-handle`** - Opens `.jepsen` file handle for incremental writes
3. **`save-0!`** - Writes initial test state
4. **`with-sessions`** - Opens SSH connections to all nodes
5. **`with-os`** - Calls `os/setup!` on each node in parallel
6. **`with-db`** - Calls `db/cycle!` (teardown + setup) on each node
7. **`with-client+nemesis-setup-teardown`** - Opens clients and nemesis
8. **`run-case!`** - Launches worker threads executing operations from generator
9. **`save-1!`** - Writes test with complete operation history

**Sources:** [jepsen/src/jepsen/core.clj:333-424](), [jepsen/src/jepsen/core.clj:93-100](), [jepsen/src/jepsen/core.clj:175-184]()

### 3. Analysis Phase

After execution completes:

1. **`analyze!`** - Invokes `checker/check-safe` on the recorded history
2. **`save-2!`** - Writes final results including `:valid?` determination
3. **`log-results`** - Prints summary to console

**Sources:** [jepsen/src/jepsen/core.clj:226-239](), [jepsen/src/jepsen/core.clj:241-254]()

---

## Operation Flow

### From Generator to History

```mermaid
graph TB
    subgraph GeneratorSystem["Generation"]
        Generator["jepsen.generator<br/>Produces ops"]
        Context["jepsen.generator.context<br/>Tracks time, threads"]
        Interpreter["jepsen.generator.interpreter/run!<br/>Worker pool coordinator"]
    end
    
    subgraph Execution["Execution"]
        ClientWorker["Client Worker Threads<br/>(one per node)"]
        NemesisWorker["Nemesis Worker Thread"]
        ClientImpl["Client/invoke!<br/>Executes against DB"]
        NemesisImpl["Nemesis/invoke!<br/>Injects faults"]
    end
    
    subgraph Recording["Recording"]
        ConjOp["jepsen.core/conj-op!<br/>Appends to history atom"]
        History["History<br/>(atom of operations)"]
        BigVector["jepsen.store.format/BigVector<br/>Chunked, lazy-loaded"]
    end
    
    Generator --> Context
    Context --> Interpreter
    Interpreter --> ClientWorker
    Interpreter --> NemesisWorker
    
    ClientWorker --> ClientImpl
    NemesisWorker --> NemesisImpl
    
    ClientImpl --> ConjOp
    NemesisImpl --> ConjOp
    
    ConjOp --> History
    History --> BigVector
```

**Diagram: Operation Flow from Generation to Storage**

### Operation Structure

Each operation is a map with standard fields:

```clojure
{:type     :invoke  ; or :ok, :fail, :info
 :process  0        ; worker thread ID
 :f        :read    ; operation function
 :value    42       ; operation argument/result
 :time     123456   ; nanoseconds since test start
 :index    789}     ; position in history
```

### Worker Thread Execution

1. `jepsen.generator.interpreter/run!` spawns worker threads (one per `:concurrency`)
2. Each worker repeatedly:
   - Requests an operation from the generator (via `jepsen.generator/op`)
   - Records `:invoke` operation to history via `conj-op!`
   - Passes operation to `client/invoke!` or `nemesis/invoke!`
   - Records completion (`:ok`, `:fail`, or `:info`) to history
3. When generator exhausts, workers terminate
4. History is written to disk as chunked `BigVector` for efficient loading

**Sources:** [jepsen/src/jepsen/core.clj:59-63](), [jepsen/src/jepsen/generator/interpreter.clj](), [jepsen/src/jepsen/util.clj:836-852]()

---

## Result Storage

### File Structure

Tests are stored in `store/<test-name>/<timestamp>/`:

| File | Format | Purpose | Written By |
|------|--------|---------|------------|
| `test.jepsen` | Binary (custom) | Complete test with lazy history | `store/save-0!`, `save-1!`, `save-2!` |
| `history.txt` | Text | Human-readable operation log | `store/write-history!` |
| `history.edn` | EDN | Machine-readable operation log | `store/write-history!` |
| `results.edn` | EDN | Checker output | `store/write-results!` |
| `jepsen.log` | Text | Execution log | `store/start-logging!` |
| `<node>/` | Directory | Per-node log files | `jepsen.core/snarf-logs!` |

### Incremental Persistence

The `.jepsen` format supports incremental writes for crash recovery:

1. **`save-0!`** - Writes initial test state (before execution)
2. **`save-1!`** - Adds complete operation history (after execution)
3. **`save-2!`** - Adds checker results (after analysis)

This allows resuming analysis of a crashed test or re-analyzing with different checkers.

**Sources:** [jepsen/src/jepsen/store.clj:71-91](), [jepsen/src/jepsen/store.clj:426-466](), [jepsen/src/jepsen/store/format.clj]()

---

## Key Dependencies

| Library | Purpose | Version |
|---------|---------|---------|
| `org.clojure/clojure` | Core language | 1.12.3 |
| `elle` | Transactional consistency checker | 0.2.6-SNAPSHOT |
| `knossos` | Linearizability checker | 0.3.13 |
| `com.hierynomus/sshj` | SSH client implementation | 0.40.0 |
| `org.clojure/data.fressian` | Binary serialization | 1.1.0 |
| `gnuplot` | Performance graph rendering | 0.1.3 |

**Sources:** [jepsen/project.clj:6-35]()

---

## Entry Points

### Running Tests

**Command Line:**
```bash
lein run test --nodes n1,n2,n3,n4,n5 --time-limit 300
```

Entry point: `jepsen.cli/-main` in [jepsen/src/jepsen/cli.clj]()

**Programmatic:**
```clojure
(require '[jepsen.core :as jepsen])

(jepsen/run! {:name "my-test"
              :nodes ["n1" "n2" "n3" "n4" "n5"]
              :os os-impl
              :db db-impl
              :client client-impl
              :nemesis nemesis-impl
              :generator generator
              :checker checker})
```

Entry point: `jepsen.core/run!` in [jepsen/src/jepsen/core.clj:333-424]()

### Browsing Results

**Web Interface:**
```bash
lein run serve
```

Entry point: `jepsen.web/serve!` in [jepsen/src/jepsen/web.clj:477-482]()

**REPL:**
```clojure
(require '[jepsen.store :as store])

; Load most recent test
(def test (store/test -1))

; Inspect results
(:valid? (:results test))
(count (:history test))
```

Entry point: `jepsen.store/test` in [jepsen/src/jepsen/store.clj:264-283]()

**Sources:** [README.md:130-147](), [README.md:148-245](), [jepsen/src/jepsen/cli.clj](), [jepsen/src/jepsen/web.clj:1-28]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/whats-here.md](doc/whats-here.md)
- [jepsen/project.clj](jepsen/project.clj)
- [jepsen/src/jepsen/client.clj](jepsen/src/jepsen/client.clj)
- [jepsen/src/jepsen/core.clj](jepsen/src/jepsen/core.clj)
- [jepsen/src/jepsen/store.clj](jepsen/src/jepsen/store.clj)
- [jepsen/src/jepsen/tests.clj](jepsen/src/jepsen/tests.clj)
- [jepsen/src/jepsen/util.clj](jepsen/src/jepsen/util.clj)
- [jepsen/src/jepsen/web.clj](jepsen/src/jepsen/web.clj)
- [jepsen/test/jepsen/core_test.clj](jepsen/test/jepsen/core_test.clj)
- [jepsen/test/jepsen/store_test.clj](jepsen/test/jepsen/store_test.clj)
- [jepsen/test/jepsen/util_test.clj](jepsen/test/jepsen/util_test.clj)

</details>



## Purpose and Scope

This page describes the major components of the Jepsen distributed systems testing framework and how they interact to orchestrate tests. It covers the core architectural layers from user entry points through test execution to result storage.

For information about specific test execution phases and the history recording mechanism, see [Test Lifecycle and History](#2.1). For details on individual component protocols (Client, Generator, Checker, Nemesis), see their respective pages under [Core Test Execution](#2).

---

## Architectural Overview

Jepsen is organized into five major layers that work together to test distributed systems:

```mermaid
graph TB
    subgraph "Layer 1: Entry Points"
        CLI["jepsen.cli<br/>-main, run!"]
        WebUI["jepsen.web<br/>serve!"]
    end
    
    subgraph "Layer 2: Test Orchestration"
        Core["jepsen.core/run!<br/>Test Lifecycle Manager"]
        Store["jepsen.store<br/>Persistence Layer"]
    end
    
    subgraph "Layer 3: Test Components"
        Generator["jepsen.generator<br/>Operation Producer"]
        Client["jepsen.client<br/>Client Protocol"]
        Nemesis["jepsen.nemesis<br/>Fault Injector"]
        Checker["jepsen.checker<br/>Correctness Validator"]
    end
    
    subgraph "Layer 4: Remote Execution"
        Control["jepsen.control<br/>SSH Coordinator"]
        OS["jepsen.os<br/>OS Setup"]
        DB["jepsen.db<br/>DB Lifecycle"]
    end
    
    subgraph "Layer 5: Target System"
        Nodes["Distributed System<br/>n1, n2, n3, n4, n5"]
    end
    
    CLI --> Core
    WebUI --> Store
    Core --> Store
    Core --> Generator
    Core --> Client
    Core --> Nemesis
    Core --> Checker
    Core --> OS
    Core --> DB
    Generator --> Client
    Generator --> Nemesis
    Control --> OS
    Control --> DB
    Control --> Client
    Control --> Nemesis
    OS --> Nodes
    DB --> Nodes
    Client --> Nodes
    Nemesis --> Nodes
```

**Sources:** [jepsen/src/jepsen/core.clj:1-425](), [jepsen/src/jepsen/cli.clj](), [jepsen/src/jepsen/web.clj:1-483](), [README.md:18-36]()

---

## Layer 1: Entry Points

### Command-Line Interface

The primary entry point is `jepsen.cli/-main`, which provides subcommands for running tests:

| Command | Function | Description |
|---------|----------|-------------|
| `test` | `single-test!` | Run a single test configuration |
| `test-all` | `test-all!` | Run multiple test configurations |
| `serve` | Web server | Browse stored test results |

**Sources:** [jepsen/src/jepsen/cli.clj](), [README.md:130-146]()

### Web Interface

`jepsen.web/serve!` provides an HTTP interface for browsing the `store/` directory. It renders test results with color-coded validity indicators and allows downloading test data as zip archives.

**Sources:** [jepsen/src/jepsen/web.clj:477-483]()

---

## Layer 2: Test Orchestration

### The Test Map

The central data structure in Jepsen is the **test map**, which flows through the entire system. Key fields include:

```clojure
{:nodes        ["n1" "n2" "n3" "n4" "n5"]  ; Target nodes
 :name         "test-name"                  ; Test identifier
 :start-time   <DateTime>                   ; Test start timestamp
 :concurrency  5                            ; Worker thread count
 :ssh          {...}                        ; SSH credentials
 :os           <OS>                         ; OS protocol impl
 :db           <DB>                         ; DB protocol impl
 :client       <Client>                     ; Client protocol impl
 :nemesis      <Nemesis>                    ; Nemesis protocol impl
 :generator    <Generator>                  ; Operation generator
 :checker      <Checker>                    ; Correctness checker
 :history      []                           ; Operation history (added during run)
 :results      {...}                        ; Checker results (added at end)
}
```

**Sources:** [jepsen/src/jepsen/core.clj:333-399]()

### Core Test Execution Flow

The `jepsen.core/run!` function orchestrates the entire test lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant run! as "jepsen.core/run!"
    participant Store as "jepsen.store"
    participant Setup as "Setup Phase"
    participant Execute as "run-case!"
    participant Analyze as "analyze!"
    
    User->>run!: Test map
    run!->>run!: prepare-test
    run!->>Store: with-handle
    run!->>Store: save-0!
    
    Note over Setup: with-sessions, with-os, with-db
    run!->>Setup: Open SSH sessions
    Setup->>Setup: os/setup!
    Setup->>Setup: db/cycle! (teardown+setup)
    Setup->>Setup: db/setup-primary!
    
    Note over Execute: with-client+nemesis-setup-teardown
    run!->>Execute: nemesis/setup!, client/open!, client/setup!
    Execute->>Execute: gen.interpreter/run!
    Execute-->>run!: Test with history
    
    run!->>Store: save-1! (test + history)
    run!->>Analyze: checker/check-safe
    run!->>Store: save-2! (test + results)
    run!-->>User: Completed test
```

**Sources:** [jepsen/src/jepsen/core.clj:333-424]()

### Test Orchestration Functions

| Function | Line Range | Purpose |
|----------|-----------|---------|
| `prepare-test` | [jepsen/src/jepsen/core.clj:313-331]() | Ensures test has start-time, concurrency, barrier |
| `with-sessions` | [jepsen/src/jepsen/core.clj:277-297]() | Opens SSH sessions to all nodes |
| `with-os` | [jepsen/src/jepsen/core.clj:93-100]() | Wraps body in OS setup/teardown |
| `with-db` | [jepsen/src/jepsen/core.clj:175-184]() | Wraps body in DB lifecycle + log snarfing |
| `with-client+nemesis-setup-teardown` | [jepsen/src/jepsen/core.clj:186-217]() | Sets up clients and nemesis |
| `run-case!` | [jepsen/src/jepsen/core.clj:219-224]() | Runs generator through interpreter |
| `analyze!` | [jepsen/src/jepsen/core.clj:226-239]() | Runs checker on history |

**Sources:** [jepsen/src/jepsen/core.clj:93-424]()

### Storage System

The `jepsen.store` namespace handles persistence through three incremental save points:

| Function | When Called | What It Saves |
|----------|-------------|---------------|
| `save-0!` | After prepare-test | Initial test configuration |
| `save-1!` | After run-case! | Test + complete history |
| `save-2!` | After analyze! | Test + results |

Files are written to `store/<test-name>/<start-time>/`:
- `test.jepsen` - Binary test data (custom format)
- `history.txt` - Human-readable operation log
- `history.edn` - EDN operation log
- `results.edn` - Checker results
- `jepsen.log` - Test execution logs
- `<node>/` - Per-node log files

**Sources:** [jepsen/src/jepsen/store.clj:426-466](), [jepsen/src/jepsen/core.clj:404-423]()

---

## Layer 3: Test Components

### Component Interaction During Execution

```mermaid
graph TB
    Interpreter["jepsen.generator.interpreter/run!<br/>Worker Pool Manager"]
    
    Generator["Generator<br/>jepsen.generator<br/>update, op"]
    
    Context["Execution Context<br/>gen.context<br/>time, free-threads, workers"]
    
    Client["Client Impl<br/>user-defined<br/>invoke!"]
    
    Nemesis["Nemesis Impl<br/>user-defined<br/>invoke!"]
    
    History["History Atom<br/>conj-op!<br/>Append-only log"]
    
    Interpreter --> Generator
    Generator --> Context
    Context --> Generator
    Generator -.":invoke op".-> Interpreter
    Interpreter --> Client
    Interpreter --> Nemesis
    Client -.":ok/:fail/:info".-> Interpreter
    Nemesis -.":ok/:fail/:info".-> Interpreter
    Interpreter --> History
```

**Sources:** [jepsen/src/jepsen/core.clj:59-63](), [jepsen/src/jepsen/generator/interpreter.clj]()

### Generator System

Generators are pure data structures implementing the `Generator` protocol:

```clojure
(defprotocol Generator
  (update [gen test context event]
    "Updates generator state based on event")
  (op [gen test context]
    "Returns [op gen'] pair or nil"))
```

Common generator constructors:
- `gen/once` - Single operation
- `gen/each-thread` - One op per worker
- `gen/limit` - Limit operation count
- `gen/time-limit` - Limit by wall-clock time
- `gen/phases` - Sequential phases with synchronization
- `gen/clients` - Operations for client workers only
- `gen/nemesis` - Operations for nemesis only

**Sources:** [jepsen/src/jepsen/generator.clj](), [jepsen/src/jepsen/generator/interpreter.clj]()

### Client Protocol

The `jepsen.client/Client` protocol defines five lifecycle methods:

| Method | When Called | Purpose |
|--------|-------------|---------|
| `open!` | Once per node | Open connection to a node |
| `setup!` | Once per test | Initialize test state |
| `invoke!` | Per operation | Execute operation, return completion |
| `teardown!` | Once per test | Clean up test state |
| `close!` | Per crash or completion | Close connection |

Operations flow through clients as maps:
```clojure
;; Invoke operation
{:type :invoke, :process 0, :f :write, :value 42, :time 123456789}

;; Completion operation (returned by invoke!)
{:type :ok,     :process 0, :f :write, :value 42, :time 123456999}
```

**Sources:** [jepsen/src/jepsen/client.clj:9-31](), [jepsen/src/jepsen/core.clj:186-217]()

### Nemesis Protocol

The `jepsen.nemesis/Nemesis` protocol is similar to Client but has only three methods:

| Method | Purpose |
|--------|---------|
| `setup!` | Initialize nemesis state |
| `invoke!` | Execute fault operation |
| `teardown!` | Clean up nemesis state |

Nemesis operations are identified by `:process :nemesis` in the operation map.

**Sources:** [jepsen/src/jepsen/nemesis.clj](), [jepsen/src/jepsen/core.clj:192-202]()

### Checker Protocol

The `jepsen.checker/Checker` protocol analyzes test history:

```clojure
(defprotocol Checker
  (check [checker test history opts]
    "Returns a results map with :valid? key"))
```

Checkers return maps with standardized keys:
- `:valid?` - Boolean or `:unknown`
- `:anomaly-types` - Set of detected anomaly types
- `:errors` - Sequence of error descriptions
- Additional checker-specific analysis

Common checkers:
- `checker/unbridled-optimism` - Always passes
- `checker/linearizable` - Uses Knossos for linearizability
- `checker/compose` - Runs multiple checkers in parallel
- `checker/stats` - Computes success/fail/info rates
- `checker/perf` - Generates performance graphs

**Sources:** [jepsen/src/jepsen/checker.clj](), [jepsen/src/jepsen/core.clj:232-235]()

---

## Layer 4: Remote Execution

### Control System Architecture

```mermaid
graph TB
    subgraph "High-Level API"
        ControlAPI["jepsen.control<br/>exec, upload, download<br/>on-nodes"]
        ControlUtil["jepsen.control.util<br/>install-archive!<br/>daemon management"]
    end
    
    subgraph "Session Management"
        Session["Dynamic Bindings<br/>*host*, *session*, *dir*"]
        Retry["jepsen.control.retry<br/>5 attempts<br/>exponential backoff"]
        Reconnect["jepsen.reconnect<br/>RW Lock<br/>Auto-reconnect"]
    end
    
    subgraph "Remote Protocol"
        Remote["jepsen.control.core/Remote<br/>connect, execute, upload, download"]
        SSHJ["jepsen.control.sshj<br/>default SSH impl"]
        Docker["jepsen.control.docker<br/>docker exec"]
    end
    
    ControlAPI --> Session
    ControlUtil --> ControlAPI
    Session --> Retry
    Retry --> Reconnect
    Reconnect --> Remote
    Remote --> SSHJ
    Remote --> Docker
```

**Sources:** [jepsen/src/jepsen/control.clj](), [jepsen/src/jepsen/control/core.clj](), [jepsen/src/jepsen/control/sshj.clj]()

### Remote Control Functions

| Namespace | Key Functions | Purpose |
|-----------|--------------|---------|
| `jepsen.control` | `exec`, `cd`, `upload`, `download` | Shell command execution |
| `jepsen.control` | `on-nodes`, `on-many` | Run function on multiple nodes |
| `jepsen.control.util` | `install-archive!`, `start-daemon!` | Common operations |
| `jepsen.control.retry` | `wrap-retry` | Auto-retry wrapper |
| `jepsen.reconnect` | `open`, `close!` | Connection lifecycle |

**Sources:** [jepsen/src/jepsen/control.clj](), [jepsen/src/jepsen/control/util.clj](), [jepsen/src/jepsen/control/retry.clj]()

### OS Protocol

The `jepsen.os/OS` protocol prepares nodes for testing:

```clojure
(defprotocol OS
  (setup! [os test node]
    "Install packages, configure system")
  (teardown! [os test node]
    "Clean up OS state"))
```

Common implementation: `jepsen.os.debian/os` for Debian-based systems.

**Sources:** [jepsen/src/jepsen/os.clj](), [jepsen/src/jepsen/os/debian.clj]()

### DB Protocol

The `jepsen.db/DB` protocol manages database lifecycle:

| Method | Purpose |
|--------|---------|
| `setup!` | Install and start database |
| `teardown!` | Stop and uninstall database |

Optional protocols:
- `Kill` - Forceful process termination
- `Pause` - Pause/resume process
- `Primary` - Special setup for primary node
- `LogFiles` - Specify log files to download

The `jepsen.db/cycle!` function performs a complete teardown-then-setup cycle across all nodes.

**Sources:** [jepsen/src/jepsen/db.clj](), [jepsen/src/jepsen/core.clj:175-184]()

---

## Layer 5: Data Flow Summary

### Complete Test Execution Path

```mermaid
flowchart TD
    Start["User invokes test"] --> PrepareTest["prepare-test<br/>Add start-time, concurrency, barrier"]
    PrepareTest --> OpenHandle["store/with-handle<br/>Open .jepsen file handle"]
    OpenHandle --> Save0["store/save-0!<br/>Write initial test config"]
    
    Save0 --> OpenSessions["with-sessions<br/>Open SSH to all nodes"]
    OpenSessions --> SetupOS["with-os<br/>os/setup! on each node"]
    SetupOS --> SetupDB["with-db<br/>db/cycle! (teardown + setup)<br/>db/setup-primary! on n1"]
    
    SetupDB --> SetupClients["with-client+nemesis-setup-teardown<br/>nemesis/setup!<br/>client/open! + client/setup!"]
    SetupClients --> RunCase["run-case!<br/>gen.interpreter/run!"]
    
    RunCase --> WorkerLoop["Worker threads<br/>loop until generator exhausted"]
    WorkerLoop --> GenOp["gen/op produces operation"]
    GenOp --> Invoke["client/invoke! or nemesis/invoke!"]
    Invoke --> Record["conj-op! to history atom"]
    Record --> WorkerLoop
    
    WorkerLoop --> SaveHistory["store/save-1!<br/>Write test + history<br/>Write history.txt, history.edn"]
    SaveHistory --> Analyze["analyze!<br/>checker/check-safe"]
    Analyze --> SaveResults["store/save-2!<br/>Write test + results<br/>Write results.edn"]
    SaveResults --> Teardown["Teardown<br/>client/teardown! + client/close!<br/>nemesis/teardown!<br/>db/teardown!<br/>os/teardown!"]
    Teardown --> Return["Return completed test map"]
```

**Sources:** [jepsen/src/jepsen/core.clj:333-424]()

### Key Data Structures

| Structure | Type | Purpose |
|-----------|------|---------|
| Test Map | `clojure.lang.PersistentHashMap` | Central configuration and results |
| History | `jepsen.history.History` (lazy vector) | Sequence of operations |
| Operation | `jepsen.history.Op` (defrecord) | Single invocation or completion |
| Context | `jepsen.generator.context` | Generator execution state |

**Sources:** [jepsen/src/jepsen/core.clj:333-399](), [jepsen/src/jepsen/history.clj]()

---

## Key Protocols Summary

| Protocol | Namespace | Methods | Implemented By |
|----------|-----------|---------|----------------|
| `Generator` | `jepsen.generator` | `update`, `op` | Generator data structures |
| `Client` | `jepsen.client` | `open!`, `setup!`, `invoke!`, `teardown!`, `close!` | User-defined clients |
| `Nemesis` | `jepsen.nemesis` | `setup!`, `invoke!`, `teardown!` | User-defined nemeses |
| `Checker` | `jepsen.checker` | `check` | Built-in and user checkers |
| `OS` | `jepsen.os` | `setup!`, `teardown!` | OS implementations |
| `DB` | `jepsen.db` | `setup!`, `teardown!` | User DB implementations |
| `Remote` | `jepsen.control.core` | `connect`, `execute`, `upload`, `download` | SSH, Docker, K8s |

**Sources:** [jepsen/src/jepsen/generator.clj](), [jepsen/src/jepsen/client.clj](), [jepsen/src/jepsen/nemesis.clj](), [jepsen/src/jepsen/checker.clj](), [jepsen/src/jepsen/os.clj](), [jepsen/src/jepsen/db.clj](), [jepsen/src/jepsen/control/core.clj]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/whats-here.md](doc/whats-here.md)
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



This page guides you through installing Jepsen, setting up your test environment, and running your first distributed systems test. It covers prerequisites, environment configuration, and basic usage patterns. For architectural details about how Jepsen's components work together, see [System Architecture](#1.1). For command-line interface specifics, see [Command-Line Interface](#5).

---

## Prerequisites

Jepsen requires several tools on the **control node** (the machine that orchestrates tests):

| Component | Purpose | Installation |
|-----------|---------|--------------|
| **JVM** | Runtime for Clojure code | Version 1.8 or higher (OpenJDK recommended) |
| **JNA** | Enables JVM-to-SSH communication | `libjna-java` package on Debian/Ubuntu |
| **Leiningen** | Clojure build tool | Download from [leiningen.org](https://leiningen.org/) |
| **Gnuplot** | Renders performance plots | `gnuplot` package |
| **Graphviz** | Renders transactional anomaly graphs | `graphviz` package |

On Debian-based systems:

```bash
sudo apt install openjdk-17-jdk libjna-java gnuplot graphviz
```

**Note:** Debian's Leiningen packages are outdated; download the `lein` script directly from the web instead.

Sources: [README.md:115-129]()

---

## Environment Setup

Jepsen tests run from a **control node** that manages multiple **DB nodes** via SSH. The control node executes test logic while DB nodes host the distributed system under test.

### Environment Options

```mermaid
graph TB
    Control["Control Node<br/>(orchestrates tests)"]
    
    AWS["AWS Marketplace<br/>Full VMs<br/>Clock skew supported"]
    LXC["LXC Containers<br/>Local machine<br/>No clock skew"]
    Docker["Docker Compose<br/>Single machine<br/>Unsupported"]
    VMs["VMs / Real Hardware<br/>Custom setup<br/>Full features"]
    
    Control --> AWS
    Control --> LXC
    Control --> Docker
    Control --> VMs
    
    AWS --> DBNodes1["DB Nodes<br/>n1, n2, n3, n4, n5"]
    LXC --> DBNodes2["DB Nodes<br/>n1, n2, n3, n4, n5"]
    Docker --> DBNodes3["DB Nodes<br/>n1, n2, n3, n4, n5"]
    VMs --> DBNodes4["DB Nodes<br/>n1, n2, n3, n4, n5"]
```

**Comparison of environment options:**

| Environment | Setup Effort | Clock Skew Testing | Cost | Use Case |
|-------------|--------------|-------------------|------|----------|
| **AWS Marketplace** | Low | Yes (real VMs) | ~$1/hr/node | Production testing, funded projects |
| **LXC** | Medium | No (containers) | Free | Local development, quick iteration |
| **Docker** | Medium | No (containers) | Free | Experimental (frequently breaks) |
| **VMs/Hardware** | High | Yes (if real hardware) | Varies | Custom requirements |

Sources: [README.md:49-107]()

---

## DB Node Requirements

All DB nodes must satisfy these requirements:

### Network and SSH Access

DB nodes need:
- **TCP network connectivity** to the control node
- **SSH server** running
- **Sudo or root access** for the control user

By default, Jepsen expects nodes named `n1`, `n2`, `n3`, `n4`, `n5`. Test the SSH connection manually:

```bash
ssh myuser@n1
```

If this works, Jepsen can reach the node.

### SSH Configuration

Jepsen's CLI provides these SSH-related options:

| Option | Default | Purpose |
|--------|---------|---------|
| `--username USER` | `root` | SSH login username |
| `--password PASS` | `root` | Password for sudo access |
| `--ssh-private-key FILE` | (none) | Path to SSH identity file |
| `--strict-host-key-checking` | `false` | Whether to verify host keys |

These map to the `:ssh` configuration in your test map:

```clojure
{:ssh {:username "root"
       :password "root"
       :strict-host-key-checking false
       :private-key-path "/path/to/key"}}
```

Sources: [README.md:76-95](), [jepsen/src/jepsen/cli.clj:259-277]()

### Node Naming

Default node names are defined in `jepsen.cli/default-nodes`:

```clojure
(def default-nodes ["n1" "n2" "n3" "n4" "n5"])
```

Override these via:
- Multiple `--node` flags: `--node n1 --node n2 --node n3`
- `--nodes` comma-separated list: `--nodes n1,n2,n3`
- `--nodes-file` pointing to a file with one hostname per line

The CLI's `parse-nodes` function merges these options:

Sources: [jepsen/src/jepsen/cli.clj:18](), [jepsen/src/jepsen/cli.clj:205-240]()

### Security Warning

⚠️ **Jepsen tests are destructive.** They may:
- Manipulate system clocks
- Add apt repositories
- Kill processes with `killall -9`
- Corrupt files
- Partition networks

**Never point Jepsen at production systems** unless you fully understand what the test does.

Sources: [README.md:88-91]()

---

## Running Your First Test

### Basic Test Execution

Navigate to a test directory and run:

```bash
cd aerospike
lein test
```

Or use the CLI runner:

```bash
lein run test
```

The test execution flow:

```mermaid
sequenceDiagram
    participant CLI as "jepsen.cli/run!"
    participant Core as "jepsen.core/run!"
    participant SSH as "SSH Sessions"
    participant OS as "jepsen.os"
    participant DB as "jepsen.db"
    participant Gen as "Generator"
    participant Client as "Client"
    participant Check as "Checker"
    
    CLI->>Core: "run! test-map"
    Core->>SSH: "Establish connections"
    Core->>OS: "setup! nodes"
    Core->>DB: "setup! database"
    Core->>Gen: "Generate operations"
    
    loop "Worker threads"
        Gen->>Client: "invoke! operation"
        Client-->>Gen: "Record result"
    end
    
    Core->>DB: "teardown! database"
    Core->>Check: "check history"
    Check-->>CLI: "Return :valid?"
```

### CLI Options

Common options from `test-opt-spec`:

| Option | Default | Purpose |
|--------|---------|---------|
| `--concurrency NUMBER` | `1n` | Worker threads (e.g., `3n` = 3 × node count) |
| `--time-limit SECONDS` | `60` | Test duration excluding setup/teardown |
| `--test-count NUMBER` | `1` | How many times to repeat the test |
| `--leave-db-running` | `false` | Don't tear down DB after test |

Example:

```bash
lein run test --concurrency 5n --time-limit 300
```

This runs 5 workers per node (25 total with 5 nodes) for 300 seconds.

Sources: [jepsen/src/jepsen/cli.clj:99-146](), [jepsen/src/jepsen/cli.clj:425-436]()

---

## Understanding Test Output

### Exit Codes

The `single-test-cmd` function defines these exit codes:

| Code | Meaning |
|------|---------|
| `0` | All tests passed (`:valid? true`) |
| `1` | Some test failed (`:valid? false`) |
| `2` | Indeterminate result (`:valid? :unknown`) |
| `254` | Invalid command-line arguments |
| `255` | Internal Jepsen error |

Sources: [README.md:166-173](), [jepsen/src/jepsen/cli.clj:433-436]()

### Test Results Structure

Tests write results to `store/<test-name>/<date>/`:

```
store/
└── etcd-append/
    └── 20221003T124714.485-0400/
        ├── test.jepsen          # Test map with history and results
        ├── jepsen.log           # Execution log
        ├── latency-raw.png      # Performance graphs
        ├── latency-quantiles.png
        └── timeline.html        # Interactive operation timeline
```

Symlinks point to the latest test for convenience.

Sources: [README.md:32-36]()

### Example Output

A failed test might output:

```clojure
INFO  jepsen.core - Analysis invalid! (ﾉಥ益ಥ）ﾉ ┻━┻

{:valid? false,
 :counter
 {:valid? false,
  :reads
  [[190 193 194]
   [199 200 201]
   [253 255 256]
   ...]}}
```

This indicates the checker found correctness violations (e.g., lost updates, stale reads).

Sources: [README.md:132-146]()

---

## Working with Test Results

### Loading Tests at the REPL

Start a REPL in your test directory:

```bash
lein repl
```

Load a test using `jepsen.store/test`:

```clojure
user=> (require '[jepsen.store :as store])
user=> (def t (store/test -1))  ; -1 = most recent test
```

Index semantics:
- `-1`: Last test run
- `-2`: Second-to-last
- `0`: First test
- `1`: Second test
- Or use the full path string

Example with path:

```clojure
user=> (def t (store/test "/home/aphyr/jepsen.etcd/store/etcd append etcdctl kill/20221003T124714.485-0400"))
```

Sources: [README.md:148-165]()

### Test Map Structure

Loaded tests are Clojure maps with lazy-loaded fields:

```clojure
jepsen.etcd=> (:name t)
"etcd append etcdctl kill"

jepsen.etcd=> (:ops-per-key t)
200

jepsen.etcd=> (count (:history t))  ; Lazy-loads history from disk
52634
```

The test map includes:
- `:name`: Test name
- `:history`: Vector of operations (lazy-loaded)
- `:results`: Checker analysis results (lazy-loaded)
- Test-specific configuration fields

**Note:** Some fields like `:checker`, `:client`, `:db` are not serialized since they contain live code.

Sources: [README.md:167-185]()

### Analyzing Results

Example: Finding an aborted read anomaly:

```clojure
jepsen.etcd=> (def writer (-> t :results :workload :anomalies :G1a first :writer))
jepsen.etcd=> (def reader (-> t :results :workload :anomalies :G1a first :op))

jepsen.etcd=> (:value writer)
[[:r 559 nil] [:r 558 nil] [:append 559 11] [:append 559 12]]

jepsen.etcd=> (:error writer)
[:duplicate-key "rpc error: code = InvalidArgument desc = etcdserver: duplicate key given in txn request"]

jepsen.etcd=> (:value reader)
[[:r 559 [12]] [:r 557 [1]]]
```

Here, a failed append of `[11 12]` to key `559` was observed by a reader as `[12]`—an aborted read anomaly.

Sources: [README.md:187-213]()

### Filtering History

Find all successful transactions affecting a specific key:

```clojure
jepsen.etcd=> (def txns 
                (->> t :history 
                     (filter #(and (= :txn (:f %)) 
                                   (= :ok (:type %))))
                     (map :value)))

jepsen.etcd=> (->> txns 
                   (filter (partial some (comp #{559} second))) 
                   pprint)
```

This filters the history to `:ok` transactions with function `:txn`, then selects those affecting key `559`.

Sources: [README.md:215-241]()

---

## File Format and Storage

### The .jepsen Format

Tests serialize to a custom binary format at `store/<test-name>/<date>/test.jepsen`. The format supports:

- **Incremental writes**: History written during test execution
- **Lazy loading**: Load `:valid?` without deserializing full history
- **Crash recovery**: Checkpoint system survives test failures
- **Parallel access**: Chunked history enables parallel analysis

Structure overview:

```
| "JEPSEN" | version | block-index-offset | block 1 | block 2 | ... | block index |
```

Key block types:

| Type | Purpose | Details |
|------|---------|---------|
| **Index** (type 1) | Maps block IDs to file offsets | Root pointer + block map |
| **Fressian** (type 2) | Serialized Clojure data | Uses Fressian + BlockRefs |
| **PartialMap** (type 3) | Linked list of map chunks | Fast `:valid?` access |
| **FressianStream** (type 4) | Sequential values | History chunks |
| **BigVector** (type 5) | Chunked vectors | Lazy-loaded history |

Sources: [jepsen/src/jepsen/store/format.clj:1-226]()

### Incremental Checkpointing

The `save-0!`, `save-1!`, `save-2!` functions provide crash recovery:

```mermaid
sequenceDiagram
    participant Test as "Test Execution"
    participant Store as "jepsen.store"
    participant File as "test.jepsen"
    
    Test->>Store: "save-0! (initial)"
    Store->>File: "Write test map"
    
    Test->>Test: "Run operations..."
    Test->>Store: "save-1! (with history)"
    Store->>File: "Append history chunks"
    Store->>File: "Update index"
    
    Test->>Test: "Analyze results..."
    Test->>Store: "save-2! (with results)"
    Store->>File: "Append results"
    Store->>File: "Update index"
```

If the test crashes between checkpoints, you can still recover the partial history written so far.

Sources: [jepsen/src/jepsen/store/format.clj:182-208]()

---

## Docker Development Environment

### Setup

The Docker environment includes a control container and DB node containers:

```yaml
# docker-compose.dev.yml
services:
  control:
    volumes:
      - ${JEPSEN_ROOT}:/jepsen  # Mount local repo
```

On startup, the control container:
1. Starts SSH agent
2. Adds SSH keys
3. Changes to `/jepsen` directory

Sources: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:1-17]()

### Running Tests

Inside the control container:

```bash
cd etcd && lein run test --concurrency 10
```

**Limitations:**
- Docker containers lack real clocks (no clock skew testing)
- Platform compatibility issues (breaks frequently on different systems)
- Officially unsupported

For reliable local development, use LXC instead.

Sources: [README.md:97-107](), [docker/control/bashrc:13-14]()

---

## Troubleshooting SSH

### JSCH Authentication Failures

If you see `com.jcraft.jsch.JSchException: Auth fail`:

1. **Verify manual SSH access:**
   ```bash
   ssh -v myuser@n1
   ```
   Check whether it uses password or key-based auth.

2. **For password auth:** Confirm `:username` and `:password` in your test's `:ssh` map.

3. **For key-based auth:**
   ```bash
   ssh-add -l  # Should show your key
   ssh-agent   # Start agent if needed
   ssh-add     # Add key if missing
   ```

4. **Known hosts issues:**
   ```bash
   ssh-keyscan -t rsa n1 >> ~/.ssh/known_hosts
   ssh-keyscan -t rsa n2 >> ~/.ssh/known_hosts
   # ... repeat for all nodes
   ```

Sources: [README.md:247-281]()

### SSHJ Authentication Failures

If you see `net.schmizz.sshj.transport.TransportException: Could not verify 'ssh-ed25519' host key`:

SSHJ only verifies ed25519 keys by default. Add them explicitly:

```bash
ssh-keyscan -t ed25519 n1 >> ~/.ssh/known_hosts
ssh-keyscan -t ed25519 n2 >> ~/.ssh/known_hosts
# ... repeat for all nodes
```

Sources: [README.md:283-294]()

---

## Next Steps

Now that you have Jepsen running, explore:

- **[System Architecture](#1.1)**: Understand how components interact
- **[Core Test Execution](#2)**: Deep dive into `jepsen.core/run!`
- **[Command-Line Interface](#5)**: Full CLI reference
- **[Docker Development Environment](#6.3)**: More Docker details

You can also browse the [Jepsen tutorial](doc/tutorial/index.md) to learn test development, or check the [API documentation](http://jepsen-io.github.io/jepsen/) for reference material.

Sources: [README.md:38-46]()

---

# Page: Core Test Execution

# Core Test Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/project.clj](jepsen/project.clj)
- [jepsen/src/jepsen/client.clj](jepsen/src/jepsen/client.clj)
- [jepsen/src/jepsen/core.clj](jepsen/src/jepsen/core.clj)
- [jepsen/src/jepsen/store.clj](jepsen/src/jepsen/store.clj)
- [jepsen/src/jepsen/tests.clj](jepsen/src/jepsen/tests.clj)
- [jepsen/src/jepsen/util.clj](jepsen/src/jepsen/util.clj)
- [jepsen/src/jepsen/web.clj](jepsen/src/jepsen/web.clj)
- [jepsen/test/jepsen/core_test.clj](jepsen/test/jepsen/core_test.clj)
- [jepsen/test/jepsen/store_test.clj](jepsen/test/jepsen/store_test.clj)
- [jepsen/test/jepsen/util_test.clj](jepsen/test/jepsen/util_test.clj)

</details>



The Core Test Execution system is the central orchestration mechanism in Jepsen, responsible for coordinating the setup of testing environments, running distributed systems tests, injecting faults, collecting results, and analyzing test outcomes. This page explains how Jepsen's core test execution flow works and the key abstractions that enable distributed systems testing.

For information about specific test components like generators, see [Generator System](#2.3), for checkers see [Checker System](#2.1), and for fault injection see [Nemesis System](#2.2).

## Test Anatomy 

A Jepsen test is represented as a Clojure map containing various components that control test execution:

```mermaid
graph TD
    subgraph "Jepsen Test Map"
        nodes["nodes
        (List of node hostnames)"]
        os["os
        (OS setup/teardown)"]
        db["db
        (Database interface)"]
        client["client
        (System client)"]
        generator["generator
        (Operation generator)"]
        nemesis["nemesis
        (Fault injector)"]
        checker["checker
        (Result validator)"]
        barrier["barrier
        (Synchronization primitive)"]
        history["history
        (Operation log)"]
    end

    client --> db
    generator --> client
    nemesis --> db
    history --> checker
```

Sources: [jepsen/src/jepsen/core.clj:322-363]()

The required components in a test map include:

| Component | Purpose |
|-----------|---------|
| `:nodes` | Sequence of node hostnames/IPs to test against |
| `:ssh` | SSH connection configuration |
| `:os` | Operating system setup/teardown implementation |
| `:db` | Database setup/teardown implementation |
| `:client` | Client for interacting with the database |
| `:nemesis` | Fault injection implementation |
| `:generator` | Produces operations for the test |
| `:checker` | Validates the test history |

During test execution, additional fields are added:

| Field | Purpose |
|-------|---------|
| `:start-time` | When the test began |
| `:history` | Operations performed during the test |
| `:results` | Analysis results from the checker |
| `:barrier` | Synchronization primitive for coordinating nodes |
| `:store` | State for reading/writing test data to disk |

Sources: [jepsen/src/jepsen/core.clj:302-320](), [jepsen/src/jepsen/core.clj:322-363]()

## Test Execution Flow

The central function for running tests is `jepsen.core/run!`, which orchestrates the entire testing process:

```mermaid
flowchart TD
    start["Start"] --> prepare["prepare-test
    - Add :start-time
    - Set up :barrier
    - Prepare generator"]
    
    prepare --> logging["with-logging
    - Set up logging
    - Log test start"]
    
    logging --> store["with-handle
    - Open store for results"]
    
    store --> save0["save-0!
    - Initial test serialization
    - Update current symlink"]
    
    save0 --> sessions["with-sessions
    - Set up SSH sessions"]
    
    sessions --> os["with-os
    - Set up OS on all nodes"]
    
    os --> db["with-db
    - Set up database on all nodes
    - Set up primary if needed"]
    
    db --> runCase["run-case!
    - Start clients and nemesis
    - Run generator"]
    
    runCase --> save1["save-1!
    - Write history files
    - Update symlinks"]
    
    save1 --> analyze["analyze!
    - Run checker on history
    - Save results"]
    
    analyze --> teardown["Teardown
    - DB teardown
    - OS teardown
    - Close sessions"]
    
    teardown --> end["End"]
```

Sources: [jepsen/src/jepsen/core.clj:322-413](), [jepsen/src/jepsen/core.clj:287-301]()

### 1. Test Preparation

Before executing a test, Jepsen prepares the test map with `prepare-test`:

1. Adds a `:start-time` timestamp
2. Sets up a `:concurrency` level (defaults to node count)
3. Creates a `:barrier` for synchronization (using `CyclicBarrier`)
4. Wraps the generator in a "forgettable" reference to prevent memory leaks

Sources: [jepsen/src/jepsen/core.clj:302-320]()

### 2. Environment Setup

Setting up the test environment involves several coordinated steps:

```mermaid
flowchart TD
    start["Test Start"] --> sessions["with-sessions
    - Open SSH sessions to nodes"]
    
    sessions --> osSetup["OS Setup
    - Call os/setup! on all nodes"]
    
    osSetup --> dbTeardown["DB Teardown
    - Clean up previous DB state"]
    
    dbTeardown --> dbSetup["DB Setup
    - Call db/setup! on all nodes"]
    
    dbSetup --> primarySetup["Primary Setup
    - Call setup-primary! on primary node"]
    
    primarySetup --> nemesisSetup["Nemesis Setup
    - Prepare fault injection"]
    
    nemesisSetup --> clientSetup["Client Setup
    - Open client on each node
    - Call client/setup!"]
```

Sources: [jepsen/src/jepsen/core.clj:92-105](), [jepsen/src/jepsen/core.clj:164-173](), [jepsen/src/jepsen/core.clj:158-162]()

Key features of environment setup:

- `synchronize`: A function that blocks until all nodes reach the same point, avoiding deadlocks in DB setup
- `with-os`: Wraps setup and teardown of OS configuration
- `with-db`: Wraps DB lifecycle and log collection
- `with-sessions`: Creates SSH sessions to each test node
- `cycle!`: Attempts to set up the database, with retry logic

Sources: [jepsen/src/jepsen/core.clj:43-56](), [jepsen/src/jepsen/core.clj:92-105](), [jepsen/src/jepsen/core.clj:164-173](), [jepsen/src/jepsen/db.clj:158-198]()

### 3. Running Tests

The actual test execution happens in `run-case!` which:

1. Sets up clients and nemesis
2. Runs the generator to produce operations
3. Applies operations to the database through clients
4. Records operations in the test history

```mermaid
sequenceDiagram
    participant Generator
    participant Core as "Jepsen Core"
    participant Client
    participant Nemesis
    participant Database
    participant History
    
    Core->>Generator: Request next operation
    Generator-->>Core: Return operation
    
    alt normal operation
        Core->>Client: invoke!(op)
        Client->>Database: Apply operation
        Database-->>Client: Result
        Client-->>Core: Completed operation
    else nemesis operation
        Core->>Nemesis: invoke!(op)
        Nemesis->>Database: Inject fault
        Database-->>Nemesis: Result
        Nemesis-->>Core: Completed operation
    end
    
    Core->>History: conj-op!(op)
    
    Note over Core: Repeat until generator complete
```

Sources: [jepsen/src/jepsen/core.clj:208-213](), [jepsen/src/jepsen/core.clj:175-206](), [jepsen/src/jepsen/core.clj:58-62]()

The `with-client+nemesis-setup-teardown` macro handles:

1. Setting up the nemesis
2. Creating clients for each node
3. Ensuring proper teardown of clients and nemesis, even during errors

The generator interpreter (referenced through `gen.interpreter/run!`) drives the actual test execution, managing worker threads and operation flow.

Sources: [jepsen/src/jepsen/core.clj:175-206]()

### 4. Results Collection and Analysis

After test execution, Jepsen:

1. Collects logs from the database nodes
2. Runs the checker to validate the history
3. Saves results and updates symlinks

```mermaid
flowchart TD
    runCase["Test Run Complete"] --> logSnarf["snarf-logs!
    - Download DB logs
    - Update symlinks"]
    
    logSnarf --> analyze["analyze!
    - Run checker on history"]
    
    analyze --> save["save-2!
    - Write test.jepsen with results
    - Write results.edn
    - Update symlinks"]
    
    save --> logResults["log-results
    - Display validation status
    - Log checker results"]
```

Sources: [jepsen/src/jepsen/core.clj:101-141](), [jepsen/src/jepsen/core.clj:215-228](), [jepsen/src/jepsen/core.clj:230-243](), [jepsen/src/jepsen/store.clj:456-466](), [jepsen/src/jepsen/store.clj:369-374]()

## Key Components and Protocols

The core execution system relies on several protocols and interfaces:

### DB Protocol

The `DB` protocol defines how Jepsen interacts with the system under test:

```mermaid
classDiagram
    class DB {
        +setup!(db, test, node)
        +teardown!(db, test, node)
    }
    
    class Kill {
        +kill!(db, test, node)
        +start!(db, test, node)
    }
    
    class Pause {
        +pause!(db, test, node)
        +resume!(db, test, node)
    }
    
    class Primary {
        +primaries(db, test)
        +setup-primary!(db, test, node)
    }
    
    class LogFiles {
        +log-files(db, test, node)
    }
    
    DB <|-- Kill
    DB <|-- Pause
    DB <|-- Primary
    DB <|-- LogFiles
```

Sources: [jepsen/src/jepsen/db.clj:12-14](), [jepsen/src/jepsen/db.clj:16-19](), [jepsen/src/jepsen/db.clj:30-33](), [jepsen/src/jepsen/db.clj:35-42](), [jepsen/src/jepsen/db.clj:44-48]()

### Client Protocol

The `Client` protocol defines how Jepsen interacts with the database:

```mermaid
classDiagram
    class Client {
        +open!(client, test, node)
        +close!(client, test)
        +setup!(client, test)
        +invoke!(client, test, operation)
        +teardown!(client, test)
    }
    
    class Reusable {
        +reusable?(client, test)
    }
    
    Client <|-- Reusable
```

Sources: [jepsen/src/jepsen/client.clj:9-31](), [jepsen/src/jepsen/client.clj:33-38]()

### Storage System

Jepsen's store system persists test results in multiple phases:

```mermaid
flowchart TD
    prepare["prepare-test"] --> save0["save-0!
    - Initial metadata
    - Update current symlink"]
    
    save0 --> test["Test execution"]
    
    test --> save1["save-1!
    - Write test.jepsen with history
    - Write history files
    - Update symlinks"]
    
    save1 --> analyze["analyze!
    - Run checker"]
    
    analyze --> save2["save-2!
    - Write test.jepsen with results
    - Write results.edn
    - Update symlinks"]
```

Sources: [jepsen/src/jepsen/store.clj:426-434](), [jepsen/src/jepsen/store.clj:436-449](), [jepsen/src/jepsen/store.clj:451-466]()

## Error Handling and Recovery

Jepsen includes several mechanisms for error handling and recovery:

1. Database setup retries (`cycle-tries` attempts)
2. Worker recovery when clients crash
3. Operation timeouts
4. Log capturing during crashes

```mermaid
flowchart TD
    setup["DB Setup"] -- "Error" --> retry["Retry up to cycle-tries times"]
    retry -- "Success" --> continue["Continue test"]
    retry -- "Still failing" --> abort["Abort test"]
    
    worker["Worker thread"] -- "Client crash" --> recover["Create new client"]
    recover --> resume["Resume operations"]
    
    test["Test execution"] -- "Crash" --> capture["Capture logs"]
    test -- "JVM shutdown" --> hook["Run shutdown hook"]
    hook --> capture
```

Sources: [jepsen/src/jepsen/db.clj:158-198](), [jepsen/src/jepsen/core.clj:142-162]()

## Synchronization Primitives

Jepsen uses several synchronization mechanisms:

1. `CyclicBarrier` for coordinating nodes during setup
2. `synchronize` function with timeouts to prevent deadlocks
3. Shutdown hooks for clean resource release

Sources: [jepsen/src/jepsen/core.clj:43-56](), [jepsen/src/jepsen/core.clj:147-162]()

## Test Lifecycle Phases

The full lifecycle of a Jepsen test can be summarized as:

1. **Initialization**
   - Parse command line arguments
   - Prepare test configuration
   - Set up logging

2. **Environment Setup**
   - Create SSH sessions to nodes
   - Configure operating systems
   - Set up database instances
   - Configure primary/leader nodes

3. **Test Execution**
   - Set up clients and nemesis
   - Generate and apply operations
   - Record operation history
   - Inject faults via nemesis

4. **Cleanup**
   - Collect logs and artifacts
   - Tear down database and OS
   - Close SSH sessions

5. **Analysis**
   - Run checker against history
   - Determine test validity
   - Save results to disk

Sources: [jepsen/src/jepsen/core.clj:322-413]()

## Using the Core Test System

To create and run a test, you need to:

1. Define a test map with all required components
2. Call `jepsen.core/run!` with your test map

The minimal components required are shown in the `noop-test` template:

Sources: [jepsen/src/jepsen/tests.clj:11-24]()

Complete examples of real-world tests can be found in the database-specific test suites like [Dgraph Tests](#4.1), [TiDB Tests](#4.2), and others.

---

# Page: Test Lifecycle and History

# Test Lifecycle and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/project.clj](jepsen/project.clj)
- [jepsen/src/jepsen/cli.clj](jepsen/src/jepsen/cli.clj)
- [jepsen/src/jepsen/client.clj](jepsen/src/jepsen/client.clj)
- [jepsen/src/jepsen/core.clj](jepsen/src/jepsen/core.clj)
- [jepsen/src/jepsen/store.clj](jepsen/src/jepsen/store.clj)
- [jepsen/src/jepsen/store/FileOffsetOutputStream.java](jepsen/src/jepsen/store/FileOffsetOutputStream.java)
- [jepsen/src/jepsen/store/format.clj](jepsen/src/jepsen/store/format.clj)
- [jepsen/src/jepsen/store/fressian.clj](jepsen/src/jepsen/store/fressian.clj)
- [jepsen/src/jepsen/tests.clj](jepsen/src/jepsen/tests.clj)
- [jepsen/src/jepsen/util.clj](jepsen/src/jepsen/util.clj)
- [jepsen/src/jepsen/web.clj](jepsen/src/jepsen/web.clj)
- [jepsen/test/jepsen/cli_test.clj](jepsen/test/jepsen/cli_test.clj)
- [jepsen/test/jepsen/core_test.clj](jepsen/test/jepsen/core_test.clj)
- [jepsen/test/jepsen/store/format_test.clj](jepsen/test/jepsen/store/format_test.clj)
- [jepsen/test/jepsen/store_test.clj](jepsen/test/jepsen/store_test.clj)
- [jepsen/test/jepsen/util_test.clj](jepsen/test/jepsen/util_test.clj)

</details>



This page explains the lifecycle of a Jepsen test execution and the history recording system. It covers the phases a test progresses through from initialization to completion, how operations are recorded in the history, and the incremental checkpointing mechanism that enables crash recovery.

For details on the individual test components that execute during these phases, see [Client Protocol](#2.2), [Generator System](#2.3), [Checker System](#2.4), and [Nemesis System](#2.5). For the storage format used by the checkpointing system, see [Storage Format](#6.1).

---

## Test Lifecycle Overview

A Jepsen test progresses through four distinct phases, each with specific responsibilities and state transitions. The `jepsen.core/run!` function orchestrates this entire lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Preparation
    Preparation --> Setup
    Setup --> Execution
    Execution --> Analysis
    Analysis --> [*]
    
    Preparation: prepare-test<br/>Add start-time, concurrency, barrier<br/>Initialize store handle
    Setup: with-sessions<br/>with-os<br/>with-db<br/>Setup clients & nemesis
    Execution: run-case!<br/>Generator produces ops<br/>Workers execute ops<br/>Record to history
    Analysis: analyze!<br/>Invoke checkers<br/>Compute results
```

**Sources:** [jepsen/src/jepsen/core.clj:333-424](), [jepsen/src/jepsen/core.clj:313-331]()

### Phase 1: Preparation

The `prepare-test` function initializes essential test fields before execution begins. This phase always succeeds and is idempotent.

| Field | Purpose |
|-------|---------|
| `:start-time` | Timestamp when test begins (via `util/local-time`) |
| `:concurrency` | Number of worker threads (defaults to node count) |
| `:barrier` | `CyclicBarrier` for synchronizing DB setup across nodes |
| `:generator` | Wrapped in `forgettable` reference to avoid retaining head |
| `:store :handle` | File handle for reading/writing test data |

The barrier is particularly important: it allows `synchronize` calls during DB setup to ensure all nodes complete each phase together before proceeding.

**Sources:** [jepsen/src/jepsen/core.clj:313-331](), [jepsen/src/jepsen/core.clj:44-57]()

### Phase 2: Setup

The setup phase establishes the test environment: SSH sessions, operating system configuration, database initialization, and client/nemesis preparation.

```mermaid
graph TB
    Start["start-logging!<br/>Begin test logging"]
    Sessions["with-sessions<br/>Open SSH to all nodes"]
    OS["with-os<br/>os/setup! on each node"]
    DB["with-db<br/>db/cycle! (teardown + setup)<br/>db/setup-primary! on first node"]
    ClientNem["with-client+nemesis-setup-teardown<br/>Setup clients (parallel)<br/>Setup nemesis"]
    Save0["save-0!<br/>Write initial test state"]
    
    Start --> Sessions
    Sessions --> Save0
    Save0 --> OS
    OS --> DB
    DB --> ClientNem
    
    style Save0 fill:#f9f9f9
```

The `with-sessions` macro establishes SSH connections to all nodes, storing them in `:sessions` map keyed by node name. These sessions persist for the test duration.

The `with-os` and `with-db` macros call `control/on-nodes` to execute setup operations in parallel across nodes. The `db/cycle!` function performs a full database restart: teardown first (cleaning any previous state), then setup.

Client and nemesis setup occurs in parallel. Each client is opened with `client/open!` for its specific node, then `client/setup!` prepares it for operations. The nemesis is set up once via `nemesis/setup!`.

**Sources:** [jepsen/src/jepsen/core.clj:277-297](), [jepsen/src/jepsen/core.clj:93-100](), [jepsen/src/jepsen/core.clj:175-184](), [jepsen/src/jepsen/core.clj:186-217]()

### Phase 3: Execution

The execution phase runs the test workload. A generator produces operations, worker threads execute them via clients or the nemesis, and all invocations and completions are recorded to the history.

```mermaid
sequenceDiagram
    participant Gen as Generator
    participant Worker as Worker Thread
    participant Client as Client/Nemesis
    participant History as History Atom
    
    loop Until generator exhausted
        Worker->>Gen: Request operation
        Gen-->>Worker: Operation {:type :invoke}
        Worker->>History: conj! invoke op
        Worker->>Client: invoke! test op
        Client-->>Worker: Completion {:type :ok/:fail/:info}
        Worker->>History: conj! completion op
    end
    
    Note over Worker,History: save-1! writes history to disk
```

The `run-case!` function delegates to `gen.interpreter/run!`, which manages a pool of worker threads (one per `:concurrency`). Each worker:

1. Requests an operation from the generator
2. Records the invocation (`:type :invoke`) to history via `conj-op!`
3. Calls `client/invoke!` or `nemesis/invoke!` to execute it
4. Records the completion (`:type :ok`, `:fail`, or `:info`) to history

Time is tracked in nanoseconds relative to the start of execution via `with-relative-time`, which binds `*relative-time-origin*`. Operations use `relative-time-nanos` for their `:time` field.

**Sources:** [jepsen/src/jepsen/core.clj:219-224](), [jepsen/src/jepsen/core.clj:59-63](), [jepsen/src/jepsen/util.clj:463-473]()

### Phase 4: Analysis

After execution completes, the `analyze!` function invokes checkers to validate the recorded history and produce results.

```mermaid
graph LR
    Test["Test with<br/>:history"]
    CheckerCall["checker/check-safe<br/>(:checker test)"]
    Results["Test with<br/>:results {:valid? ...}"]
    Save2["save-2!<br/>Write results"]
    
    Test --> CheckerCall
    CheckerCall --> Results
    Results --> Save2
```

The checker receives the entire test map and history, analyzes it for correctness violations, and returns a results map. The `:valid?` field indicates test outcome:

| Value | Meaning |
|-------|---------|
| `true` | No violations found |
| `false` | Correctness violations detected |
| `:unknown` | Errors during analysis, but no definitive violations |

The `check-safe` wrapper catches exceptions during checker execution and marks results as `:unknown` with error details.

**Sources:** [jepsen/src/jepsen/core.clj:226-239](), [jepsen/src/jepsen/core.clj:241-254]()

---

## History: The Operation Log

The history is the central data structure recording all operations performed during a test. It is an append-only log of operation maps, stored in the `:history` atom.

### Operation Structure

Each operation is represented by a map conforming to the `jepsen.history.Op` record:

```clojure
{:index    ; Sequential operation number (assigned by history)
 :time     ; Nanoseconds since test execution start
 :type     ; :invoke, :ok, :fail, or :info
 :process  ; Worker thread ID or :nemesis
 :f        ; Operation function (e.g., :read, :write, :cas)
 :value    ; Operation argument and/or return value
 }
```

The `:type` field distinguishes operation lifecycle stages:

- `:invoke` - Operation begins execution
- `:ok` - Operation completed successfully
- `:fail` - Operation failed (definite failure)
- `:info` - Operation result unknown (crashed, timeout, etc.)

**Sources:** [jepsen/src/jepsen/util.clj:300-308]()

### History Recording Flow

Operations are recorded through the `conj-op!` function, which atomically appends to the `:history` atom:

```mermaid
graph TB
    GenOp["Generator produces<br/>{:type :invoke, :f :write, :value 42}"]
    Invoke["Worker calls conj-op!<br/>Adds :time, :process, :index"]
    InvokeHistory["History: [... {:type :invoke, :process 3, :time 1234, ...}]"]
    ClientExec["client/invoke! executes operation"]
    Complete["Worker calls conj-op!<br/>Records completion"]
    CompleteHistory["History: [... invoke-op completion-op]"]
    
    GenOp --> Invoke
    Invoke --> InvokeHistory
    InvokeHistory --> ClientExec
    ClientExec --> Complete
    Complete --> CompleteHistory
```

The history atom uses a specialized data structure (`jepsen.history/History`) that provides:

- **Efficient appends**: O(1) conj operations via chunked vector
- **Lazy loading**: History chunks loaded on-demand from disk
- **Parallel access**: Reducers and `fold` support for parallel analysis
- **Pairing index**: Fast lookup of completions for invocations

**Sources:** [jepsen/src/jepsen/core.clj:59-63]()

### History Size and Checkpointing

Histories can grow very large (millions of operations). To handle this:

1. **Chunked storage**: History written in chunks to disk via `BigVector` blocks
2. **Incremental writes**: Operations flushed periodically during execution
3. **Lazy deserialization**: Chunks loaded only when accessed
4. **Parallel reduction**: Checkers can process chunks in parallel via `fold`

The `save-1!` function writes the complete history to disk at the end of execution, enabling crash recovery and post-test analysis.

**Sources:** [jepsen/src/jepsen/store/format.clj:144-174]()

---

## Incremental Checkpointing

Jepsen uses a three-stage checkpointing system to enable crash recovery and incremental persistence. Each checkpoint writes progressively more test state to disk.

### Checkpoint Timeline

```mermaid
graph LR
    PrepTest["prepare-test<br/>Set start-time,<br/>open store handle"]
    Save0["save-0!<br/>Initial test state<br/>(no history)"]
    RunCase["run-case!<br/>Execute workload<br/>(periodic flushes)"]
    Save1["save-1!<br/>Test + full history"]
    Analyze["analyze!<br/>Run checkers"]
    Save2["save-2!<br/>Test + history<br/>+ results"]
    
    PrepTest --> Save0
    Save0 --> RunCase
    RunCase --> Save1
    Save1 --> Analyze
    Analyze --> Save2
    
    style Save0 fill:#f9f9f9
    style Save1 fill:#f9f9f9
    style Save2 fill:#f9f9f9
```

**Sources:** [jepsen/src/jepsen/core.clj:400-424]()

### save-0!: Initial State

Called before test execution begins, `save-0!` writes the initial test configuration to disk:

```clojure
(defn save-0!
  "Writes a test at the start of a test run. Updates symlinks. Returns a new
  version of test which should be used for subsequent writes."
  [test]
  (let [stest  (serializable-test test)
        stest' (store.format/write-initial-test! (:handle (:store test))
                                                 stest)]
    (update-current-symlink! test)
    (vary-meta test merge (meta stest'))))
```

This checkpoint includes:
- Test name and start time
- Configuration (nodes, concurrency, SSH options)
- Empty history placeholder
- No results

The `serializable-test` helper strips non-serializable fields like `:db`, `:client`, `:nemesis`, `:generator`, and `:barrier` before writing.

**Purpose**: Establishes test directory structure and allows recovery of test parameters if execution crashes before completion.

**Sources:** [jepsen/src/jepsen/store.clj:426-434](), [jepsen/src/jepsen/store.clj:103-106]()

### save-1!: Test + History

Called after workload execution completes, `save-1!` writes the full history to disk:

```clojure
(defn save-1!
  "Phase 1: after completing the history, writes test.jepsen and history files
  to disk and updates latest symlinks. Returns test with metadata which should
  be preserved for calls to save-2!"
  [test]
  (let [stest   (serializable-test test)
        jepsen  (future (util/with-thread-name "jepsen format"
                          (store.format/write-test-with-history!
                            (:handle (:store test)) stest)))
        history (future (util/with-thread-name "jepsen history"
                          (write-history! stest)))]
    @jepsen @history
    (update-symlinks! test)
    ; We want to merge the jepsen writer's metadata back into the original test.
    (vary-meta test merge (meta @jepsen))))
```

This checkpoint includes:
- All test configuration
- Complete operation history
- Human-readable history files (`history.txt`, `history.edn`)

The history is written in two parallel tasks:
1. Binary format to `test.jepsen` (efficient, lazy-loadable)
2. Text formats for debugging and manual inspection

**Purpose**: Preserves test execution results before potentially slow/failing analysis phase. Enables post-mortem analysis even if checkers crash.

**Sources:** [jepsen/src/jepsen/store.clj:436-450](), [jepsen/src/jepsen/store.clj:375-386]()

### save-2!: Test + Results

Called after analysis completes, `save-2!` writes the checker results:

```clojure
(defn save-2!
  "Phase 2: after computing results, we update the .jepsen file and write
  results as EDN. Returns test with metadata that should be preserved for
  future save calls."
  [test]
  (let [stest   (serializable-test test)
        jepsen  (future (util/with-thread-name "jepsen format"
                          (store.format/write-test-with-results!
                            (:handle (:store test)) stest)))
        results (future (util/with-thread-name "jepsen results"
                          (write-results! stest)))]
    @jepsen @results
    (update-symlinks! test)
    ; Return the Jepsen writer's results; it's got metadata.
    (vary-meta test merge (meta @jepsen))))
```

This checkpoint adds:
- Checker results (`:valid?`, analysis details)
- Results as human-readable `results.edn`
- Updated symlinks (latest, current)

**Purpose**: Completes the test record with analysis outcomes. The `:valid?` field can be quickly accessed without deserializing the entire history.

**Sources:** [jepsen/src/jepsen/store.clj:452-466](), [jepsen/src/jepsen/store.clj:369-373]()

### Crash Recovery Mechanism

The checkpoint system enables recovery at each stage:

| Crash Point | Recovery State | Lost Data |
|-------------|----------------|-----------|
| Before `save-0!` | No test record | Everything |
| After `save-0!` | Test parameters | Execution results |
| During execution | Partial history | Recent operations |
| After `save-1!` | Complete history | Analysis results |
| After `save-2!` | Complete test | Nothing |

The `.jepsen` file format supports incremental writes during execution. The `big-vector-block-writer!` streams history chunks to disk as operations complete:

```mermaid
graph TB
    Op1["Operations 1-16384<br/>written to chunk 1"]
    Flush1["Flush chunk 1<br/>Update BigVector index"]
    Op2["Operations 16385-32768<br/>written to chunk 2"]
    Flush2["Flush chunk 2<br/>Update BigVector index"]
    More["..."]
    
    Op1 --> Flush1
    Flush1 --> Op2
    Op2 --> Flush2
    Flush2 --> More
```

Each flush updates the file's block index, making that chunk recoverable even if the process crashes. This means tests can recover most of their history even if interrupted mid-execution.

**Sources:** [jepsen/src/jepsen/store/format.clj:182-207](), [jepsen/src/jepsen/store/format.clj:372-376]()

### Storage Location and Symlinks

Tests are stored in `store/<test-name>/<start-time>/` directories. Symlinks provide quick access:

| Symlink | Target |
|---------|--------|
| `store/current` | Currently running test |
| `store/latest` | Most recently completed test |
| `store/<test-name>/latest` | Most recent test for this name |

Symlinks are updated by `update-symlinks!` at checkpoints 1 and 2, and `update-current-symlink!` at checkpoint 0.

**Sources:** [jepsen/src/jepsen/store.clj:331-357]()

---

# Page: Client Protocol

# Client Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/project.clj](jepsen/project.clj)
- [jepsen/src/jepsen/client.clj](jepsen/src/jepsen/client.clj)
- [jepsen/src/jepsen/core.clj](jepsen/src/jepsen/core.clj)
- [jepsen/src/jepsen/store.clj](jepsen/src/jepsen/store.clj)
- [jepsen/src/jepsen/tests.clj](jepsen/src/jepsen/tests.clj)
- [jepsen/src/jepsen/util.clj](jepsen/src/jepsen/util.clj)
- [jepsen/src/jepsen/web.clj](jepsen/src/jepsen/web.clj)
- [jepsen/test/jepsen/core_test.clj](jepsen/test/jepsen/core_test.clj)
- [jepsen/test/jepsen/store_test.clj](jepsen/test/jepsen/store_test.clj)
- [jepsen/test/jepsen/util_test.clj](jepsen/test/jepsen/util_test.clj)

</details>



This page documents the `jepsen.client/Client` protocol, which defines how clients execute operations against a distributed system under test. For information about the overall test lifecycle and how clients fit into test execution, see [Test Lifecycle and History](#2.1). For database setup and teardown, see [Database Management](#3.2).

## Overview

The Client protocol is the interface between Jepsen's test orchestration and the distributed system being tested. Each client implementation knows how to connect to a specific database node, execute operations (reads, writes, transactions, etc.), and translate those operations into the concrete API calls required by that system.

During test execution, Jepsen creates one client instance per node. Each client runs operations generated by the generator system (see [Generator System](#2.3)) and records the results in the test history.

Sources: [jepsen/src/jepsen/client.clj:1-31](), [jepsen/src/jepsen/core.clj:1-14]()

## Protocol Definition

### Client Protocol Methods

The `jepsen.client/Client` protocol defines five lifecycle methods:

```mermaid
graph TB
    subgraph "Client Lifecycle Methods"
        open["open!<br/>(client test node)<br/>→ client"]
        setup["setup!<br/>(client test)<br/>→ client"]
        invoke["invoke!<br/>(client test op)<br/>→ operation"]
        teardown["teardown!<br/>(client test)<br/>→ void"]
        close["close!<br/>(client test)<br/>→ void"]
    end
    
    open --> setup
    setup --> invoke
    invoke --> invoke
    invoke --> teardown
    teardown --> close
    
    style invoke fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [jepsen/src/jepsen/client.clj:9-31]()

| Method | Arguments | Returns | Purpose |
|--------|-----------|---------|---------|
| `open!` | `client test node` | New client instance | Establish connection to a specific node. Should not modify logical test state. |
| `setup!` | `client test` | Modified client instance | Initialize database state needed for testing (e.g., create tables, insert initial data). |
| `invoke!` | `client test operation` | Completed operation map | Execute an operation and return the result with `:type` set to `:ok`, `:fail`, or `:info`. |
| `teardown!` | `client test` | void | Clean up database state after testing completes. |
| `close!` | `client test` | void | Close connection to node, releasing resources. |

Sources: [jepsen/src/jepsen/client.clj:9-31]()

### Operation Flow

The `invoke!` method is the core execution method. It receives an operation map from the generator and returns a completed operation:

```mermaid
sequenceDiagram
    participant G as Generator
    participant W as Worker Thread
    participant C as Client
    participant DB as Database Node
    
    G->>W: {:type :invoke<br/>:f :write<br/>:value 42<br/>:process 0}
    W->>C: invoke!(client test op)
    C->>DB: Execute write(42)
    alt Success
        DB-->>C: OK
        C-->>W: {:type :ok<br/>:f :write<br/>:value 42<br/>:process 0}
    else Failure
        DB-->>C: Error
        C-->>W: {:type :fail<br/>:f :write<br/>:value 42<br/>:error "timeout"<br/>:process 0}
    else Indeterminate
        DB-->>C: Network timeout
        C-->>W: {:type :info<br/>:f :write<br/>:value 42<br/>:error "timeout"<br/>:process 0}
    end
```

Sources: [jepsen/src/jepsen/client.clj:26-29]()

**Operation Types**:
- `:invoke` - Initial operation from generator (input to `invoke!`)
- `:ok` - Operation completed successfully
- `:fail` - Operation definitely failed
- `:info` - Indeterminate result (e.g., network timeout; operation may or may not have succeeded)

Sources: [jepsen/src/jepsen/client.clj:26-29]()

## Client Lifecycle in Tests

### Lifecycle Stages

```mermaid
graph LR
    subgraph "Per-Node Client Lifecycle"
        Create["Client created<br/>from test map"]
        Open["open! called<br/>with node name"]
        Setup["setup! called<br/>once per client"]
        Execute["invoke! called<br/>repeatedly for ops"]
        Teardown["teardown! called<br/>at test end"]
        Close["close! called<br/>to release resources"]
    end
    
    Create --> Open
    Open --> Setup
    Setup --> Execute
    Execute --> Execute
    Execute --> Teardown
    Teardown --> Close
```

Sources: [jepsen/src/jepsen/core.clj:186-217]()

### Parallel Setup and Execution

Jepsen opens and sets up clients in parallel across all nodes:

```mermaid
sequenceDiagram
    participant Core as jepsen.core/run!
    participant N1 as Node n1 Thread
    participant N2 as Node n2 Thread
    participant N3 as Node n3 Thread
    
    Note over Core: with-client+nemesis-setup-teardown
    
    par Open Clients
        Core->>N1: open!(client test "n1")
        Core->>N2: open!(client test "n2")
        Core->>N3: open!(client test "n3")
    end
    
    par Setup Clients
        N1->>N1: setup!(client1 test)
        N2->>N2: setup!(client2 test)
        N3->>N3: setup!(client3 test)
    end
    
    Note over Core,N3: Clients ready for operations
    
    par Execute Operations
        N1->>N1: invoke! repeatedly
        N2->>N2: invoke! repeatedly
        N3->>N3: invoke! repeatedly
    end
    
    par Teardown Clients
        N1->>N1: teardown!(client1 test)
        N2->>N2: teardown!(client2 test)
        N3->>N3: teardown!(client3 test)
    end
    
    par Close Clients
        Core->>N1: close!(client1 test)
        Core->>N2: close!(client2 test)
        Core->>N3: close!(client3 test)
    end
```

Sources: [jepsen/src/jepsen/core.clj:186-217]()

The macro `with-client+nemesis-setup-teardown` at [jepsen/src/jepsen/core.clj:186-217]() orchestrates this lifecycle:

1. **Open**: Clients are opened in parallel using `real-pmap` across all nodes
2. **Setup**: Each opened client calls `setup!` to initialize database state
3. **Execute**: The generator interpreter runs operations through `invoke!`
4. **Teardown**: Clients call `teardown!` in parallel to clean up state
5. **Close**: Clients call `close!` in parallel to release connections

Sources: [jepsen/src/jepsen/core.clj:186-217]()

## Reusable Protocol

The `Reusable` protocol allows clients to be reused after crashes:

```clojure
(defprotocol Reusable
  (reusable? [client test]
             "If true, this client can be re-used with a fresh process after a
             call to `invoke` throws or returns an `info` operation. If false
             (or if this protocol is not implemented), crashed clients will be
             closed and new ones opened to replace them."))
```

Sources: [jepsen/src/jepsen/client.clj:33-38]()

**Default Behavior**: If `Reusable` is not implemented, crashed clients are closed and replaced with fresh instances via `open!`.

**When to Implement**: Implement `reusable?` returning `true` when:
- Opening new connections is expensive
- The client can recover from failures without re-establishing the connection
- Client state remains valid after operation failures

Sources: [jepsen/src/jepsen/client.clj:33-48]()

## Utility Wrappers

### Validate Wrapper

The `Validate` wrapper ensures clients return properly-formed operations:

```mermaid
graph LR
    subgraph "jepsen.client/Validate"
        Input["Operation from<br/>generator"]
        Invoke["invoke! on<br/>wrapped client"]
        Validate["Validation checks"]
        Output["Validated operation<br/>or exception"]
    end
    
    Input --> Invoke
    Invoke --> Validate
    Validate --> Output
    
    Validate -.-> Check1["✓ Result is a map"]
    Validate -.-> Check2["✓ :type is :ok/:info/:fail"]
    Validate -.-> Check3["✓ :process unchanged"]
    Validate -.-> Check4["✓ :f unchanged"]
```

Sources: [jepsen/src/jepsen/client.clj:68-118]()

The `Validate` wrapper at [jepsen/src/jepsen/client.clj:68-118]() checks that `invoke!` returns:
- A map (not nil or other type)
- `:type` is one of `:ok`, `:info`, or `:fail`
- `:process` matches the input operation
- `:f` matches the input operation

If validation fails, it throws an exception with `:type ::invalid-completion`.

Sources: [jepsen/src/jepsen/client.clj:68-118]()

### Timeout Wrapper

The `Timeout` wrapper adds automatic timeouts to operations:

```clojure
; Fixed timeout for all operations
(client/timeout 5000 my-client)

; Dynamic timeout based on operation
(client/timeout (fn [op] 
                  (case (:f op)
                    :read  1000
                    :write 5000))
                my-client)
```

Sources: [jepsen/src/jepsen/client.clj:120-152]()

Operations that exceed the timeout return `{:type :info, :error :jepsen.client/timeout}`. This is useful when database client libraries have unreliable built-in timeouts.

Sources: [jepsen/src/jepsen/client.clj:143-152]()

## Implementing a Client

### Basic Implementation Pattern

```mermaid
graph TB
    subgraph "Client Implementation Structure"
        Record["defrecord MyClient<br/>[connection config]"]
        
        Open["open!<br/>Connect to node<br/>Return new client instance"]
        Setup["setup!<br/>Create tables/indexes<br/>Initialize data"]
        Invoke["invoke!<br/>Pattern match on :f<br/>Execute DB operation<br/>Return completion"]
        Teardown["teardown!<br/>Drop tables<br/>Clean up data"]
        Close["close!<br/>Close connection<br/>Release resources"]
    end
    
    Record --> Open
    Record --> Setup
    Record --> Invoke
    Record --> Teardown
    Record --> Close
```

Sources: [jepsen/test/jepsen/core_test.clj:28-47](), [jepsen/src/jepsen/tests.clj:33-66]()

### Example: Tracking Client

A minimal client implementation for testing:

```clojure
(defn tracking-client
  "Tracks connections in an atom."
  ([conns]
   (tracking-client conns (atom 0)))
  ([conns uid]
   (reify client/Client
     (open! [c test node]
       (let [uid (swap! uid inc)]
         (swap! conns conj uid)
         (tracking-client conns uid)))

     (setup! [c test] c)

     (invoke! [c test op]
       (assoc op :type :ok))

     (teardown! [c test] c)

     (close! [c test]
       (swap! conns disj uid)))))
```

Sources: [jepsen/test/jepsen/core_test.clj:28-47]()

### Example: CAS Client

A more complete example with operation handling:

```clojure
(defn atom-client
  "A CAS client which uses an atom for state."
  ([state]
   (atom-client state (atom [])))
  ([state meta-log]
   (reify client/Client
     (open!     [this test node]
       (swap! meta-log conj :open)
       this)
     
     (setup!    [this test]
       (swap! meta-log conj :setup)
       this)
     
     (teardown! [this test] 
       (swap! meta-log conj :teardown))
     
     (close!    [this test] 
       (swap! meta-log conj :close))
     
     (invoke!   [this test op]
       (Thread/sleep 1) ; Simulate network delay
       (case (:f op)
         :write (do (reset! state (:value op))
                    (assoc op :type :ok))

         :cas   (let [[cur new] (:value op)]
                  (try
                    (swap! state (fn [v]
                                   (if (= v cur)
                                     new
                                     (throw (RuntimeException. "CAS failed")))))
                    (assoc op :type :ok)
                    (catch RuntimeException e
                      (assoc op :type :fail))))

         :read  (assoc op :type :ok
                       :value @state))))))
```

Sources: [jepsen/src/jepsen/tests.clj:33-66]()

### Implementation Guidelines

| Guideline | Rationale |
|-----------|-----------|
| **`open!` should return a new client instance** | Each node gets its own isolated client. Don't mutate the original. |
| **Don't modify logical state in `open!`** | Use `setup!` for initialization. `open!` is just for establishing connections. |
| **Pattern match on `:f` in `invoke!`** | Different operations (`:read`, `:write`, `:cas`, etc.) require different handling. |
| **Always preserve `:process` and `:f`** | These fields identify the operation in the history and must remain unchanged. |
| **Use `:info` for indeterminate outcomes** | When you can't tell if an operation succeeded (e.g., timeout), return `:info`. |
| **Make `setup!` and `teardown!` idempotent** | They may be called multiple times if tests crash and restart. |
| **Release resources in `close!`** | Close connections, file handles, thread pools, etc. |

Sources: [jepsen/src/jepsen/client.clj:9-31]()

## Client Usage in Test Maps

Clients are specified in the test map passed to `jepsen.core/run!`:

```clojure
{:name      "my-test"
 :nodes     ["n1" "n2" "n3"]
 :client    (my-database-client {:timeout 5000})
 :generator (gen/mix [read-gen write-gen])
 ; ... other test configuration
 }
```

Sources: [jepsen/src/jepsen/core.clj:333-399]()

During test execution at [jepsen/src/jepsen/core.clj:333-424]():

1. The test map's `:client` is used as a template
2. `open!` is called per node to create node-specific instances
3. Each node's client calls `setup!` once
4. Worker threads call `invoke!` with operations from the generator
5. At test end, `teardown!` and `close!` are called

Sources: [jepsen/src/jepsen/core.clj:186-217]()

## Noop Client

Jepsen provides a no-op client for testing:

```clojure
(def noop
  "Does nothing."
  (reify Client
    (setup!    [this test])
    (teardown! [this test])
    (invoke!   [this test op] (assoc op :type :ok))
    (open!     [this test node] this)
    (close!    [this test])))
```

Sources: [jepsen/src/jepsen/client.clj:50-57]()

This is useful for:
- Testing generator and checker logic without a real database
- Prototyping test structures
- Creating minimal test cases (see `jepsen.tests/noop-test`)

Sources: [jepsen/src/jepsen/client.clj:50-57](), [jepsen/src/jepsen/tests.clj:11-24]()

## Error Handling

### Client Lifecycle Errors

Exceptions thrown during client lifecycle methods are propagated and cause the test to abort:

```mermaid
graph TD
    subgraph "Error Handling Flow"
        Setup["Client setup! throws"]
        Catch["jepsen.core catches exception"]
        Cleanup["Attempts teardown<br/>of other clients"]
        Rethrow["Exception rethrown<br/>to test runner"]
    end
    
    Setup --> Catch
    Catch --> Cleanup
    Cleanup --> Rethrow
```

Sources: [jepsen/test/jepsen/core_test.clj:318-343]()

The test at [jepsen/test/jepsen/core_test.clj:318-343]() verifies that errors in `open!`, `setup!`, `teardown!`, and `close!` are properly rethrown, causing the test to fail.

### Operation Errors

Exceptions during `invoke!` are caught by the worker thread and recorded as `:info` operations:

```clojure
; If invoke! throws an exception
(try
  (invoke! client test op)
  (catch Exception e
    (assoc op :type :info, :error (str e))))
```

This prevents a single failing operation from crashing the entire test.

Sources: [jepsen/src/jepsen/generator/interpreter.clj]()

## Thread Safety

**Important**: Client instances are NOT shared between threads. Each worker thread in the generator interpreter has its own client instance bound to a specific process and node.

**Concurrency model**:
- Each test has N nodes
- Each node has 1 client instance
- Each client may be used by multiple worker threads over time, but only one at a time
- Operations on the same client are serialized

This design means client implementations don't need to be thread-safe internally, but they should not maintain shared mutable state that would cause issues if the client is replaced (after a crash) or reopened.

Sources: [jepsen/src/jepsen/core.clj:186-217]()

---

# Page: Generator System

# Generator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/independent.clj](jepsen/src/jepsen/independent.clj)
- [jepsen/test/jepsen/generator_test.clj](jepsen/test/jepsen/generator_test.clj)
- [jepsen/test/jepsen/independent_test.clj](jepsen/test/jepsen/independent_test.clj)
- [jepsen/test/jepsen/perf_test.clj](jepsen/test/jepsen/perf_test.clj)

</details>



The Generator System is one of the core components of the Jepsen testing framework, responsible for producing operations for tests to execute. This page explains how generators work, the generator protocol, available generator types, and how they can be composed to create complex testing scenarios.

## Purpose and Overview

Generators tell Jepsen what operations to perform during a test and when to perform them. They are purely functional objects that produce a stream of operations for the system under test to execute, based on the current context (time, available threads, etc.), and can evolve in response to events such as operation invocations and completions.

Unlike the earlier "classic generators" in Jepsen (which used mutable state), the current generator system is purely functional, providing benefits such as deterministic testing, explicit time modeling, and better composability.

```mermaid
graph TB
    subgraph "Jepsen Test Execution"
        core["jepsen.core
        (Test Orchestration)"]
        interpreter["jepsen.generator.interpreter
        (Generator Interpreter)"]
        history["jepsen.history
        (Test History)"]
    end
    
    subgraph "Generator System"
        generator["jepsen.generator
        (Generator Protocol)"]
        context["jepsen.generator.context
        (State & Thread Management)"]
        types["Generator Types
        (Maps, Sequences, Functions, etc.)"]
        combinators["Generator Combinators
        (map, filter, limit, phases, etc.)"]
    end
    
    subgraph "Execution Environment"
        client["jepsen.client
        (DB Client)"]
        nemesis["jepsen.nemesis
        (Fault Injection)"]
    end
    
    core --> interpreter
    interpreter --> generator
    generator --> context
    generator --> types
    generator --> combinators
    interpreter --> client
    interpreter --> nemesis
    client --> history
    nemesis --> history
```

Sources: [jepsen/src/jepsen/generator.clj:1-17](), [jepsen/src/jepsen/generator/interpreter.clj:1-5]()

## The Generator Protocol

At the heart of the generator system is the `Generator` protocol, which defines two key functions:

1. **op(gen, test, context)**: Obtains the next operation from the generator, returning:
   - `nil` if the generator is exhausted
   - `:pending` if the generator doesn't know what to do yet
   - `[op, gen']` where `op` is the next operation to execute and `gen'` is the resulting generator state

2. **update(gen, test, context, event)**: Updates the generator to reflect an event having taken place (like an operation being invoked or completed), returning a new generator state.

```mermaid
sequenceDiagram
    participant I as "Interpreter"
    participant G as "Generator"
    participant C as "Context"
    participant W as "Worker Thread"
    
    I->>G: op(test, context)
    G->>C: Check time, free threads
    G-->>I: [operation, new-generator-state]
    I->>W: Dispatch operation
    W-->>I: Return completion
    I->>G: update(test, context, event)
    G->>C: Update based on event
    G-->>I: Return updated generator
```

Sources: [jepsen/src/jepsen/generator.clj:408-416]()

## Context in Generators

A context is a map that provides information about the state of the world to generators. It manages thread and process tracking, time, and other state needed by generators.

Key information in a context includes:
- Current time (in nanoseconds)
- Which threads are free vs. busy
- Mapping between threads and processes
- Custom user values

The context system is optimized for performance, with specialized data structures for fast thread management.

```mermaid
classDiagram
    class Context {
        time: long
        next-thread-index: int
        translation-table: TranslationTable
        all-threads: BitSet
        free-threads: BitSet
        thread-index->process: Object[]
        process->thread: IMap
        ext-map: Map
        +all-threads() ISet
        +free-threads() ISet
        +process->thread() Object
        +thread->process() Object
        +busy-thread() Context
        +free-thread() Context
    }
    
    class IContext {
        <<interface>>
        +all-threads(ctx)
        +free-threads(ctx)
        +process->thread(ctx, process)
        +thread->process(ctx, thread)
        +busy-thread(ctx, time, thread)
        +free-thread(ctx, time, thread)
    }
    
    IContext <|.. Context
```

Sources: [jepsen/src/jepsen/generator/context.clj:1-13](), [jepsen/src/jepsen/generator/context.clj:95-156]()

## Standard Generator Types

Jepsen provides several built-in generator types:

### 1. Maps
Maps are one-shot generators that emit themselves once as an operation, with default values for time, process, and type provided from the context.

### 2. Sequences
Sequences are generators that assume their elements are themselves generators. They emit all operations from the first generator, then all from the second, and so on.

### 3. Functions
Functions are generators that, when called, produce a new generator. The function's returned generator is used until exhausted, then the function is called again.

### 4. Promises and Delays
These yield `:pending` until realized, then are replaced by whatever generator they contain.

```mermaid
graph TD
    subgraph "Generator Types"
        map["Map Generator
        {f: op-type, value: data}"]
        seq["Sequence Generator
        [gen1, gen2, gen3, ...]"]
        func["Function Generator
        (fn [] generator)"]
        promise["Promise/Delay Generator
        (delay (gen/limit 3 ...))"]
    end
    
    subgraph "Operation Output"
        op1["Operation 1"]
        op2["Operation 2"]
        op3["Operation 3"]
    end
    
    map --> op1
    seq --> op1
    seq --> op2
    seq --> op3
    func --> seq
    promise --> |when realized| seq
```

Sources: [jepsen/src/jepsen/generator.clj:605-656]()

## Generator Combinators

The power of the generator system comes from its rich set of combinators that transform and compose generators:

### Basic Transformations
- **map**: Transforms operations with a function
- **filter**: Passes only operations matching a predicate
- **limit**: Stops after n operations
- **repeat**: Repeats a generator endlessly

### Timing Control
- **delay**: Adds time between operations
- **stagger**: Rate-limits operations
- **sleep**: Pauses for a specified time

### Sequencing and Composition
- **phases**: Runs generators sequentially
- **then**: Chains two generators
- **any**: Runs generators concurrently, taking the first available operation
- **synchronize**: Makes threads wait for each other

### Thread Management
- **each-thread**: Each thread independently executes the generator
- **clients**: Restricts a generator to client threads only
- **nemesis**: Pairs a client generator with a nemesis generator
- **on**: Restricts a generator to specific threads

```mermaid
graph LR
    subgraph "Basic Generators"
        read["{f: :read}"]
        write["{f: :write, value: 1}"]
    end
    
    subgraph "Compositors"
        map["gen/map"]
        phases["gen/phases"]
        stagger["gen/stagger"]
        each["gen/each-thread"]
        nemesis["gen/nemesis"]
    end
    
    subgraph "Complex Generators"
        complex1["(->> (gen/mix [reads writes])
                     (gen/stagger 1/10)
                     (gen/nemesis partition-generators)
                     (gen/time-limit 30))"]
    end
    
    read --> map
    write --> map
    map --> phases
    phases --> stagger
    stagger --> each
    each --> nemesis
    nemesis --> complex1
```

Sources: [jepsen/src/jepsen/generator.clj:842-880](), [jepsen/src/jepsen/generator.clj:900-925](), [jepsen/test/jepsen/generator_test.clj:109-124]()

## Generator Execution Flow

When a Jepsen test is run, the generator system follows this execution flow:

1. The test creates an initial generator
2. The interpreter initializes a context with the current time and thread information
3. The interpreter repeatedly asks the generator for operations
4. When an operation is available, it's dispatched to a worker thread
5. The worker executes the operation against the system under test
6. The completion is recorded in the history and used to update the generator
7. The process repeats until the generator is exhausted

```mermaid
flowchart TD
    start["Start Test"]
    init["Initialize Generator & Context"]
    ask["Ask Generator for Operation"]
    op["op(gen, test, context)"]
    check["Check Return Value"]
    nil["nil: Generator Exhausted"]
    pending["pending: Not Ready"]
    opgen["[op, gen']: Operation Ready"]
    wait["Wait for Future Time"]
    dispatch["Dispatch to Worker"]
    execute["Execute Operation"]
    complete["Handle Completion"]
    update["update(gen, test, context, event)"]
    done["Test Complete"]
    
    start --> init
    init --> ask
    ask --> op
    op --> check
    check --> |nil| nil
    nil --> done
    check --> |:pending| pending
    pending --> ask
    check --> |[op, gen']| opgen
    opgen --> |op.time > current time| wait
    wait --> ask
    opgen --> |op.time <= current time| dispatch
    dispatch --> execute
    execute --> complete
    complete --> update
    update --> ask
```

Sources: [jepsen/src/jepsen/generator/interpreter.clj:185-338]()

## Independent Generators

For more complex scenarios, Jepsen provides tools for creating independent tests through the `jepsen.independent` namespace. This is useful for testing systems like distributed key-value stores where each key can be tested independently.

The two main types of independent generators are:

1. **Sequential Generator**: Takes a sequence of keys and runs a specific generator for each key in sequence.

2. **Concurrent Generator**: Creates groups of threads, each working on different keys concurrently.

```mermaid
graph TB
    subgraph "Sequential Independent Generator"
        seq_gen["sequential-generator[:k1, :k2, :k3]"]
        k1_gen["Generator for :k1"]
        k2_gen["Generator for :k2"]
        k3_gen["Generator for :k3"]
        seq_gen --> k1_gen
        seq_gen --> k2_gen
        seq_gen --> k3_gen
    end
    
    subgraph "Concurrent Independent Generator"
        conc_gen["concurrent-generator[2, [:k1, :k2, :k3]]"]
        g1["Thread Group 1 (threads 0,1)"]
        g2["Thread Group 2 (threads 2,3)"]
        g3["Thread Group 3 (threads 4,5)"]
        conc_gen --> g1
        conc_gen --> g2
        conc_gen --> g3
        g1 --> k1["Key :k1"]
        g2 --> k2["Key :k2"] 
        g3 --> k3["Key :k3"]
    end
```

Sources: [jepsen/src/jepsen/independent.clj:37-53](), [jepsen/src/jepsen/independent.clj:232-257]()

## Example Generators

Here are some examples of common generator patterns:

1. **Single Operation**:
   ```clojure
   {:f :read}
   ```

2. **Sequence of Operations**:
   ```clojure
   [{:f :write, :value 3} {:f :read}]
   ```

3. **Rate-Limited Operations**:
   ```clojure
   (->> (repeat {:f :read})
        (gen/stagger 1/10))
   ```

4. **Time-Limited Test with Mixed Operations**:
   ```clojure
   (->> (gen/mix [(repeat {:f :read})
                 (map (fn [x] {:f :write, :value x}) (range))])
        (gen/stagger 1/10)
        (gen/time-limit 30))
   ```

5. **Complex Test with Recovery**:
   ```clojure
   (gen/phases
     (->> (gen/mix [(repeat {:f :read})
                   (map (fn [x] {:f :write, :value x}) (range))])
          (gen/stagger 1/10)
          (gen/nemesis (->> (cycle [{:f :break}
                                   {:f :repair}])
                           (gen/stagger 5)))
          (gen/time-limit 30))
     (gen/log "Recovering")
     (gen/nemesis {:f :repair})
     (gen/sleep 10)
     (gen/clients (gen/each-thread (gen/until-ok {:f :read}))))
   ```

Sources: [jepsen/src/jepsen/generator.clj:169-244]()

## Implementation Details

### Performance Considerations

The generator system is designed to be efficient, with optimizations like:
- Fair thread selection to prevent starvation
- Specialized data structures for context management
- Lazy initialization of complex structures

### Testing Generators

The `jepsen.generator.test` namespace provides utilities for testing generators, including:
- `simulate`: Simulates operation generation
- `quick`: Returns just invocations
- `perfect`: Simulates successful operations
- `imperfect`: Simulates a mix of failures and successes

Sources: [jepsen/src/jepsen/generator.clj:462-501](), [jepsen/src/jepsen/generator/test.clj:64-123]()

## Best Practices

1. Use `gen/phases` to clearly separate different stages of your test
2. Use `gen/stagger` to control operation rates rather than `gen/sleep`
3. Prefer using built-in combinators over custom logic when possible
4. Use `gen/nemesis` to pair client and nemesis operations
5. For complex tests, use the independent generators to test different workloads concurrently

By effectively using and composing generators, you can create sophisticated distributed systems tests that explore a wide range of behaviors and edge cases.

Sources: [jepsen/src/jepsen/generator.clj:169-244](), [jepsen/test/jepsen/generator_test.clj:283-316]()

---

# Page: Checker System

# Checker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/resources/bump-time.c](jepsen/resources/bump-time.c)
- [jepsen/resources/strobe-time.c](jepsen/resources/strobe-time.c)
- [jepsen/src/jepsen/checker.clj](jepsen/src/jepsen/checker.clj)
- [jepsen/src/jepsen/checker/clock.clj](jepsen/src/jepsen/checker/clock.clj)
- [jepsen/src/jepsen/checker/perf.clj](jepsen/src/jepsen/checker/perf.clj)
- [jepsen/src/jepsen/checker/plot.clj](jepsen/src/jepsen/checker/plot.clj)
- [jepsen/src/jepsen/checker/timeline.clj](jepsen/src/jepsen/checker/timeline.clj)
- [jepsen/test/jepsen/checker/timeline_test.clj](jepsen/test/jepsen/checker/timeline_test.clj)
- [jepsen/test/jepsen/checker_test.clj](jepsen/test/jepsen/checker_test.clj)

</details>



## Purpose and Scope

The Checker System validates distributed system correctness by analyzing operation histories produced during test execution. Checkers examine the recorded history of operations (invocations and completions) to detect anomalies, verify consistency properties, and generate performance metrics. This document covers the checker protocol, built-in checkers, composition mechanisms, and visualization tools.

For information about how histories are recorded during test execution, see [Test Lifecycle and History](#2.1). For details on the storage format used to persist histories, see [Storage Format](#6.1).

## Checker Protocol

The `jepsen.checker/Checker` protocol defines the core interface for all checkers. It consists of a single method:

```clojure
(check [checker test history opts])
```

This method takes:
- `checker`: The checker instance
- `test`: The test map containing configuration and metadata
- `history`: The sequence of operations to analyze
- `opts`: Options map with keys like `:subdirectory` for output files

The method returns a map that must include a `:valid?` key with one of three values:
- `true`: The history is valid
- `false`: The history contains errors or anomalies
- `:unknown`: Unable to determine validity (e.g., due to insufficient data or exceptions)

**Checker Protocol Structure**
```mermaid
graph TB
    CheckerProtocol["jepsen.checker/Checker<br/>Protocol"]
    CheckMethod["check method<br/>(checker test history opts)"]
    
    ResultMap["Result Map<br/>{:valid? true|false|:unknown<br/> ...additional-keys...}"]
    
    ValidPriorities["valid-priorities<br/>{true 0, false 1, :unknown 0.5}"]
    MergeValid["merge-valid function<br/>Combines multiple :valid? values"]
    
    CheckerProtocol --> CheckMethod
    CheckMethod --> ResultMap
    ResultMap --> ValidPriorities
    ValidPriorities --> MergeValid
    
    TestMap["test map<br/>:name, :start-time, etc."]
    History["history<br/>Sequence of operations"]
    Opts["opts map<br/>:subdirectory, etc."]
    
    TestMap --> CheckMethod
    History --> CheckMethod
    Opts --> CheckMethod
```

Sources: [jepsen/src/jepsen/checker.clj:59-74](), [jepsen/src/jepsen/checker.clj:36-57]()

### Valid Priority Merging

When multiple checkers are composed together, their `:valid?` results are merged using priority ordering. The `valid-priorities` map [jepsen/src/jepsen/checker.clj:36-41]() assigns weights: `false` (1.0) takes precedence over `:unknown` (0.5), which takes precedence over `true` (0.0). The `merge-valid` function [jepsen/src/jepsen/checker.clj:43-57]() reduces multiple results to the highest priority value.

Sources: [jepsen/src/jepsen/checker.clj:36-57]()

## Checker Composition and Execution

### Compose Checker

The `Compose` record [jepsen/src/jepsen/checker.clj:101-108]() enables parallel execution of multiple checkers. The `compose` function [jepsen/src/jepsen/checker.clj:110-116]() accepts a map of names to checkers:

```clojure
(compose {:stats        (stats)
          :linearizable (linearizable {:model model})
          :perf         (perf)})
```

The composed checker runs each sub-checker in parallel using `pmap`, wraps each execution with `check-safe` for exception handling, and merges the results with a top-level `:valid?` key.

**Checker Composition Flow**
```mermaid
graph TB
    ComposeChecker["Compose record<br/>{:checkers map-of-checkers}"]
    CheckersMap["Checkers Map<br/>{:stats (stats)<br/>:linearizable (linearizable ...)<br/>:perf (perf)}"]
    
    Pmap["pmap parallel execution<br/>One thread per checker"]
    CheckSafe["check-safe wrapper<br/>Catches exceptions"]
    
    Checker1["Checker 1<br/>Returns {:valid? v1 ...}"]
    Checker2["Checker 2<br/>Returns {:valid? v2 ...}"]
    Checker3["Checker 3<br/>Returns {:valid? v3 ...}"]
    
    MergedResult["Merged Result<br/>{:stats {...}<br/>:linearizable {...}<br/>:perf {...}<br/>:valid? (merge-valid [v1 v2 v3])}"]
    
    ComposeChecker --> CheckersMap
    CheckersMap --> Pmap
    Pmap --> CheckSafe
    CheckSafe --> Checker1
    CheckSafe --> Checker2
    CheckSafe --> Checker3
    Checker1 --> MergedResult
    Checker2 --> MergedResult
    Checker3 --> MergedResult
```

Sources: [jepsen/src/jepsen/checker.clj:101-116]()

### Exception Handling

The `check-safe` function [jepsen/src/jepsen/checker.clj:87-99]() wraps checker execution to catch exceptions and convert them to standardized error maps with `:valid? :unknown` and an `:error` key containing the datafied exception. This prevents one failing checker from crashing the entire analysis.

Sources: [jepsen/src/jepsen/checker.clj:87-99]()

### Concurrency Limiting

The `concurrency-limit` wrapper [jepsen/src/jepsen/checker.clj:118-135]() uses a fair `Semaphore` to bound concurrent checker executions. This is useful for memory-intensive checkers:

```clojure
(concurrency-limit 2 (linearizable {:model model}))
```

Sources: [jepsen/src/jepsen/checker.clj:118-135]()

## Built-in Correctness Checkers

### Statistics Checker

The `Stats` checker [jepsen/src/jepsen/checker.clj:203-223]() computes basic success and failure rates using the `stats-fold` [jepsen/src/jepsen/checker.clj:179-201](). It counts `:ok`, `:info`, and `:fail` completions both overall and per operation `:f`.

**Example Result:**
```clojure
{:valid?     true
 :count      1000
 :ok-count   950
 :fail-count 40
 :info-count 10
 :by-f {:read  {:valid? true, :count 500, :ok-count 475, ...}
        :write {:valid? true, :count 500, :ok-count 475, ...}}}
```

The checker considers a history valid only if every `:f` has at least one `:ok` operation.

Sources: [jepsen/src/jepsen/checker.clj:179-223]()

### Linearizability Checker

The `Linearizable` checker [jepsen/src/jepsen/checker.clj:225-259]() validates linearizability using Knossos algorithms. It supports three algorithms:
- `:linear`: Basic linear search [jepsen/src/jepsen/checker.clj:229]()
- `:wgl`: Wing-Gong linearization [jepsen/src/jepsen/checker.clj:230]()
- Competition checker (default) [jepsen/src/jepsen/checker.clj:231]()

Usage:
```clojure
(linearizable {:model (model/cas-register)
               :algorithm :wgl})
```

When a violation is detected, the checker renders an SVG visualization using `linear.report/render-analysis!` [jepsen/src/jepsen/checker.clj:236-239]().

Sources: [jepsen/src/jepsen/checker.clj:225-259]()

### Set Checkers

**Basic Set Checker**

The `Set` checker [jepsen/src/jepsen/checker.clj:286-349]() verifies that all successfully added elements appear in a final read. It categorizes elements as:
- `:ok`: Elements both attempted and read
- `:lost`: Elements successfully added but not read
- `:unexpected`: Elements read but never attempted
- `:recovered`: Elements from uncertain adds that were read

**Set-Full Checker**

The `SetFull` checker [jepsen/src/jepsen/checker.clj:518-646]() provides rigorous analysis by tracking element states through read operations. It computes:
- **Stable time**: When an element becomes permanently visible
- **Lost time**: When an element becomes permanently invisible
- **Stale elements**: Elements with delayed visibility (for linearizable tests)

The checker uses `SetFullElement` records [jepsen/src/jepsen/checker.clj:370-401]() to track state:
- `:known`: When the add completed or first observed
- `:last-present`: Most recent read invocation observing the element
- `:last-absent`: Most recent read invocation not observing the element

**Set Checker Categorization**
```mermaid
graph TB
    AddInvoke["Add Invocation<br/>:type :invoke :f :add"]
    AddComplete["Add Completion<br/>:type :ok|:info|:fail"]
    
    ReadOps["Read Operations<br/>:type :invoke/:ok :f :read"]
    
    KnownTime["Known Time<br/>Add completes or first observed"]
    LastPresent["Last Present<br/>Most recent observing read"]
    LastAbsent["Last Absent<br/>Most recent non-observing read"]
    
    Stable["Stable Element<br/>last-absent < last-present"]
    Lost["Lost Element<br/>last-present < last-absent<br/>AND after known time"]
    NeverRead["Never Read<br/>No reads after known time"]
    
    AddInvoke --> AddComplete
    AddComplete --> KnownTime
    ReadOps --> LastPresent
    ReadOps --> LastAbsent
    
    KnownTime --> Stable
    LastPresent --> Stable
    LastAbsent --> Stable
    
    KnownTime --> Lost
    LastPresent --> Lost
    LastAbsent --> Lost
    
    KnownTime --> NeverRead
```

Sources: [jepsen/src/jepsen/checker.clj:286-349](), [jepsen/src/jepsen/checker.clj:370-646]()

### Queue Checkers

**Basic Queue Checker**

The `Queue` checker [jepsen/src/jepsen/checker.clj:261-284]() validates queue FIFO ordering by reducing the history through a model. It assumes all non-failing enqueues succeeded and only `:ok` dequeues succeeded.

**Total Queue Checker**

The `TotalQueue` checker [jepsen/src/jepsen/checker.clj:682-746]() verifies that every enqueue has a corresponding dequeue. It uses the `expand-queue-drain-ops` fold [jepsen/src/jepsen/checker.clj:648-680]() to transform `:drain` operations into individual `:dequeue` operations.

The checker categorizes elements as:
- `:lost`: Successfully enqueued but never dequeued
- `:unexpected`: Dequeued but never enqueued
- `:duplicated`: Dequeued more times than enqueued
- `:recovered`: Dequeued from uncertain enqueues

Sources: [jepsen/src/jepsen/checker.clj:261-284](), [jepsen/src/jepsen/checker.clj:648-746]()

### Counter Checker

The `Counter` checker [jepsen/src/jepsen/checker.clj:790-863]() validates monotonic counter semantics. It tracks bounds on the counter value:
- **Lower bound**: Sum of all successful `:add` operations
- **Upper bound**: Sum of all attempted `:add` operations (including uncertain)

For each `:read` operation, the checker verifies that `lower-bound <= read-value <= upper-bound`. The implementation uses `loopr` [jepsen/src/jepsen/checker.clj:794]() for efficient iteration, looking ahead to determine which operations will complete successfully.

Sources: [jepsen/src/jepsen/checker.clj:790-863]()

### Unique IDs Checker

The `UniqueIds` checker [jepsen/src/jepsen/checker.clj:748-788]() verifies that ID generation operations produce distinct values. It uses Tesser to collect frequencies of generated IDs and reports duplicates. The checker is useful for testing distributed ID generators and sequence number systems.

Sources: [jepsen/src/jepsen/checker.clj:748-788]()

### Unhandled Exceptions Checker

The `UnhandledExceptions` checker [jepsen/src/jepsen/checker.clj:146-177]() analyzes `:info` operations with `:exception` fields, grouping them by exception type and reporting frequency counts with example operations.

Sources: [jepsen/src/jepsen/checker.clj:146-177]()

## Performance and Visualization Checkers

### Latency Graphs

The `LatencyGraph` checker [jepsen/src/jepsen/checker.clj:865-879]() generates two PNG plots:

1. **Raw latency points** (`latency-raw.png`): Shows individual operation latencies as scatter points [jepsen/src/jepsen/checker/perf.clj:498-530]()
2. **Latency quantiles** (`latency-quantiles.png`): Shows 50th, 95th, 99th, and 100th percentile latencies over time [jepsen/src/jepsen/checker/perf.clj:532-569]()

**Latency Graph Components**
```mermaid
graph TB
    LatencyGraphChecker["LatencyGraph record<br/>jepsen.checker/LatencyGraph"]
    
    PointGraph["point-graph!<br/>jepsen.checker.perf/point-graph!"]
    QuantilesGraph["quantiles-graph!<br/>jepsen.checker.perf/quantiles-graph!"]
    
    HistoryLatencies["history->latencies<br/>Compute latency for each op"]
    InvokesByFType["invokes-by-f-type<br/>Group by :f and :type"]
    
    LatencyPoint["latency-point<br/>[time-secs latency-ms]"]
    LatenciesToQuantiles["latencies->quantiles<br/>Bucket by time window"]
    
    NemesisRegions["nemesis-regions<br/>Shaded rectangles"]
    NemesisLines["nemesis-lines<br/>Vertical lines"]
    
    GnuplotRender["gnuplot plot!<br/>Render PNG with nemesis overlay"]
    
    LatencyGraphChecker --> PointGraph
    LatencyGraphChecker --> QuantilesGraph
    
    PointGraph --> HistoryLatencies
    PointGraph --> InvokesByFType
    PointGraph --> LatencyPoint
    
    QuantilesGraph --> HistoryLatencies
    QuantilesGraph --> LatenciesToQuantiles
    
    PointGraph --> NemesisRegions
    PointGraph --> NemesisLines
    QuantilesGraph --> NemesisRegions
    QuantilesGraph --> NemesisLines
    
    PointGraph --> GnuplotRender
    QuantilesGraph --> GnuplotRender
```

Both graphs overlay nemesis activity as shaded regions [jepsen/src/jepsen/checker/perf.clj:251-280]() and vertical lines [jepsen/src/jepsen/checker/perf.clj:282-304]().

Sources: [jepsen/src/jepsen/checker.clj:865-879](), [jepsen/src/jepsen/checker/perf.clj:498-569]()

### Rate Graph

The `RateGraph` checker [jepsen/src/jepsen/checker.clj:881-894]() generates throughput plots showing operations per second over time. It uses `rate-graph!` [jepsen/src/jepsen/checker/perf.clj:578-634]() which buckets completions into time windows and computes rates by dividing counts by window duration.

Sources: [jepsen/src/jepsen/checker.clj:881-894](), [jepsen/src/jepsen/checker/perf.clj:578-634]()

### Performance Composition

The `perf` function [jepsen/src/jepsen/checker.clj:896-903]() composes latency and rate graphs:

```clojure
(perf) ; Uses defaults
(perf {:nemeses #{{:name "partition" :color "#ff0000"}}})
```

Sources: [jepsen/src/jepsen/checker.clj:896-903]()

### Clock Plot

The `ClockPlot` checker [jepsen/src/jepsen/checker.clj:905-914]() visualizes clock offsets across nodes over time. It looks for operations with `:clock-offsets` fields (typically nemesis operations) and renders them using `jepsen.checker.clock/plot!` [jepsen/src/jepsen/checker/clock.clj:48-76](). The plot shows how clock skew evolves during the test, with each node as a separate series.

Sources: [jepsen/src/jepsen/checker.clj:905-914](), [jepsen/src/jepsen/checker/clock.clj:48-76]()

### Operation Color Plot

The `OpColorPlot` checker [jepsen/src/jepsen/checker.clj:916-928]() creates scatter plots where operations are colored by outcome (`:ok`, `:fail`, `:info`). The vertical position is splayed to show throughput density. It uses `op-color-plot!` [jepsen/src/jepsen/checker/plot.clj:87-145]() which divides history into time windows and positions points vertically proportional to window throughput.

Sources: [jepsen/src/jepsen/checker.clj:916-928](), [jepsen/src/jepsen/checker/plot.clj:87-145]()

### Timeline HTML

The `jepsen.checker.timeline/html` checker [jepsen/src/jepsen/checker/timeline.clj:209-215]() generates interactive HTML visualizations showing operations as colored boxes positioned by time and process. The `pairs` function [jepsen/src/jepsen/checker/timeline.clj:38-58]() matches invocations with their completions, and boxes extend vertically based on operation duration.

The timeline is limited to 10,000 operations [jepsen/src/jepsen/checker/timeline.clj:13-15]() to ensure usability on large histories.

Sources: [jepsen/src/jepsen/checker/timeline.clj:209-215](), [jepsen/src/jepsen/checker/timeline.clj:13-58]()

## Processing Framework

Checkers use several processing frameworks for efficient history analysis:

### Tesser Parallel Folds

Many checkers leverage Tesser [jepsen/src/jepsen/checker.clj:33]() for map-reduce style parallel computation. For example, the `Stats` checker uses fused folds [jepsen/src/jepsen/checker.clj:210-212]():

```clojure
(->> (t/fuse {:all (t/fold stats-fold)
              :by-f (->> (t/group-by :f)
                        (t/fold stats-fold))})
     (h/tesser history))
```

The `h/tesser` function from `jepsen.history` executes the fold on the history.

Sources: [jepsen/src/jepsen/checker.clj:210-213]()

### History Folds

The `jepsen.history.fold/loopf` macro [jepsen/src/jepsen/checker.clj:181]() creates custom folds optimized for history processing. The `stats-fold` [jepsen/src/jepsen/checker.clj:179-201]() demonstrates its use:
- A reduce phase accumulating counts
- A combine phase merging partial results
- Final transformation to result map

Sources: [jepsen/src/jepsen/checker.clj:179-201]()

### Async Tasks

The `h/task` macro [jepsen/src/jepsen/checker.clj:292-309]() enables concurrent computation with derefable futures:

```clojure
(let [attempts (h/task history attempts []
                      (->> (t/filter h/invoke?)
                           (t/map :value)
                           (t/set)
                           (h/tesser history)))
      adds (h/task history adds []
                  (...))
      attempts @attempts    ; Dereference when needed
      adds @adds]
  ...)
```

Sources: [jepsen/src/jepsen/checker.clj:292-312]()

### Loopr Macro

The `loopr` macro from `dom-top.core` [jepsen/src/jepsen/checker.clj:14]() provides efficient loop-reduce operations. The `Counter` checker uses it extensively [jepsen/src/jepsen/checker.clj:794-836]() to maintain state while iterating through history.

Sources: [jepsen/src/jepsen/checker.clj:794-836]()

## Writing Custom Checkers

To implement a custom checker:

1. **Define a record implementing the Checker protocol:**

```clojure
(defrecord MyChecker [options]
  checker/Checker
  (check [this test history opts]
    (let [result (analyze-history history options)]
      {:valid? (if (:errors result) false true)
       :errors (:errors result)
       :stats  (:stats result)})))
```

2. **Create a constructor function:**

```clojure
(defn my-checker
  "Validates custom property X."
  ([] (my-checker {}))
  ([options]
   (MyChecker. options)))
```

3. **Process the history efficiently:**

Use Tesser for parallel analysis:
```clojure
(->> (t/filter relevant-op?)
     (t/map extract-data)
     (t/fold combine-results)
     (h/tesser history))
```

Or use loopf for sequential processing:
```clojure
(h/fold history
  (f/loopf {:name :my-fold}
    ([state initial-value]
     [op]
     (recur (update-state state op))
     (finalize-state state))
    ...))
```

4. **Handle edge cases:**
- Return `:valid? :unknown` for insufficient data
- Use `check-safe` wrapper if composed with other checkers
- Write output files to `(store/path! test (:subdirectory opts) "filename.ext")`

5. **Compose with other checkers:**

```clojure
(checker/compose {:stats      (checker/stats)
                  :custom     (my-checker)
                  :perf       (checker/perf)})
```

Sources: [jepsen/src/jepsen/checker.clj:59-74](), [jepsen/src/jepsen/checker.clj:101-116]()

### Example: Log File Pattern Checker

The `LogFilePattern` checker [jepsen/src/jepsen/checker.clj:930-...]() demonstrates file system integration. It searches log files on nodes for patterns and reports matches:

```clojure
(defrecord LogFilePattern [pattern filename]
  Checker
  (check [this test history opts]
    (let [matches (search-log-files (:nodes test) pattern filename)]
      {:valid? (empty? matches)
       :matches matches})))
```

This checker uses `jepsen.control` for remote file access during the checking phase.

Sources: [jepsen/src/jepsen/checker.clj:930-...]()

## Checker Execution in Test Lifecycle

Checkers are invoked during the analysis phase of `jepsen.core/run!` after test execution completes. The orchestrator:

1. Loads the saved history from disk
2. Invokes `(check checker test history opts)` for the composed checker
3. Saves results with `store/save-2!` including `:results` and `:valid?` keys
4. Uses the `:valid?` result to determine test outcome

For details on this lifecycle, see [Test Lifecycle and History](#2.1).

**Checker Invocation Context**
```mermaid
graph TB
    TestComplete["Test Execution Complete<br/>jepsen.core/run!"]
    LoadHistory["Load History<br/>store/load"]
    
    CheckerMap["Test :checker<br/>(compose {...})"]
    CheckInvoke["(check checker test history opts)"]
    
    ParallelCheck["Parallel execution<br/>pmap over sub-checkers"]
    SubChecker1["stats checker"]
    SubChecker2["linearizable checker"]
    SubChecker3["perf checker"]
    
    MergeResults["Merge results<br/>merge-valid on :valid?"]
    FinalResult["Test result<br/>{:valid? ...  :results {...}}"]
    
    SaveResults["store/save-2!<br/>Persist final results"]
    ExitCode["CLI exit code<br/>0 if valid, 1 if invalid"]
    
    TestComplete --> LoadHistory
    LoadHistory --> CheckerMap
    CheckerMap --> CheckInvoke
    CheckInvoke --> ParallelCheck
    ParallelCheck --> SubChecker1
    ParallelCheck --> SubChecker2
    ParallelCheck --> SubChecker3
    SubChecker1 --> MergeResults
    SubChecker2 --> MergeResults
    SubChecker3 --> MergeResults
    MergeResults --> FinalResult
    FinalResult --> SaveResults
    FinalResult --> ExitCode
```

Sources: [jepsen/src/jepsen/checker.clj:101-116]()

---

# Page: Nemesis System

# Nemesis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/nemesis.clj](jepsen/src/jepsen/nemesis.clj)
- [jepsen/src/jepsen/nemesis/combined.clj](jepsen/src/jepsen/nemesis/combined.clj)
- [jepsen/src/jepsen/nemesis/time.clj](jepsen/src/jepsen/nemesis/time.clj)
- [jepsen/src/jepsen/net.clj](jepsen/src/jepsen/net.clj)
- [jepsen/src/jepsen/net/proto.clj](jepsen/src/jepsen/net/proto.clj)
- [jepsen/test/jepsen/nemesis/combined_test.clj](jepsen/test/jepsen/nemesis/combined_test.clj)
- [jepsen/test/jepsen/nemesis_test.clj](jepsen/test/jepsen/nemesis_test.clj)

</details>



## Purpose and Scope

The Nemesis System provides fault injection capabilities for distributed system testing. A nemesis introduces controlled failures into the system under test, such as network partitions, clock skew, process crashes, and file corruption. This system is responsible for creating, managing, and coordinating these faults during test execution.

For information about how nemesis operations are scheduled, see [Generator System](#2.3). For client-side operations on the database, see [Client Protocol](#2.2). For database lifecycle management that nemeses may interact with, see [Database Management](#3.2).

Sources: [jepsen/src/jepsen/nemesis.clj:15-20](), [jepsen/src/jepsen/nemesis/combined.clj:1-15]()

## Nemesis Protocol

The core abstraction is the `Nemesis` protocol, which defines three lifecycle methods:

```clojure
(defprotocol Nemesis
  (setup! [this test] "Set up the nemesis to work with the cluster")
  (invoke! [this test op] "Apply an operation to the nemesis")
  (teardown! [this test] "Tear down the nemesis when work is complete"))
```

The `Reflection` protocol provides introspection capabilities:

```clojure
(defprotocol Reflection
  (fs [this] "What :f functions does this nemesis support?"))
```

**Lifecycle Flow:**

```mermaid
sequenceDiagram
    participant Core as "jepsen.core/run!"
    participant Nemesis as "Nemesis"
    participant Test as "Test Cluster"
    
    Core->>Nemesis: setup!(test)
    Note over Nemesis: "Prepare for operations"
    Nemesis-->>Core: "Ready nemesis"
    
    loop "Test Execution"
        Core->>Nemesis: invoke!(test, op)
        Note over Nemesis: "Execute fault"
        Nemesis->>Test: "Apply disruption"
        Test-->>Nemesis: "Result"
        Nemesis-->>Core: "Completed op"
    end
    
    Core->>Nemesis: teardown!(test)
    Note over Nemesis: "Clean up and restore"
    Nemesis-->>Core: "Done"
```

**Operation Structure:**

Nemesis operations follow the standard Jepsen operation format:

| Field | Description | Example |
|-------|-------------|---------|
| `:type` | Always `:info` | `:info` |
| `:f` | Fault function identifier | `:start`, `:kill`, `:bump-clock` |
| `:value` | Operation-specific parameters | `[:majority]`, `{:n1 5000}` |
| `:process` | Process ID (for tracking) | `:nemesis` |

The `invoke!` method must return the operation with `:type` set to `:info` and preserve `:process` and `:f` fields unchanged.

Sources: [jepsen/src/jepsen/nemesis.clj:15-26](), [jepsen/src/jepsen/nemesis.clj:53-94]()

## Nemesis Composition

Multiple nemeses can be combined using the `compose` function, which routes operations to the appropriate child nemesis based on the `:f` value.

**Composition Architecture:**

```mermaid
graph TB
    Op["Operation<br/>{:f :kill}"] --> Compose["compose<br/>ReflCompose or MapCompose"]
    
    Compose --> FMap["f-map lookup"]
    FMap --> Route{"Route by :f"}
    
    Route -->|":kill"| DbNem["db-nemesis"]
    Route -->|":start-partition"| PartNem["partition-nemesis"]
    Route -->|":bump-clock"| ClockNem["clock-nemesis"]
    Route -->|":bitflip"| FileNem["file-corruption-nemesis"]
    
    DbNem --> Result1["Result op"]
    PartNem --> Result2["Result op"]
    ClockNem --> Result3["Result op"]
    FileNem --> Result4["Result op"]
    
    Result1 --> ComposeOut["Combined result"]
    Result2 --> ComposeOut
    Result3 --> ComposeOut
    Result4 --> ComposeOut
```

**Reflection-Based Composition:**

When all child nemeses implement `Reflection/fs`, `compose` automatically builds a routing table:

```clojure
(compose [partition-nemesis clock-nemesis db-nemesis])
```

The `ReflCompose` record builds a map from `:f` values to nemesis indices for efficient routing.

**Map-Based Composition:**

For explicit control, provide a map of `:f` mappings:

```clojure
(compose {{:split-start :start
           :split-stop  :stop} (partition-random-halves)
          {:kill :start} (hammer-time)})
```

The `MapCompose` record translates `:f` values before invoking child nemeses.

**f-map Transformation:**

The `f-map` function remaps `:f` values for symmetry with generator/f-map:

```clojure
(f-map (fn [f] [:network f]) partitioner)
; Accepts {:f [:network :start]} and calls partitioner with {:f :start}
```

Sources: [jepsen/src/jepsen/nemesis.clj:333-438](), [jepsen/src/jepsen/nemesis.clj:289-331]()

## Nemesis Package System

A **nemesis package** bundles a nemesis with its generator, final generator, and performance metrics. This abstraction simplifies building complex fault scenarios.

**Package Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `:nemesis` | `Nemesis` | The fault injection implementation |
| `:generator` | `Generator` | Produces nemesis operations during test |
| `:final-generator` | `Generator` | Cleanup operations at test end |
| `:perf` | `Set` | Performance metric specifications for visualization |

**Package Composition Flow:**

```mermaid
graph TB
    Opts["Options Map<br/>{:db db<br/>:faults #{:partition :kill :clock}<br/>:interval 10}"]
    
    Opts --> NemPkgs["nemesis-packages"]
    
    NemPkgs --> PartPkg["partition-package"]
    NemPkgs --> PacketPkg["packet-package"]
    NemPkgs --> DbPkg["db-package"]
    NemPkgs --> ClockPkg["clock-package"]
    NemPkgs --> FilePkg["file-corruption-package"]
    
    PartPkg --> Compose["compose-packages"]
    PacketPkg --> Compose
    DbPkg --> Compose
    ClockPkg --> Compose
    FilePkg --> Compose
    
    Compose --> GenAny["gen/any<br/>(interleave generators)"]
    Compose --> NemCompose["n/compose<br/>(merge nemeses)"]
    Compose --> PerfUnion["set/union<br/>(merge perf specs)"]
    
    GenAny --> FinalPkg["Final Package"]
    NemCompose --> FinalPkg
    PerfUnion --> FinalPkg
```

**Creating a Package:**

```clojure
(require '[jepsen.nemesis.combined :as nc])

(nc/nemesis-package
  {:db       my-db
   :faults   #{:partition :kill :clock}
   :interval 10})
```

This returns a package with composed nemesis, interleaved generators, and combined performance metrics.

Sources: [jepsen/src/jepsen/nemesis/combined.clj:34-38](), [jepsen/src/jepsen/nemesis/combined.clj:501-512](), [jepsen/src/jepsen/nemesis/combined.clj:526-586]()

## Network Partitions

Network partitions isolate groups of nodes from communicating. The partition system uses a **grudge**: a map from nodes to the set of nodes they should not communicate with.

**Grudge Construction:**

```mermaid
graph LR
    Nodes["Nodes<br/>[n1 n2 n3 n4 n5]"] --> PartSpec["Partition Spec<br/>:majority"]
    
    PartSpec --> Grudge["grudge function"]
    
    Grudge --> Split["bisect<br/>[[n1 n2] [n3 n4 n5]]"]
    Split --> Complete["complete-grudge"]
    
    Complete --> GrudgeMap["Grudge Map<br/>{n1 #{n3 n4 n5}<br/>n2 #{n3 n4 n5}<br/>n3 #{n1 n2}<br/>n4 #{n1 n2}<br/>n5 #{n1 n2}}"]
    
    GrudgeMap --> NetDrop["net/drop-all!"]
    NetDrop --> IPTables["iptables rules"]
```

**Partition Specs:**

| Spec | Description | Use Case |
|------|-------------|----------|
| `:one` | Isolates single node | Split-brain scenarios |
| `:majority` | Clean majority/minority split | Quorum testing |
| `:minority-third` | Isolates up to 1/3 of nodes | Partition tolerance |
| `:majorities-ring` | Overlapping majorities | Complex consensus scenarios |
| `:primaries` | Isolates primary nodes | Leader election testing |

**Partitioner Implementation:**

The `partitioner` nemesis responds to `:start` and `:stop` operations:

```clojure
(defn partitioner
  ([] (partitioner nil))
  ([grudge]
   (reify Nemesis
     (invoke! [this test op]
       (case (:f op)
         :start (let [grudge (or (:value op) (grudge (:nodes test)))]
                  (net/drop-all! test grudge)
                  (assoc op :value [:isolated grudge]))
         :stop  (do (net/heal! (:net test) test)
                    (assoc op :value :network-healed)))))))
```

**Grudge Helper Functions:**

- `bisect` - Splits nodes in half: [jepsen/src/jepsen/nemesis.clj:112-115]()
- `split-one` - Isolates one node: [jepsen/src/jepsen/nemesis.clj:117-122]()
- `complete-grudge` - Computes mutual isolation: [jepsen/src/jepsen/nemesis.clj:124-136]()
- `bridge` - Creates bridge partition: [jepsen/src/jepsen/nemesis.clj:148-159]()
- `majorities-ring` - Overlapping majorities: [jepsen/src/jepsen/nemesis.clj:264-279]()

**Network Implementation:**

Low-level partition enforcement uses `iptables` to drop packets:

```clojure
(drop! [net test src dest]
  (on-nodes test [dest]
    (fn [test node]
      (su (exec :iptables :-A :INPUT :-s (control.net/ip src) 
                :-j :DROP :-w)))))
```

Sources: [jepsen/src/jepsen/nemesis.clj:161-187](), [jepsen/src/jepsen/nemesis/combined.clj:164-196](), [jepsen/src/jepsen/nemesis/combined.clj:198-226](), [jepsen/src/jepsen/nemesis/combined.clj:228-248](), [jepsen/src/jepsen/net.clj:176-233]()

## Clock Manipulation

Clock faults introduce time skew between nodes to test time-dependent logic. The clock nemesis uses compiled C programs for precise time control.

**Clock Operations:**

```mermaid
graph TB
    ClockNem["clock-nemesis"]
    
    ClockNem -->|":reset"| Reset["reset-time!<br/>ntpdate -b time.google.com"]
    ClockNem -->|":bump"| Bump["bump-time!<br/>/opt/jepsen/bump-time delta"]
    ClockNem -->|":strobe"| Strobe["strobe-time!<br/>/opt/jepsen/strobe-time<br/>delta period duration"]
    ClockNem -->|":check-offsets"| Check["current-offset<br/>Compare to local clock"]
    
    Reset --> NTP["NTP Sync"]
    Bump --> BumpC["bump-time.c<br/>Adjust by delta ms"]
    Strobe --> StrobeC["strobe-time.c<br/>Oscillate clock"]
    Check --> Offset["Clock offset in seconds"]
```

**Operation Examples:**

```clojure
; Reset nodes to NTP time
{:type :info, :f :reset, :value [:n1 :n2]}

; Bump clocks by delta milliseconds
{:type :info, :f :bump, :value {:n1 5000, :n2 -3000}}

; Strobe clock back and forth
{:type :info, :f :strobe, :value {:n1 {:delta 100
                                       :period 10
                                       :duration 30}}}

; Check current offsets
{:type :info, :f :check-offsets}
```

**Implementation Details:**

The nemesis compiles C source code on nodes during `setup!`:

1. Upload C source from resources: [jepsen/src/jepsen/nemesis/time.clj:18-22]()
2. Compile to `/opt/jepsen/`: [jepsen/src/jepsen/nemesis.clj:446-465]()
3. Execute during `invoke!`: [jepsen/src/jepsen/nemesis/time.clj:111-134]()

**NTP Handling:**

Before manipulating clocks, the nemesis disables NTP services to prevent automatic correction:

```clojure
(defn maybe-disable-ntp! []
  (c/su
    ; Disable systemd-timedated NTP management
    (try+ (c/exec :service :timedated :status)
          (c/exec :timedatectl :set-ntp :false)
          (catch [:type :jepsen.control/nonzero-exit] _))
    ; Stop ntpd service
    (try+ (c/exec :service :ntpd :stop)
          (catch [:type :jepsen.control/nonzero-exit] _))))
```

Sources: [jepsen/src/jepsen/nemesis/time.clj:84-145](), [jepsen/src/jepsen/nemesis/time.clj:41-64](), [jepsen/src/jepsen/nemesis/combined.clj:332-369]()

## Process Control

The DB nemesis manipulates database processes using the `jepsen.db` protocol methods. This enables testing of crash recovery, leadership changes, and availability during restarts.

**DB Nemesis Operations:**

```mermaid
graph TB
    DbNem["db-nemesis<br/>(reify Nemesis)"]
    
    DbNem -->|":start"| StartOp["db/start!<br/>Start process"]
    DbNem -->|":kill"| KillOp["db/kill!<br/>Kill process"]
    DbNem -->|":pause"| PauseOp["db/pause!<br/>SIGSTOP process"]
    DbNem -->|":resume"| ResumeOp["db/resume!<br/>SIGCONT process"]
    
    StartOp --> DB["Database Process"]
    KillOp --> DB
    PauseOp --> DB
    ResumeOp --> DB
    
    DbNem --> NodeSpec["Node Targeting<br/>db-nodes function"]
    NodeSpec --> One[":one - Single node"]
    NodeSpec --> Minority[":minority - < majority"]
    NodeSpec --> Majority[":majority - > half"]
    NodeSpec --> Primaries[":primaries - Primary nodes"]
    NodeSpec --> All[":all - All nodes"]
```

**Node Targeting:**

The `db-nodes` function interprets node specifications:

| Node Spec | Selection Logic |
|-----------|-----------------|
| `nil` | Random non-empty subset |
| `:one` | Single random node |
| `:minority` | Random minority (< majority) |
| `:majority` | Random majority (> half) |
| `:minority-third` | Up to but not including 1/3 |
| `:primaries` | Random subset of primaries |
| `:all` | All nodes |
| `["n1" "n2"]` | Specific nodes |

**Implementation:**

```clojure
(defn db-nemesis [db]
  (reify
    n/Nemesis
    (invoke! [this test op]
      (let [f (case (:f op)
                :start   db/start!
                :kill    db/kill!
                :pause   db/pause!
                :resume  db/resume!)
            nodes (db-nodes test db (:value op))
            res (c/on-nodes test nodes (partial f db))]
        (assoc op :value res)))))
```

**Generator Pattern:**

The db package creates flip-flop generators for automatic recovery:

```clojure
; Kill then start
(gen/flip-flop kill-op (gen/repeat start-op))

; Pause then resume  
(gen/flip-flop pause-op (gen/repeat resume-op))
```

Sources: [jepsen/src/jepsen/nemesis/combined.clj:72-100](), [jepsen/src/jepsen/nemesis/combined.clj:40-63](), [jepsen/src/jepsen/nemesis/combined.clj:102-162]()

## Packet Disruption

The packet nemesis shapes network traffic using Linux `tc` (traffic control) and `netem` (network emulation). This enables testing realistic network conditions.

**Packet Behaviors:**

```mermaid
graph TB
    PacketNem["packet-nemesis"]
    
    PacketNem --> Shape["net/shape!<br/>Configure tc/netem"]
    
    Shape --> Behaviors["Traffic Control Behaviors"]
    
    Behaviors --> Delay["delay<br/>:time :jitter :correlation<br/>:distribution"]
    Behaviors --> Loss["loss<br/>:percent :correlation"]
    Behaviors --> Corrupt["corrupt<br/>:percent :correlation"]
    Behaviors --> Duplicate["duplicate<br/>:percent :correlation"]
    Behaviors --> Reorder["reorder<br/>:percent :correlation"]
    Behaviors --> Rate["rate<br/>:rate (bandwidth limit)"]
    
    Shape --> TC["Linux tc qdisc"]
    TC --> Prio["prio qdisc<br/>Priority bands"]
    Prio --> Netem["netem qdisc<br/>Network emulation"]
    Netem --> Filter["tc filter<br/>Target specific IPs"]
```

**Behavior Configuration:**

Default values in `all-packet-behaviors`:

```clojure
{:delay     {:time         :50ms
             :jitter       :10ms
             :correlation  :25%
             :distribution :normal}
 :loss      {:percent      :20%
             :correlation  :75%}
 :corrupt   {:percent      :20%}
 :duplicate {:percent      :20%}
 :reorder   {:percent      :20%}
 :rate      {:rate         :1mbit}}
```

**Operation Format:**

```clojure
{:type  :info
 :f     :start-packet
 :value [[:one]                    ; Node spec
         {:delay {:time :100ms}    ; Behaviors
          :loss  {:percent :10%}}]}

{:type  :info
 :f     :stop-packet
 :value nil}
```

**TC Implementation:**

The implementation uses a priority qdisc with filtered netem rules:

```clojure
(su
  ; Root priority qdisc with 4 bands
  (exec tc :qdisc :add :dev dev
        :root :handle "1:" :prio :bands 4)
  ; Band 4 applies netem with behaviors
  (exec tc :qdisc :add :dev dev
        :parent "1:4" :handle "40:"
        :netem (behaviors->netem behavior))
  ; Filter traffic to target IPs into band 4
  (doseq [target targets]
    (exec tc :filter :add :dev dev :parent "1:0"
          :protocol :ip :u32 :match :ip :dst (control.net/ip target)
          :flowid "1:4")))
```

Sources: [jepsen/src/jepsen/nemesis/combined.clj:250-330](), [jepsen/src/jepsen/net.clj:67-94](), [jepsen/src/jepsen/net.clj:96-118](), [jepsen/src/jepsen/net.clj:120-162]()

## File Corruption

File corruption nemeses introduce data corruption to test recovery and validation mechanisms.

**Corruption Types:**

```mermaid
graph TB
    FileNem["file-corruption-nemesis"]
    
    FileNem -->|":bitflip"| Bitflip["bitflip<br/>Random bit corruption"]
    FileNem -->|":truncate"| Truncate["truncate-file<br/>Drop bytes from end"]
    
    Bitflip --> BitflipBin["bitflip binary<br/>/opt/jepsen/bitflip"]
    BitflipBin --> Spray["spray command<br/>Corrupt random bits"]
    
    Truncate --> TruncateCmd["truncate -c -s -N file<br/>Remove N bytes"]
    
    FileNem --> FileSelect["File Selection"]
    FileSelect --> Single["Single file path"]
    FileSelect --> Dir["Random file from directory"]
```

**Bitflip Nemesis:**

Uses the `bitflip` utility to corrupt random bits:

```clojure
(defrecord Bitflip []
  Nemesis
  (setup! [this test]
    (c/with-test-nodes test
      (c/su
        (cu/install-archive! 
          "https://github.com/aybabtme/bitflip/releases/download/v0.2.0/bitflip_0.2.0_Linux_x86_64.tar.gz" 
          bitflip-dir))))
  
  (invoke! [this test {:keys [value] :as op}]
    (c/on-nodes test (keys value)
      (fn flip [test node]
        (let [{:keys [file probability]} (get value node)
              file (if (cu/file? file) file (rand/nth (cu/ls-full file)))
              percent (* 100 probability)]
          (c/su
            (c/exec (str bitflip-dir "/bitflip")
                    :spray (format "percent:%.32f" percent) file)))))))
```

**Truncate Nemesis:**

Removes bytes from the end of files:

```clojure
(defn truncate-file []
  (reify Nemesis
    (invoke! [this test op]
      (let [plan (:value op)]
        (c/on-nodes test (keys plan)
          (fn [_ node]
            (let [{:keys [file drop]} (plan node)
                  file (if (cu/file? file) file (rand/nth (cu/ls-full file)))]
              (c/su
                (c/exec :truncate :-c :-s (str "-" drop) file))
              {:file file :drop drop})))))))
```

**Operation Format:**

```clojure
; Bitflip
{:type  :info
 :f     :bitflip
 :value {"n1" {:file "/var/lib/db/data"
               :probability 0.001}}}

; Truncate
{:type  :info
 :f     :truncate
 :value {"n1" {:file "/var/lib/db/log"
               :drop 64}}}
```

**File Selection:**

If `:file` is a directory, a random file is selected from it on each operation using `cu/ls-full`.

Sources: [jepsen/src/jepsen/nemesis.clj:559-593](), [jepsen/src/jepsen/nemesis.clj:595-642](), [jepsen/src/jepsen/nemesis/combined.clj:371-411](), [jepsen/src/jepsen/nemesis/combined.clj:413-476]()

## Additional Nemesis Utilities

**Validation Wrapper:**

The `validate` function wraps a nemesis to verify correct operation protocol compliance:

```clojure
(defrecord Validate [nemesis]
  Nemesis
  (invoke! [this test op]
    (let [op' (invoke! nemesis test op)
          problems (cond-> []
                     (not (map? op')) (conj "should be a map")
                     (not (#{:info} (:type op'))) (conj ":type should be :info")
                     (not= (:process op) (:process op')) (conj ":process should be the same")
                     (not= (:f op) (:f op')) (conj ":f should be the same"))]
      (when (seq problems)
        (throw+ {:type ::invalid-completion, :op op, :op' op', :problems problems}))
      op')))
```

**Timeout Wrapper:**

The `timeout` function wraps operations with a timeout:

```clojure
(defn timeout [timeout-ms nemesis]
  (reify Nemesis
    (invoke! [this test op]
      (util/timeout timeout-ms (assoc op :value :timeout)
                    (invoke! nemesis test op)))))
```

**Node Start/Stop Helper:**

The `node-start-stopper` helper simplifies building nemeses that target specific nodes:

```clojure
(defn node-start-stopper [targeter start! stop!]
  (let [nodes (atom nil)]
    (reify Nemesis
      (invoke! [this test op]
        (case (:f op)
          :start (let [ns (util/coll (targeter test (:nodes test)))]
                   (if (compare-and-set! nodes nil ns)
                     (c/on-nodes test ns start!)
                     "nemesis already disrupting"))
          :stop (if-let [ns @nodes]
                  (let [value (c/on-nodes test ns stop!)]
                    (reset! nodes nil)
                    value)
                  :not-started))))))
```

**Hammer Time:**

A convenience nemesis for pausing processes with SIGSTOP/SIGCONT:

```clojure
(defn hammer-time
  ([process] (hammer-time rand/nth process))
  ([targeter process]
   (node-start-stopper targeter
     (fn start [t n]
       (c/su (c/exec :killall :-s "STOP" process))
       [:paused process])
     (fn stop [t n]
       (c/su (c/exec :killall :-s "CONT" process))
       [:resumed process]))))
```

Sources: [jepsen/src/jepsen/nemesis.clj:90-94](), [jepsen/src/jepsen/nemesis.clj:96-110](), [jepsen/src/jepsen/nemesis.clj:498-541](), [jepsen/src/jepsen/nemesis.clj:543-557]()

## Performance Visualization

Nemesis packages include `:perf` specifications for visual timeline rendering. Each specification describes when a fault is active:

**Perf Specification Format:**

```clojure
{:name  "partition"        ; Display name
 :start #{:start-partition} ; Operations that start the fault
 :stop  #{:stop-partition}  ; Operations that stop the fault
 :fs    #{:some-op}         ; Instantaneous operations (optional)
 :color "#E9DCA0"}          ; Color for visualization
```

**Example Perf Specs:**

```clojure
; From partition-package
{:name  "partition"
 :start #{:start-partition}
 :stop  #{:stop-partition}
 :color "#E9DCA0"}

; From clock-package
{:name  "clock"
 :start #{:bump-clock}
 :stop  #{:reset-clock}
 :fs    #{:strobe-clock}
 :color "#A0E9E3"}

; From db-package
{:name  "kill"
 :start #{:kill}
 :stop  #{:start}
 :color "#E9A4A0"}
```

The checker system uses these specifications to overlay fault activity on performance graphs, showing correlation between faults and system behavior.

Sources: [jepsen/src/jepsen/nemesis/combined.clj:245-248](), [jepsen/src/jepsen/nemesis/combined.clj:365-369](), [jepsen/src/jepsen/nemesis/combined.clj:155-162](), [jepsen/src/jepsen/nemesis/combined.clj:478-488]()

---

# Page: Remote Execution and System Management

# Remote Execution and System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [antithesis/composer/check](antithesis/composer/check)
- [antithesis/composer/op](antithesis/composer/op)
- [antithesis/src/jepsen/antithesis/composer.clj](antithesis/src/jepsen/antithesis/composer.clj)
- [antithesis/test/jepsen/antithesis/composer_test.clj](antithesis/test/jepsen/antithesis/composer_test.clj)
- [jepsen/src/jepsen/control.clj](jepsen/src/jepsen/control.clj)
- [jepsen/src/jepsen/control/clj_ssh.clj](jepsen/src/jepsen/control/clj_ssh.clj)
- [jepsen/src/jepsen/control/core.clj](jepsen/src/jepsen/control/core.clj)
- [jepsen/src/jepsen/control/docker.clj](jepsen/src/jepsen/control/docker.clj)
- [jepsen/src/jepsen/control/k8s.clj](jepsen/src/jepsen/control/k8s.clj)
- [jepsen/src/jepsen/control/net.clj](jepsen/src/jepsen/control/net.clj)
- [jepsen/src/jepsen/control/sshj.clj](jepsen/src/jepsen/control/sshj.clj)
- [jepsen/src/jepsen/control/util.clj](jepsen/src/jepsen/control/util.clj)
- [jepsen/src/jepsen/db.clj](jepsen/src/jepsen/db.clj)
- [jepsen/src/jepsen/os/debian.clj](jepsen/src/jepsen/os/debian.clj)
- [jepsen/src/jepsen/role.clj](jepsen/src/jepsen/role.clj)
- [jepsen/test/jepsen/control/net_test.clj](jepsen/test/jepsen/control/net_test.clj)
- [jepsen/test/jepsen/control/util_test.clj](jepsen/test/jepsen/control/util_test.clj)
- [jepsen/test/jepsen/control_test.clj](jepsen/test/jepsen/control_test.clj)
- [jepsen/test/jepsen/db_test.clj](jepsen/test/jepsen/db_test.clj)
- [jepsen/test/jepsen/role_test.clj](jepsen/test/jepsen/role_test.clj)

</details>



This document provides an overview of how Jepsen controls remote nodes, manages system configuration, and orchestrates database lifecycles. It covers the core abstractions and layered architecture that enable Jepsen to execute commands, transfer files, and coordinate distributed system testing across multiple nodes.

For detailed information about specific subsystems, see:
- Remote control implementation details: [3.1](#3.1)
- Database lifecycle management: [3.2](#3.2)  
- Operating system configuration: [3.3](#3.3)

## Architecture Overview

Jepsen's remote execution system uses a layered architecture that separates high-level operations from transport-specific implementations:

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        Core["jepsen.core/run!"]
        TestMap["Test Map<br/>:nodes, :sessions, :db, :os"]
    end
    
    subgraph "High-Level Control API"
        ExecAPI["jepsen.control<br/>exec, upload, download<br/>cd, sudo, su"]
        UtilAPI["jepsen.control.util<br/>install-archive!<br/>start-daemon!<br/>stop-daemon!"]
    end
    
    subgraph "Session Management"
        Sessions["Session Bindings<br/>*host*, *session*<br/>*dir*, *sudo*"]
        WithNodes["with-nodes<br/>with-all-nodes"]
    end
    
    subgraph "Remote Protocol"
        Protocol["Remote Protocol<br/>connect, disconnect!<br/>execute!, upload!<br/>download!"]
    end
    
    subgraph "Transport Implementations"
        SSHJ["SSHJRemote<br/>default"]
        CljSSH["clj-ssh Remote<br/>legacy"]
        Docker["DockerRemote<br/>docker exec"]
        K8s["K8sRemote<br/>kubectl exec"]
    end
    
    subgraph "Node Management"
        OS["jepsen.os/OS<br/>setup!, teardown!"]
        DB["jepsen.db/DB<br/>setup!, teardown!<br/>kill!, start!"]
    end
    
    Core --> TestMap
    TestMap --> WithNodes
    TestMap --> OS
    TestMap --> DB
    
    ExecAPI --> Sessions
    UtilAPI --> ExecAPI
    OS --> ExecAPI
    DB --> ExecAPI
    
    WithNodes --> Sessions
    Sessions --> Protocol
    
    Protocol --> SSHJ
    Protocol --> CljSSH
    Protocol --> Docker
    Protocol --> K8s
    
    SSHJ -.SSH.-> Nodes["Target Nodes<br/>n1, n2, n3..."]
    CljSSH -.SSH.-> Nodes
    Docker -.docker exec.-> Nodes
    K8s -.kubectl exec.-> Nodes
```

Sources: [jepsen/src/jepsen/control.clj:1-364](), [jepsen/src/jepsen/control/core.clj:1-178](), [jepsen/src/jepsen/db.clj:1-227](), [jepsen/src/jepsen/os/debian.clj:1-193]()

## The Remote Protocol

The `jepsen.control.core/Remote` protocol defines the core abstraction for remote operations. All transport implementations must implement these five methods:

| Method | Purpose |
|--------|---------|
| `connect` | Establish a connection to a remote node |
| `disconnect!` | Close an existing connection |
| `execute!` | Run a shell command and return results |
| `upload!` | Copy local files to remote node |
| `download!` | Copy remote files to local machine |

Each method receives a **context map** containing execution parameters:

```
Context Map:
  :dir           - Working directory for commands
  :sudo          - User to execute commands as
  :sudo-password - Password for sudo authentication (if needed)
```

Sources: [jepsen/src/jepsen/control/core.clj:9-64]()

## Connection and Session Management

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Test as "Test Orchestration"
    participant Control as "jepsen.control"
    participant Remote as "Remote Implementation"
    participant Node as "Target Node"
    
    Test->>Control: with-ssh {:username, :password...}
    Test->>Remote: connect(conn-spec)
    Remote->>Node: Establish connection
    Remote-->>Test: session object
    
    Note over Test,Node: Session stored in test :sessions map
    
    Test->>Control: with-node test node
    Control->>Control: Bind *host*, *session*
    Test->>Control: exec :whoami
    Control->>Remote: execute!(session, ctx, action)
    Remote->>Node: Run command
    Node-->>Remote: {:exit 0 :out "root" :err ""}
    Remote-->>Test: result
    
    Test->>Remote: disconnect!(session)
    Remote->>Node: Close connection
```

Sessions are established during test setup and stored in the test map's `:sessions` field, which maps node names to `Remote` objects. The `with-node` macro binds the appropriate session to dynamic variables for subsequent operations.

Sources: [jepsen/src/jepsen/control.clj:230-284](), [jepsen/src/jepsen/control/sshj.clj:119-145]()

### Dynamic Binding Variables

The `jepsen.control` namespace uses dynamic bindings to track execution context:

| Variable | Purpose | Default |
|----------|---------|---------|
| `*host*` | Current target hostname | `nil` |
| `*session*` | Current Remote session | `nil` |
| `*dir*` | Working directory | `"/"` |
| `*sudo*` | User to sudo to | `nil` |
| `*username*` | SSH username | `"root"` |
| `*password*` | SSH password | `"root"` |
| `*port*` | SSH port | `22` |
| `*remote*` | Remote implementation | `ssh` (SSHJ) |

These bindings are established by macros like `with-ssh`, `with-session`, and `with-node`.

Sources: [jepsen/src/jepsen/control.clj:44-57]()

## Transport Implementations

### SSHJ (Default)

The default transport uses the SSHJ library for SSH connections:

- **Implementation**: `jepsen.control.sshj/SSHJRemote`
- **Concurrency limit**: 6 concurrent channels per connection
- **Authentication**: Public key (with agent support), then username/password fallback
- **Optimizations**: Native `scp` for file transfers

Sources: [jepsen/src/jepsen/control/sshj.clj:1-211](), [jepsen/src/jepsen/control/sshj.clj:196-202]()

### clj-ssh (Legacy)

Alternative SSH implementation using clj-ssh:

- **Implementation**: `jepsen.control.clj-ssh/Remote`
- **Concurrency limit**: 8 concurrent channels per connection
- **Access**: `jepsen.control/clj-ssh`

Sources: [jepsen/src/jepsen/control/clj_ssh.clj:1-102](), [jepsen/src/jepsen/control.clj:35-41]()

### Docker

For containerized testing environments:

- **Implementation**: `jepsen.control.docker/DockerRemote`
- **Operations**: Uses `docker exec` and `docker cp`
- **Node resolution**: Resolves container IDs from host:port mappings

Sources: [jepsen/src/jepsen/control/docker.clj:1-93]()

### Kubernetes

For testing in Kubernetes clusters:

- **Implementation**: `jepsen.control.k8s/K8sRemote`
- **Operations**: Uses `kubectl exec` and `kubectl cp`
- **Configuration**: Supports custom context and namespace

Sources: [jepsen/src/jepsen/control/k8s.clj:1-112]()

## Core Operations

### Command Execution

The `exec` function is the primary interface for running remote commands:

```clojure
(c/exec :whoami)                    ; Simple command
(c/exec :echo "hello" :> "/tmp/f")  ; With redirection
(c/exec :ls :-la "/var/log")        ; With flags
```

Command construction flow:

```mermaid
graph LR
    Args["Arguments<br/>:ls :-la /tmp"] --> Escape["escape<br/>Shell escaping"]
    Escape --> Command["Command String<br/>'ls -la /tmp'"]
    Command --> WrapCD["wrap-cd<br/>Prepend 'cd /dir;'"]
    WrapCD --> WrapSudo["wrap-sudo<br/>Wrap in sudo if needed"]
    WrapSudo --> SSH["ssh*<br/>Execute via Remote"]
    SSH --> Throw["throw-on-nonzero-exit<br/>Check exit code"]
    Throw --> Stdout["just-stdout<br/>Extract output"]
```

Sources: [jepsen/src/jepsen/control.clj:155-161](), [jepsen/src/jepsen/control.clj:107-118](), [jepsen/src/jepsen/control.clj:125-153]()

### File Transfer

Upload and download operations use the Remote protocol:

```clojure
(c/upload "local.txt" "/remote/path")
(c/download "/remote/log" "local-dir")
(c/upload-resource! "resource.conf" "/etc/app.conf")
```

Sources: [jepsen/src/jepsen/control.clj:171-193]()

### Context Management

Macros modify execution context for nested operations:

```clojure
(c/cd "/var/log"
  (c/exec :ls))  ; Executes in /var/log

(c/sudo "nobody"
  (c/exec :id))  ; Runs as nobody

(c/su  ; sudo root
  (c/exec :systemctl :restart :nginx))
```

Sources: [jepsen/src/jepsen/control.clj:207-228]()

## Parallel Node Operations

### with-nodes Pattern

Execute operations across multiple nodes concurrently:

```mermaid
graph TB
    Test["Test Map<br/>:nodes [n1 n2 n3 n4 n5]<br/>:sessions {n1->sess1...}"]
    WithNodes["with-nodes* test nodes f"]
    
    Test --> WithNodes
    
    WithNodes --> Thread1["Thread: n1<br/>with-session n1 sess1<br/>(f n1)"]
    WithNodes --> Thread2["Thread: n2<br/>with-session n2 sess2<br/>(f n2)"]
    WithNodes --> Thread3["Thread: n3<br/>with-session n3 sess3<br/>(f n3)"]
    
    Thread1 --> Result["Result Map<br/>{n1 result1<br/>n2 result2<br/>n3 result3}"]
    Thread2 --> Result
    Thread3 --> Result
```

Usage examples:

```clojure
; Execute on all nodes
(c/with-all-nodes test
  (c/exec :hostname))

; Execute on specific nodes
(c/with-nodes test [:n1 :n2]
  (c/exec :uptime))

; Function-based form
(c/with-nodes* test nodes
  (fn [node]
    (c/exec :df :-h)))
```

Sources: [jepsen/src/jepsen/control.clj:285-323]()

## Utility Functions

The `jepsen.control.util` namespace provides high-level operations built on the core control API:

### Software Installation

| Function | Purpose |
|----------|---------|
| `install-archive!` | Download and extract tarball/zip to destination |
| `wget!` | Download file via wget with retry logic |
| `cached-wget!` | Download with caching in `/tmp/jepsen/wget-cache` |

### Daemon Management

| Function | Purpose |
|----------|---------|
| `start-daemon!` | Start daemon with `start-stop-daemon` |
| `stop-daemon!` | Stop daemon by pidfile or process name |
| `daemon-running?` | Check if daemon is alive via pidfile |
| `signal!` | Send signal to named process |

### File Operations

| Function | Purpose |
|----------|---------|
| `file?` | Check if path is a regular file |
| `exists?` | Check if path exists |
| `ls` | List directory entries with options |
| `write-file!` | Write string to file |
| `tmp-file!` | Create temporary file |
| `tmp-dir!` | Create temporary directory |

Sources: [jepsen/src/jepsen/control/util.clj:1-487]()

## Integration with Test Lifecycle

Remote execution integrates with test phases through the DB and OS protocols:

```mermaid
sequenceDiagram
    participant Core as "jepsen.core/run!"
    participant Sessions as "with-sessions"
    participant OS as "jepsen.os/OS"
    participant DB as "jepsen.db/DB"
    participant Control as "jepsen.control"
    
    Note over Core: Preparation Phase
    Core->>Sessions: Open SSH connections
    Sessions->>Control: connect for each node
    Control-->>Sessions: sessions map
    
    Core->>OS: with-os test
    loop For each node
        OS->>Control: with-node test node
        OS->>Control: setup! test node
        Control->>Control: exec commands
    end
    
    Core->>DB: with-db test
    loop For each node
        DB->>Control: with-node test node
        DB->>Control: setup! test node
        Control->>Control: exec, upload, etc.
    end
    
    Note over Core: Execution Phase
    Note over Core: (operations run)
    
    Note over Core: Teardown Phase
    Core->>DB: db/teardown!
    Core->>OS: os/teardown!
    Core->>Sessions: Close connections
```

Sources: [jepsen/src/jepsen/db.clj:162-199]()

## Role-Based Node Management

For heterogeneous clusters where nodes have different roles (e.g., coordinator nodes vs storage nodes), the `jepsen.role` namespace provides utilities:

### Role Assignment

Tests define roles in the `:roles` map:

```clojure
{:nodes ["n1" "n2" "n3" "n4" "n5"]
 :roles {:coordinator ["n1"]
         :worker      ["n2" "n3" "n4" "n5"]}}
```

### Role-Aware Components

The namespace provides wrappers that restrict operations to specific roles:

| Component | Purpose |
|-----------|---------|
| `jepsen.role/db` | DB that dispatches to role-specific DBs |
| `restrict-client` | Client that connects only to specific role nodes |
| `restrict-nemesis` | Nemesis that operates on specific role nodes |

Example DB with roles:

```clojure
(def db
  (role/db
    {:zookeeper (zk-db)
     :kafka     (kafka-db)}))

; When setup! is called on node "n1" with role :zookeeper,
; it calls (zk-db)'s setup! with a restricted test map
; containing only zookeeper nodes
```

Sources: [jepsen/src/jepsen/role.clj:1-174]()

## Error Handling and Retry Logic

### Automatic Retry

The remote implementations include automatic retry for transient failures:

```mermaid
graph TD
    Execute["execute! action"] --> Try["Attempt operation"]
    Try --> Success{"Success?"}
    Success -->|Yes| Return["Return result"]
    Success -->|No| Error["Check error type"]
    
    Error --> Recoverable{"Recoverable?<br/>Session down<br/>Packet corrupt<br/>Connection error"}
    
    Recoverable -->|Yes| Retries{"Retries < 5?"}
    Recoverable -->|No| Throw["Throw exception"]
    
    Retries -->|Yes| Backoff["Exponential backoff"]
    Retries -->|No| Throw
    
    Backoff --> Try
```

Retry is configured via `*retries*` dynamic variable (default: 5 attempts).

Sources: [jepsen/src/jepsen/control/sshj.clj:88-112](), [jepsen/src/jepsen/control.clj:57]()

### Exception Types

Control operations throw structured exceptions:

| Exception Type | When Thrown |
|----------------|-------------|
| `:jepsen.control/session-error` | Failed to establish SSH connection |
| `:jepsen.control/ssh-failed` | SSH operation failed (retryable) |
| `:jepsen.control/nonzero-exit` | Command exited with non-zero status |
| `:jepsen.control/dummy` | Dummy mode enabled (no real execution) |
| `:jepsen.control/no-session-available` | No session bound in dynamic scope |

Sources: [jepsen/src/jepsen/control/core.clj:161-177](), [jepsen/src/jepsen/control.clj:134-140]()

## Network Utilities

The `jepsen.control.net` namespace provides network-related control operations:

| Function | Purpose |
|----------|---------|
| `reachable?` | Test if node is reachable via ping |
| `local-ip` | Get local node's IP address |
| `ip` | Resolve hostname to IP (memoized) |
| `control-ip` | Get control node's IP as seen by DB node |

IP resolution attempts local DNS first, then falls back to remote `getent`:

```clojure
(cn/ip "n1")           ; => "192.168.1.101"
(cn/control-ip)        ; => "192.168.1.1" (from DB node perspective)
```

Sources: [jepsen/src/jepsen/control/net.clj:1-79]()

## Concurrency and Performance

### Channel Limits

SSH connections have limited concurrent channels. Implementations use semaphores to prevent exceeding these limits:

- **SSHJ**: 6 concurrent operations per connection
- **clj-ssh**: 8 concurrent operations per connection

### SCP Optimization

File transfers automatically fall back to native `scp` command for better performance than SFTP:

```clojure
; Automatically uses native scp if available
(c/upload "large-file.tar.gz" "/remote/path")
```

Sources: [jepsen/src/jepsen/control/sshj.clj:196-202](), [jepsen/src/jepsen/control/clj_ssh.clj:87-93]()

---

# Page: Remote Control System

# Remote Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/control.clj](jepsen/src/jepsen/control.clj)
- [jepsen/src/jepsen/control/clj_ssh.clj](jepsen/src/jepsen/control/clj_ssh.clj)
- [jepsen/src/jepsen/control/core.clj](jepsen/src/jepsen/control/core.clj)
- [jepsen/src/jepsen/control/docker.clj](jepsen/src/jepsen/control/docker.clj)
- [jepsen/src/jepsen/control/k8s.clj](jepsen/src/jepsen/control/k8s.clj)
- [jepsen/src/jepsen/control/sshj.clj](jepsen/src/jepsen/control/sshj.clj)
- [jepsen/src/jepsen/control/util.clj](jepsen/src/jepsen/control/util.clj)
- [jepsen/test/jepsen/control/util_test.clj](jepsen/test/jepsen/control/util_test.clj)
- [jepsen/test/jepsen/control_test.clj](jepsen/test/jepsen/control_test.clj)

</details>



## Purpose and Scope

The Remote Control System provides Jepsen's abstraction for executing commands, uploading files, and downloading files on remote database nodes. It supports multiple transport mechanisms including SSH (via SSHJ or clj-ssh), Docker containers, and Kubernetes pods. This system is used throughout Jepsen's test lifecycle for database setup, fault injection, and teardown operations.

For information about how this system is used to manage database lifecycles, see [Database Management](#3.2). For OS-level setup operations, see [Operating System Setup](#3.3).

**Sources:** [jepsen/src/jepsen/control.clj:1-8](), [jepsen/src/jepsen/control/core.clj:1-7]()

## Core Concepts

### Remote Protocol

The `Remote` protocol defines the interface for all remote execution implementations. It provides four core operations:

| Operation | Description | Return Value |
|-----------|-------------|--------------|
| `connect` | Establish connection to a node | Connected Remote instance |
| `disconnect!` | Close connection to a node | nil |
| `execute!` | Run a shell command | Map with `:exit`, `:out`, `:err` |
| `upload!` | Copy local files to remote node | nil |
| `download!` | Copy remote files to local machine | nil |

```mermaid
graph TB
    Protocol["Remote Protocol<br/>jepsen.control.core"]
    
    subgraph "Protocol Methods"
        Connect["connect<br/>(conn-spec → Remote)"]
        Disconnect["disconnect!<br/>(Remote → nil)"]
        Execute["execute!<br/>(context, action → result)"]
        Upload["upload!<br/>(local-paths, remote-path)"]
        Download["download!<br/>(remote-paths, local-path)"]
    end
    
    subgraph "Implementations"
        SSHJ["SSHJRemote<br/>jepsen.control.sshj"]
        CljSSH["Remote<br/>jepsen.control.clj-ssh"]
        Docker["DockerRemote<br/>jepsen.control.docker"]
        K8s["K8sRemote<br/>jepsen.control.k8s"]
    end
    
    Protocol --> Connect
    Protocol --> Disconnect
    Protocol --> Execute
    Protocol --> Upload
    Protocol --> Download
    
    Connect -.-> SSHJ
    Connect -.-> CljSSH
    Connect -.-> Docker
    Connect -.-> K8s
    
    Disconnect -.-> SSHJ
    Disconnect -.-> CljSSH
    Disconnect -.-> Docker
    Disconnect -.-> K8s
    
    Execute -.-> SSHJ
    Execute -.-> CljSSH
    Execute -.-> Docker
    Execute -.-> K8s
```

**Sources:** [jepsen/src/jepsen/control/core.clj:9-64]()

### Connection Specification

Connection specifications are maps containing the parameters needed to establish a connection:

```clojure
{:host                     "n1"
 :port                     22
 :username                 "root"
 :password                 "root"
 :private-key-path         "/path/to/key"
 :strict-host-key-checking :yes}
```

These specifications are constructed from dynamic variables in `jepsen.control` via the `conn-spec` function.

**Sources:** [jepsen/src/jepsen/control.clj:59-74]()

### Dynamic Session State

Jepsen uses dynamic variables to maintain session state across nested function calls. This allows control operations to implicitly use the current host and connection without passing them explicitly:

| Variable | Purpose | Default |
|----------|---------|---------|
| `*host*` | Current hostname | nil |
| `*session*` | Current Remote instance | nil |
| `*dir*` | Working directory | "/" |
| `*sudo*` | User to sudo to | nil |
| `*sudo-password*` | Password for sudo | nil |
| `*username*` | SSH username | "root" |
| `*password*` | SSH password | "root" |
| `*port*` | SSH port | 22 |
| `*remote*` | Remote implementation | `ssh` (SSHJ) |
| `*retries*` | Connection retry count | 5 |

```mermaid
graph LR
    subgraph "Dynamic Bindings"
        Host["*host*<br/>n1"]
        Session["*session*<br/>SSHJRemote instance"]
        Dir["*dir*<br/>/opt/db"]
        Sudo["*sudo*<br/>dbuser"]
    end
    
    subgraph "Context Construction"
        ConnSpec["conn-spec<br/>{:host, :port, ...}"]
        CmdContext["cmd-context<br/>{:dir, :sudo, ...}"]
    end
    
    subgraph "Operations"
        Exec["exec<br/>Run command"]
        Upload["upload<br/>Copy file"]
        CD["cd<br/>Change dir"]
        SudoMacro["sudo<br/>Change user"]
    end
    
    Host --> ConnSpec
    Session --> Exec
    Dir --> CmdContext
    Sudo --> CmdContext
    
    ConnSpec --> Session
    CmdContext --> Exec
    
    CD --> Dir
    SudoMacro --> Sudo
    Exec --> Upload
```

**Sources:** [jepsen/src/jepsen/control.clj:44-57](), [jepsen/src/jepsen/control.clj:59-83]()

### Command Execution Pipeline

Commands flow through a series of transformations before execution:

```mermaid
graph TB
    Input["User Command<br/>:echo 'hello'"]
    
    Escape["escape<br/>Shell escaping"]
    WrapCD["wrap-cd<br/>Prepend 'cd /dir'"]
    WrapSudo["wrap-sudo<br/>Wrap in sudo"]
    WrapTrace["wrap-trace<br/>Log if tracing"]
    
    SSH["ssh*<br/>Execute via Remote"]
    Result["Result<br/>{:exit, :out, :err}"]
    Throw["throw-on-nonzero-exit<br/>Check exit code"]
    JustStdout["just-stdout<br/>Extract stdout"]
    
    Input --> Escape
    Escape --> WrapCD
    WrapCD --> WrapSudo
    WrapSudo --> WrapTrace
    WrapTrace --> SSH
    SSH --> Result
    Result --> Throw
    Throw --> JustStdout
```

**Sources:** [jepsen/src/jepsen/control.clj:107-161](), [jepsen/src/jepsen/control/core.clj:148-159]()

## SSH Implementations

### SSHJ (Default)

The SSHJ implementation is the default and recommended SSH backend. It uses the [net.schmizz.sshj](https://github.com/hierynomus/sshj) library.

#### Architecture

```mermaid
graph TB
    subgraph "SSHJRemote Record"
        ConcLimit["concurrency-limit<br/>6 channels"]
        ConnSpec["conn-spec<br/>Connection params"]
        Client["SSHClient<br/>SSHJ client instance"]
        Semaphore["Semaphore<br/>Controls concurrency"]
    end
    
    subgraph "Authentication Methods"
        PrivKey["Private Key<br/>From :private-key-path"]
        Agent["SSH Agent<br/>AgentProxy"]
        StdKeys["Standard Keys<br/>id_rsa, id_dsa"]
        Password["Username/Password"]
    end
    
    subgraph "Operations"
        Session["Start Session<br/>client.startSession"]
        ExecCmd["Execute Command<br/>session.exec"]
        SFTP["SFTP Client<br/>client.newSFTPClient"]
    end
    
    ConnSpec --> Client
    
    PrivKey --> Client
    Agent --> Client
    StdKeys --> Client
    Password --> Client
    
    Client --> Session
    Session --> ExecCmd
    Client --> SFTP
    
    Semaphore --> Session
    ConcLimit --> Semaphore
```

**Sources:** [jepsen/src/jepsen/control/sshj.clj:114-211](), [jepsen/src/jepsen/control/sshj.clj:46-75]()

#### Key Features

**Concurrency Limiting:** SSHJ limits concurrent channels to 6 per connection to avoid hitting OpenSSH's default limit of 10. This prevents channel exhaustion during high-concurrency operations:

```clojure
(def concurrency-limit
  "OpenSSH has a standard limit of 10 concurrent channels per connection.
  However, commands run in quick succession with 10 concurrent *also* seem to
  blow out the channel limit--perhaps there's an asynchronous channel teardown
  process. We set the limit a bit lower here."
  6)
```

**EOF Handling:** SSHJ has a bug where it doesn't send EOF when closing stdin, causing commands to hang. The implementation works around this by manually sending an EOF message:

```clojure
(defn send-eof!
  [^SSHClient client, ^Session session]
  (.. client
      getTransport
      (write (.. (SSHPacket. Message/CHANNEL_EOF)
                 (putUInt32 (.getRecipient session))))))
```

**Sources:** [jepsen/src/jepsen/control/sshj.clj:196-202](), [jepsen/src/jepsen/control/sshj.clj:77-86]()

#### Error Handling

SSHJ exceptions are caught and remapped to Jepsen's error types. The implementation preserves `InterruptedException` and `InterruptedIOException` for proper thread cancellation:

```mermaid
graph TB
    Execute["execute! called"]
    
    TryBlock["Try block<br/>Acquire semaphore<br/>Start session<br/>Execute command"]
    
    Exception["SSHJ Exception"]
    
    CheckInterrupt{"InterruptedException<br/>or<br/>InterruptedIOException?"}
    
    Rethrow["Rethrow<br/>Preserve interrupt"]
    
    WrapError["throw+<br/>{:type :jepsen.control/ssh-failed}"]
    
    Release["Release semaphore<br/>in finally block"]
    
    Execute --> TryBlock
    TryBlock --> Exception
    Exception --> CheckInterrupt
    CheckInterrupt -->|Yes| Rethrow
    CheckInterrupt -->|No| WrapError
    TryBlock --> Release
    Exception --> Release
```

**Sources:** [jepsen/src/jepsen/control/sshj.clj:88-112](), [jepsen/src/jepsen/control/sshj.clj:150-178]()

### clj-ssh (Alternative)

The clj-ssh implementation uses the [clj-ssh](https://github.com/clj-commons/clj-ssh) library, which wraps JSch. It was the original SSH backend and remains available as an alternative.

#### Key Differences from SSHJ

| Aspect | SSHJ | clj-ssh |
|--------|------|---------|
| Library | net.schmizz.sshj | clj-ssh/JSch |
| Concurrency Limit | 6 | 8 |
| Default | Yes (as of recent versions) | No |
| SSH Agent | Custom AgentProxy | Built-in agent support |
| Performance | Faster | Slower |

**Agent Caching:** The clj-ssh implementation caches the SSH agent in a delay to avoid expensive repeated initialization:

```clojure
(def clj-ssh-agent
  "Acquiring an SSH agent is expensive and involves a global lock; we save the
  agent and re-use it to speed things up."
  (delay (ssh/ssh-agent {})))
```

**Sources:** [jepsen/src/jepsen/control/clj_ssh.clj:11-29](), [jepsen/src/jepsen/control/clj_ssh.clj:87-101]()

## Connection Management

### Session Lifecycle

Sessions are managed through macros that establish bindings and ensure proper cleanup:

```mermaid
sequenceDiagram
    participant Test as Test
    participant WithSSH as with-ssh
    participant Session as session fn
    participant Remote as Remote impl
    participant WithSession as with-session
    participant Code as User code
    participant Disconnect as disconnect
    
    Test->>WithSSH: Bind SSH config
    WithSSH->>Session: Create session
    Session->>Remote: connect(conn-spec)
    Remote-->>Session: Connected Remote
    Session->>WithSession: Bind *host*, *session*
    WithSession->>Code: Execute body
    Code-->>WithSession: Return value
    WithSession->>Disconnect: Finally block
    Disconnect->>Remote: disconnect!()
    Remote-->>Disconnect: Closed
```

**Sources:** [jepsen/src/jepsen/control.clj:230-334]()

### Retry Logic

The retry system is implemented as a wrapper around Remote implementations. It provides automatic retries with exponential backoff for transient failures.

While the specific retry implementation isn't in the provided files, references to it appear in the remote construction:

```clojure
(defn remote
  "Constructs an SSHJ remote."
  []
  (-> (SSHJRemote. concurrency-limit nil nil nil)
      ; We *can* use our own SCP, but shelling out is faster.
      scp/remote
      retry/remote))
```

The system retries operations up to `*retries*` times (default 5) when encountering packet corruption or connection errors.

**Sources:** [jepsen/src/jepsen/control/sshj.clj:204-210](), [jepsen/src/jepsen/control.clj:57]()

### Reconnection Handling

Reconnection logic is managed by the `jepsen.control.reconnect` namespace (not provided in files, but referenced). It uses read-write locks to coordinate reconnection attempts across threads, ensuring that only one thread attempts to reconnect at a time while others wait.

**Sources:** [jepsen/src/jepsen/control/sshj.clj:9]()

## Alternative Transports

### Docker Transport

The Docker transport executes commands via `docker exec` and copies files via `docker cp`. It's useful for development and testing scenarios where databases run in containers.

```mermaid
graph TB
    subgraph "DockerRemote"
        ContainerID["container-id<br/>Resolved from host:port"]
    end
    
    subgraph "Host Resolution"
        Host["Host string<br/>localhost:30404"]
        DockerPS["docker ps<br/>List containers"]
        AWK["awk<br/>Extract container ID"]
        Validate["Validate<br/>12-char hex"]
    end
    
    subgraph "Operations"
        Exec["docker exec<br/>container-id sh -c cmd"]
        CPTo["docker cp<br/>local → container:remote"]
        CPFrom["docker cp<br/>container:remote → local"]
    end
    
    Host --> DockerPS
    DockerPS --> AWK
    AWK --> Validate
    Validate --> ContainerID
    
    ContainerID --> Exec
    ContainerID --> CPTo
    ContainerID --> CPFrom
```

**Container ID Resolution:** The Docker transport uses a workaround for a Docker bug by parsing `docker ps` output:

```clojure
(defn resolve-container-id
  "Takes a host, e.g. `localhost:30404`, and resolves the Docker container id
  exposing that port. Due to a bug in Docker
  (https://github.com/moby/moby/pull/40442) this is more difficult than it
  should be."
  [host]
  (if-let [[_address port] (str/split host #":")]
    (let [ps (:out (sh "docker" "ps"))
          cid (-> (sh "awk" (str "/" port "/ { print $1 }") :in ps)
                  :out
                  str/trim-newline)]
      ...)))
```

**Sources:** [jepsen/src/jepsen/control/docker.clj:1-93](), [jepsen/src/jepsen/control/docker.clj:14-28]()

### Kubernetes Transport

The Kubernetes transport uses `kubectl exec` and `kubectl cp` to interact with pods. It supports custom contexts and namespaces.

```mermaid
graph TB
    subgraph "K8sRemote"
        Context["context<br/>--context=value"]
        Namespace["namespace<br/>--namespace=value"]
        PodName["pod-name<br/>From :host"]
    end
    
    subgraph "Operations"
        KubectlExec["kubectl exec<br/>pod-name -- sh -c cmd"]
        KubectlCPTo["kubectl cp<br/>local pod:remote"]
        KubectlCPFrom["kubectl cp<br/>pod:remote local"]
    end
    
    Context --> KubectlExec
    Namespace --> KubectlExec
    PodName --> KubectlExec
    
    Context --> KubectlCPTo
    Namespace --> KubectlCPTo
    PodName --> KubectlCPTo
    
    Context --> KubectlCPFrom
    Namespace --> KubectlCPFrom
    PodName --> KubectlCPFrom
```

**Parameter Construction:** The K8s transport conditionally includes context and namespace parameters:

```clojure
(defn- or-parameter
  "A helper function that encodes a parameter if present"
  [p, v]
  (if v (str "--" p "=" (c/escape v)) ""))
```

**Sources:** [jepsen/src/jepsen/control/k8s.clj:1-112](), [jepsen/src/jepsen/control/k8s.clj:74-85]()

## Utility Functions

The `jepsen.control.util` namespace provides high-level operations built on the core control API:

### File Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `exists?` | Check if path exists | boolean |
| `file?` | Check if regular file exists | boolean |
| `ls` | List directory entries | seq of strings |
| `write-file!` | Write string to file | filename |
| `tmp-file!` | Create temp file | filename |
| `tmp-dir!` | Create temp directory | dirname |

```mermaid
graph TB
    subgraph "File System Operations"
        Exists["exists?<br/>exec :stat filename"]
        File["file?<br/>exec :test :-f filename"]
        LS["ls<br/>exec :find with filters"]
        Write["write-file!<br/>cat > file with stdin"]
    end
    
    subgraph "Temporary Paths"
        TmpBase["tmp-dir-base<br/>/tmp/jepsen"]
        TmpFile["tmp-file!<br/>Random name + .tmp"]
        TmpDir["tmp-dir!<br/>Random directory"]
    end
    
    TmpBase --> TmpFile
    TmpBase --> TmpDir
```

**Sources:** [jepsen/src/jepsen/control/util.clj:33-149]()

### Archive Management

Archive installation is a common pattern for deploying databases. The `install-archive!` function downloads, extracts, and installs tarballs or zip files:

```mermaid
sequenceDiagram
    participant User
    participant InstallArchive as install-archive!
    participant CachedWget as cached-wget!
    participant Extract as Extraction
    participant Move as Move to dest
    
    User->>InstallArchive: URL, dest, opts
    InstallArchive->>CachedWget: Download URL
    CachedWget-->>InstallArchive: Local file path
    InstallArchive->>Extract: unzip or tar
    Extract-->>InstallArchive: Files in tmpdir
    
    alt Single root directory
        InstallArchive->>Move: mv root/* dest
    else Multiple roots
        InstallArchive->>Move: mv tmpdir dest
    end
    
    Move-->>User: dest path
```

**Caching Strategy:** Downloads are cached in `/tmp/jepsen/wget-cache` with base64-encoded URLs as filenames. This ensures version changes in URLs don't reuse old cached files:

```clojure
(def wget-cache-dir
  "Directory for caching files from the web."
  (str tmp-dir-base "/wget-cache"))

(defn cached-wget!
  "Downloads a string URL to the Jepsen wget cache directory, and returns the
  full local filename as a string. Skips if the file already exists. Local
  filenames are base64-encoded URLs, as opposed to the name of the file--this
  is helpful when you want to download a package like
  https://foo.com/v1.2/foo.tar; since the version is in the URL but not a part
  of the filename, downloading a new version could silently give you the old
  version instead."
  [url]
  (let [encoded-url (encode url)
        dest-file   (str wget-cache-dir "/" encoded-url)]
    ...))
```

**Sources:** [jepsen/src/jepsen/control/util.clj:246-325](), [jepsen/src/jepsen/control/util.clj:205-244]()

### Daemon Management

Daemon management functions provide a high-level API for starting and stopping background processes:

```mermaid
graph TB
    subgraph "start-daemon!"
        SSD["start-stop-daemon<br/>--start"]
        Opts["Options<br/>:env, :chdir, :logfile,<br/>:pidfile, :background?"]
        Matching["Process Matching<br/>:match-executable?<br/>:match-process-name?"]
    end
    
    subgraph "stop-daemon!"
        Kill["killall or kill -9"]
        Cleanup["Remove pidfile"]
        Timeout["30s timeout"]
    end
    
    subgraph "daemon-running?"
        ReadPID["cat pidfile"]
        CheckPS["ps -o pid= -p PID"]
    end
    
    Opts --> SSD
    Matching --> SSD
    
    Kill --> Cleanup
    Timeout --> Kill
    
    ReadPID --> CheckPS
```

**Environment Variables:** The `start-daemon!` function supports environment variable injection via the `:env` option:

```clojure
(util/start-daemon! {:env {:DOG "bark"
                           :CAT "meow mix"}
                     :chdir "/tmp"
                     :logfile logfile
                     :pidfile pidfile}
                    "/usr/bin/perl"
                    :-e
                    "$|++; print \"$ENV{'CAT'}\\n\"; sleep 10;")
```

**Sources:** [jepsen/src/jepsen/control/util.clj:390-487](), [jepsen/test/jepsen/control/util_test.clj:28-64]()

### Network Utilities

The `await-tcp-port` function blocks until a TCP port becomes available:

```clojure
(defn await-tcp-port
  "Blocks until a local TCP port is bound. Options:

  :retry-interval   How long between retries, in ms. Default 1s.
  :log-interval     How long between logging that we're still waiting, in ms.
                    Default `retry-interval.
  :timeout          How long until giving up and throwing :type :timeout, in
                    ms. Default 60 seconds."
  [port opts]
  (util/await-fn
    (fn check-port []
      (exec :nc :-z :localhost port)
      nil)
    (merge {:log-message (str "Waiting for port " port " ...")}
           opts)))
```

**Sources:** [jepsen/src/jepsen/control/util.clj:15-31]()

### Process Control

The `grepkill!` function terminates processes by pattern matching:

```clojure
(defn grepkill!
  "Kills processes by grepping for the given string. If a signal is given,
  sends that signal instead."
  [signal pattern]
  (try+ (exec :pgrep :-f :--ignore-ancestors pattern
              | :xargs :--no-run-if-empty :kill (str "-" (name+ signal)))
        (catch [:type :jepsen.control/nonzero-exit, :exit 0] _
          nil)
        (catch [:type :jepsen.control/nonzero-exit, :exit 123] e
          (if (re-find #"No such process" (:err e))
            nil
            (throw+ e)))))
```

The implementation uses `pgrep` with `--ignore-ancestors` to avoid killing the bash wrapper process.

**Sources:** [jepsen/src/jepsen/control/util.clj:365-388]()

## Error Handling

### Exception Types

The control system defines several exception types:

| Exception Type | Trigger | Fields |
|----------------|---------|--------|
| `:jepsen.control/session-error` | Connection failure | `:host`, `:port`, `:username`, `:message` |
| `:jepsen.control/ssh-failed` | SSH operation failure | `:host`, context map |
| `:jepsen.control/nonzero-exit` | Command exit code ≠ 0 | `:host`, `:cmd`, `:exit`, `:out`, `:err` |
| `:jepsen.control/no-session-available` | No session bound | debug data |
| `:jepsen.control/dummy` | Dummy mode operation | none |

**Sources:** [jepsen/src/jepsen/control.clj:134-140](), [jepsen/src/jepsen/control/core.clj:161-177]()

### Error Context

All exceptions include rich debugging context:

```mermaid
graph TB
    Exception["Exception Thrown"]
    
    subgraph "Context Map"
        Type[":type<br/>Exception type"]
        Host[":host<br/>Node name"]
        Cmd[":cmd<br/>Command string"]
        Exit[":exit<br/>Exit code"]
        Out[":out<br/>stdout"]
        Err[":err<br/>stderr"]
        Action[":action<br/>Original action map"]
    end
    
    Exception --> Type
    Exception --> Host
    Exception --> Cmd
    Exception --> Exit
    Exception --> Out
    Exception --> Err
    Exception --> Action
```

**Sources:** [jepsen/src/jepsen/control/core.clj:161-177]()

### Retrying Operations

Network operations are wrapped in retry logic to handle transient failures. The `wget-helper!` function demonstrates this pattern:

```clojure
(defn wget-helper!
  "A helper for wget! and cached-wget!. Calls wget with options; catches name
  resolution and other network errors, and retries them. EC2 name resolution
  can be surprisingly flaky."
  [& args]
  (loop [tries 5]
    (let [res (try+
                (exec :wget args)
                (catch [:type :jepsen.control/nonzero-exit, :exit 4] e
                  (if (pos? tries)
                    ::retry
                    (throw+ e))))]
      (if (= ::retry res)
        (recur (dec tries))
        res))))
```

**Sources:** [jepsen/src/jepsen/control/util.clj:160-174]()

## Concurrency Control

### Channel Limiting

Both SSH implementations use semaphores to limit concurrent channels per connection:

```mermaid
graph TB
    subgraph "Connection Pool"
        Remote["Remote Instance"]
        Semaphore["Semaphore<br/>Max: 6 (SSHJ) or 8 (clj-ssh)"]
    end
    
    subgraph "Workers"
        W1["Worker 1"]
        W2["Worker 2"]
        W3["Worker 3"]
        WN["Worker N"]
    end
    
    W1 -->|acquire| Semaphore
    W2 -->|acquire| Semaphore
    W3 -->|acquire| Semaphore
    WN -->|wait| Semaphore
    
    Semaphore --> Remote
    
    Remote -->|release| Semaphore
```

**Rationale:** OpenSSH limits connections to 10 concurrent channels by default. Jepsen reduces this to 6-8 to account for asynchronous channel teardown and prevent errors during high-concurrency operations.

**Sources:** [jepsen/src/jepsen/control/sshj.clj:196-202](), [jepsen/src/jepsen/control/clj_ssh.clj:87-93]()

### Thread Safety

The control system is designed for concurrent access from multiple worker threads. Tests verify that concurrent command execution produces correct results:

```clojure
(testing "thread safety"
  (let [concurrency 20
        str-count 10
        rep-count 5
        xs  (->> (range concurrency)
                 (map (fn [i]
                        (str/join "," (repeat str-count i)))))]
    (->> (for [x xs]
           (future
             (dotimes [i rep-count]
               (is (= x (c/exec :echo x))))))
         vec
         (mapv deref))))
```

**Sources:** [jepsen/test/jepsen/control_test.clj:119-141]()

## Example Usage Patterns

### Basic Remote Execution

```clojure
(c/with-ssh {:username "jepsen"
             :password "jepsen"
             :strict-host-key-checking false}
  (c/on "n1"
    (c/exec :echo "Hello, world!")))
```

**Sources:** [jepsen/test/jepsen/control_test.clj:22-39]()

### Working with Files

```clojure
(c/on "n1"
  ; Upload a file
  (c/upload-resource! "config.yaml" "/opt/db/config.yaml")
  
  ; Download a file
  (c/download "/var/log/db.log" "./local-db.log")
  
  ; Write a file directly
  (cu/write-file! "data content" "/tmp/data.txt"))
```

**Sources:** [jepsen/test/jepsen/control_test.clj:52-89]()

### Installing Software

```clojure
(cu/install-archive! 
  "https://example.com/db-v1.2.3.tar.gz"
  "/opt/db"
  {:force? false})
```

**Sources:** [jepsen/test/jepsen/control/util_test.clj:66-81]()

### Managing Daemons

```clojure
(cu/start-daemon! 
  {:logfile "/var/log/db.log"
   :pidfile "/var/run/db.pid"
   :chdir "/opt/db"}
  "/opt/db/bin/server"
  :--config "config.yaml")

(cu/stop-daemon! "/opt/db/bin/server" "/var/run/db.pid")
```

**Sources:** [jepsen/test/jepsen/control/util_test.clj:28-64]()

### Parallel Execution Across Nodes

```clojure
(c/with-test-nodes test
  (c/exec :hostname))
; Returns: {n1 "n1", n2 "n2", n3 "n3", ...}
```

**Sources:** [jepsen/src/jepsen/control.clj:285-323]()

---

# Page: Database Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/control/net.clj](jepsen/src/jepsen/control/net.clj)
- [jepsen/src/jepsen/db.clj](jepsen/src/jepsen/db.clj)
- [jepsen/src/jepsen/role.clj](jepsen/src/jepsen/role.clj)
- [jepsen/test/jepsen/control/net_test.clj](jepsen/test/jepsen/control/net_test.clj)
- [jepsen/test/jepsen/db_test.clj](jepsen/test/jepsen/db_test.clj)
- [jepsen/test/jepsen/role_test.clj](jepsen/test/jepsen/role_test.clj)

</details>



This page documents Jepsen's database management system, specifically the `jepsen.db` namespace and related protocols for controlling database lifecycles on remote nodes. This includes setup/teardown procedures, process control (kill/start/pause/resume), primary node detection, and role-based multi-database configurations.

For information about the underlying remote execution mechanisms (SSH, file transfer, etc.), see [Remote Control System](#3.1). For OS-level configuration (package installation, hostfiles), see [Operating System Setup](#3.3).

---

## DB Protocol Architecture

Jepsen defines a core `DB` protocol along with several optional protocols that provide specialized database control capabilities. All databases in Jepsen must implement at least the core `DB` protocol.

### Protocol Hierarchy

```mermaid
graph TB
    DB["DB Protocol<br/>(Required)"]
    Kill["Kill Protocol<br/>(Optional)"]
    Pause["Pause Protocol<br/>(Optional)"]
    Primary["Primary Protocol<br/>(Optional)"]
    LogFiles["LogFiles Protocol<br/>(Optional)"]
    
    DB -->|"setup! teardown!"| Setup["Node Setup<br/>& Teardown"]
    Kill -->|"kill! start!"| Process["Process<br/>Lifecycle"]
    Pause -->|"pause! resume!"| Suspend["Process<br/>Suspension"]
    Primary -->|"primaries setup-primary!"| Leader["Leader<br/>Detection"]
    LogFiles -->|"log-files"| Logs["Log File<br/>Collection"]
    
    Impl["Database Implementation"]
    Impl -.implements.-> DB
    Impl -.optionally implements.-> Kill
    Impl -.optionally implements.-> Pause
    Impl -.optionally implements.-> Primary
    Impl -.optionally implements.-> LogFiles
```

**Sources:** [jepsen/src/jepsen/db.clj:12-48]()

### Core DB Protocol

The `DB` protocol defines the minimum required interface for database management:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `setup!` | `[db test node]` | Initialize and start the database on a specific node |
| `teardown!` | `[db test node]` | Stop and clean up the database on a specific node |

These methods are called by `jepsen.core/run!` during test preparation and cleanup phases. The `setup!` method typically installs software, configures files, and starts database processes, while `teardown!` stops processes and optionally removes data directories.

**Sources:** [jepsen/src/jepsen/db.clj:12-14]()

### Kill Protocol

The `Kill` protocol (also aliased as `Process` via [jepsen/src/jepsen/db.clj:24-28]()) supports forceful process termination and restart:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `kill!` | `[db test node]` | Forcibly terminate the database process (e.g., SIGKILL) |
| `start!` | `[db test node]` | Start the database process |

This protocol is used by the nemesis system (see [Nemesis System](#2.5)) to inject process crash faults. The distinction from `teardown!`/`setup!` is that `kill!`/`start!` affect only the running process without modifying configuration or data.

**Sources:** [jepsen/src/jepsen/db.clj:16-28]()

### Pause Protocol

The `Pause` protocol enables process suspension without full termination:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `pause!` | `[db test node]` | Suspend the database process (e.g., SIGSTOP) |
| `resume!` | `[db test node]` | Resume a suspended process (e.g., SIGCONT) |

This is useful for testing how systems handle temporarily unresponsive nodes. Paused processes remain in memory but do not execute, simulating scenarios like garbage collection pauses or network timeout effects.

**Sources:** [jepsen/src/jepsen/db.clj:30-33]()

### Primary Protocol

The `Primary` protocol supports databases with leader election or primary-secondary architectures:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `primaries` | `[db test]` | Returns a collection of nodes currently acting as primaries |
| `setup-primary!` | `[db test node]` | Performs one-time setup on a designated primary node |

The `primaries` method returns a best-effort collection of nodes that currently believe they are primaries. This is used for verification and targeted fault injection. The `setup-primary!` method is called once on the first node after all nodes complete `setup!`, enabling cluster initialization tasks like bootstrapping replica sets.

**Sources:** [jepsen/src/jepsen/db.clj:35-42]()

### LogFiles Protocol

The `LogFiles` protocol enables automatic collection of database logs after test completion:

```clojure
(log-files [db test node])
```

Returns either:
1. A map from remote paths to local short names: `{"/var/log/db.log" "db.log"}`
2. A sequence of remote paths: `["/var/log/db.log" "/var/log/db-error.log"]`

Jepsen automatically downloads these files to the test's store directory for post-test analysis. The `log-files-map` function [jepsen/src/jepsen/db.clj:50-80]() normalizes both formats and detects local name collisions.

**Sources:** [jepsen/src/jepsen/db.clj:44-80]()

---

## Database Lifecycle Management

### The cycle! Function

The `cycle!` function [jepsen/src/jepsen/db.clj:162-199]() orchestrates complete database teardown and setup across all nodes. This is the primary mechanism for initializing databases at test start.

```mermaid
sequenceDiagram
    participant Core as "jepsen.core/run!"
    participant Cycle as "db/cycle!"
    participant Control as "control/on-nodes"
    participant Nodes as "DB Nodes"
    
    Core->>Cycle: "cycle! test"
    
    Note over Cycle,Nodes: Teardown Phase
    Cycle->>Control: "on-nodes (partial teardown! db)"
    Control->>Nodes: "teardown! in parallel"
    Nodes-->>Control: "complete"
    
    Note over Cycle,Nodes: Setup Phase (with retry)
    loop Up to cycle-tries (3) attempts
        Cycle->>Control: "on-nodes (partial setup! db)"
        Control->>Nodes: "setup! in parallel"
        alt Setup succeeds
            Nodes-->>Control: "complete"
            alt DB satisfies Primary protocol
                Cycle->>Control: "on-nodes [first-node] setup-primary!"
                Control->>Nodes: "setup-primary! on first node"
            end
            Nodes-->>Cycle: "success"
        else Setup throws ::setup-failed
            Nodes-->>Cycle: ":retry"
            Note over Cycle: "Tear down and retry"
        end
    end
    
    Cycle-->>Core: "complete"
```

**Sources:** [jepsen/src/jepsen/db.clj:162-199]()

The cycle has these characteristics:

1. **Parallel execution**: All `setup!` and `teardown!` calls execute concurrently across nodes via `control/on-nodes`
2. **Retry logic**: If any `setup!` or `setup-primary!` throws an exception with `:type ::setup-failed`, the entire cycle retries up to `cycle-tries` (3) times [jepsen/src/jepsen/db.clj:158-160]()
3. **Primary setup**: After successful setup on all nodes, `setup-primary!` is called on the first node if the DB implements the `Primary` protocol
4. **Thread coordination**: The test's `:barrier` (a `CyclicBarrier`) coordinates worker threads during setup

### Retry Mechanism

The retry logic handles transient setup failures like network timeouts or race conditions in cluster initialization:

```clojure
(catch [:type ::setup-failed] e
  (if (< 1 tries)
    (do (warn (:throwable &throw-context)
              "Unable to set up database; retrying...")
        :retry)
    ; Out of tries, abort!
    (throw+ e)))
```

Database implementations should throw `::setup-failed` exceptions when setup encounters recoverable errors.

**Sources:** [jepsen/src/jepsen/db.clj:190-198]()

---

## Role-Based Database Management

The `jepsen.role` namespace provides infrastructure for tests where nodes have distinct roles (e.g., ZooKeeper coordinators vs. Kafka brokers).

### Role Configuration

Tests specify roles via a `:roles` map:

```clojure
{:roles {:zookeeper ["n1" "n2" "n3"]
         :kafka     ["n4" "n5"]}}
```

**Sources:** [jepsen/src/jepsen/role.clj:1-10]()

### Role Resolution

```mermaid
graph LR
    Test["Test Map<br/>{:roles {...}<br/>:nodes [...]}"]
    RoleFn["role function<br/>jepsen.role/role"]
    NodesFn["nodes function<br/>jepsen.role/nodes"]
    RestrictFn["restrict-test function"]
    
    Test -->|"test + node"| RoleFn
    RoleFn -->|":zookeeper"| Output1["Role for node"]
    
    Test -->|"test + role"| NodesFn
    NodesFn -->|"[n1 n2 n3]"| Output2["Nodes for role"]
    
    Test -->|"test + role"| RestrictFn
    RestrictFn -->|"Modified test"| Output3["Test with<br/>restricted :nodes<br/>and :barrier"]
```

**Sources:** [jepsen/src/jepsen/role.clj:19-51]()

Key functions:

- `role`: Maps node → role, throwing `::no-role-for-node` if undefined [jepsen/src/jepsen/role.clj:19-31]()
- `nodes`: Maps role → vector of nodes [jepsen/src/jepsen/role.clj:33-38]()
- `restrict-test`: Creates a test map with only nodes for a specific role and an appropriately-sized barrier [jepsen/src/jepsen/role.clj:40-51]()

### Role-Based DB Implementation

The `jepsen.role/db` function creates a composite DB that delegates to role-specific databases:

```mermaid
graph TB
    RoleDB["role/DB record"]
    DBMap["dbs: Map of role → DB"]
    
    Setup["setup! call"]
    Node["node: n4"]
    Test["test map"]
    
    Setup -->|"db test node"| RoleDB
    RoleDB -->|"1. Determine role"| RoleFn["role test node<br/>→ :kafka"]
    RoleDB -->|"2. Get DB for role"| DBMap
    DBMap -->|"dbs[:kafka]"| KafkaDB["Kafka DB"]
    RoleDB -->|"3. Restrict test"| RestrictTest["restrict-test :kafka test"]
    RestrictTest -->|"restricted test"| KafkaDB
    KafkaDB -->|"setup! restricted-test node"| Execute["Execute Kafka setup"]
```

**Sources:** [jepsen/src/jepsen/role.clj:53-115]()

The `role/DB` record implements all DB protocols by:

1. Determining the role for the target node
2. Looking up the role-specific DB from the `dbs` map
3. Restricting the test map to that role's nodes
4. Delegating to the role-specific DB's method

This is accomplished via the `db-helper*` macro [jepsen/src/jepsen/role.clj:53-65]() which binds `role`, `db`, and `test` anaphoric variables.

**Special handling for Primary protocol:**
- `primaries`: Calls each role's DB that satisfies `Primary`, then combines results [jepsen/src/jepsen/role.clj:82-91]()
- `setup-primary!`: Calls `setup-primary!` on the first node of each role that satisfies `Primary` [jepsen/src/jepsen/role.clj:95-102]()

**Sources:** [jepsen/src/jepsen/role.clj:67-115]()

---

## Built-in DB Implementations

### noop Database

The `noop` DB does nothing, useful for tests that don't require database management:

```clojure
(def noop
  (reify DB
    (setup!    [db test node])
    (teardown! [db test node])))
```

**Sources:** [jepsen/src/jepsen/db.clj:82-86]()

### tcpdump Database

The `tcpdump` function [jepsen/src/jepsen/db.clj:88-156]() creates a DB that captures network traffic during tests. This is useful for debugging protocol-level issues.

**Configuration options:**

| Option | Type | Purpose |
|--------|------|---------|
| `:ports` | Collection | Ports to capture traffic from |
| `:clients-only?` | Boolean | If true, captures only traffic from control node |
| `:filter` | String | Additional tcpdump filter expression |

**Implementation details:**

```mermaid
graph LR
    Setup["setup! phase"]
    Teardown["teardown! phase"]
    
    Setup -->|"1. Create /tmp/jepsen/tcpdump"| Dir["Directory creation"]
    Setup -->|"2. Build filter string"| Filter["Combine port, client,<br/>custom filters"]
    Setup -->|"3. Start daemon"| Daemon["cu/start-daemon!<br/>tcpdump -w cap-file"]
    
    Teardown -->|"1. Read pidfile"| PID["Get tcpdump PID"]
    Teardown -->|"2. Send SIGINT"| Kill["Graceful shutdown"]
    Teardown -->|"3. Wait for exit"| Wait["Poll 'ps -p PID'"]
    Teardown -->|"4. Cleanup"| Cleanup["cu/stop-daemon!<br/>rm -rf dir"]
    
    Daemon -->|"Captures to"| CapFile["tcpdump.pcap"]
    Daemon -->|"Logs to"| LogFile["tcpdump.log"]
```

**Sources:** [jepsen/src/jepsen/db.clj:88-156]()

The tcpdump DB:
- Uses unbuffered mode (`-U` flag) to ensure packets are written immediately [jepsen/src/jepsen/db.clj:131]()
- Filters for control node traffic using `jepsen.control.net/control-ip` when `:clients-only?` is true [jepsen/src/jepsen/db.clj:114-115]()
- Implements `LogFiles` protocol to collect both `.pcap` and `.log` files [jepsen/src/jepsen/db.clj:153-156]()

---

## DB Composition Utilities

### map-test Wrapper

The `map-test` function [jepsen/src/jepsen/db.clj:221-226]() wraps a DB to transform the test map before delegating:

```clojure
(map-test f db)
```

This creates a new DB that calls `(f test)` before every protocol method invocation. Useful when composing DBs that require different test parameters (e.g., different `:version` values).

**Implementation via MapTest record:**

```mermaid
graph LR
    Call["Protocol method call"]
    MapTest["MapTest record"]
    Transform["f test"]
    Delegate["Wrapped DB"]
    
    Call -->|"method db test node"| MapTest
    MapTest -->|"1. Transform"| Transform
    Transform -->|"modified test"| Delegate
    Delegate -->|"method wrapped-db<br/>modified-test node"| Result["Execute method"]
```

**Sources:** [jepsen/src/jepsen/db.clj:201-226]()

The `MapTest` record implements all five protocols (`DB`, `Kill`, `Pause`, `LogFiles`, `Primary`) by delegating to the wrapped DB with the transformed test map.

---

## Integration with Test Lifecycle

Database management integrates with the broader test lifecycle as follows:

```mermaid
graph TB
    Start["Test Start"]
    Sessions["jepsen.core/with-sessions<br/>(Establish SSH connections)"]
    OS["jepsen.core/with-os<br/>(OS setup)"]
    DB["jepsen.core/with-db<br/>(DB cycle!)"]
    Test["Test Execution"]
    Teardown["jepsen.core/teardown!<br/>(DB teardown!)"]
    
    Start --> Sessions
    Sessions --> OS
    OS --> DB
    DB --> Test
    Test --> Teardown
    
    DB -->|"Calls"| Cycle["db/cycle! test"]
    Cycle -->|"1. Parallel teardown"| T1["control/on-nodes teardown!"]
    Cycle -->|"2. Parallel setup"| T2["control/on-nodes setup!"]
    Cycle -->|"3. Primary setup"| T3["setup-primary! on first node"]
    
    Teardown -->|"Calls"| T4["control/on-nodes teardown!"]
```

**Sources:** [jepsen/src/jepsen/db.clj:162-199]()

The `with-db` macro in `jepsen.core`:
1. Calls `cycle!` to initialize the database
2. Executes the test body
3. Calls `control/on-nodes` with `teardown!` in a `finally` block to ensure cleanup

This ensures databases are properly managed even when tests fail or are interrupted.

---

## Example: Multi-Role Database Setup

Here's how a Kafka + ZooKeeper test might structure its database management:

```mermaid
graph TB
    Test["Test Definition"]
    Roles["Roles Configuration"]
    ZK_DB["ZooKeeper DB"]
    Kafka_DB["Kafka DB"]
    Composite["role/db composite"]
    
    Test -->|":roles"| Roles
    Roles -->|"{:zk [n1 n2 n3]<br/>:kafka [n4 n5]}"| Map["Role Map"]
    
    Test -->|":db"| Composite
    Composite -->|"dbs map"| DBMap["{:zk zk-db<br/>:kafka kafka-db}"]
    
    DBMap -->|":zk"| ZK_DB
    DBMap -->|":kafka"| Kafka_DB
    
    Setup["setup! call on n4"]
    Setup -->|"1. role test n4"| RoleCalc["→ :kafka"]
    Setup -->|"2. Get dbs[:kafka]"| Kafka_DB
    Setup -->|"3. restrict-test :kafka test"| RestrictedTest["Test with nodes [n4 n5]"]
    Setup -->|"4. Delegate"| KafkaSetup["kafka-db setup!<br/>restricted-test n4"]
```

**Sources:** [jepsen/src/jepsen/role.clj:109-115](), [jepsen/test/jepsen/role_test.clj:59-126]()

This pattern enables:
- **Independent configuration**: Each role's DB can have different parameters
- **Isolated operations**: Setup/teardown on ZooKeeper nodes doesn't affect Kafka nodes
- **Barrier synchronization**: Each role gets its own barrier matching its node count
- **Selective primary setup**: Only roles with leader election call `setup-primary!`

---

# Page: Operating System Setup

# Operating System Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [antithesis/composer/check](antithesis/composer/check)
- [antithesis/composer/op](antithesis/composer/op)
- [antithesis/src/jepsen/antithesis/composer.clj](antithesis/src/jepsen/antithesis/composer.clj)
- [antithesis/test/jepsen/antithesis/composer_test.clj](antithesis/test/jepsen/antithesis/composer_test.clj)
- [jepsen/src/jepsen/os/debian.clj](jepsen/src/jepsen/os/debian.clj)

</details>



## Purpose and Scope

This document covers Jepsen's operating system setup and configuration layer, which prepares test nodes for database deployment. The OS setup system handles package installation, hostfile configuration, repository management, and system utilities required by Jepsen tests.

For information about remote execution mechanics (SSH sessions, command execution), see [Remote Control System](#3.1). For database lifecycle management built on top of OS setup, see [Database Management](#3.2).

## OS Protocol

Jepsen defines the `jepsen.os/OS` protocol to abstract operating system preparation. Implementations must provide two lifecycle methods:

| Method | Purpose |
|--------|---------|
| `setup!` | Prepares a node's operating system for testing |
| `teardown!` | Cleans up OS-level state after testing |

The protocol allows different OS implementations (Debian, Ubuntu, CentOS, etc.) to be plugged into the test framework. The `setup!` method is called during test initialization via `jepsen.core/run!`, before database installation begins.

**OS Protocol Integration Flow**

```mermaid
graph TB
    Core["jepsen.core/run!"]
    WithOS["with-os"]
    OSSetup["os/setup!"]
    OSImpl["OS Implementation<br/>(e.g., Debian)"]
    Node["Test Node"]
    
    Core --> WithOS
    WithOS --> OSSetup
    OSSetup --> OSImpl
    OSImpl --> Node
    
    WithOS -.teardown.-> OSTeardown["os/teardown!"]
    OSTeardown --> OSImpl
```

Sources: [jepsen/src/jepsen/os/debian.clj:155-190]()

## Debian Implementation

The `jepsen.os.debian/Debian` type provides OS setup for Debian and Ubuntu-based systems. It implements the `os/OS` protocol with comprehensive package management and system configuration.

### Package Management

The Debian implementation provides several package management functions:

**Core Package Functions**

```mermaid
graph LR
    installed["installed<br/>Check installed packages"]
    install["install<br/>Install packages"]
    uninstall["uninstall!<br/>Remove packages"]
    installedVersion["installed-version<br/>Get package version"]
    
    dpkg["dpkg --get-selections"]
    aptget["apt-get install"]
    aptcache["apt-cache policy"]
    
    installed --> dpkg
    install --> aptget
    uninstall --> aptget
    installedVersion --> aptcache
```

Sources: [jepsen/src/jepsen/os/debian.clj:50-123]()

#### Package Detection

The `installed` function queries which packages are present on the system:

```
Input: ["curl" "vim" "wget"]
       ↓
dpkg --get-selections curl vim wget
       ↓
Parse output for "install" status
       ↓
Output: #{"curl" "vim" "wget"}
```

The function filters for packages with "install" status and strips architecture suffixes (`:amd64`, `:i386`) for normalized package names [jepsen/src/jepsen/os/debian.clj:50-61]().

#### Package Installation

The `install` function supports two modes:

**Mode 1: Any Version**
- Input: Collection of package names
- Checks which packages are already installed
- Installs only missing packages with `apt-get install -y`

**Mode 2: Specific Versions**
- Input: Map of package name → version string
- Checks each package's installed version
- Installs/downgrades to specified version using `package=version` syntax

Both modes use `DEBIAN_FRONTEND=noninteractive` to prevent interactive prompts and pass flags for `--allow-downgrades` and `--allow-change-held-packages` [jepsen/src/jepsen/os/debian.clj:86-123]().

#### Update Management

The implementation includes intelligent update timing:

**Update Decision Flow**

```mermaid
graph TD
    MaybeUpdate["maybe-update!"]
    CheckTime["time-since-last-update"]
    StatCache["stat /var/cache/apt/pkgcache.bin"]
    Compare["Compare > 86400 seconds?"]
    Update["update!<br/>apt-get update"]
    Skip["Skip update"]
    
    MaybeUpdate --> CheckTime
    CheckTime --> StatCache
    StatCache --> Compare
    Compare -->|Yes| Update
    Compare -->|No| Skip
```

Sources: [jepsen/src/jepsen/os/debian.clj:32-48]()

The `time-since-last-update` function checks the modification time of `/var/cache/apt/pkgcache.bin` to determine when `apt-get update` was last run. Updates only occur if more than 86400 seconds (24 hours) have elapsed, reducing unnecessary network traffic.

### Hostfile Configuration

The `setup-hostfile!` function ensures proper hostname resolution by configuring `/etc/hosts`:

**Hostfile Setup Process**

```mermaid
sequenceDiagram
    participant Jepsen
    participant Node
    participant Hostfile as "/etc/hosts"
    
    Jepsen->>Node: hostname
    Node-->>Jepsen: "n1"
    Jepsen->>Node: cat /etc/hosts
    Node-->>Jepsen: Current contents
    Jepsen->>Jepsen: Parse lines
    Jepsen->>Jepsen: Normalize 127.0.0.1 line
    Jepsen->>Node: echo new_contents > /etc/hosts
    Note over Node,Hostfile: Ensures "127.0.0.1 localhost"
```

Sources: [jepsen/src/jepsen/os/debian.clj:17-30]()

The function reads the current hostfile, finds lines beginning with `127.0.0.1`, and ensures they map to `localhost` only. This prevents hostname resolution issues where the loopback address maps to the node's actual hostname, which can cause database startup failures.

### Repository Management

The Debian implementation provides functions for adding custom apt repositories:

| Function | Parameters | Purpose |
|----------|------------|---------|
| `add-key!` | `keyserver`, `key` | Receives GPG key from keyserver using `apt-key adv` |
| `add-repo!` | `repo-name`, `apt-line`, `keyserver`, `key` | Adds apt source list file with optional key |
| `install-jdk11!` | None | Adds stretch-backports repo and installs OpenJDK 11 |

**Repository Addition Flow**

```mermaid
graph TB
    AddRepo["add-repo!<br/>(repo-name, apt-line, keyserver, key)"]
    CheckExists["Check /etc/apt/sources.list.d/<br/>repo-name.list exists?"]
    AddKey["add-key!<br/>(keyserver, key)"]
    WriteList["echo apt-line > list-file"]
    Update["update!"]
    Done["Repository ready"]
    
    AddRepo --> CheckExists
    CheckExists -->|No| AddKey
    AddKey --> WriteList
    WriteList --> Update
    Update --> Done
    CheckExists -->|Yes| Done
```

Sources: [jepsen/src/jepsen/os/debian.clj:125-153]()

The `add-repo!` function checks if the repository is already configured by testing for the existence of `/etc/apt/sources.list.d/<repo-name>.list`. If not present, it optionally adds the GPG key, writes the apt source line, and runs `apt-get update`.

## Concurrency Control

Package management operations must be serialized per node to prevent concurrent `apt-get` processes from corrupting the dpkg lock:

**Node Lock Architecture**

```mermaid
graph TD
    Op1["Thread 1:<br/>install curl"]
    Op2["Thread 2:<br/>install vim"]
    Op3["Thread 3:<br/>uninstall wget"]
    
    Locks["node-locks<br/>util/named-locks"]
    
    Lock1["Lock for n1"]
    Lock2["Lock for n2"]
    
    AptGet1["apt-get on n1"]
    AptGet2["apt-get on n2"]
    
    Op1 --> Locks
    Op2 --> Locks
    Op3 --> Locks
    
    Locks --> Lock1
    Locks --> Lock2
    
    Lock1 -.serialize.-> AptGet1
    Lock2 -.serialize.-> AptGet2
```

Sources: [jepsen/src/jepsen/os/debian.clj:13-15](), [jepsen/src/jepsen/os/debian.clj:41](), [jepsen/src/jepsen/os/debian.clj:66](), [jepsen/src/jepsen/os/debian.clj:99](), [jepsen/src/jepsen/os/debian.clj:114]()

The `node-locks` variable holds a named lock registry created by `jepsen.util/named-locks`. Functions that modify package state (`update!`, `install`, `uninstall!`) wrap their operations in `util/with-named-lock`, using `c/*host*` (the current node hostname from `jepsen.control`) as the lock key. This ensures only one apt operation runs per node at a time, even when multiple test threads are active.

## Setup Lifecycle

The `Debian` type's `setup!` method orchestrates node preparation:

**Debian Setup Sequence**

```mermaid
sequenceDiagram
    participant Core as "jepsen.core"
    participant OS as "Debian/setup!"
    participant Node
    
    Core->>OS: setup! (test, node)
    OS->>OS: setup-hostfile!
    OS->>Node: Configure /etc/hosts
    OS->>OS: maybe-update!
    Note over OS: Only if > 24h since last update
    OS->>Node: apt-get update (if needed)
    OS->>OS: install base packages
    OS->>Node: apt-get install [...26 packages]
    OS->>OS: net/heal! (network recovery)
    Note over OS: Removes any existing partitions
    OS-->>Core: Node ready
```

Sources: [jepsen/src/jepsen/os/debian.clj:155-190]()

The setup process:

1. **Hostfile Configuration**: Calls `setup-hostfile!` to ensure `127.0.0.1` maps correctly [jepsen/src/jepsen/os/debian.clj:160]()
2. **Conditional Update**: Calls `maybe-update!` to refresh package lists if stale [jepsen/src/jepsen/os/debian.clj:161]()
3. **Base Package Installation**: Installs 26 essential packages required for Jepsen testing [jepsen/src/jepsen/os/debian.clj:163-186]()
4. **Network Healing**: Calls `net/heal!` to clear any existing network partitions [jepsen/src/jepsen/os/debian.clj:188]()

### Required Base Packages

The implementation installs these packages on every node:

| Category | Packages | Purpose |
|----------|----------|---------|
| Package Management | `apt-transport-https`, `apt-utils` | Secure apt sources, package utilities |
| Build Tools | `build-essential`, `bzip2`, `tar`, `unzip` | Compiling and archiving |
| Network Tools | `curl`, `wget`, `netcat-openbsd`, `iproute2`, `iputils-ping` | HTTP clients, connectivity testing |
| Fault Injection | `iptables`, `tcpdump` | Network partitioning, packet capture |
| System Utilities | `dirmngr`, `faketime`, `logrotate`, `man-db`, `ntpdate`, `psmisc`, `rsyslog`, `vim` | Key management, time manipulation, logging, process management |
| Libraries | `libzip4` | Archive support |

Sources: [jepsen/src/jepsen/os/debian.clj:165-186]()

These packages provide the foundation for remote control operations, fault injection, and database installation.

## Integration Points

The OS setup layer integrates with other Jepsen components:

**OS Setup in Test Lifecycle**

```mermaid
graph TB
    subgraph "Test Initialization"
        PrepareTest["prepare-test"]
        WithLogging["with-logging"]
        WithHandle["store/with-handle"]
        WithSessions["with-sessions<br/>(SSH)"]
        WithOS["with-os"]
        WithDB["with-db"]
    end
    
    subgraph "OS Layer"
        OSSetup["os/setup!<br/>(Debian)"]
        Hostfile["setup-hostfile!"]
        Update["maybe-update!"]
        Install["install packages"]
        Heal["net/heal!"]
    end
    
    subgraph "Database Layer"
        DBSetup["db/setup!"]
    end
    
    PrepareTest --> WithLogging
    WithLogging --> WithHandle
    WithHandle --> WithSessions
    WithSessions --> WithOS
    WithOS --> OSSetup
    OSSetup --> Hostfile
    Hostfile --> Update
    Update --> Install
    Install --> Heal
    WithOS --> WithDB
    WithDB --> DBSetup
```

Sources: [jepsen/src/jepsen/os/debian.clj:155-190]()

The `with-os` wrapper calls `os/setup!` on each node after SSH sessions are established but before database installation begins. This ensures the operating system is properly configured before any database-specific operations occur. The teardown phase (called via `with-os` cleanup) executes `os/teardown!`, though the Debian implementation provides an empty teardown [jepsen/src/jepsen/os/debian.clj:190]().

---

# Page: Testing Patterns and Workloads

# Testing Patterns and Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/resources/corrupt-file.c](jepsen/resources/corrupt-file.c)
- [jepsen/src/jepsen/control/retry.clj](jepsen/src/jepsen/control/retry.clj)
- [jepsen/src/jepsen/control/scp.clj](jepsen/src/jepsen/control/scp.clj)
- [jepsen/src/jepsen/independent.clj](jepsen/src/jepsen/independent.clj)
- [jepsen/src/jepsen/nemesis/file.clj](jepsen/src/jepsen/nemesis/file.clj)
- [jepsen/src/jepsen/reconnect.clj](jepsen/src/jepsen/reconnect.clj)
- [jepsen/src/jepsen/tests/cycle.clj](jepsen/src/jepsen/tests/cycle.clj)
- [jepsen/src/jepsen/tests/cycle/append.clj](jepsen/src/jepsen/tests/cycle/append.clj)
- [jepsen/src/jepsen/tests/cycle/wr.clj](jepsen/src/jepsen/tests/cycle/wr.clj)
- [jepsen/src/jepsen/tests/kafka.clj](jepsen/src/jepsen/tests/kafka.clj)
- [jepsen/test/jepsen/common_test.clj](jepsen/test/jepsen/common_test.clj)
- [jepsen/test/jepsen/generator_test.clj](jepsen/test/jepsen/generator_test.clj)
- [jepsen/test/jepsen/independent_test.clj](jepsen/test/jepsen/independent_test.clj)
- [jepsen/test/jepsen/nemesis/file_test.clj](jepsen/test/jepsen/nemesis/file_test.clj)
- [jepsen/test/jepsen/perf_test.clj](jepsen/test/jepsen/perf_test.clj)
- [jepsen/test/jepsen/tests/kafka_test.clj](jepsen/test/jepsen/tests/kafka_test.clj)

</details>



## Purpose and Scope

This section documents reusable testing patterns and workload generators that can be applied across different distributed systems. These patterns provide pre-built combinations of generators, clients, and checkers for common distributed system behaviors, allowing you to test your system without building everything from scratch.

For the core test execution flow, see [Core Test Execution](#2). For details on building custom generators and checkers, see [Generator System](#2.3) and [Checker System](#2.4).

## Overview of Testing Patterns

Jepsen provides several high-level testing patterns that capture common distributed system testing scenarios. These patterns consist of coordinated generators, checker implementations, and sometimes specialized client logic.

```mermaid
graph TB
    subgraph "Pattern Categories"
        Independent["Independent Key Testing<br/>jepsen.independent"]
        Cycle["Transactional Cycle Detection<br/>jepsen.tests.cycle.*"]
        Specialized["Specialized Workloads<br/>jepsen.tests.kafka"]
        Nemesis["Fault Patterns<br/>jepsen.nemesis.*"]
    end
    
    subgraph "Core Components"
        Gen["Generator"]
        Client["Client"]
        Checker["Checker"]
    end
    
    Independent --> Gen
    Independent --> Checker
    
    Cycle --> Gen
    Cycle --> Checker
    
    Specialized --> Gen
    Specialized --> Client
    Specialized --> Checker
    
    Nemesis --> Gen
    
    Gen --> Test["Test Execution"]
    Client --> Test
    Checker --> Test
```

**Testing Pattern Architecture**

Sources: [jepsen/src/jepsen/independent.clj](), [jepsen/src/jepsen/tests/cycle.clj](), [jepsen/src/jepsen/tests/kafka.clj](), [jepsen/src/jepsen/nemesis/file.clj]()

### Pattern Types

| Pattern Type | Purpose | Key Component | Use Case |
|--------------|---------|---------------|----------|
| **Independent Keys** | Test multiple independent keys concurrently or sequentially | `jepsen.independent` | Linearizability checking on many short histories |
| **Cycle Detection** | Detect transactional anomalies via dependency graphs | `jepsen.tests.cycle.*` | Transactional consistency verification |
| **Kafka Workload** | Model queue/log systems with producers/consumers | `jepsen.tests.kafka` | Queue, log, or streaming system testing |
| **File Corruption** | Inject disk-level faults | `jepsen.nemesis.file` | Testing durability and recovery |

## Independent Key Testing

The independent key pattern addresses a fundamental tradeoff: expensive checkers (like linearizability) require short histories, but short histories may not reveal concurrency bugs. The solution is to split tests across multiple independent keys, enabling both deep checking and broad concurrency coverage.

```mermaid
graph LR
    subgraph "Sequential Pattern"
        SeqGen["sequential-generator<br/>[k1 k2 k3 ...]"]
        K1Gen["Generator for k1"]
        K2Gen["Generator for k2"]
        K3Gen["Generator for k3"]
        
        SeqGen --> K1Gen
        K1Gen --> |"exhausted"| K2Gen
        K2Gen --> |"exhausted"| K3Gen
    end
    
    subgraph "Concurrent Pattern"
        ConcGen["concurrent-generator<br/>n threads per key"]
        G1["Group 1: k1<br/>threads [0 1]"]
        G2["Group 2: k2<br/>threads [2 3]"]
        G3["Group 3: k3<br/>threads [4 5]"]
        
        ConcGen --> G1
        ConcGen --> G2
        ConcGen --> G3
    end
    
    subgraph "Value Wrapping"
        Op["Operation<br/>{:value v}"]
        Wrapped["Wrapped<br/>{:value [k v]}"]
        
        Op --> Wrapped
    end
```

**Independent Key Generator Patterns**

### Key Functions

- **`sequential-generator [keys fgen]`** ([jepsen/src/jepsen/independent.clj:37-53]()): Processes keys one at a time. When a key's generator exhausts, moves to the next key.

- **`concurrent-generator [n keys fgen]`** ([jepsen/src/jepsen/independent.clj:232-257]()): Splits threads into groups of `n`, each group working on a different key concurrently.

- **`checker [checker]`** ([jepsen/src/jepsen/independent.clj:327-377]()): Lifts a checker that operates on single-key histories to work with multi-key histories. Partitions history by key, runs checker on each subhistory, and merges results.

### Value Tuple Format

Operations flowing through independent generators wrap their `:value` in a `MapEntry` tuple `[k v]`, where `k` identifies the independent key and `v` is the actual value. The independent checker automatically unwraps these before passing subhistories to the underlying checker.

Sources: [jepsen/src/jepsen/independent.clj:1-378](), [jepsen/test/jepsen/generator_test.clj:17-86](), [jepsen/test/jepsen/independent_test.clj:1-63]()

## Transactional Cycle Detection

Cycle detection patterns use Elle to identify transactional anomalies by building dependency graphs between transactions. These patterns check for phenomena like G1a (aborted reads), G1b/G1c (intermediate/circular information flow), and various write-read conflicts.

```mermaid
graph TB
    subgraph "Cycle Detection Patterns"
        Append["List Append<br/>elle.list-append<br/>jepsen.tests.cycle.append"]
        WR["Write-Read Registers<br/>elle.rw-register<br/>jepsen.tests.cycle.wr"]
        Custom["Custom Cycle Detection<br/>jepsen.tests.cycle/checker"]
    end
    
    subgraph "Analysis Pipeline"
        History["History"]
        Graph["Dependency Graph<br/>ww, wr, rw edges"]
        Cycles["Cycle Detection<br/>SCCs, anomaly classification"]
        Report["Analysis Report<br/>valid?, anomalies, graphs"]
        
        History --> Graph
        Graph --> Cycles
        Cycles --> Report
    end
    
    Append --> History
    WR --> History
    Custom --> History
```

**Cycle Detection Analysis Flow**

### List-Append Pattern

The list-append pattern (`jepsen.tests.cycle.append`) is the most common cycle detection approach. Operations append values to named lists or read entire lists.

**Operation Format:**
```clojure
{:type :invoke, :f :txn, 
 :value [[:append 3 2]    ; Append 2 to list 3
         [:r 5 nil]]}     ; Read list 5

{:type :ok, :f :txn,
 :value [[:append 3 2]    ; Appended
         [:r 5 [1 7 9]]]} ; Read values [1 7 9]
```

**Key Functions:**
- **`jepsen.tests.cycle.append/gen [opts]`** ([jepsen/src/jepsen/tests/cycle/append.clj:24-27]()): Wrapper for `elle.list-append/gen`
- **`jepsen.tests.cycle.append/checker [opts]`** ([jepsen/src/jepsen/tests/cycle/append.clj:11-22]()): Full checker delegating to `elle.list-append/check`
- **`jepsen.tests.cycle.append/test [opts]`** ([jepsen/src/jepsen/tests/cycle/append.clj:29-46]()): Partial test with generator and checker

### Write-Read Register Pattern

The write-read pattern (`jepsen.tests.cycle.wr`) tests registers where writes are unique. Operations write unique values or read current values.

**Operation Format:**
```clojure
{:type :invoke, :f :txn,
 :value [[:w 3 6]      ; Write 6 to register 3
         [:r 5 nil]]}  ; Read register 5

{:type :ok, :f :txn,
 :value [[:w 3 6]      ; Wrote
         [:r 5 2]]}    ; Read value 2
```

**Key Functions:**
- **`jepsen.tests.cycle.wr/gen [opts]`** ([jepsen/src/jepsen/tests/cycle/wr.clj:10-13]()): Wrapper for `elle.rw-register/gen`
- **`jepsen.tests.cycle.wr/checker [opts]`** ([jepsen/src/jepsen/tests/cycle/wr.clj:15-25]()): Full checker delegating to `elle.rw-register/check`
- **`jepsen.tests.cycle.wr/test [opts]`** ([jepsen/src/jepsen/tests/cycle/wr.clj:27-43]()): Partial test with generator and checker

### Custom Cycle Detection

For specialized transaction semantics, construct a custom cycle detector:

**`jepsen.tests.cycle/checker [analyze-fn]`** ([jepsen/src/jepsen/tests/cycle.clj:9-16]()): Takes a function `(analyze-fn history)` that returns `[graph explainer]`, wrapping it in a checker that delegates to `elle.core/check`.

Sources: [jepsen/src/jepsen/tests/cycle.clj:1-17](), [jepsen/src/jepsen/tests/cycle/append.clj:1-47](), [jepsen/src/jepsen/tests/cycle/wr.clj:1-44]()

## Kafka Workload Pattern

The Kafka workload pattern models queue and log systems where producers send messages to topic-partitions and consumers poll them in offset order. This pattern tests for lost writes, non-monotonic reads, poll skips, and transactional anomalies.

```mermaid
graph TB
    subgraph "Kafka Workload Components"
        TxnGen["txn-generator<br/>Rewrites list-append ops"]
        SubGen["InterleaveSubscribes<br/>Injects subscribe/assign"]
        TagRW["tag-rw<br/>Tags :poll or :send"]
        PollUnseen["PollUnseen<br/>Tracks sent but unpolled"]
        FinalPolls["final-polls<br/>Catches up to offsets"]
    end
    
    subgraph "Operation Types"
        Send[":send<br/>Append to partition"]
        Poll[":poll<br/>Read from partitions"]
        Subscribe[":subscribe<br/>Auto-assign partitions"]
        Assign[":assign<br/>Manual partition assignment"]
    end
    
    subgraph "Analysis"
        VersionOrder["Version Orders<br/>Offset → value mapping"]
        LostWrite["Lost Write Detection<br/>Uncommitted sends"]
        PollSkip["Poll Skip Detection<br/>Missing offsets"]
        Nonmonotonic["Non-monotonic Reads<br/>Backward offset movement"]
        CycleDetect["Elle Cycle Detection<br/>Transactional anomalies"]
    end
    
    TxnGen --> Send
    TxnGen --> Poll
    SubGen --> Subscribe
    SubGen --> Assign
    
    Send --> VersionOrder
    Poll --> VersionOrder
    VersionOrder --> LostWrite
    VersionOrder --> PollSkip
    VersionOrder --> Nonmonotonic
    VersionOrder --> CycleDetect
```

**Kafka Workload Architecture**

### Operation Format

Operations use micro-operations within `:value` vectors:

**Send (write) operations:**
```clojure
{:f :send, :value [[:send 3 42]]}  ; Send value 42 to key 3
; Completion includes offset:
{:f :send, :value [[:send 3 [127 42]]]}  ; Offset 127
```

**Poll (read) operations:**
```clojure
{:f :poll, :value [[:poll]]}
; Completion includes key → offset-value pairs:
{:f :poll, :value [[:poll {3 [[127 42] [128 43]]
                           5 [[64 99]]}]]}
```

**Subscribe/Assign operations:**
```clojure
{:f :subscribe, :value [3 5 7]}  ; Subscribe to keys (maps to topics)
{:f :assign, :value [3 5], :seek-to-beginning? true}  ; Manual assignment
```

### Key Generator Components

**`txn-generator [la-gen]`** ([jepsen/src/jepsen/tests/kafka.clj:210-224]()): Transforms list-append operations into Kafka send/poll micro-ops. Adds `:keys` metadata for subscribe generation.

**`interleave-subscribes [opts txn-gen]`** ([jepsen/src/jepsen/tests/kafka.clj:249-254]()): Wraps a generator, occasionally emitting `:subscribe` or `:assign` operations for recently seen keys. Probability controlled by `:sub-p` (default 1/64).

**`poll-unseen [gen]`** ([jepsen/src/jepsen/tests/kafka.clj:377-384]()): Tracks sent vs. polled offsets per key, rewriting assign/subscribe ops to include keys with unseen writes.

**`final-polls [offsets]`** ([jepsen/src/jepsen/tests/kafka.clj:435-462]()): Takes an atom of target offsets, generates operations that crash clients and poll repeatedly until all target offsets are observed. Ensures no messages are lost during analysis.

### Checker Analysis

The Kafka checker performs multiple concurrent analyses:

**1. Version Order Construction** ([jepsen/src/jepsen/tests/kafka.clj:908-1001]()): Maps each `[key offset]` pair to value(s), detecting conflicts where multiple values appear at the same offset.

**2. Lost Write Detection** ([jepsen/src/jepsen/tests/kafka.clj:1326-1406]()): For each key, finds the highest observed offset, then checks if all `:ok` sends at or below that offset were read. Reports unread successful writes.

**3. Poll Skip Detection** ([jepsen/src/jepsen/tests/kafka.clj:1535-1688]()): Detects when a consumer polls offsets [o1, o2, ..., on], then later polls an offset om > on, but om - on > 1, indicating skipped offsets.

**4. Non-monotonic Poll Detection** ([jepsen/src/jepsen/tests/kafka.clj:1690-1771]()): Identifies when a single process reads key k with highest offset o1, then later reads k with highest offset o2 where o2 < o1.

**5. Elle Cycle Detection** ([jepsen/src/jepsen/tests/kafka.clj:1861-2093]()): Builds ww/wr/rw dependency graph between transactions, checks for cycles indicating isolation violations.

**6. Internal Consistency Checks** ([jepsen/src/jepsen/tests/kafka.clj:2095-2222]()): Verifies that within a single transaction, multiple reads of the same key maintain version order consistency.

Sources: [jepsen/src/jepsen/tests/kafka.clj:1-2882](), [jepsen/test/jepsen/tests/kafka_test.clj:1-454]()

## File Corruption Nemesis Pattern

File corruption provides disk-level fault injection, testing system recovery from data corruption, truncation, and snapshot/restore scenarios.

```mermaid
graph TB
    subgraph "Corruption Modes"
        Copy["copy<br/>Replace chunk with<br/>another chunk"]
        Bitflip["bitflip<br/>Flip random bits<br/>with probability p"]
        Snapshot["snapshot<br/>Save chunks<br/>to /tmp"]
        Restore["restore<br/>Restore saved<br/>chunks"]
        Truncate["truncate<br/>Resize file<br/>to n bytes"]
    end
    
    subgraph "Targeting Strategies"
        Helix["helix-gen<br/>All nodes, different<br/>stable regions"]
        Nodes["nodes-gen<br/>At most n nodes<br/>random subsets"]
    end
    
    subgraph "Implementation"
        Clj["jepsen.nemesis.file/corrupt-file-nemesis"]
        C["corrupt-file.c<br/>Compiled binary"]
        
        Clj --> C
    end
    
    Copy --> Helix
    Bitflip --> Helix
    Snapshot --> Nodes
    Restore --> Nodes
    Truncate --> Helix
    
    Helix --> Clj
    Nodes --> Clj
```

**File Corruption Architecture**

### Corruption Operations

**Operation Format:**
```clojure
{:f :copy-file-chunks
 :value [{:node "n1"
          :file "/var/db/data.log"
          :start 1024          ; Start byte (inclusive)
          :end 2048            ; End byte (exclusive)
          :chunk-size 256      ; Chunk size in bytes
          :mod 3               ; Corrupt every 3rd chunk
          :i 0                 ; Starting with chunk 0
          :probability 0.5}]}  ; Probability per chunk
```

### Corruption Modes

**`corrupt-file-nemesis [default-opts]`** ([jepsen/src/jepsen/nemesis/file.clj:107-186]()): Nemesis that handles five corruption modes:

| Mode | Function | Description |
|------|----------|-------------|
| **copy** | Overwrites chunks with other chunks from the file | Tests pointer validity, data structure mixing |
| **bitflip** | Flips random bits with given probability | Tests checksum detection, data integrity |
| **snapshot** | Copies chunks to `/tmp/jepsen/corrupt-file/snapshots/` | Saves state for later restore |
| **restore** | Copies saved chunks back into file | Simulates lost writes, rollback |
| **truncate** | Resizes file to specified byte count | Tests handling of incomplete data |

### Generator Patterns

**`helix-gen [default-opts f-gen]`** ([jepsen/src/jepsen/nemesis/file.clj:212-240]()): Assigns each node a stable region to corrupt. Node i corrupts chunks `[i, i+mod, i+2*mod, ...]` where `mod = node-count`. Creates a helix pattern where different nodes corrupt interleaved chunks.

**`nodes-gen [n default-opts f-gen]`** ([jepsen/src/jepsen/nemesis/file.clj:268-292]()): Restricts corruption to at most `n` nodes over the test duration. Each operation affects a random subset of those nodes. Useful for testing fault tolerance thresholds.

### Binary Implementation

The actual corruption is performed by a compiled C program ([resources/corrupt-file.c:1-769]()) for efficiency and precision:

**Key features:**
- Chunk-based operations with configurable start/end/size/modulus/index
- Exponential distribution for bitflip probability
- Snapshot files stored with naming scheme `/tmp/jepsen/corrupt-file/snapshots/{file}:{start}:{end}`
- CRC32 would be straightforward to add for verification

Sources: [jepsen/src/jepsen/nemesis/file.clj:1-293](), [resources/corrupt-file.c:1-769](), [jepsen/test/jepsen/nemesis/file_test.clj:1-582]()

## Pattern Composition

Testing patterns compose with core Jepsen components and with each other to create sophisticated tests.

```mermaid
graph TB
    subgraph "Example: Independent + Cycle + Kafka"
        IndGen["independent/concurrent-generator<br/>Partition keys across thread groups"]
        KafkaGen["kafka/txn-generator<br/>Convert to send/poll ops"]
        SubGen["kafka/interleave-subscribes<br/>Add subscription ops"]
        
        IndChecker["independent/checker<br/>Split history by key"]
        KafkaChecker["kafka/checker<br/>Analyze each key's log"]
        
        IndGen --> KafkaGen
        KafkaGen --> SubGen
        SubGen --> |"Operations"| History
        
        History --> IndChecker
        IndChecker --> KafkaChecker
    end
    
    subgraph "Example: Cycle + File Corruption"
        AppendGen["cycle.append/gen<br/>List-append txns"]
        FileNem["file/nodes-gen<br/>Corrupt minority of nodes"]
        
        Gen["gen/clients AppendGen"]
        Nem["gen/nemesis FileNem"]
        
        AppendGen --> Gen
        FileNem --> Nem
        
        Gen --> |"Mix"| History2["History"]
        Nem --> |"Mix"| History2
        
        History2 --> AppendChecker["cycle.append/checker<br/>Detect anomalies"]
    end
```

**Pattern Composition Examples**

### Composing Independent with Kafka

Testing multiple independent Kafka-style logs:

```clojure
(def test
  {:generator
   (gen/nemesis
     (gen/mix [(nemesis/clock-gen)
               (nemesis/partition-gen)]))
   
   :client
   (kafka-client)
   
   :generator
   (->> (gen/mix [read-gen write-gen])
        (kafka/txn-generator)
        (kafka/interleave-subscribes opts)
        (independent/concurrent-generator
          2                    ; 2 threads per key
          (range 10))          ; 10 independent keys
        gen/clients)
   
   :checker
   (checker/compose
     {:kafka    (independent/checker
                  (kafka/checker))
      :timeline (checker/timeline)})})
```

### Composing Cycle Detection with File Corruption

Testing transactional consistency under disk corruption:

```clojure
(def test
  {:nemesis
   (nemesis/compose
     {{:partition     (nemesis/partitioner)
       :file-corrupt  (file/corrupt-file-nemesis
                        {:chunk-size 4096})}})
   
   :generator
   (->> (gen/mix [(cycle.append/gen {:key-count 3})
                  (gen/nemesis
                    (gen/mix
                      [(nemesis/partition-gen)
                       (file/nodes-gen
                         (comp util/minority count :nodes)
                         {:file "/var/db/tx.log"}
                         (gen/repeat {:f :bitflip-file-chunks}))]))])
        (gen/time-limit 300))
   
   :checker
   (checker/compose
     {:cycle    (cycle.append/checker)
      :timeline (checker/timeline)})})
```

Sources: [jepsen/src/jepsen/independent.clj:232-257](), [jepsen/src/jepsen/tests/kafka.clj:210-254](), [jepsen/src/jepsen/tests/cycle/append.clj:24-46](), [jepsen/src/jepsen/nemesis/file.clj:212-292]()

## Pattern Selection Guide

| System Property | Recommended Pattern | Rationale |
|-----------------|-------------------|-----------|
| Single-object linearizability | Independent + Linearizability checker | Short histories per key, broad concurrency |
| Read-write transactions | Cycle Detection (list-append or rw-register) | Dependency graph analysis finds isolation violations |
| Queue/log semantics | Kafka workload | Models offset-based ordering, lost messages |
| Multiple independent subsystems | Independent + any workload | Partition testing across subsystems |
| Durability concerns | File corruption nemesis | Tests recovery from disk-level faults |
| Large state spaces | Independent + specialized workload | Keeps individual histories tractable |

### Integration Points

All patterns integrate with core Jepsen infrastructure:

**Generator Integration:**
- Patterns provide generators that produce operations in expected formats
- Compose with `gen/clients`, `gen/nemesis`, `gen/mix`, `gen/time-limit`
- Support standard generator protocols for updates and contexts

**Client Integration:**
- Clients implement the standard `jepsen.client/Client` protocol
- Operations use consistent `:f` (function) and `:value` (argument) structure
- Patterns expect clients to handle their specific operation types

**Checker Integration:**
- Checkers implement `jepsen.checker/Checker` protocol
- Return maps with `:valid?` boolean and optional `:results` data
- Compose with `checker/compose` for parallel analysis

**Nemesis Integration:**
- Fault patterns implement `jepsen.nemesis/Nemesis` protocol
- Coordinate with test execution via standard operation types
- Nemesis operations interleave with client operations in history

Sources: [jepsen/src/jepsen/independent.clj:1-378](), [jepsen/src/jepsen/tests/cycle/append.clj:1-47](), [jepsen/src/jepsen/tests/kafka.clj:1-2882](), [jepsen/src/jepsen/nemesis/file.clj:1-293]()

---

# Page: Independent Testing

# Independent Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/independent.clj](jepsen/src/jepsen/independent.clj)
- [jepsen/test/jepsen/generator_test.clj](jepsen/test/jepsen/generator_test.clj)
- [jepsen/test/jepsen/independent_test.clj](jepsen/test/jepsen/independent_test.clj)
- [jepsen/test/jepsen/perf_test.clj](jepsen/test/jepsen/perf_test.clj)

</details>



## Purpose and Scope

The `jepsen.independent` namespace provides facilities for testing multiple independent keys concurrently or sequentially within a single test run. This is particularly useful when testing expensive properties like linearizability, which require short histories but benefit from testing many independent instances to increase coverage of concurrency errors.

Independent testing transforms a test of a single entity (e.g., one register) into a test of multiple independent entities (e.g., a map of keys to registers), where each key's operations are isolated from others. This allows Jepsen to sample more operation sequences without increasing the length of any single history that must be checked.

For information about the general checker system that validates these histories, see [Checker System](#2.4). For information about how generators produce operations, see [Generator System](#2.3).

---

## Core Concepts

### Tuple Format

Independent operations wrap their values in **tuples** represented as `clojure.lang.MapEntry` instances. Each operation value becomes `[k v]` where `k` is the key identifying the independent entity and `v` is the actual operation value.

```mermaid
graph LR
    subgraph "Original Operation"
        OrigOp["op<br/>{:type :invoke<br/>:f :read<br/>:value 42}"]
    end
    
    subgraph "Independent Operation"
        IndepOp["op<br/>{:type :invoke<br/>:f :read<br/>:value [:key-a 42]}"]
    end
    
    subgraph "Tuple Structure"
        Tuple["MapEntry<br/>key = :key-a<br/>val = 42"]
    end
    
    OrigOp -->|"wrap with key"| IndepOp
    IndepOp -->|":value field"| Tuple
```

**Sources:** [jepsen/src/jepsen/independent.clj:27-35]()

| Function | Purpose |
|----------|---------|
| `tuple` | Constructs a `MapEntry` tuple `[k v]` |
| `tuple?` | Returns true if value is a `MapEntry` instance |

### Motivation

Expensive checkers like linearizability analysis have computational complexity that grows with history length. However, testing only short histories reduces the probability of exposing concurrency bugs. Independent testing solves this by:

1. **Parallelizing verification**: Each key's history can be checked independently
2. **Increasing sample diversity**: Test many short histories instead of one long history
3. **Maintaining test cost**: Overall analysis time remains bounded

**Sources:** [jepsen/src/jepsen/independent.clj:1-7]()

---

## Sequential Generator

The `sequential-generator` produces operations for a sequence of keys one at a time. It exhausts all operations for the first key before moving to the second key, and so on.

### Sequential Generator Flow

```mermaid
sequenceDiagram
    participant Gen as "sequential-generator"
    participant FGen as "fgen function"
    participant SubGen1 as "Generator for k1"
    participant SubGen2 as "Generator for k2"
    participant Output as "Operation Stream"
    
    Gen->>FGen: Call with k1
    FGen->>SubGen1: Return generator
    loop Until k1 exhausted
        SubGen1->>Output: {:value 0}
        Gen->>Output: Wrap as [:k1 0]
        SubGen1->>Output: {:value 1}
        Gen->>Output: Wrap as [:k1 1]
    end
    
    Gen->>FGen: Call with k2
    FGen->>SubGen2: Return generator
    loop Until k2 exhausted
        SubGen2->>Output: {:value 0}
        Gen->>Output: Wrap as [:k2 0]
    end
```

**Sources:** [jepsen/src/jepsen/independent.clj:37-53]()

### Function Signature

```clojure
(sequential-generator keys fgen)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `keys` | sequence | Collection of keys `[k1 k2 ...]` |
| `fgen` | function | Pure function `(fgen k)` that returns a generator for key `k` |

**Returns:** A generator that processes keys sequentially, wrapping each operation's `:value` in a `[k value]` tuple.

**Requirements:** The `fgen` function must be **pure** (deterministic, no side effects).

### Example Usage

From test code [jepsen/test/jepsen/generator_test.clj:17-32]():

```clojure
(independent/sequential-generator
  [:x :y]
  (fn [k]
    (->> (range)
         (map (partial hash-map :type :invoke, :value))
         (gen/limit 3))))
```

This generates operations like:
- `{:value [:x 0]}`, `{:value [:x 1]}`, `{:value [:x 2]}` (key `:x`)
- `{:value [:y 0]}`, `{:value [:y 1]}`, `{:value [:y 2]}` (key `:y`)

**Sources:** [jepsen/test/jepsen/generator_test.clj:17-32]()

---

## Concurrent Generator

The `concurrent-generator` enables multiple keys to be tested simultaneously by partitioning threads into groups. Each group works on a single key until that key's generator is exhausted, then moves to the next available key.

### Thread Group Architecture

```mermaid
graph TB
    subgraph "Worker Threads"
        T0["Thread 0"]
        T1["Thread 1"]
        T2["Thread 2"]
        T3["Thread 3"]
        T4["Thread 4"]
        T5["Thread 5"]
    end
    
    subgraph "Thread Groups (n=2)"
        G0["Group 0<br/>{0, 1}"]
        G1["Group 1<br/>{2, 3}"]
        G2["Group 2<br/>{4, 5}"]
    end
    
    subgraph "Key Assignment"
        K0["Key k0<br/>Generator"]
        K1["Key k1<br/>Generator"]
        K2["Key k2<br/>Generator"]
    end
    
    T0 --> G0
    T1 --> G0
    T2 --> G1
    T3 --> G1
    T4 --> G2
    T5 --> G2
    
    G0 -.->|"initially"| K0
    G1 -.->|"initially"| K1
    G2 -.->|"initially"| K2
    
    G0 -.->|"when k0 done"| K3["Key k3"]
    G1 -.->|"when k1 done"| K4["Key k4"]
```

**Sources:** [jepsen/src/jepsen/independent.clj:55-99]()

### Function Signature

```clojure
(concurrent-generator n keys fgen)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `n` | positive integer | Number of threads per group (must divide total thread count evenly) |
| `keys` | sequence | Collection of keys to process |
| `fgen` | function | Pure function `(fgen k)` that returns a generator for key `k` |

**Returns:** A generator that processes multiple keys concurrently using thread groups.

**Requirements:**
- Thread IDs must be contiguous starting from 0
- Total thread count must be a multiple of `n`
- Only worker threads participate (nemesis excluded by design)
- `fgen` must be pure

**Sources:** [jepsen/src/jepsen/independent.clj:232-257]()

### ConcurrentGenerator Implementation

The `ConcurrentGenerator` record maintains the following state:

| Field | Type | Purpose |
|-------|------|---------|
| `n` | integer | Threads per group |
| `fgen` | function | Generator factory function |
| `group->threads` | vector | Maps group index to set of thread IDs (lazy init) |
| `thread->group` | map | Maps thread ID to group index (lazy init) |
| `group->context-filter` | vector | Context filters for each group (lazy init) |
| `keys` | sequence | Remaining keys to process |
| `gens` | vector | Current generator for each group (nil if exhausted) |

**Sources:** [jepsen/src/jepsen/independent.clj:109-125]()

### Operation Generation Algorithm

```mermaid
flowchart TD
    Start["gen/op called"] --> InitMaps["Initialize thread/group<br/>mappings if needed"]
    InitMaps --> InitGens["Initialize generators<br/>for each group<br/>(consume first N keys)"]
    InitGens --> GetFree["Identify free<br/>thread groups"]
    GetFree --> LoopGroups["For each free group"]
    
    LoopGroups --> CheckGen{"Generator<br/>exists?"}
    CheckGen -->|"no"| TryReplace{"More keys<br/>available?"}
    TryReplace -->|"yes"| Replace["Create new generator<br/>from next key"]
    TryReplace -->|"no"| NextGroup["Next group"]
    Replace --> AskOp
    
    CheckGen -->|"yes"| AskOp["Ask generator<br/>for operation"]
    AskOp --> GotOp{"Got op?"}
    GotOp -->|"yes"| Compare["Compare with<br/>soonest so far"]
    GotOp -->|"no"| TryReplace
    
    Compare --> NextGroup
    NextGroup --> MoreGroups{"More free<br/>groups?"}
    MoreGroups -->|"yes"| LoopGroups
    MoreGroups -->|"no"| HaveSoonest{"Have soonest<br/>op?"}
    
    HaveSoonest -->|"yes"| ReturnOp["Return [op, gen']"]
    HaveSoonest -->|"no"| CheckPending{"Any generators<br/>still active?"}
    CheckPending -->|"yes"| ReturnPending["Return [:pending, gen']"]
    CheckPending -->|"no"| ReturnNil["Return nil"]
```

**Sources:** [jepsen/src/jepsen/independent.clj:128-221]()

The algorithm:

1. **Lazy initialization**: On first call, builds thread/group mappings and creates initial generators
2. **Free group detection**: Identifies which groups have available threads
3. **Per-group polling**: Asks each free group's generator for an operation
4. **Generator replacement**: When a generator exhausts, replaces it with a new key if available
5. **Soonest selection**: Returns the operation with the earliest execution time
6. **Pending state**: If no operation is immediately available but generators remain active, returns `:pending`

### Update Routing

When an operation completes, the `update` method routes it to the appropriate group's generator:

```clojure
(update [this test ctx event]
  (let [process (:process event)
        thread  (gen/process->thread ctx process)
        group   (thread->group thread)
        unlifted-op (update event :value val)]
    (ConcurrentGenerator.
      n fgen group->threads thread->group group->context-filter keys
      (update gens group gen/update test ctx unlifted-op))))
```

Note that the operation value is "unlifted" by extracting the `val` portion of the tuple before passing to the underlying generator.

**Sources:** [jepsen/src/jepsen/independent.clj:223-230]()

### Example Usage

From test code [jepsen/test/jepsen/generator_test.clj:34-70]():

```clojure
(independent/concurrent-generator
  2                     ; 2 threads per group
  [:k0 :k1 :k2 :k3 :k4] ; 5 keys
  (fn [k]
    (->> [:v0 :v1 :v2]  ; Three values per key
         (map (partial hash-map :type :invoke, :value)))))
```

With 6 worker threads, this creates 3 groups of 2 threads each. Groups 0, 1, and 2 initially work on keys k0, k1, and k2 concurrently. When a group finishes its key, it picks up the next available key (k3 or k4).

**Sources:** [jepsen/test/jepsen/generator_test.clj:34-70]()

---

## Independent Checker

The `checker` function lifts a checker that operates on simple values to one that operates on `[k v]` tuple values. It partitions the history by key and runs the underlying checker on each subhistory independently.

### Subhistory Partitioning

```mermaid
graph TB
    subgraph "Original History"
        H["Full History<br/>[:k0 :v0]<br/>[:k1 :v0]<br/>[:k0 :v1]<br/>[:k1 :v1]<br/>{:nemesis :start}"]
    end
    
    subgraph "Partition by Key"
        HK["history-keys<br/>Extract unique keys"]
        SH["subhistories<br/>Concurrent fold"]
    end
    
    subgraph "Subhistories"
        SK0["k0 subhistory<br/>[:k0 :v0]<br/>[:k0 :v1]<br/>{:nemesis :start}"]
        SK1["k1 subhistory<br/>[:k1 :v0]<br/>[:k1 :v1]<br/>{:nemesis :start}"]
    end
    
    subgraph "Checking"
        C0["checker/check<br/>on k0 history"]
        C1["checker/check<br/>on k1 history"]
    end
    
    subgraph "Results"
        R0["k0 results<br/>{:valid? true}"]
        R1["k1 results<br/>{:valid? false}"]
        Merged["Merged<br/>{:valid? false<br/>:results {k0..., k1...}<br/>:failures [k1]}"]
    end
    
    H --> HK
    HK --> SH
    SH --> SK0
    SH --> SK1
    
    SK0 --> C0
    SK1 --> C1
    
    C0 --> R0
    C1 --> R1
    
    R0 --> Merged
    R1 --> Merged
```

**Sources:** [jepsen/src/jepsen/independent.clj:259-325](), [jepsen/src/jepsen/independent.clj:327-378]()

### Subhistory Construction

The `subhistories` function uses a parallel fold over the history to construct per-key subhistories:

1. **Extract keys**: Identifies all unique keys in the history
2. **Concurrent fold**: Uses `jepsen.history.fold/loopf` to partition operations
3. **Tuple operations**: Operations with `[k v]` tuples are unwrapped and added to key `k`'s subhistory
4. **Non-tuple operations**: Operations without tuples (e.g., nemesis operations) are added to **every** subhistory

This ensures that each subhistory contains:
- All operations for its specific key (unwrapped)
- All non-keyed operations like nemesis faults and info logs

**Sources:** [jepsen/src/jepsen/independent.clj:271-325]()

### Checker Results Structure

The independent checker returns a result map with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `:valid?` | boolean/`:unknown` | Merged validity using `merge-valid` (false > unknown > true) |
| `:results` | sorted map | Map of keys to individual checker results |
| `:failures` | vector | Keys whose checker results were not valid |

Each key's results are written to:
- `store/<test-name>/independent/<key>/results.edn` - Analysis results
- `store/<test-name>/independent/<key>/history.edn` - Subhistory

**Sources:** [jepsen/src/jepsen/independent.clj:342-378]()

### Example Usage

From test code [jepsen/test/jepsen/independent_test.clj:42-62]():

```clojure
(let [even-checker (reify checker/Checker
                     (check [this test history opts]
                       {:valid? (even? (count history))}))
      history (->> (fn [k] (->> (range k)
                                (map (partial array-map :value))))
                   (sequential-generator [0 1 2 3])
                   (gen/nemesis nil)
                   ...)]
  (checker/check (checker even-checker)
                 test
                 history
                 {}))
```

Returns:
```clojure
{:valid? false
 :results {1 {:valid? true}
           2 {:valid? false}
           3 {:valid? true}}
 :failures [2]}
```

**Sources:** [jepsen/test/jepsen/independent_test.clj:42-62]()

---

## Integration with Test Components

### Generator Integration

Independent generators work with the standard generator protocol and can be composed with other generators:

```mermaid
graph LR
    subgraph "Generator Composition"
        Indep["independent/<br/>sequential-generator<br/>or concurrent-generator"]
        Clients["gen/clients<br/>(excludes nemesis)"]
        Nemesis["gen/nemesis<br/>(for faults)"]
        Final["Final Generator"]
    end
    
    Indep --> Clients
    Clients --> Final
    Nemesis --> Final
```

Note: `concurrent-generator` automatically applies `gen/clients` to exclude the nemesis thread, while `sequential-generator` should be wrapped with `gen/clients` explicitly.

**Sources:** [jepsen/src/jepsen/independent.clj:256-257](), [jepsen/test/jepsen/generator_test.clj:30-31]()

### Client Implementation

Clients receive operations with tuple values and must unwrap them:

```clojure
(invoke! [client test op]
  (let [[k v] (:value op)]
    ; Work with key k and value v
    ...))
```

The client should not return the tuple in the result; the generator system handles tuple wrapping/unwrapping automatically.

### Checker Composition

Independent checkers compose with other checkers via `checker/compose`:

```clojure
(checker/compose
  {:independent (independent/checker my-checker)
   :perf        (checker/perf)
   :stats       (checker/stats)})
```

Each independent key's results are stored in separate subdirectories under `independent/`.

**Sources:** [jepsen/src/jepsen/independent.clj:349-363]()

---

## Performance Considerations

### Memory and Parallelism

The independent checker uses `bounded-pmap` for parallel checking of subhistories, which limits concurrent checker invocations to avoid memory exhaustion:

| Aspect | Implementation |
|--------|----------------|
| Parallelism | `bounded-pmap` in `checker/check` |
| Subhistory storage | Materialized in memory using Bifurcan collections |
| Lazy loading | Subhistories are built lazily during fold |
| File I/O | Per-key results and histories written to disk |

**Sources:** [jepsen/src/jepsen/independent.clj:346-366]()

### Thread Count Requirements

For `concurrent-generator`:
- Total thread count must be a multiple of `n` (group size)
- Fewer groups = larger histories per key (more expensive to check)
- More groups = more keys tested concurrently (better parallelism)

The generator validates these requirements and throws descriptive errors if violated:

```clojure
(assert (= thread-count (* group-size group-count))
        (str "This jepsen.independent/concurrent-generator has "
             thread-count " threads to work with, but can only use "
             (* group-size group-count) " of those threads..."))
```

**Sources:** [jepsen/src/jepsen/independent.clj:70-79]()

---

## Common Patterns

### Register Map Testing

Transform a single register test into a map of independent registers:

```clojure
{:generator (independent/sequential-generator
              (range 10)  ; 10 independent keys
              (fn [k]
                (gen/mix [r w cas])))
 :checker   (independent/checker
              (checker/linearizable {:model (model/register)}))}
```

### Key Space Exploration

Use concurrent generation to explore a large key space with limited checker cost:

```clojure
{:concurrency 12  ; 12 worker threads
 :generator (independent/concurrent-generator
              3                    ; 3 threads per key
              (range 1000)         ; Test 1000 keys
              (fn [k] 
                (gen/limit 100 ops-for-key)))
 :checker (independent/checker expensive-checker)}
```

This tests up to 4 keys concurrently (12 threads ÷ 3 threads per key), with each key's history limited to 100 operations.

### Nemesis Integration

Non-tuple operations (like nemesis faults) appear in all subhistories:

```clojure
(gen/nemesis
  (gen/seq (cycle [{:type :info, :f :start}
                   (gen/sleep 30)
                   {:type :info, :f :stop}
                   (gen/sleep 30)])))
```

These operations provide timing context for understanding anomalies in individual keys.

**Sources:** [jepsen/src/jepsen/independent.clj:300-307]()

---

# Page: Cycle Detection

# Cycle Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/tests/cycle.clj](jepsen/src/jepsen/tests/cycle.clj)
- [jepsen/src/jepsen/tests/cycle/append.clj](jepsen/src/jepsen/tests/cycle/append.clj)
- [jepsen/src/jepsen/tests/cycle/wr.clj](jepsen/src/jepsen/tests/cycle/wr.clj)

</details>



Cycle detection is a core technique in Jepsen for identifying consistency violations in distributed systems. By analyzing the relationships between operations in a history, Jepsen constructs dependency graphs where cycles indicate violations of the expected consistency model. This page explains the cycle detection subsystem, its implementation, and how to use it in Jepsen tests.

## Key Concepts

Distributed systems with consistency guarantees should execute transactions in an order that respects certain invariants. When these invariants are violated, we can detect them by finding cycles in a dependency graph constructed from the operation history.

### Dependency Graphs

Dependency graphs represent ordered relationships between operations. Each node is a transaction or operation, and edges represent dependencies between them. Different types of graphs capture different consistency properties:

```mermaid
graph LR
    subgraph wrGraph["cycle/wr-graph"]
        tx1["Transaction 1"] -->|"write → read"| tx2["Transaction 2"]
    end
    
    subgraph monotonicGraph["cycle/monotonic-key-graph"]
        mtx1["Transaction 1"] -->|"monotonic value"| mtx2["Transaction 2"]
    end
    
    subgraph realtimeGraph["cycle/realtime-graph"]
        rtx1["Transaction 1"] -->|"realtime order"| rtx2["Transaction 2"]
    end
```

Sources: [jepsen/src/jepsen/tests/cycle.clj:9-16](), [tidb/src/tidb/monotonic.clj:106-108]()

### Cycles as Consistency Violations

When a cycle exists in a dependency graph, it indicates a consistency violation. Different types of cycles correspond to different anomalies:

```mermaid
graph LR
    t1["T1: write(x=1)"] -->|"write → read"| t2["T2: read(x=1), write(y=1)"]
    t2 -->|"write → read"| t3["T3: read(y=1), write(z=1)"]
    t3 -->|"write → read"| t4["T4: read(z=1), write(x=0)"]
    t4 -->|"write → read"| t1["T1"]
    
    subgraph cycleName["Cycle (Consistency Violation)"]
        t1
        t2
        t3
        t4
    end
```

Sources: [tidb/src/tidb/monotonic.clj:106-108](), [dgraph/src/jepsen/dgraph/wr.clj:23-26]()

## Architecture

Jepsen's cycle detection system is built around the `jepsen.tests.cycle` namespace, which provides a checker that delegates most of the actual cycle detection to the Elle library.

```mermaid
graph TD
    testHistory["Test History"] --> jepsenCycleChecker["jepsen.tests.cycle/checker"]
    jepsenCycleChecker --> analyzeFn["analyze-fn"]
    analyzeFn --> graphConstruction["Graph Construction"]
    graphConstruction --> elleCheck["elle.core/check"]
    elleCheck --> cycleDetection["Cycle Detection"]
    cycleDetection --> detectedAnomalies["Detected Anomalies"]
```

Sources: [jepsen/src/jepsen/tests/cycle.clj:9-16]()

### Core Cycle Checker

The `jepsen.tests.cycle/checker` function creates a checker that uses an analysis function to construct a dependency graph, then passes that graph to Elle for cycle detection:

```mermaid
sequenceDiagram
    participant jepsenTest as "Jepsen Test"
    participant client as "Client" 
    participant db as "Database Under Test"
    participant checker as "jepsen.tests.cycle/checker"
    participant analyzeFn as "analyze-fn"
    participant elle as "elle.core/check"
    
    jepsenTest->>client: "invoke! operations"
    client->>db: "Execute transactions"
    db->>client: "Results"
    client->>jepsenTest: "Complete history"
    jepsenTest->>checker: "history"
    checker->>analyzeFn: "history"
    analyzeFn->>analyzeFn: "Construct dependency graphs"
    analyzeFn->>elle: "[graph, explainer]"
    elle->>elle: "Detect cycles"
    elle->>checker: "Results with anomalies"
    checker->>jepsenTest: "Test results"
```

Sources: [jepsen/src/jepsen/tests/cycle.clj:9-16]()

The checker is implemented as a thin wrapper around Elle's core functionality. It takes an `analyze-fn` function that processes a history and returns a pair of `[graph, explainer]`, which are then passed to `elle.core/check`.

## Specialized Cycle Detectors

Jepsen provides specialized cycle detectors for different types of operations.

### List Append Operations

The `jepsen.tests.cycle.append` namespace provides a checker for operations that append to lists and read their values:

```
jepsen.tests.cycle.append/checker
└── elle.list-append/check
    ├── Constructs dependency graphs from list appends
    └── Detects cycles indicating consistency violations
```

This checker analyzes histories where transactions perform appends and reads on named lists. It can detect anomalies like G1a (read skew), G1b (write skew), G1c (circular information flow), and G2 (anti-dependency cycles).

Sources: [jepsen/src/jepsen/tests/cycle/append.clj:11-22]()

### Write-Read Operations

The `jepsen.tests.cycle.wr` namespace provides a checker for simple write and read operations:

```
jepsen.tests.cycle.wr/checker
└── elle.rw-register/check
    ├── Constructs dependency graphs from reads and writes
    └── Detects cycles indicating consistency violations
```

This checker is specialized for testing systems where operations are direct reads and writes to registers.

Sources: [jepsen/src/jepsen/tests/cycle/wr.clj:10-25]()

## Usage Examples

### Basic Cycle Checking

To use the basic cycle checker, you need to provide an analysis function that constructs a dependency graph from your operation history:

```clojure
(cycle/checker
  (cycle/combine cycle/monotonic-key-graph
                cycle/realtime-graph))
```

This example combines two graph types:
- `monotonic-key-graph`: Tracks monotonically increasing values
- `realtime-graph`: Adds edges based on real-time happens-before relationships

Sources: [tidb/src/tidb/monotonic.clj:106-108]()

### Write-Read Cycle Checking

For systems with simple read and write operations, you can use the write-read cycle checker:

```clojure
(wr/checker {:wfr-keys?         true
             :sequential-keys?   true
             :anomalies          [:G0 :G1c :G-single :G1a :G1b :internal]
             :additional-graphs  [elle/realtime-graph]})
```

This configures the checker to detect specific anomalies and to include additional dependency edges based on real-time ordering.

Sources: [dgraph/src/jepsen/dgraph/wr.clj:22-27]()

### List-Append Cycle Checking

For systems that support list append operations, you can use the list-append cycle checker:

```clojure
(append/checker {:anomalies         [:G-single]
                 :additional-graphs [cycle/realtime-graph]})
```

This checks for G-single anomalies and includes realtime edges in the dependency graph.

Sources: [tidb/src/tidb/monotonic.clj:211-212]()

## Integration with Test Workloads

Cycle detection is typically integrated into Jepsen tests through workloads that combine generators, clients, and checkers.

### Monotonic Increment Workload

The `tidb.monotonic/inc-workload` function creates a workload that tests monotonically increasing values:

```clojure
{:client (IncrementClient. nil)
 :checker (checker/compose
            {:cycle (cycle/checker
                      (cycle/combine cycle/monotonic-key-graph
                                    cycle/realtime-graph))
             :timeline (timeline/html)})
 :generator (->> (gen/mix [(incs key-count)
                          (reads key-count)]))}
```

This workload:
1. Uses `IncrementClient` to interact with the database
2. Applies a cycle checker that combines monotonic-key and realtime graphs
3. Generates a mix of increment and read operations

Sources: [tidb/src/tidb/monotonic.clj:101-111]()

### Append Workload

The `tidb.monotonic/append-workload` function creates a workload for testing list append operations:

```clojure
{:client (append-client (txn/client {:val-type "text"}))
 :generator (->> (append-txns {:min-txn-length      1
                              :max-txn-length      4
                              :key-count           5
                              :max-writes-per-key  16})
                 (map (fn [txn] {:type :invoke, :f :txn, :value txn}))
                 gen/seq)
 :checker (append/checker {:anomalies         [:G-single]
                          :additional-graphs [cycle/realtime-graph]})}
```

This workload:
1. Uses a specialized `append-client` that handles list append operations
2. Generates transactions with append operations
3. Applies the `append/checker` to detect cycles

Sources: [tidb/src/tidb/monotonic.clj:201-212]()

## Conclusion

Cycle detection is a powerful technique for identifying consistency violations in distributed systems. Jepsen's cycle detection subsystem provides a flexible way to define dependency relationships between operations and detect cycles that indicate violations of the system's consistency guarantees.

The system integrates tightly with Elle, a more comprehensive library for analyzing consistency anomalies. Through specialized checkers for different types of operations, Jepsen makes it easy to test a wide range of distributed systems for various consistency properties.

---

# Page: Kafka Workload Pattern

# Kafka Workload Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/resources/corrupt-file.c](jepsen/resources/corrupt-file.c)
- [jepsen/src/jepsen/control/retry.clj](jepsen/src/jepsen/control/retry.clj)
- [jepsen/src/jepsen/control/scp.clj](jepsen/src/jepsen/control/scp.clj)
- [jepsen/src/jepsen/nemesis/file.clj](jepsen/src/jepsen/nemesis/file.clj)
- [jepsen/src/jepsen/reconnect.clj](jepsen/src/jepsen/reconnect.clj)
- [jepsen/src/jepsen/tests/kafka.clj](jepsen/src/jepsen/tests/kafka.clj)
- [jepsen/test/jepsen/common_test.clj](jepsen/test/jepsen/common_test.clj)
- [jepsen/test/jepsen/nemesis/file_test.clj](jepsen/test/jepsen/nemesis/file_test.clj)
- [jepsen/test/jepsen/tests/kafka_test.clj](jepsen/test/jepsen/tests/kafka_test.clj)

</details>



## Purpose and Scope

This document describes the Kafka workload pattern, a specialized testing framework for systems that behave like Apache Kafka or compatible queue systems (e.g., Redpanda). The workload models append-only logs with topic-partition semantics, producer-consumer operations, and transactional guarantees. It provides generators for producing realistic workloads and sophisticated checkers for detecting various consistency anomalies.

For general transactional testing patterns using list-append, see [Cycle Detection](#4.2). For testing independent keys concurrently, see [Independent Testing](#4.1).

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1-171]()

## Abstract Model

The Kafka workload models a distributed queueing system with the following concepts:

| Concept | Description |
|---------|-------------|
| **Partition** | A totally-ordered append-only log storing messages at sequential offsets |
| **Topic** | A collection of partitions, providing partial ordering |
| **Offset** | An integer position within a partition's log |
| **Message** | An arbitrary unique value stored at a specific offset |
| **Key** | An abstract integer mapping bijectively to a topic-partition pair |

Each client maintains both a **producer** (for sending messages) and a **consumer** (for polling messages). Consumers can either **subscribe** to topics (letting the system assign partitions) or **assign** themselves specific partitions manually.

```mermaid
graph TB
    subgraph "Abstract Model"
        Key["Key (Integer)"]
        TopicPartition["Topic-Partition"]
        Log["Append-Only Log"]
        
        Key -->|"maps to"| TopicPartition
        TopicPartition -->|"contains"| Log
        
        Log -->|"stores"| M0["Offset 0: Value"]
        Log -->|"stores"| M1["Offset 1: Value"]
        Log -->|"stores"| M2["Offset 2: Value"]
        Log -->|"stores"| Mn["Offset n: Value"]
    end
    
    subgraph "Client Operations"
        Producer["Producer"]
        Consumer["Consumer"]
        
        Producer -->|"send(key, value)"| TopicPartition
        Consumer -->|"poll()"| TopicPartition
        Consumer -->|"subscribe([keys])"| TopicPartition
        Consumer -->|"assign([keys])"| TopicPartition
    end
    
    style Key fill:#f9f9f9
    style TopicPartition fill:#f9f9f9
    style Log fill:#f9f9f9
```

**Diagram: Kafka Abstract Model**

The workload uses abstract integer keys rather than explicit topic-partition identifiers, with clients responsible for the bijective mapping.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:6-23](), [jepsen/src/jepsen/tests/kafka.clj:93-98]()

## Operation Types

### Basic Operations

Operations are represented as micro-operations within transaction values:

| Operation | Invocation Format | Completion Format | Description |
|-----------|------------------|-------------------|-------------|
| `:send` | `[:send key value]` | `[:send key [offset value]]` | Append value to key's partition, returns offset |
| `:poll` | `[:poll]` | `[:poll {key [[offset value] ...]}]` | Retrieve messages from assigned partitions |
| `:subscribe` | `{:f :subscribe, :value [k1 k2 ...]}` | Same | Subscribe to topics containing keys |
| `:assign` | `{:f :assign, :value [k1 k2 ...]}` | Same | Manually assign partitions |

### Transaction Wrappers

Operations are grouped by transaction type:

- **`:poll`** - Pure read transactions containing only `[:poll]` micro-ops
- **`:send`** - Pure write transactions containing only `[:send k v]` micro-ops  
- **`:txn`** - Mixed transactions with both sends and polls

```mermaid
graph LR
    subgraph "Operation Construction"
        LA["list-append<br/>generator"]
        TxnGen["txn-generator"]
        
        LA -->|"[:append k v]<br/>[:r]"| TxnGen
        TxnGen -->|"[:send k v]<br/>[:poll]"| Tagged["tag-rw"]
        Tagged -->|":f :send/:poll/:txn"| Interleave["InterleaveSubscribes"]
        Interleave -->|"+ :subscribe/:assign"| Final["Operations"]
    end
    
    subgraph "Micro-Operations"
        Send["[:send key value]"]
        Poll["[:poll]"]
        Subscribe["{:f :subscribe<br/>:value [keys]}"]
        Assign["{:f :assign<br/>:value [keys]}"]
    end
    
    Final --> Send
    Final --> Poll
    Final --> Subscribe
    Final --> Assign
```

**Diagram: Operation Construction Pipeline**

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:24-83](), [jepsen/src/jepsen/tests/kafka.clj:210-224]()

## Generator Components

### Core Generator Pipeline

The Kafka workload builds on top of list-append generators, transforming and enriching operations:

```mermaid
graph TD
    subgraph "Generator Stack"
        Base["list-append<br/>generator<br/>(from append/gen)"]
        TxnG["txn-generator<br/>:append → :send<br/>:r → :poll"]
        TagRW["tag-rw<br/>Tags pure send/poll"]
        IntSub["InterleaveSubscribes<br/>Adds subscribe/assign ops"]
        PollU["PollUnseen<br/>Tracks unread offsets"]
        Track["TrackKeyOffsets<br/>Records max offsets"]
        Final["FinalPolls<br/>Ensures complete reads"]
        Crash["crash-client-gen<br/>Optional client crashes"]
        
        Base --> TxnG
        TxnG --> TagRW
        TagRW --> IntSub
        IntSub --> PollU
        PollU --> Track
        Track --> Final
        Crash -.->|"interleaved"| PollU
    end
```

**Diagram: Generator Composition Stack**

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:208-254]()

### Key Generator Records

#### `txn-generator`

Transforms list-append operations to Kafka-specific micro-operations:
- `[:append k v]` → `[:send k v]`
- `[:r]` → `[:poll]`
- Adds `:keys` field tracking which keys the operation touches

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:210-224]()

#### `InterleaveSubscribes`

With probability `sub-p` (default 1/64), replaces operations with `:subscribe` or `:assign` operations for recently seen keys. This tests dynamic partition assignment and rebalancing.

**Fields:**
- `sub-p` - Probability of emitting subscribe/assign instead of normal op
- `gen` - Underlying generator

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:226-254]()

#### `PollUnseen`

Tracks sent but unpolled offsets per key. When operations include `:assign` or `:subscribe`, occasionally injects keys with unseen data to encourage reading uncommitted writes.

**State:**
- `sent` - Map of keys to maximum sent offsets
- `polled` - Map of keys to maximum polled offsets

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:326-384]()

#### `TrackKeyOffsets`

Maintains an atom tracking the highest offset observed for each key, used by `FinalPolls` to ensure complete coverage.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:386-406]()

#### `FinalPolls`

Generates final polling operations to ensure all written data has been read before analysis. Repeats every 10 seconds until caught up to target offsets:

1. Crash client (force fresh state)
2. Check topic-partition state via admin API
3. Assign all keys and seek to beginning
4. Poll repeatedly

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:408-462]()

## Analysis Pipeline

### Version Order Construction

The checker first constructs a canonical order of values for each key by examining offsets from both sends and polls:

```mermaid
graph TB
    subgraph "Version Order Construction"
        History["Operation History"]
        Fold["Parallel Fold<br/>(version-orders)"]
        Logs["Bifurcan IntMap<br/>offset → Set[values]"]
        Datafy["datafy-version-order-log"]
        Final["Version Order<br/>{:by-index [values]<br/>:by-value {v → idx}<br/>:log [offsets → values]}"]
        
        History --> Fold
        Fold --> Logs
        Logs --> Datafy
        Datafy --> Final
    end
    
    subgraph "Error Detection"
        Final --> Inconsistent["Inconsistent Offsets<br/>Same offset, different values"]
    end
```

**Diagram: Version Order Analysis**

The version order maps each key to:
- `:log` - Vector mapping offsets to sets of values (may have gaps)
- `:by-index` - Dense vector mapping indices to single values
- `:by-value` - Map from values to their index in the dense order

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:908-1021]()

### Helper Functions for Operation Analysis

| Function | Purpose |
|----------|---------|
| `op-writes` | Extract map of keys to values written |
| `op-write-offsets` | Extract map of keys to offsets written |
| `op-write-pairs` | Extract map of keys to [offset, value] pairs written |
| `op-reads` | Extract map of keys to values read (memoized via `op-reads-index`) |
| `op-read-offsets` | Extract map of keys to offsets read |
| `op-read-pairs` | Extract map of keys to [offset, value] pairs read |

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:494-597]()

## Anomaly Detection

### 1. Inconsistent Offsets (G0)

Occurs when the same key-offset pair maps to multiple distinct values. This violates the fundamental assumption that offsets uniquely identify messages.

```mermaid
graph LR
    subgraph "Inconsistent Offset Example"
        W1["Write: [k, offset=5] → value_a"]
        W2["Write: [k, offset=5] → value_b"]
        Error["Error: offset 5<br/>has multiple values"]
        
        W1 -.-> Error
        W2 -.-> Error
    end
```

**Diagram: Inconsistent Offset Anomaly**

**Detection:** During version order construction, any offset mapping to multiple values in `:log` triggers an error.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1014-1021]()

### 2. Aborted Reads (G1a)

Occurs when a `:fail` send operation's value is later observed by a poll. This means the system exposed uncommitted data.

**Detection:** Compare failed writes against successfully read values.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1023-1034]()

### 3. Lost Writes

A write with offset ≤ the maximum observed offset for a key should have been visible to all consumers. If an `:ok` send at offset O is never polled, but higher offsets are polled, the write was lost.

```mermaid
graph TB
    subgraph "Lost Write Detection"
        Send1["send(k, v1) → offset 3<br/>:ok"]
        Send2["send(k, v2) → offset 5<br/>:ok"]
        Poll["poll() reads offsets 0,1,2,5<br/>for key k"]
        Error["Lost Write: v1 at offset 3<br/>never observed"]
        
        Send1 --> Error
        Send2 -.->|"proves offset 5 exists"| Error
        Poll -.->|"skips offset 3"| Error
    end
```

**Diagram: Lost Write Anomaly**

For each key:
1. Find highest polled index
2. Check all `:ok` sends at or below that index
3. Report any that were never polled

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1036-1116]()

### 4. Poll Skips

Within a single process, successive poll operations should advance monotonically through offsets. A skip occurs when poll operations observe offsets [o1, o2], then [o4, o5], but we know offset o3 exists.

**State Tracking:** Maintains per-process state of last-polled offsets per key. Resets on `:subscribe` or `:assign` operations that change the key set.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1118-1279]()

### 5. Non-Monotonic Polls

A process polls key k and observes final value v1, then later polls k again with first value v2 where v2 appears before v1 in the version order. This indicates the consumer's offset went backwards.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1281-1365]()

### 6. Non-Monotonic Sends

A process sends values [v1, v2] to key k in transaction T1, then sends [v3, v4] in T2, but v1 appears after v3 in the version order. This indicates writes were reordered.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1367-1446]()

### 7. Internal Poll Skips

Within a single transaction or across multiple `[:poll]` micro-ops in one transaction, offsets should be contiguous (modulo transaction control messages). Gaps indicate the consumer skipped messages.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1448-1523]()

### 8. Internal Send Gaps

Within a single transaction, multiple sends to the same key should produce consecutive offsets. Gaps indicate interference from other transactions or lost writes.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1525-1595]()

### 9. Transactional Cycle Analysis

Uses Elle to detect cycles in the transaction dependency graph based on:

- **ww (write-write):** T1 sends v1 to k, T2 sends v2 to k, and v1 < v2 in version order
- **wr (write-read):** T1 sends v1 to k, T2's highest read of k is v1
- **rw (read-write):** T1's highest read of k is at index i1, T2 sends at i2, and i1 < i2

```mermaid
graph LR
    subgraph "Dependency Graph Construction"
        VO["Version Orders<br/>per key"]
        Pairs["Transaction Pairs<br/>(all T1, T2 where T1 ≠ T2)"]
        WW["ww-deps<br/>Write-Write"]
        WR["wr-deps<br/>Write-Read"]
        RW["rw-deps<br/>Read-Write"]
        Graph["Elle Dependency<br/>Graph"]
        Cycles["Elle Cycle<br/>Detection"]
        
        VO --> Pairs
        Pairs --> WW
        Pairs --> WR
        Pairs --> RW
        WW --> Graph
        WR --> Graph
        RW --> Graph
        Graph --> Cycles
    end
```

**Diagram: Transactional Dependency Analysis**

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1597-1928]()

### 10. Zombie Writes

Crashed transactions that appear to have committed. When an `:info` send is later observed by a poll, and we cannot prove it committed (via successful reads of its other writes), it may have committed despite the crash.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1930-1981]()

### 11. Duplicate Reads

The same value appears multiple times in a single transaction's polls of a key, indicating the consumer re-read the same offset.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:1983-2019]()

### 12. Precommitted Reads

A transaction reads a value it wrote in the same transaction. Illegal in Kafka's read-committed isolation model.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2021-2047]()

## Checker Implementation

### Main Checker Function

The `checker` function composes all anomaly detectors:

```clojure
(checker/compose
  {:stats                    (checker/stats)
   :exceptions               (checker/unhandled-exceptions)
   :kafka                    (reify checker/Checker ...)
   :timeline                 (checker/timeline)
   :rate                     (perf/rate)})
```

The `:kafka` checker performs the full analysis pipeline:

1. Build `reads-by-type` and `writes-by-type` indices
2. Construct `version-orders` for all keys
3. Detect inconsistent offsets and G1a
4. Build transaction dependency graph
5. Run Elle cycle detection
6. Check for lost writes, poll skips, non-monotonic operations
7. Detect internal gaps and zombie writes

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2275-2327]()

### Workload Function

The `workload` function constructs a complete test map:

```clojure
(defn workload [opts]
  {:generator (construct-generator opts)
   :checker   (checker)
   :client    nil  ; User must provide
   ...})
```

Clients must implement the `jepsen.client/Client` protocol, handling:
- `:subscribe` - Subscribe to topics
- `:assign` - Assign specific partitions
- `:send` - Send messages
- `:poll` - Poll for messages
- `:txn` - Execute mixed transactions
- `:crash` - Force client reconnection

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2329-2411]()

## Visualization

The checker generates multiple visualizations:

### Timeline Plot

Shows operation timelines color-coded by result type, with rebalance events overlaid.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2191-2207]()

### Rate Graph

Plots operations per second over time using `jepsen.checker.perf/rate`.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2276]()

### Dependency Graphs

For detected anomalies, generates SVG visualizations of:
- Transaction dependency graphs
- Value order chains
- Specific anomaly examples (e.g., lost writes, poll skips)

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2049-2189]()

## Usage Example

```clojure
(ns my-test
  (:require [jepsen.tests.kafka :as kafka]
            [jepsen.tests.cycle.append :as append]))

(defn kafka-test [opts]
  (merge
    (kafka/workload opts)
    {:name    "kafka-test"
     :client  (MyKafkaClient.)  ; User-defined client
     :db      (MyKafkaDB.)      ; Database setup/teardown
     :nemesis (nemesis/...)     ; Fault injection
     ...}))
```

The workload handles generator construction, operation tracking, and comprehensive analysis. Users only need to provide client implementation and database management.

**Sources:** [jepsen/src/jepsen/tests/kafka.clj:2329-2411]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/cli.clj](jepsen/src/jepsen/cli.clj)
- [jepsen/src/jepsen/store/FileOffsetOutputStream.java](jepsen/src/jepsen/store/FileOffsetOutputStream.java)
- [jepsen/src/jepsen/store/format.clj](jepsen/src/jepsen/store/format.clj)
- [jepsen/src/jepsen/store/fressian.clj](jepsen/src/jepsen/store/fressian.clj)
- [jepsen/test/jepsen/cli_test.clj](jepsen/test/jepsen/cli_test.clj)
- [jepsen/test/jepsen/store/format_test.clj](jepsen/test/jepsen/store/format_test.clj)

</details>



## Purpose and Scope

This document describes Jepsen's command-line interface (CLI), which provides the primary method for running tests, analyzing results, and managing the web interface. The CLI is implemented in `jepsen.cli` and provides a flexible subcommand system for test orchestration.

For information about the core test execution lifecycle after CLI invocation, see [Core Test Execution](#2). For details about the web interface functionality, see the web server documentation.

---

## Overview

The Jepsen CLI uses a subcommand-based architecture where each command (e.g., `test`, `analyze`, `serve`) has its own option specification and execution logic. The system is built on `clojure.tools.cli` and provides consistent option parsing, validation, and error handling across all commands.

**Exit Codes:**
- `0`: All tests passed
- `1`: Some test failed
- `2`: Some test had `:unknown` validity
- `254`: Invalid command-line arguments
- `255`: Internal Jepsen error

Sources: [jepsen/src/jepsen/cli.clj:164-173]()

---

## CLI Architecture

### Subcommand Execution Flow

```mermaid
graph TB
    User["User Invocation<br/>lein run -- COMMAND args"]
    Main["jepsen.cli/-main"]
    RunFn["jepsen.cli/run!"]
    
    subgraph "Command Dispatch"
        Parse["Parse Subcommand"]
        Validate["Validate Command Exists"]
        HelpCheck["Check for --help"]
    end
    
    subgraph "Option Processing"
        CliParse["tools.cli/parse-opts<br/>Parse Arguments"]
        OptFn["opt-fn<br/>Transform Options"]
        ValidateOpts["Validate Options"]
    end
    
    subgraph "Command Execution"
        RunCmd["Execute :run Function"]
        TestFn["test-fn<br/>Construct Test"]
        JepsenRun["jepsen.core/run!<br/>Execute Test"]
    end
    
    Exit["System/exit<br/>With Status Code"]
    
    User --> Main
    Main --> RunFn
    RunFn --> Parse
    Parse --> Validate
    Validate --> HelpCheck
    HelpCheck --> CliParse
    CliParse --> OptFn
    OptFn --> ValidateOpts
    ValidateOpts --> RunCmd
    RunCmd --> TestFn
    TestFn --> JepsenRun
    JepsenRun --> Exit
```

Sources: [jepsen/src/jepsen/cli.clj:293-370]()

---

## Core Functions

### `run!` - Main CLI Dispatcher

The `run!` function is the central dispatcher that processes subcommands and their arguments.

**Function Signature:**
```clojure
(run! subcommands [command & arguments])
```

**Parameters:**
- `subcommands`: Map of command names to subcommand specifications
- Command-line arguments vector

**Subcommand Specification:**
Each subcommand is defined as a map with:
- `:opt-spec` - Vector of option specifications for `tools.cli`
- `:opt-fn` - Function to transform parsed options (default: `identity`)
- `:usage` - Usage string for help text
- `:run` - Function executed with parsed options

**Execution Flow:**
1. Validates command exists in subcommands map
2. Parses arguments using `:opt-spec`
3. Applies `:opt-fn` transformation
4. Checks for help flag
5. Validates parsed options
6. Executes `:run` function
7. Exits with appropriate status code

Sources: [jepsen/src/jepsen/cli.clj:293-370]()

---

## Built-in Commands

### Command Hierarchy

```mermaid
graph TB
    CLI["jepsen.cli/run!"]
    
    Serve["serve<br/>jepsen.cli/serve-cmd"]
    Test["test<br/>jepsen.cli/single-test-cmd"]
    Analyze["analyze<br/>jepsen.cli/single-test-cmd"]
    TestAll["test-all<br/>jepsen.cli/test-all-cmd"]
    
    CLI --> Serve
    CLI --> Test
    CLI --> Analyze
    CLI --> TestAll
    
    ServeWeb["web/serve!<br/>Start Web Server"]
    RunTest["jepsen.core/run!<br/>Execute Test"]
    LoadTest["store/test<br/>Load from Disk"]
    AnalyzeTest["jepsen/analyze!<br/>Run Checkers"]
    RunSuite["test-all-run-tests!<br/>Execute Multiple Tests"]
    
    Serve --> ServeWeb
    Test --> RunTest
    Analyze --> LoadTest
    LoadTest --> AnalyzeTest
    TestAll --> RunSuite
    
    RunSuite --> RunTest
```

Sources: [jepsen/src/jepsen/cli.clj:372-565]()

### `serve` Command

Starts the Jepsen web interface for browsing test results.

**Options:**
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-b` | `--host HOST` | Hostname to bind to | `0.0.0.0` |
| `-p` | `--port NUMBER` | Port number | `8080` |
| `-h` | `--help` | Print help message | - |

**Example:**
```bash
lein run -- serve --port 8080 --host 0.0.0.0
```

Sources: [jepsen/src/jepsen/cli.clj:372-389]()

### `test` Command

Executes a single Jepsen test with specified configuration.

**Key Features:**
- Runs test(s) multiple times if `--test-count` is specified
- Exits with status code based on test validity
- Automatically saves test results to disk

**Example:**
```bash
lein run -- test --nodes n1,n2,n3 --time-limit 60 --concurrency 10
```

Sources: [jepsen/src/jepsen/cli.clj:391-477]()

### `analyze` Command

Re-analyzes a previously-run test without re-executing it.

**Options:**
| Short | Long | Description | Default |
|-------|------|-------------|---------|
| `-t` | `--test INDEX_OR_PATH` | Test index (-1 = most recent) or file path | `-1` |

**Process:**
1. Loads test from disk using `store/test`
2. Extracts original CLI arguments from stored test
3. Re-parses arguments to reconstruct test map
4. Merges stored test data with freshly-constructed test
5. Runs `jepsen/analyze!` with updated test

**Example:**
```bash
lein run -- analyze --test -1
lein run -- analyze --test /path/to/test.jepsen
```

Sources: [jepsen/src/jepsen/cli.clj:438-477]()

### `test-all` Command

Executes a suite of tests and summarizes results.

**Process Flow:**

```mermaid
sequenceDiagram
    participant User
    participant CLI as test-all-cmd
    participant TestsFn as :tests-fn
    participant RunTests as test-all-run-tests!
    participant Core as jepsen.core/run!
    participant Summary as test-all-print-summary!
    participant Exit as test-all-exit!
    
    User->>CLI: Execute test-all
    CLI->>TestsFn: Generate test sequence
    TestsFn->>RunTests: tests collection
    
    loop Each Test
        RunTests->>Core: Execute test
        Core->>RunTests: Return result
        RunTests->>RunTests: Record outcome
    end
    
    RunTests->>Summary: Group by outcome
    Summary->>Summary: Print results by category
    Summary->>Exit: Pass results map
    
    Exit->>User: System/exit with code
```

**Exit Code Logic:**
- `255`: Any test crashed
- `2`: Any test had unknown validity
- `1`: Any test failed
- `0`: All tests passed

Sources: [jepsen/src/jepsen/cli.clj:479-565]()

---

## Standard Test Options

### `test-opt-spec` - Common Test Options

The `test-opt-spec` vector defines standard options available across test commands:

**Node Configuration:**

| Option | Description | Default |
|--------|-------------|---------|
| `-n, --node HOSTNAME` | Individual node (repeatable) | `["n1" "n2" "n3" "n4" "n5"]` |
| `--nodes NODE_LIST` | Comma-separated node list | - |
| `--nodes-file FILENAME` | File with nodes (one per line) | - |

**SSH Configuration:**

| Option | Description | Default |
|--------|-------------|---------|
| `--username USER` | SSH username | `"root"` |
| `--password PASS` | Password for sudo | `"root"` |
| `--strict-host-key-checking` | Check SSH host keys | `false` |
| `--no-ssh` | Disable SSH connections | `false` |
| `--ssh-private-key FILE` | Path to SSH identity file | - |

**Test Parameters:**

| Option | Description | Default |
|--------|-------------|---------|
| `--concurrency NUMBER` | Worker count (e.g., `3n` = 3 × nodes) | `"1n"` |
| `--time-limit SECONDS` | Test duration (excluding setup) | `60` |
| `--test-count NUMBER` | Number of test repetitions | `1` |
| `--leave-db-running` | Keep DB running after test | `false` |
| `--logging-json` | Use JSON structured logging | `false` |

Sources: [jepsen/src/jepsen/cli.clj:99-146]()

### Node Specification Merging

```mermaid
graph TB
    Input["CLI Arguments"]
    
    subgraph "Node Sources"
        NodeFlag["--node flags<br/>(repeatable)"]
        NodesOpt["--nodes list<br/>(comma-separated)"]
        NodesFile["--nodes-file<br/>(one per line)"]
    end
    
    subgraph "parse-nodes Processing"
        DefaultCheck{"Is --node<br/>still default?"}
        Override{"Are other<br/>options present?"}
        DropDefault["Drop default nodes"]
        KeepDefault["Keep default nodes"]
        ReadFile["Read nodes-file"]
        Concatenate["Concatenate all sources"]
    end
    
    Output["Final :nodes Vector"]
    
    Input --> NodeFlag
    Input --> NodesOpt
    Input --> NodesFile
    
    NodeFlag --> DefaultCheck
    NodesOpt --> Override
    NodesFile --> Override
    
    DefaultCheck -->|Yes| Override
    DefaultCheck -->|No| Concatenate
    
    Override -->|Yes| DropDefault
    Override -->|No| KeepDefault
    
    DropDefault --> ReadFile
    KeepDefault --> Concatenate
    ReadFile --> Concatenate
    NodeFlag --> Concatenate
    NodesOpt --> Concatenate
    
    Concatenate --> Output
```

**Implementation Details:**
- If `--node` is at default value AND other options provided → drop default
- Otherwise → merge all three sources
- Result stored in `:nodes` key
- Original `:node` and `:nodes-file` keys removed

Sources: [jepsen/src/jepsen/cli.clj:205-240]()

---

## Option Processing Pipeline

### `test-opt-fn` - Standard Transformation

The `test-opt-fn` applies several transformations to parsed options:

```mermaid
graph LR
    Input["Parsed Options<br/>from tools.cli"]
    
    SSH["rename-ssh-options<br/>Group SSH config"]
    Rename["rename-options<br/>Map key names"]
    Nodes["parse-nodes<br/>Merge node sources"]
    Concurrency["parse-concurrency<br/>Expand 'n' notation"]
    
    Output["Transformed Options<br/>Ready for test"]
    
    Input --> SSH
    SSH --> Rename
    Rename --> Nodes
    Nodes --> Concurrency
    Concurrency --> Output
```

Sources: [jepsen/src/jepsen/cli.clj:280-289]()

### SSH Options Restructuring

Transforms flat SSH options into nested map:

**Input:**
```clojure
{:no-ssh                   false
 :username                 "root"
 :password                 "root"
 :strict-host-key-checking false
 :ssh-private-key          "/path/to/key"}
```

**Output:**
```clojure
{:ssh {:dummy?                    false
       :username                  "root"
       :password                  "root"
       :strict-host-key-checking  false
       :private-key-path          "/path/to/key"}}
```

Sources: [jepsen/src/jepsen/cli.clj:258-277]()

### Concurrency Parsing

Supports two formats:
- **Absolute:** `"10"` → 10 workers
- **Per-node:** `"3n"` → 3 × node count workers

**Implementation:**
```clojure
; Pattern: (\d+)(n?)
; "5n" with 3 nodes → 15 workers
; "10" → 10 workers
```

Sources: [jepsen/src/jepsen/cli.clj:185-203]()

---

## Helper Functions and Utilities

### Option Specification Helpers

#### `repeated-opt`

Creates repeatable options that build vectors:

**Features:**
- Replaces default on first use (via `identical?` check)
- Supports special `"all"` keyword with parse-map
- Builds vector from multiple flag invocations

**Example:**
```clojure
(repeated-opt "-n" "--node HOST" "Node to test" default-nodes)
; First --node n1     → [:node ["n1"]]
; Then  --node n2     → [:node ["n1" "n2"]]
```

Sources: [jepsen/src/jepsen/cli.clj:27-50]()

#### `merge-opt-specs`

Merges two option specifications, with latter taking precedence:

```clojure
(merge-opt-specs base-opts custom-opts)
; Groups by long option name (second element)
; Takes first spec from each group
```

Sources: [jepsen/src/jepsen/cli.clj:52-59]()

#### `without-defaults-for`

Removes `:default` clauses from specific options:

**Use Case:** `test-all` command often needs to distinguish between:
- User explicitly set option to default value
- User didn't specify option at all

**Example:**
```clojure
(without-defaults-for [:workload :nemesis] opt-spec)
; Removes :default from --workload and --nemesis options
; Useful for test-all where absence has special meaning
```

Sources: [jepsen/src/jepsen/cli.clj:79-94]()

### Package/Tarball Options

#### `package-opt` and `tarball-opt`

Convenience functions for adding package URL options:

**Validation:**
- Must be `file://`, `http://`, or `https://` URL
- Must end in `.tar`, `.tgz`, or `.zip`

**Example:**
```clojure
(tarball-opt "http://example.com/db.tgz")
; Adds --tarball option with validation
```

Sources: [jepsen/src/jepsen/cli.clj:148-160]()

---

## Command Construction

### `single-test-cmd` - Test Command Builder

Creates both `test` and `analyze` commands from a specification:

**Input Specification:**
```clojure
{:opt-spec  [...]              ; Additional options to merge
 :opt-fn    (fn [opts] ...)    ; Extra option transformation
 :opt-fn*   (fn [opts] ...)    ; Replace test-opt-fn entirely
 :tarball   "http://..."       ; Add --tarball option
 :usage     "Usage: ..."       ; Custom usage string
 :test-fn   (fn [opts] test)}  ; Construct test from options
```

**Generated Commands:**

1. **`test` command:**
   - Parses options
   - Calls `:test-fn` to construct test
   - Executes with `jepsen.core/run!`
   - Repeats `:test-count` times
   - Exits based on validity

2. **`analyze` command:**
   - Loads test from disk
   - Re-parses original CLI args
   - Reconstructs test via `:test-fn`
   - Merges with stored test data
   - Runs `jepsen/analyze!`

Sources: [jepsen/src/jepsen/cli.clj:391-477]()

### `test-all-cmd` - Suite Command Builder

Creates a `test-all` command for running multiple tests:

**Input Specification:**
```clojure
{:opt-spec  [...]                ; Additional options
 :opt-fn    (fn [opts] ...)      ; Option transformation
 :opt-fn*   (fn [opts] ...)      ; Replace test-opt-fn
 :usage     "Usage: ..."         ; Custom usage string
 :tests-fn  (fn [opts] [tests])} ; Generate test sequence
```

**Process:**
1. Parses options
2. Calls `:tests-fn` to generate test sequence
3. Executes each test via `test-all-run-tests!`
4. Groups results by outcome (true/false/:unknown/:crashed)
5. Prints summary via `test-all-print-summary!`
6. Exits with appropriate code via `test-all-exit!`

Sources: [jepsen/src/jepsen/cli.clj:537-565]()

---

## Option Validation and Error Handling

### Error Handling Flow

```mermaid
graph TB
    Start["Parse Arguments"]
    
    HelpCheck{"--help<br/>flag?"}
    PrintHelp["Print Usage & Summary"]
    Exit0["Exit 0"]
    
    ErrorCheck{"Parse<br/>errors?"}
    PrintErrors["Print Error Messages"]
    Exit254["Exit 254"]
    
    Execute["Execute Command"]
    
    Success["Exit 0"]
    TestFailure["Exit 1 or 2"]
    
    Exception["Catch Throwable"]
    LogError["Log Exception"]
    Exit255["Exit 255"]
    
    Start --> HelpCheck
    HelpCheck -->|Yes| PrintHelp
    PrintHelp --> Exit0
    
    HelpCheck -->|No| ErrorCheck
    ErrorCheck -->|Yes| PrintErrors
    PrintErrors --> Exit254
    
    ErrorCheck -->|No| Execute
    Execute -->|Success| Success
    Execute -->|Test Result| TestFailure
    Execute -->|Exception| Exception
    
    Exception --> LogError
    LogError --> Exit255
```

Sources: [jepsen/src/jepsen/cli.clj:344-370]()

### Common Validation Functions

#### `validate-tarball`

Ensures a tarball URL is provided when required:

```clojure
(validate-tarball parsed)
; Checks :tarball in :options
; Adds error if missing
```

Sources: [jepsen/src/jepsen/cli.clj:178-183]()

#### `one-of`

Generates validation error messages for enum options:

```clojure
(one-of [:foo :bar :baz])
; → "Must be one of bar, baz, foo"
```

Sources: [jepsen/src/jepsen/cli.clj:20-25]()

---

## Integration with Test Execution

### Test Construction Pattern

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI Parser
    participant TestFn as :test-fn
    participant Core as jepsen.core
    participant Store as jepsen.store
    
    User->>CLI: lein run -- test [options]
    CLI->>CLI: Parse & transform options
    CLI->>TestFn: Call with options map
    TestFn->>TestFn: Construct test map
    TestFn->>Core: jepsen.core/run!
    
    Core->>Core: Prepare test
    Core->>Core: Execute test phases
    Core->>Store: Save test results
    Core->>CLI: Return test with :results
    
    CLI->>CLI: Check :valid? field
    CLI->>User: Exit with status code
```

**Test Map Construction:**
The `:test-fn` receives the transformed options map and must return a test map containing:
- `:name` - Test name
- `:db` - Database lifecycle implementation
- `:client` - Client implementation
- `:generator` - Operation generator
- `:checker` - Checker(s) for validation
- `:nemesis` - Fault injection (optional)
- `:nodes` - Node list (from CLI)
- `:concurrency` - Worker count (from CLI)
- `:time-limit` - Test duration (from CLI)
- `:ssh` - SSH configuration (from CLI)

Sources: [jepsen/src/jepsen/cli.clj:425-436]()

---

## Usage Examples

### Basic Test Execution

```bash
# Run single test with default settings
lein run -- test

# Run with custom nodes
lein run -- test --nodes n1,n2,n3,n4,n5

# Run with specific concurrency (10 workers per node)
lein run -- test --concurrency 10n

# Run for 5 minutes
lein run -- test --time-limit 300

# Run test 3 times
lein run -- test --test-count 3
```

### Node Configuration

```bash
# Use nodes file
lein run -- test --nodes-file /tmp/nodes.txt

# Mix node sources (file + individual flags)
lein run -- test --nodes-file base-nodes.txt --node extra1 --node extra2

# Override default nodes
lein run -- test --nodes n1,n2,n3
```

### SSH Configuration

```bash
# Custom SSH user and key
lein run -- test --username admin --ssh-private-key ~/.ssh/id_rsa

# Disable SSH (for Docker/local testing)
lein run -- test --no-ssh
```

### Analysis

```bash
# Analyze most recent test
lein run -- analyze

# Analyze specific test by index
lein run -- analyze --test -2

# Analyze specific test file
lein run -- analyze --test /path/to/store/test.jepsen
```

### Web Interface

```bash
# Start web server on default port
lein run -- serve

# Custom host and port
lein run -- serve --host 127.0.0.1 --port 9090
```

---

## Default Values Reference

| Option | Default | Notes |
|--------|---------|-------|
| `--node` | `["n1" "n2" "n3" "n4" "n5"]` | Overridden by --nodes or --nodes-file |
| `--username` | `"root"` | SSH username |
| `--password` | `"root"` | Sudo password |
| `--strict-host-key-checking` | `false` | Disable for test environments |
| `--no-ssh` | `false` | Set true for Docker tests |
| `--concurrency` | `"1n"` | 1 worker per node |
| `--time-limit` | `60` | Seconds |
| `--test-count` | `1` | Number of test runs |
| `--leave-db-running` | `false` | Cleanup by default |
| `--logging-json` | `false` | Plain text logging |
| `--host` (serve) | `"0.0.0.0"` | Bind to all interfaces |
| `--port` (serve) | `8080` | Web server port |
| `--test` (analyze) | `-1` | Most recent test |

Sources: [jepsen/src/jepsen/cli.clj:18, 99-146, 375-381, 439-444]()

---

# Page: Advanced Topics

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

# Page: Storage Format

# Storage Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jepsen/src/jepsen/cli.clj](jepsen/src/jepsen/cli.clj)
- [jepsen/src/jepsen/store/FileOffsetOutputStream.java](jepsen/src/jepsen/store/FileOffsetOutputStream.java)
- [jepsen/src/jepsen/store/format.clj](jepsen/src/jepsen/store/format.clj)
- [jepsen/src/jepsen/store/fressian.clj](jepsen/src/jepsen/store/fressian.clj)
- [jepsen/test/jepsen/cli_test.clj](jepsen/test/jepsen/cli_test.clj)
- [jepsen/test/jepsen/store/format_test.clj](jepsen/test/jepsen/store/format_test.clj)

</details>



## Purpose and Scope

This page documents Jepsen's custom `.jepsen` file format, a block-based storage system designed for efficient, crash-resilient persistence of test data. The format addresses specific challenges in distributed systems testing: incremental history writing during test execution, fast access to test results without deserializing large histories, lazy loading of multi-million operation histories, and parallel processing of stored data.

For information about how this storage system is used during test execution, see [Test Lifecycle and History](#2.1). For the higher-level store API that uses this format, see `jepsen.store`.

Sources: [jepsen/src/jepsen/store/format.clj:1-34]()

---

## File Format Overview

### Structure

A `.jepsen` file consists of a fixed-size header followed by a series of self-describing blocks:

```mermaid
graph LR
    File["'.jepsen' File"]
    Header["Header<br/>18 bytes"]
    Blocks["Block Sequence"]
    
    File --> Header
    File --> Blocks
    
    Header --> Magic["Magic String<br/>'JEPSEN'<br/>6 bytes"]
    Header --> Version["Version<br/>4 bytes"]
    Header --> IndexPtr["Block Index Offset<br/>8 bytes"]
    
    Blocks --> Block1["Block 1"]
    Blocks --> Block2["Block 2"]
    Blocks --> BlockN["Block N"]
    Blocks --> Index["Block Index<br/>(pointed to by header)"]
```

**Diagram: .jepsen File Structure**

The header contains:
- **Magic string** "JEPSEN" (6 bytes at offset 0) - identifies file type
- **Version** (4 bytes at offset 6) - current version is 1
- **Block index offset** (8 bytes at offset 10) - file offset pointing to the index block

Blocks are written sequentially but accessed randomly via the block index, which maps logical block IDs to file offsets. This design enables incremental writes without moving existing data.

Sources: [jepsen/src/jepsen/store/format.clj:36-62](), [jepsen/src/jepsen/store/format.clj:267-309]()

---

## Block Structure

### Common Block Header

All blocks share a common 14-byte header format:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 8 bytes | Length | Total block size including header |
| 8 | 4 bytes | CRC32 | Checksum of data + header |
| 12 | 2 bytes | Type | Block type identifier |
| 14+ | Variable | Data | Type-specific block data |

**Table: Block Header Structure**

```mermaid
graph TB
    Block["Block Structure"]
    
    Block --> Header["Block Header<br/>14 bytes"]
    Block --> Data["Block Data<br/>Variable length"]
    
    Header --> Len["Length<br/>8 bytes<br/>Total including header"]
    Header --> CRC["CRC32 Checksum<br/>4 bytes<br/>Data + header"]
    Header --> Type["Type Code<br/>2 bytes<br/>1-5"]
    
    Data --> TypeData["Type-Specific Data"]
```

**Diagram: Block Header and Data**

The checksum is computed by first calculating the CRC32 of the data region, then including the header (with checksum field zeroed) in the CRC32 calculation. This order allows streaming writes where the final size is unknown when writing begins.

Sources: [jepsen/src/jepsen/store/format.clj:66-80](), [jepsen/src/jepsen/store/format.clj:312-351]()

### Block Types Mapping

```clojure
{(short 1) :block-index
 (short 2) :fressian
 (short 3) :partial-map
 (short 4) :fressian-stream
 (short 5) :big-vector}
```

Sources: [jepsen/src/jepsen/store/format.clj:337-343]()

---

## Block Types

### Block Index (Type 1)

The block index is the file's metadata structure, mapping logical block IDs to file offsets:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 bytes | Root ID | Block ID containing the test map |
| 4+ | Variable | Mappings | Pairs of (block-id, offset) |

Each mapping is 12 bytes: 4-byte block ID followed by 8-byte file offset. Block IDs start at 1 (0 is reserved as a nil sentinel).

```mermaid
graph TB
    Index["Block Index Block"]
    
    Index --> Root["Root ID<br/>4 bytes<br/>Points to test map"]
    Index --> Map["Block Mappings"]
    
    Map --> Entry1["Block ID 1<br/>4 bytes"]
    Map --> Offset1["Offset 1<br/>8 bytes"]
    Map --> Entry2["Block ID 2<br/>4 bytes"]
    Map --> Offset2["Offset 2<br/>8 bytes"]
    Map --> More["..."]
```

**Diagram: Block Index Structure**

The file always maintains at least one block index. When updating the file, a new index block is written to the end, then the header's index offset is atomically updated to point to it. This ensures consistency even if the write is interrupted.

Sources: [jepsen/src/jepsen/store/format.clj:82-96](), [jepsen/src/jepsen/store/format.clj:822-858](), [jepsen/src/jepsen/store/format.clj:860-886]()

### Fressian Block (Type 2)

Fressian blocks store serialized Clojure data using the Fressian format. The block data is a Fressian-encoded value:

```
| Fressian serialized data ... |
```

Fressian is a binary format similar to EDN but more compact and efficient. Jepsen extends it with custom write/read handlers for types like `Op`, `MultiSet`, `DateTime`, `Atom`, etc.

The key innovation is the `BlockRef` type - a Fressian-encoded reference to another block by ID:

```clojure
(defrecord BlockRef [^int id])
```

When deserializing, `BlockRef` instances remain as lazy references. They're only resolved when accessed, enabling efficient partial deserialization of large structures.

Sources: [jepsen/src/jepsen/store/format.clj:97-111](), [jepsen/src/jepsen/store/format.clj:377-382](), [jepsen/src/jepsen/store/fressian.clj:28-100]()

### PartialMap (Type 3)

PartialMaps enable fast access to specific keys without deserializing entire maps. The structure is a linked list of map fragments:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 4 bytes | Rest Pointer | Block ID of next PartialMap (0 if none) |
| 4+ | Variable | Fressian Data | Serialized map fragment |

**Table: PartialMap Structure**

```mermaid
graph LR
    PM1["PartialMap Block 1"]
    PM2["PartialMap Block 2"]
    PM3["PartialMap Block 3"]
    
    PM1 --> RestPtr1["Rest Pointer: 2"]
    PM1 --> Data1["Map: {:valid? false}"]
    
    PM2 --> RestPtr2["Rest Pointer: 3"]
    PM2 --> Data2["Map: {:error :timeout}"]
    
    PM3 --> RestPtr3["Rest Pointer: 0"]
    PM3 --> Data3["Map: {:long-analysis ...}"]
```

**Diagram: PartialMap Chain**

This design is particularly useful for results maps: the `:valid?` field can be stored in the first block for fast access, while expensive analysis data (graphs, traces) lives in subsequent blocks, only loaded on demand.

Sources: [jepsen/src/jepsen/store/format.clj:112-128](), [jepsen/src/jepsen/store/format.clj:1150-1218]()

### FressianStream (Type 4)

FressianStream blocks store sequential Fressian values without a count prefix:

```
| fressian value 1 | fressian value 2 | fressian value 3 | ... |
```

Readers start at the beginning and deserialize values sequentially until the block is exhausted. This format is efficient for writing chunks of data in a single pass (e.g., batches of operations during test execution).

FressianStream blocks are typically deserialized into vectors for O(1) access and efficient reduction operations.

Sources: [jepsen/src/jepsen/store/format.clj:130-142](), [jepsen/src/jepsen/store/format.clj:1220-1274]()

### BigVector (Type 5)

BigVector provides chunked storage for large vectors (histories). The block stores metadata and pointers to chunk blocks:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 8 bytes | Count | Total elements across all chunks |
| 8+ | Variable | Chunk Metadata | Pairs of (index, block-id) |

Each chunk metadata entry is 12 bytes: 8-byte starting index followed by 4-byte block ID pointing to the chunk data.

```mermaid
graph TB
    BV["BigVector Block"]
    
    BV --> Count["Total Count<br/>8 bytes<br/>e.g., 100,000 ops"]
    BV --> Chunks["Chunk Pointers"]
    
    Chunks --> C1["Index: 0<br/>Block: 10"]
    Chunks --> C2["Index: 16,384<br/>Block: 11"]
    Chunks --> C3["Index: 32,768<br/>Block: 12"]
    Chunks --> More["..."]
    
    C1 -.-> Chunk1["FressianStream Block 10<br/>16,384 operations"]
    C2 -.-> Chunk2["FressianStream Block 11<br/>16,384 operations"]
    C3 -.-> Chunk3["FressianStream Block 12<br/>Remaining operations"]
```

**Diagram: BigVector Chunked Structure**

Chunk data can be stored in FressianStream blocks, Fressian blocks, or even nested BigVectors. The default chunk size is 16,384 elements. This design enables:

- **O(1) count** via the count field
- **Lazy loading** - chunks loaded on first access and cached
- **Parallel processing** - multiple threads can process different chunks concurrently
- **Incremental writing** - chunks written as test proceeds

Sources: [jepsen/src/jepsen/store/format.clj:143-175](), [jepsen/src/jepsen/store/format.clj:353-375](), [jepsen/src/jepsen/store/format.clj:1276-1497]()

---

## Fressian Serialization

### Custom Write Handlers

Jepsen extends Fressian with custom handlers for Jepsen-specific types:

| Type | Tag | Fields | Purpose |
|------|-----|--------|---------|
| `Op` | `jepsen.history.Op` | index, time, type, process, f, value, extmap | Test operations with caching |
| `MultiSet` | `multiset` | multiplicities | Multiset data structure |
| `DateTime` | `date-time` | ISO-8601 string | Timestamps |
| `Instant` | `instant` | ISO-8601 string | Java time instants |
| `Atom` | `atom` | dereferenced value | Mutable references |
| `Throwable` | `throwable` | datafied exception | Serialized errors |
| `PersistentHashSet` | `persistent-hash-set` | sequence | Hash sets |
| `PersistentTreeSet` | `persistent-sorted-set` | sequence | Sorted sets |
| `MapEntry` | `map-entry` | key, value | Map entries |

**Table: Custom Fressian Handlers**

The `Op` handler caches the `:type` and `:f` fields during serialization, reducing redundancy for repeated values. This is critical for histories with millions of similar operations.

Sources: [jepsen/src/jepsen/store/fressian.clj:28-95](), [jepsen/src/jepsen/store/fressian.clj:102-157]()

### BlockRef Serialization

`BlockRef` instances serialize as Fressian tags containing just the block ID:

```clojure
(defrecord BlockRef [^int id])

; Write handler
{"block-ref" (reify WriteHandler
              (write [_ w ref]
                (.writeTag w "block-ref" 1)
                (.writeInt w (:id ref))))}

; Read handler
{"block-ref" (reify ReadHandler
              (read [_ rdr tag component-count]
                (BlockRef. (.readInt rdr))))}
```

When a `BlockRef` is encountered during deserialization, it remains as a lazy reference. The actual data is loaded only when accessed through the `PartialMap` or `SoftChunkedVector` interfaces.

Sources: [jepsen/src/jepsen/store/format.clj:377-382](), [jepsen/src/jepsen/store/format.clj:972-1011]()

---

## Writing Tests

### Incremental Write Lifecycle

Tests are written in three phases, each creating new blocks and updating the block index:

```mermaid
sequenceDiagram
    participant T as Test Code
    participant H as Handle
    participant F as File
    
    Note over T,F: Phase 1: Initial Test (save-0!)
    T->>H: write-initial-test!(base-test)
    H->>F: Write empty history block (ID 1)
    H->>F: Write test map with BlockRef to history
    H->>F: Write block index
    H->>F: Update header pointer
    
    Note over T,F: Phase 2: History Recording (save-1!)
    loop During Test Execution
        T->>H: append-to-big-vector-block!(op)
        H->>F: Write op to current chunk
        alt Chunk Full
            H->>F: Seal chunk as FressianStream
            H->>F: Write new BigVector with chunk
            H->>F: Write new block index
        end
    end
    
    Note over T,F: Phase 3: Analysis Results (save-2!)
    T->>H: write-test-with-results!(final-test)
    H->>F: Write results as PartialMap
    H->>F: Write final test map
    H->>F: Write block index
    H->>F: Update header pointer
```

**Diagram: Incremental Test Write Lifecycle**

Sources: [jepsen/src/jepsen/store/format.clj:182-223]()

### Phase 1: Initial Test

`write-initial-test!` establishes the file structure:

1. Write file header (magic, version)
2. Create empty history BigVector (block 1)
3. Write test map as Fressian block with `(block-ref 1)` for history
4. Write block index with test map as root
5. Update header's index offset pointer

The test map now exists on disk with a placeholder for history.

Sources: [jepsen/src/jepsen/store/format.clj:1617-1658]()

### Phase 2: History Writing

During test execution, operations are streamed to disk using `BigVectorBlockWriter`:

```clojure
; Create writer for history block
(let [writer (big-vector-block-writer! handle history-block-id chunk-size)]
  ; Stream operations
  (reduce append-to-big-vector-block! writer ops)
  ; Close to finalize
  (.close writer))
```

The writer maintains an in-memory buffer of operations. When the buffer reaches `chunk-size` (default 16,384):

1. Current chunk is written as a FressianStream block
2. New BigVector block created with updated chunk list
3. New block index written pointing to new BigVector
4. Header updated to point to new index

This checkpoint process ensures crash recovery - if Jepsen crashes, the history up to the last checkpoint is recoverable.

Sources: [jepsen/src/jepsen/store/format.clj:1499-1590](), [jepsen/src/jepsen/store/format.clj:1660-1674]()

### Phase 3: Results Writing

`write-test-with-results!` stores analysis results efficiently:

1. Extract `:valid?` field from results map
2. Write remaining results as PartialMap block (rest)
3. Write `:valid?` as PartialMap block pointing to rest block
4. Write final test map with `BlockRef` to results PartialMap
5. Write new block index with final test as root

The two-level PartialMap structure means reading `:valid?` only requires deserializing the first small block, not the potentially large analysis data.

Sources: [jepsen/src/jepsen/store/format.clj:1676-1737]()

### File Writing Helpers

The `FileOffsetOutputStream` Java class enables efficient streaming writes with CRC32 computation:

```java
public class FileOffsetOutputStream extends OutputStream {
  public final FileChannel file;
  public final long offset;
  public final CRC32 checksum;
  
  public void write(byte[] bs) {
    // Write to file at current offset
    // Update checksum
    // Advance offset
  }
}
```

This allows Fressian writers to stream data directly to disk while computing checksums, without buffering entire blocks in memory.

Sources: [jepsen/src/jepsen/store/FileOffsetOutputStream.java:1-75]()

---

## Reading Tests

### Lazy Loading Architecture

Reading a test involves minimal upfront work:

```mermaid
graph TB
    ReadTest["read-test"]
    
    ReadTest --> CheckMagic["Check magic string"]
    ReadTest --> CheckVersion["Verify version"]
    ReadTest --> LoadIndex["Load block index<br/>into memory"]
    ReadTest --> ReadRoot["Read root block"]
    
    ReadRoot --> TestMap["Test Map<br/>(Fressian)"]
    
    TestMap --> Name["Immediate fields<br/>:name, :nodes, etc."]
    TestMap --> HistoryRef["History<br/>BlockRef → BigVector"]
    TestMap --> ResultsRef["Results<br/>BlockRef → PartialMap"]
    
    HistoryRef -.->|Lazy| LoadHistory["Load when accessed"]
    ResultsRef -.->|Lazy| LoadResults["Load when accessed"]
```

**Diagram: Lazy Test Loading**

The test map is returned immediately with `BlockRef` instances for large fields. These refs are wrapped in special types (`PartialMap`, `SoftChunkedVector`) that implement Clojure interfaces and load data on demand.

Sources: [jepsen/src/jepsen/store/format.clj:1739-1815]()

### PartialMap Access

`PartialMap` implements Clojure's map interfaces while loading blocks lazily:

```clojure
(def-map-type PartialMap
  [handle      ; File handle
   block-id    ; This block's ID
   this-data   ; Deserialized map from this block
   rest-ref    ; BlockRef to next PartialMap (or nil)
   rest-cache] ; Atom caching loaded rest
   
  (get [this k default]
    (if (contains? this-data k)
      (get this-data k)
      ; Not in this block - check rest
      (if-let [rest-map @rest-cache]
        (get rest-map k default)
        ; Load rest and cache
        (when rest-ref
          (let [rest-map (load-block-ref handle rest-ref)]
            (reset! rest-cache rest-map)
            (get rest-map k default)))))))
```

This implementation means:
- Keys in the first block are accessed in O(1) time
- Keys in subsequent blocks require loading those blocks
- Once loaded, blocks are cached for subsequent accesses
- The entire map appears as a normal Clojure map to users

Sources: [jepsen/src/jepsen/store/format.clj:1150-1218]()

### BigVector / SoftChunkedVector Access

Histories are read as `SoftChunkedVector` instances, which load chunks on demand:

```clojure
; Count is O(1) - stored in BigVector metadata
(count history) ; => 100000

; nth triggers chunk loading
(nth history 50000)
; Finds chunk containing index 50000
; Loads that chunk's FressianStream block
; Returns operation at offset within chunk

; Efficient sequential access
(reduce f init history)
; Loads chunks sequentially as needed

; Parallel reduction
(r/fold combine-fn reduce-fn history)
; Splits vector at chunk boundaries
; Processes chunks in parallel
```

Chunks are loaded into soft references, allowing the JVM to reclaim memory when needed while maintaining a cache of recently-accessed chunks.

Sources: [jepsen/src/jepsen/store/format.clj:1276-1497](), [jepsen/history/src/jepsen/history/core.clj:1-200]() (conceptual, based on `SoftChunkedVector` usage)

---

## Garbage Collection

### Block Reachability

As tests are incrementally updated, old blocks (previous versions of the history, old test maps) become unreachable. The `gc!` function reclaims this space using mark-and-sweep garbage collection:

```mermaid
graph TB
    GC["gc! Process"]
    
    GC --> Load["Load current<br/>block index"]
    GC --> Mark["Mark Phase"]
    GC --> Sweep["Sweep Phase"]
    GC --> Write["Write compacted file"]
    
    Mark --> Root["Start from root block"]
    Mark --> Traverse["Traverse BlockRefs<br/>recursively"]
    Mark --> Reachable["Build reachable set"]
    
    Sweep --> Compare["Compare all blocks<br/>vs reachable set"]
    Sweep --> Identify["Identify<br/>unreachable blocks"]
    
    Write --> NewFile["Create new file"]
    Write --> CopyReachable["Copy only<br/>reachable blocks"]
    Write --> UpdateIndex["Write new<br/>block index"]
    Write --> Atomic["Atomically replace<br/>original file"]
```

**Diagram: Garbage Collection Process**

The algorithm:

1. **Mark Phase**: Starting from the root block, recursively traverse all `BlockRef` instances, building a set of reachable block IDs
2. **Sweep Phase**: Compare the set of all block IDs in the index against reachable blocks
3. **Compact**: Write a new file containing only reachable blocks, with new sequential block IDs
4. **Replace**: Atomically replace the original file

This can significantly reduce file size after multiple incremental writes and re-analyses.

Sources: [jepsen/src/jepsen/store/format.clj:1817-1967]()

### Example Size Reduction

From test output:

```clojure
; Before GC: 1602 bytes
; After GC:  639 bytes
; Savings:   ~60%
```

The savings come from removing:
- Old history BigVector blocks (before final version)
- Intermediate test map versions
- Old results PartialMap blocks (when re-running analysis)

Sources: [jepsen/test/jepsen/store/format_test.clj:370-377]()

---

## Implementation Reference

### Key Functions

| Function | Purpose | File Location |
|----------|---------|---------------|
| `open` | Create file handle | [jepsen/src/jepsen/store/format.clj:402-414]() |
| `write-header!` | Write magic/version | [jepsen/src/jepsen/store/format.clj:465-485]() |
| `write-block-index!` | Persist index | [jepsen/src/jepsen/store/format.clj:830-858]() |
| `write-fressian-block!` | Write Fressian data | [jepsen/src/jepsen/store/format.clj:1013-1028]() |
| `write-partial-map-block!` | Write PartialMap | [jepsen/src/jepsen/store/format.clj:1038-1082]() |
| `big-vector-block-writer!` | Create history writer | [jepsen/src/jepsen/store/format.clj:1499-1590]() |
| `write-initial-test!` | Phase 1 write | [jepsen/src/jepsen/store/format.clj:1617-1658]() |
| `write-test-with-results!` | Phase 3 write | [jepsen/src/jepsen/store/format.clj:1676-1737]() |
| `read-test` | Load test from disk | [jepsen/src/jepsen/store/format.clj:1739-1815]() |
| `gc!` | Garbage collect | [jepsen/src/jepsen/store/format.clj:1817-1967]() |

**Table: Key Storage Format Functions**

### Constants

```clojure
(def magic "JEPSEN")
(def current-version 1)
(def magic-size 6)
(def version-size 4)
(def block-offset-size 8)
(def block-header-size 14)
(def big-vector-chunk-size 16384)
(def fressian-buffer-size 16384)
```

Sources: [jepsen/src/jepsen/store/format.clj:267-375]()

### Type Definitions

```clojure
; Reference to another block
(defrecord BlockRef [^int id])

; File handle
(defrecord Handle
  [^FileChannel file
   version        ; Atom: file version
   block-index    ; Atom: {:root id, :blocks {id -> offset}}
   written?       ; Atom: header written?
   read?])        ; Atom: file read yet?
```

Sources: [jepsen/src/jepsen/store/format.clj:377-395]()

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Load test metadata | O(1) | Only loads root block |
| Access `:valid?` in results | O(1) | First PartialMap block |
| Count history | O(1) | Stored in BigVector |
| Access history element | O(log chunks) | Binary search on chunks |
| Sequential history scan | O(n) | Loads chunks sequentially |
| Parallel history reduction | O(n/p) | Chunks processed in parallel |
| Write operation to history | O(1) amortized | Buffered, checkpointed |
| GC time | O(reachable blocks) | Mark-sweep-compact |

**Table: Performance Characteristics**

The format is optimized for:
- Fast test result lookups without loading full history
- Efficient incremental history writing during tests
- Parallel processing of large histories
- Crash recovery with minimal data loss (one checkpoint interval)

Sources: [jepsen/src/jepsen/store/format.clj:1-34]()

---

# Page: Antithesis Integration

# Antithesis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [antithesis/.gitignore](antithesis/.gitignore)
- [antithesis/CHANGELOG.md](antithesis/CHANGELOG.md)
- [antithesis/LICENSE](antithesis/LICENSE)
- [antithesis/README.md](antithesis/README.md)
- [antithesis/composer/check](antithesis/composer/check)
- [antithesis/composer/op](antithesis/composer/op)
- [antithesis/doc/intro.md](antithesis/doc/intro.md)
- [antithesis/project.clj](antithesis/project.clj)
- [antithesis/src/jepsen/antithesis.clj](antithesis/src/jepsen/antithesis.clj)
- [antithesis/src/jepsen/antithesis/Random.java](antithesis/src/jepsen/antithesis/Random.java)
- [antithesis/src/jepsen/antithesis/composer.clj](antithesis/src/jepsen/antithesis/composer.clj)
- [antithesis/test/jepsen/antithesis/composer_test.clj](antithesis/test/jepsen/antithesis/composer_test.clj)
- [antithesis/test/jepsen/antithesis_test.clj](antithesis/test/jepsen/antithesis_test.clj)
- [jepsen/src/jepsen/os/debian.clj](jepsen/src/jepsen/os/debian.clj)

</details>



This document describes Jepsen's integration with the Antithesis platform, which enables deterministic testing and fault injection in virtualized environments. The integration provides randomness replacement, lifecycle hooks, assertion instrumentation, and a test orchestration system driven by Antithesis Test Composer.

For information about the custom storage format, see [6.1](#6.1). For Docker-based development environments, see [6.3](#6.3).

## Overview

The Antithesis integration is located in the `antithesis/` subdirectory and provides three main capabilities:

| Capability | Purpose | Key Components |
|-----------|---------|----------------|
| **RNG Replacement** | Replaces `jepsen.random` with Antithesis entropy source | `with-rng`, `Random.java` |
| **Instrumentation** | Adds assertions and lifecycle tracking to tests | `client`, `checker`, `checker+` |
| **Test Composer** | Enables external test orchestration via FIFOs | `jepsen.antithesis.composer` |

The integration is designed to be minimally invasive—in non-Antithesis environments, it has no effect.

**Sources:** [antithesis/README.md:1-113](), [antithesis/src/jepsen/antithesis.clj:1-28]()

## Detection and Configuration

### Environment Detection

```mermaid
graph TB
    EnvCheck["antithesis?"]
    CheckEnv["System/getenv ANTITHESIS_OUTPUT_DIR"]
    HasDir{"Directory exists?"}
    ReturnTrue["Returns true"]
    ReturnFalse["Returns false"]
    
    EnvCheck --> CheckEnv
    CheckEnv --> HasDir
    HasDir -->|Yes| ReturnTrue
    HasDir -->|No| ReturnFalse
```

The `antithesis?` function detects whether the JVM is running in an Antithesis environment by checking for the `ANTITHESIS_OUTPUT_DIR` environment variable. This directory is used for SDK logging via `sdk.jsonl`.

**Sources:** [antithesis/src/jepsen/antithesis.clj:104-119]()

### Project Configuration

Antithesis SDK requires Jackson 2.2.3, conflicting with Jepsen's Jackson 2.16 dependency. Project configuration must exclude Jackson from Jepsen:

```clojure
:dependencies [[io.jepsen/antithesis "0.1.0"]
               [jepsen "0.3.10"
                :exclusions [com.fasterxml.jackson.core/jackson-databind
                            com.fasterxml.jackson.core/jackson-annotations
                            com.fasterxml.jackson.core/jackson-core]]]
```

**Sources:** [antithesis/project.clj:1-20](), [antithesis/README.md:10-22]()

## Randomness System

### RNG Replacement Architecture

```mermaid
graph TB
    WithRng["with-rng macro"]
    CheckAntithesis{"antithesis?"}
    JepsenRng["jepsen.random/rng<br/>(j.u.Random)"]
    AntithesisRng["jepsen.antithesis.Random<br/>(Antithesis SDK)"]
    
    Redefs["Redefine:<br/>- double-weighted-index<br/>- long<br/>- bool"]
    
    WithRng --> CheckAntithesis
    CheckAntithesis -->|No| JepsenRng
    CheckAntithesis -->|Yes| AntithesisRng
    AntithesisRng --> Redefs
    
    AntithesisRng -.-> SDKRandom["com.antithesis.sdk.Random"]
    SDKRandom --> GetRandom["getRandom()"]
    SDKRandom --> RandomChoice["randomChoice(List)"]
```

The `with-rng` macro replaces Jepsen's random generator when running in Antithesis. It performs three key substitutions:

**Sources:** [antithesis/src/jepsen/antithesis.clj:161-183]()

### Custom Random Implementation

The `jepsen.antithesis.Random` class implements `java.util.random.RandomGenerator` by delegating to Antithesis SDK:

| Method | Implementation | Purpose |
|--------|---------------|---------|
| `nextLong()` | `r.getRandom()` | Returns 64-bit random value |
| `nextDouble()` | `(r.getRandom() >>> 11) / (1L << 53)` | Generates doubles in [0, 1) |
| `nextBoolean()` | `r.randomChoice([true, false])` | Uses Antithesis choice mechanism |
| `randomChoice(List)` | `r.randomChoice(list)` | Direct Antithesis choice API |

**Sources:** [antithesis/src/jepsen/antithesis/Random.java:1-39]()

### Choice-Based Optimization

```mermaid
graph TB
    LongCall["rand/long"]
    CheckRange{"Range < 16?"}
    RandomChoice["Antithesis randomChoice<br/>(discrete selection)"]
    NextLong["Antithesis getRandom<br/>(continuous entropy)"]
    
    LongCall --> CheckRange
    CheckRange -->|Yes| RandomChoice
    CheckRange -->|No| NextLong
    
    BoolCall["rand/bool p"]
    CheckProb{"1/16 < p < 15/16?"}
    NextBool["Antithesis nextBoolean"]
    RandDouble["Compare rand/double to p"]
    
    BoolCall --> CheckProb
    CheckProb -->|Yes| NextBool
    CheckProb -->|No| RandDouble
```

When the range is small (< 16 options), the integration uses `randomChoice` instead of raw entropy. This helps Antithesis more efficiently explore branching decisions.

**Sources:** [antithesis/src/jepsen/antithesis.clj:131-159]()

## Lifecycle Management

### Setup and Event Tracking

```mermaid
sequenceDiagram
    participant Test
    participant Client
    participant Lifecycle as "Lifecycle SDK"
    participant AntithesisUI as "Antithesis UI"
    
    Test->>Client: open!(test, node)
    Test->>Client: setup!(test)
    Client->>Lifecycle: setupComplete(details)
    Lifecycle->>AntithesisUI: Log setup complete
    
    loop Operations
        Test->>Client: invoke!(test, op)
        Client->>Lifecycle: sendEvent(name, details)
        Lifecycle->>AntithesisUI: Log event
    end
```

The lifecycle functions emit structured events to Antithesis:

| Function | Parameters | When to Call |
|----------|-----------|--------------|
| `setup-complete!` | Optional details map | After test initialization (e.g., end of `Client/setup!`) |
| `event!` | name (String), optional details | When significant events occur during test execution |

**Sources:** [antithesis/src/jepsen/antithesis.clj:185-201]()

### JSON Serialization

The `ToJsonNode` protocol converts Clojure data structures to Jackson JSON nodes for Antithesis SDK:

```mermaid
graph LR
    CljData["Clojure Data"]
    Protocol["ToJsonNode protocol"]
    
    Map["IPersistentMap<br/>→ ObjectNode"]
    Set["IPersistentSet<br/>→ ArrayNode"]
    Seq["Sequential<br/>→ ArrayNode"]
    Keyword["Keyword<br/>→ String (name)"]
    Number["Number<br/>→ Number"]
    
    CljData --> Protocol
    Protocol --> Map
    Protocol --> Set
    Protocol --> Seq
    Protocol --> Keyword
    Protocol --> Number
```

Keywords are converted to strings via `(name k)`, and map keys are stringified because JSON only supports string keys.

**Sources:** [antithesis/src/jepsen/antithesis.clj:50-102]()

## Assertion System

### Assertion Types

The integration provides five assertion macros, each with different semantics:

| Macro | Semantics | Use Case |
|-------|-----------|----------|
| `assert-always` | Must be true every time AND called at least once | Critical invariants that must never fail |
| `assert-always-or-unreachable` | Must be true every time, OR never called | Optional paths that cannot fail if taken |
| `assert-sometimes` | Must be true at least once AND reached | Desired outcomes (e.g., successful operations) |
| `assert-unreachable` | Must never be reached | Error paths that indicate bugs |
| `assert-reachable` | Must be reached at least once | Code coverage assertions |

**Sources:** [antithesis/src/jepsen/antithesis.clj:203-236]()

### Assertion Usage Pattern

```clojure
(assert-always (not (db-corrupted?))
               "Database not corrupted"
               {:node node, :timestamp (System/currentTimeMillis)})

(assert-sometimes (= :ok (:type op))
                  "Some operations succeed"
                  {:f (:f op)})
```

Each assertion takes:
1. A boolean expression
2. A message string
3. A data map (converted to JSON)

**Sources:** [antithesis/README.md:79-97]()

## Test Instrumentation

### Test Map Transformation

```mermaid
graph TB
    UserTest["User Test Map"]
    TestWrapper["a/test"]
    CheckAntithesis{"antithesis?"}
    NoChange["Return unchanged"]
    Transform["Assoc:<br/>:os → os/noop<br/>:db → db/noop<br/>:ssh → {:dummy? true}"]
    
    UserTest --> TestWrapper
    TestWrapper --> CheckAntithesis
    CheckAntithesis -->|No| NoChange
    CheckAntithesis -->|Yes| Transform
```

The `test` function modifies the test map for Antithesis environments by disabling components that would interact with real infrastructure:

**Sources:** [antithesis/src/jepsen/antithesis.clj:428-444]()

### Client Instrumentation

```mermaid
sequenceDiagram
    participant Test
    participant ClientWrapper as "a/Client wrapper"
    participant UserClient as "User's Client"
    participant SDK as "Antithesis SDK"
    
    Test->>ClientWrapper: setup!(test)
    ClientWrapper->>UserClient: setup!(test)
    UserClient-->>ClientWrapper: result
    ClientWrapper->>SDK: setupComplete!
    ClientWrapper-->>Test: result
    
    Test->>ClientWrapper: invoke!(test, op)
    ClientWrapper->>SDK: assert-reachable "invoke :f"
    ClientWrapper->>UserClient: invoke!(test, op)
    UserClient-->>ClientWrapper: op'
    ClientWrapper->>SDK: assert-sometimes (:type = :ok)
    ClientWrapper-->>Test: op'
```

The `Client` record wraps user clients to add instrumentation:
- Calls `setup-complete!` after client setup
- Emits `assert-reachable` for each operation type `:f`
- Emits `assert-sometimes` that at least one invocation succeeds per `:f`

**Sources:** [antithesis/src/jepsen/antithesis.clj:238-286]()

### Checker Instrumentation

#### Simple Checker Wrapper

```mermaid
graph TB
    UserChecker["User Checker"]
    Wrapper["a/checker name checker"]
    CheckAntithesis{"antithesis?"}
    NoWrap["Return unchanged"]
    AlwaysChecker["AlwaysChecker record"]
    
    UserChecker --> Wrapper
    Wrapper --> CheckAntithesis
    CheckAntithesis -->|No| NoWrap
    CheckAntithesis -->|Yes| AlwaysChecker
    
    AlwaysChecker --> CheckMethod["check method"]
    CheckMethod --> DelegateCheck["checker/check inner-checker"]
    DelegateCheck --> AssertAlways["assert-always (:valid? r)"]
```

The `checker` function wraps a single checker in an `AlwaysChecker` that asserts the result is `:valid? true`.

**Sources:** [antithesis/src/jepsen/antithesis.clj:308-317]()

#### Recursive Checker Transformation

```mermaid
graph TB
    UserChecker["Checker tree<br/>(compose, maps, etc)"]
    CheckerPlus["a/checker+"]
    
    Traverse["Traverse data structure"]
    CheckSatisfies{"Satisfies<br/>a/Checker<br/>protocol?"}
    SkipNode["Skip (has own assertions)"]
    CheckJepsen{"Satisfies<br/>checker/Checker<br/>protocol?"}
    WrapIt["Wrap with AlwaysChecker"]
    RecurChildren["Recursively process children"]
    
    UserChecker --> CheckerPlus
    CheckerPlus --> Traverse
    Traverse --> CheckSatisfies
    CheckSatisfies -->|Yes| SkipNode
    CheckSatisfies -->|No| CheckJepsen
    CheckJepsen -->|Yes| WrapIt
    CheckJepsen -->|No| RecurChildren
    RecurChildren --> Traverse
```

The `checker+` function recursively traverses checker trees (e.g., from `checker/compose`), wrapping each leaf checker with assertions. It skips:
- Checkers satisfying `jepsen.antithesis/Checker` protocol (e.g., `Stats`, which can fail on histories with no `:ok` operations)
- Their children

**Sources:** [antithesis/src/jepsen/antithesis.clj:319-383]()

### Generator Instrumentation

#### Early Termination Generator

```mermaid
stateDiagram-v2
    [*] --> Emitting
    Emitting --> CheckInterval: remaining = 0
    CheckInterval --> FlipCoin: Antithesis randomChoice
    FlipCoin --> Terminate: Continue? = false
    FlipCoin --> Emitting: Continue? = true
    Emitting --> Emitting: Emit op,<br/>decrement remaining
    Terminate --> [*]
```

The `early-termination-generator` allows Antithesis to terminate tests early, enabling exploration of both short and long execution paths:

| Option | Default | Purpose |
|--------|---------|---------|
| `:interval` | (required) | Operations between coin flips |
| `:probability` | 0.5 | Probability of termination at each interval |

```clojure
(if (antithesis?)
  (a/early-termination-generator {:interval 100} my-gen)
  (gen/time-limit 300 my-gen))
```

**Sources:** [antithesis/src/jepsen/antithesis.clj:385-426](), [antithesis/README.md:56-69]()

## Composer Test Orchestration

### Architecture Overview

Antithesis Test Composer drives Jepsen tests externally via shell scripts and FIFOs, enabling fine-grained control over test execution.

```mermaid
graph TB
    Composer["Antithesis Test Composer"]
    Script["Shell Script<br/>(composer/op, composer/check)"]
    FIFO["FIFO Files<br/>(/tmp/jepsen/antithesis/)"]
    FifoWatcher["FIFO Watcher Thread<br/>fifo-watcher!"]
    Interpreter["Interpreter Thread<br/>interpret!"]
    Generator["Test Generator"]
    Workers["Worker Threads"]
    
    Composer -->|1. Invokes| Script
    Script -->|2. Creates & blocks on| FIFO
    FifoWatcher -->|3. Detects| FIFO
    FifoWatcher -->|4. Enqueues FifoOp| Interpreter
    Interpreter -->|5. Reads from| Generator
    Interpreter -->|6. Dispatches to| Workers
    Workers -->|7. Executes & returns| Interpreter
    Interpreter -->|8. Writes result to| FIFO
    Script -->|9. Reads & exits| Composer
```

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:1-24]()

### FIFO Protocol

#### Operation Types

| FIFO Name | Purpose | Response |
|-----------|---------|----------|
| `op-{id}` | Execute single operation from generator | Serialized completion op (pr-str) |
| `check` | End main phase, run final generator, check history | "checked" string |

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:16-20]()

#### Shell Scripts

The `composer/op` script creates a unique FIFO and blocks reading from it:

```bash
#!/bin/bash
DIR="/tmp/jepsen/antithesis"
mkdir -p "$DIR"
ID="$(date +%s.%N)-${$}"
FIFO="${DIR}/op-${ID}"
mkfifo "$FIFO"
cat "$FIFO"  # Blocks until Jepsen writes
```

**Sources:** [antithesis/composer/op:1-19]()

### FIFO Watcher Implementation

```mermaid
sequenceDiagram
    participant Test
    participant FifoWatcher as "fifo-watcher! future"
    participant WatchService as "WatchService"
    participant Queue as "BlockingQueue"
    participant Interpreter
    
    Test->>FifoWatcher: Launch (creates dir, clears files)
    FifoWatcher->>WatchService: Register /tmp/jepsen/antithesis
    
    loop Watch for files
        WatchService->>FifoWatcher: ENTRY_CREATE event
        FifoWatcher->>FifoWatcher: Create FifoOp record
        FifoWatcher->>Queue: .put(FifoOp)
        Queue->>Interpreter: .poll(timeout)
    end
    
    Test->>FifoWatcher: Cancel future on exit
```

The `fifo-watcher!` function creates a future that:
1. Ensures `/tmp/jepsen/antithesis` exists and is empty
2. Registers a `WatchService` on the directory
3. For each `ENTRY_CREATE` event, creates a `FifoOp` record
4. Enqueues `FifoOp` into `(:fifo-queue test)`

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:92-133]()

### Generator Control Flow

#### Main/Final Phase Management

```mermaid
stateDiagram-v2
    [*] --> MainPhase
    MainPhase --> MainGen: Generator emits ops
    MainGen --> WaitFIFO: Wait for FIFO op
    WaitFIFO --> Invoke: Receive op-{id}
    WaitFIFO --> FinalPhase: Receive check
    Invoke --> MainPhase: Complete to FIFO
    FinalPhase --> FinalGen: Switch generator
    FinalGen --> Check: Exhaust final ops
    Check --> [*]
```

The `main-gen` wrapper enables phase transitions:
- While `(:antithesis-phase test)` is `:main`, emits operations
- When phase changes (via "check" FIFO), returns `nil`, forcing composed generators to proceed to next phase

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:144-172]()

### Interpreter Modifications

The Composer interpreter adapts `jepsen.generator.interpreter/interpret!` to:

| Modification | Purpose |
|-------------|---------|
| Poll `:fifo-queue` before invoking operations | Block main phase until Test Composer requests an operation |
| Store `FifoOp` per thread in `fifo-ops` map | Track which FIFO corresponds to each in-flight operation |
| Call `complete-fifo-op!` with result | Write serialized completion to FIFO, unblocking shell script |
| Handle "check" FIFO specially | Trigger phase transition from `:main` to `:final` |
| Use longer `max-pending-interval` (1ms vs 1µs) | Avoid tight spinning while waiting for Test Composer |

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:178-404]()

### Run Lifecycle

```mermaid
sequenceDiagram
    participant CLI
    participant ComposerRun as "composer/run!"
    participant FifoWatcher as "FIFO Watcher"
    participant RunCase as "run-case!"
    participant Interpreter as "interpret!"
    participant Analysis as "jepsen/analyze!"
    participant NotifyChecked
    
    CLI->>ComposerRun: Invoke with test
    ComposerRun->>ComposerRun: prepare-test, assoc :antithesis-phase
    ComposerRun->>FifoWatcher: Launch watcher
    ComposerRun->>RunCase: Execute test case
    RunCase->>Interpreter: Run generator
    
    loop Until check FIFO
        Interpreter->>Interpreter: Process main phase ops
    end
    
    Interpreter->>Interpreter: Process final phase
    Interpreter-->>RunCase: Return with history
    RunCase-->>ComposerRun: Test with results
    
    ComposerRun->>Analysis: analyze! test
    Analysis-->>ComposerRun: Test with :results
    ComposerRun->>NotifyChecked: complete-fifo-op! "checked"
    ComposerRun->>FifoWatcher: Cancel future
    ComposerRun-->>CLI: Final test
```

The `run!` function orchestrates the complete Composer test lifecycle:
1. Prepares test with `:antithesis-phase` atom and `:fifo-queue`
2. Saves initial state via `store/save-0!`
3. Launches FIFO watcher
4. Runs test case via `run-case!` (wraps clients/nemesis, calls `interpret!`)
5. Saves history via `store/save-1!`
6. Analyzes results via `jepsen/analyze!`
7. Completes "check" FIFO with "checked" response
8. Cleans up watcher

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:422-450]()

### CLI Integration

The `antithesis-cmd` function creates a CLI command for `jepsen.cli`:

```clojure
(cli/single-test-cmd
  {:opt-spec [...]
   :opt-fn (fn [opts] ...)
   :test-fn my-test-fn
   :tarball ...}
  (a/antithesis-cmd
    {:opt-spec [...]
     :opt-fn (fn [opts] ...)
     :test-fn my-test-fn}))
```

The command supports the same options as `test-cmd`, but uses `composer/run!` instead of `jepsen.core/run!`.

**Sources:** [antithesis/src/jepsen/antithesis/composer.clj:452-481]()

## Usage Patterns

### Complete Test Integration

```clojure
(ns my-test.core
  (:require [jepsen.antithesis :as a]
            [jepsen [checker :as checker]
                    [client :as client]
                    [generator :as gen]]))

(defn my-test
  [opts]
  (a/with-rng
    (a/test
      {:name "my-test"
       :nodes ["n1" "n2" "n3"]
       :client (a/client (my-client))
       :checker (a/checker+ (checker/compose ...))
       :generator (if (a/antithesis?)
                    (a/early-termination-generator
                      {:interval 100}
                      (a/main-gen my-gen))
                    (gen/time-limit 300 my-gen))
       ...})))
```

**Sources:** [antithesis/README.md:24-98]()

### Assertion Placement Strategies

| Location | Assertion Type | Example |
|----------|---------------|---------|
| Client `invoke!` | `assert-always`, `assert-unreachable` | Invariants checked during operation execution |
| Checker `check` | `assert-always` | Post-test history analysis (via `a/checker` wrapper) |
| Generator | `assert-reachable` | Ensure specific operation types are invoked |

**Sources:** [antithesis/README.md:79-97]()

---

# Page: Docker Development Environment

# Docker Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/control/bashrc](docker/control/bashrc)
- [docker/docker-compose.dev.yml](docker/docker-compose.dev.yml)
- [jepsen/src/jepsen/os/ubuntu.clj](jepsen/src/jepsen/os/ubuntu.clj)

</details>



## Purpose and Scope

This document explains the Docker-based development environment for Jepsen. The Docker environment provides an isolated, reproducible setup for developing and testing Jepsen itself, as well as developing tests for distributed systems. The environment consists of a control container that runs Jepsen tests and multiple node containers that simulate a distributed cluster. For information about the remote control protocols that connect these containers, see page 3.1 (Remote Control System).

## Docker Environment Architecture

The Jepsen Docker environment consists of a control container that orchestrates tests and multiple node containers that simulate a distributed system. This architecture allows Jepsen to create a full testing environment on a single machine while maintaining network isolation between nodes.

```mermaid
flowchart TD
    subgraph "Jepsen Docker Environment"
        control["Control Container
        (Test orchestration)"]
        
        subgraph "Node Containers"
            n1["Node 1"]
            n2["Node 2"]
            n3["Node 3"]
            n4["Node 4"]
            n5["Node 5"]
        end
        
        subgraph "Volumes"
            jepsen_code["Jepsen Code Volume
            (Host → Control container)"]
            results["Test Results Volume
            (Persistent storage)"]
        end
        
        control --> n1
        control --> n2
        control --> n3
        control --> n4
        control --> n5
        
        jepsen_code --> control
        control --> results
    end
```

Sources: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:1-18]()

### Control Container

The control container serves as the development and test execution environment. It includes:

1. **Jepsen source code**: Mounted from `$JEPSEN_ROOT` on the host to `/jepsen` in the container
2. **SSH configuration**: Automatically configured via [docker/control/bashrc:1-2]() to enable passwordless SSH to node containers
3. **Development tools**: Leiningen, JVM, and all dependencies for building Jepsen
4. **Test execution**: Entry point for running `jepsen.cli` commands against the node containers

On container startup, [docker/control/bashrc:1-2]() initializes an SSH agent and adds the private key, allowing the control container to execute commands on node containers through `jepsen.control`.

Sources: [docker/control/bashrc:1-17](), [docker/docker-compose.dev.yml:1-5]()

### Node Containers

Each node container represents a single node in the distributed system being tested. Node containers:

1. **Database hosting**: Run the system under test (e.g., etcd, Cassandra, MongoDB)
2. **Remote execution**: Accept SSH connections from the control container for command execution via `jepsen.control`
3. **Network isolation**: Support network partitioning through `iptables` and `tc` commands (see page 2.5)
4. **OS environment**: Run Ubuntu with packages installed by [jepsen/src/jepsen/os/ubuntu.clj:13-46]()

The `Ubuntu` OS implementation ([jepsen/src/jepsen/os/ubuntu.clj:13-46]()) installs necessary packages including `iptables`, `iproute2`, `faketime`, and `ntpdate` to support Jepsen's fault injection capabilities.

Sources: [jepsen/src/jepsen/os/ubuntu.clj:13-46]()

## Docker Compose Configuration

The development environment uses `docker-compose.dev.yml` to configure the control and node containers. The key configuration is the volume mount that enables live development.

#### Volume Mount Configuration

```mermaid
graph LR
    host["Host Machine<br/>$JEPSEN_ROOT"]
    control["Control Container<br/>/jepsen"]
    host -->|"docker-compose.dev.yml:4"| control
```

Sources: [docker/docker-compose.dev.yml:1-5]()

The volume mount in [docker/docker-compose.dev.yml:3-4]() binds the host's `$JEPSEN_ROOT` directory to `/jepsen` inside the control container. This allows:

1. **Live code updates**: Changes to source files on the host are immediately visible in the container
2. **Persistent results**: Test results written to `/jepsen/store` persist on the host
3. **Shared configuration**: Test configurations in the repository are accessible from both host and container

### Setup Process

To set up the development environment:

1. **Set environment variable**: Export `JEPSEN_ROOT` pointing to your local Jepsen repository clone
2. **Start containers**: Run `docker-compose -f docker/docker-compose.dev.yml up`
3. **Access control container**: Connect with `docker exec -it jepsen-control bash`
4. **Verify SSH**: The [docker/control/bashrc:1-2]() script automatically configures SSH on login

The [docker/control/bashrc:4-15]() script displays a welcome message and changes to the `/jepsen` directory, preparing the environment for development work.

Sources: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:1-17]()

## Running Tests in Containers

Tests execute within the control container and target the node containers. The control container uses the same `jepsen.cli` entry point as other environments, but connects to nodes via Docker networking instead of external SSH.

#### Test Execution Architecture

```mermaid
graph TB
    control["Control Container<br/>jepsen.cli/run!"]
    
    subgraph nodes["Node Containers"]
        n1["n1"]
        n2["n2"]
        n3["n3"]
        n4["n4"]
        n5["n5"]
    end
    
    control -->|"SSH via docker network"| n1
    control -->|"SSH via docker network"| n2
    control -->|"SSH via docker network"| n3
    control -->|"SSH via docker network"| n4
    control -->|"SSH via docker network"| n5
```

Sources: [docker/control/bashrc:13-14]()

### Example Test Execution

From the control container, navigate to a test directory and run tests using Leiningen:

```bash
cd etcd && lein run test --concurrency 10
```

This command:
1. Invokes `jepsen.cli/-main` with the test arguments (see page 5)
2. Executes `jepsen.core/run!` which orchestrates the test lifecycle (see page 2)
3. Uses `jepsen.control` to SSH into node containers for setup and operations (see page 3.1)
4. Stores results in `/jepsen/store` which persists to the host via the volume mount

Sources: [docker/control/bashrc:13-14]()

## Development Workflow

The Docker environment is optimized for iterative development of Jepsen itself and Jepsen tests. The volume mount enables a fast edit-test cycle.

#### Development Cycle

```mermaid
graph LR
    edit["Edit source files<br/>(on host)"]
    sync["Files visible in container<br/>(via volume mount)"]
    install["lein install<br/>(in control container)"]
    test["Run tests<br/>(in control container)"]
    
    edit --> sync
    sync --> install
    install --> test
    test -.feedback.-> edit
```

Sources: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:11-12]()

### Core Library Development

When modifying the core `jepsen` library (in `/jepsen/jepsen/`):

1. **Edit source files** on your host machine using your preferred editor
2. **Install the library** in the control container: `cd /jepsen/jepsen && lein install`
3. **Run tests** from test directories: `cd /jepsen/etcd && lein run test`

The `lein install` step is necessary because individual test projects (etcd, cassandra, etc.) depend on the core `jepsen` library as a Maven artifact. The [docker/control/bashrc:11]() welcome message reminds developers of this requirement.

### Test Development

When developing tests for a specific system:

1. **Edit test files** in the test project directory (e.g., `/jepsen/etcd/src/`)
2. **Run tests immediately** without installation: `cd /jepsen/etcd && lein run test`
3. **View results** persisted to `/jepsen/store` on both host and container

Changes to test code do not require `lein install` because tests run directly from source.

Sources: [docker/docker-compose.dev.yml:1-5](), [docker/control/bashrc:10-11]()

## Control System Integration

The Docker development environment uses SSH to connect from the control container to node containers. This is the same mechanism used in non-Docker environments, ensuring consistent behavior.

#### SSH-Based Control Flow

```mermaid
graph TB
    control_container["Control Container<br/>/jepsen"]
    ssh_agent["SSH Agent<br/>(docker/control/bashrc:1-2)"]
    jepsen_control["jepsen.control<br/>(Remote protocol)"]
    ssh_impl["jepsen.control.sshj<br/>(Default implementation)"]
    
    node1["Node Container n1<br/>SSH daemon"]
    node2["Node Container n2<br/>SSH daemon"]
    node3["Node Container n3<br/>SSH daemon"]
    
    control_container --> ssh_agent
    ssh_agent --> jepsen_control
    jepsen_control --> ssh_impl
    
    ssh_impl -->|"SSH connection"| node1
    ssh_impl -->|"SSH connection"| node2
    ssh_impl -->|"SSH connection"| node3
```

Sources: [docker/control/bashrc:1-2]()

The [docker/control/bashrc:1-2]() script initializes SSH connectivity on container startup. The `jepsen.control` system (see page 3.1) then uses standard SSH connections to execute commands on node containers, just as it would with physical machines or VMs. This design ensures:

1. **Consistent behavior**: Tests behave identically in Docker and non-Docker environments
2. **Protocol compatibility**: All `jepsen.control` features work unchanged (exec, upload, download, retry)
3. **Fault injection**: Nemesis operations use the same SSH-based mechanisms (see page 2.5)

Sources: [docker/control/bashrc:1-2]()

## Ubuntu OS Configuration

The node containers in the Docker environment typically run Ubuntu with a standard set of packages that Jepsen requires for testing:

| Package             | Purpose                                    |
|---------------------|-------------------------------------------|
| apt-transport-https | Secure package management                  |
| curl, wget          | Network utilities                          |
| vim, man-db         | Text editing and documentation             |
| faketime            | Time manipulation for testing              |
| ntpdate             | Time synchronization                       |
| iptables            | Network partitioning                       |
| iputils-ping        | Network diagnostics                        |
| iproute2            | Network configuration                      |
| sudo                | Privilege escalation                       |

These packages provide the necessary environment for Jepsen to run comprehensive distributed systems tests, including the ability to manipulate time, create network partitions, and install/configure databases.

Sources: [jepsen/src/jepsen/os/ubuntu.clj:13-46]()