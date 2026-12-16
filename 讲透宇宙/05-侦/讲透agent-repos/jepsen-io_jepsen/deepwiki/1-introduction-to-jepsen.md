<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 1 Introduction to Jepsen · fetched 2026-11-19 -->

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

