<!-- source: DeepWiki mcp.deepwiki.com · repo jepsen-io/jepsen · page 4 Testing Patterns and Workloads · fetched 2026-11-19 -->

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

