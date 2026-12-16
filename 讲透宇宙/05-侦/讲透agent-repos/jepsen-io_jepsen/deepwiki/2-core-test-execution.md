<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 2 Core Test Execution · fetched 2026-11-19 -->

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

