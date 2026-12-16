<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 9 Batch Processing and Utilities · fetched 2026-11-16 -->

# Batch Processing and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_analyze.py](batch_analyze.py)
- [src/smda/utility/BatchProcessor.py](src/smda/utility/BatchProcessor.py)
- [tests/testBatchProcessor.py](tests/testBatchProcessor.py)

</details>



The purpose of this page is to provide a high-level overview of SMDA's batch processing infrastructure and supporting utility modules. These components enable high-throughput parallel analysis of large binary corpora and supply foundational data structures, safe parsing wrappers, and canonical hashing routines used across the core disassembler backends.

For deep technical details, see the child pages:
- [BatchProcessor and Parallel Disassembly](#9.1)
- [Utility Modules](#9.2)

---

### System Overview

The batch processing system is centered around `disassembleParallel`, which manages worker pools to distribute disassembly tasks [src/smda/utility/BatchProcessor.py:18-18](). It is complemented by general utilities for binary manipulation, canonical hashing, and safe parsing.

#### Code Entity Map: Batch Infrastructure

The following diagram maps high-level batch processing concepts to their corresponding code entities in the `smda.utility` namespace and CLI scripts, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["Batch Analysis CLI"]
        BP["Batch Processing Engine"]
        Common["Common Utilities"]
    end

    subgraph "Code_Entity_Space"
        Script["batch_analyze.py"]
        DP["smda.utility.BatchProcessor.disassembleParallel()"]
        CI["smda.utility.BatchProcessor.collectInputFiles()"]
        AW["smda.utility.BatchProcessor._analyzeOneFile()"]
        RP["smda.utility.BatchProcessor._runPartitions()"]
        CH["smda.utility.common.computeReportDictIdentityHash()"]
    end

    CLI --> Script
    BP --> DP
    Common --> CH

    Script -->|calls| CI
    Script -->|calls| DP
    DP -->|partitions tasks| RP
    RP -->|spawns| AW
    AW -->|uses| CH
```
Sources: [batch_analyze.py:10-10](), [src/smda/utility/BatchProcessor.py:18-18](), [src/smda/utility/BatchProcessor.py:84-128](), [src/smda/utility/BatchProcessor.py:169-175]()

---

### Batch Processing and Parallel Disassembly

SMDA provides a specialized batch processor to handle large-scale analysis. The primary entry point is `disassembleParallel`, which partitions input files into pools and manages process execution securely [src/smda/utility/BatchProcessor.py:18-18]().

*   **Task Partitioning:** Files are separated to manage memory budgets effectively, utilizing factor settings like `SmdaConfig.LARGE_INPUT_RSS_FACTOR` [src/smda/utility/BatchProcessor.py:161-166]().
*   **Memory Management:** The system detects `cgroup` memory limits (common in containerized environments) alongside physical memory via `sysconf` to establish a safe RSS budget [src/smda/utility/BatchProcessor.py:22-60]().
*   **Worker Recycling:** To mitigate memory fragmentation or leaks during extended runs, workers can be recycled after processing a configurable number of tasks via `max_tasks_per_child` [batch_analyze.py:70-76]().
*   **Resilience:** The driver uses a wave-loop pattern in `_runPartitions` to handle pool exceptions and ensure execution continuity [src/smda/utility/BatchProcessor.py:169-175]().

For deep technical details on task partitioning, worker recycling, CLI flags, BrokenProcessPool handling, and wave loops, see [BatchProcessor and Parallel Disassembly](#9.1).

Sources: [src/smda/utility/BatchProcessor.py:22-60](), [src/smda/utility/BatchProcessor.py:169-175](), [batch_analyze.py:70-76]()

---

### Utility Modules

The utility layer provides foundational functions used across the disassembler backends and batch processors. These utilities ensure consistency in data handling, report verification, and robust file parsing.

| Utility Component | Responsibility | Key Function / Class |
|:---|:---|:---|
| **Common Utils** | Merging overlapping code areas and canonical hashing. | `mergeCodeAreas`, `computeReportDictIdentityHash` |
| **Identity Hashing** | Generating stable identity hashes of reports while ignoring volatile metadata. | `computeReportDictIdentityHash` |
| **Path Handling** | Deriving unique report stems to prevent collisions in nested directories. | `deriveReportStem` [src/smda/utility/BatchProcessor.py:74-78]() |
| **LIEF Helper** | Safe parsing of malformed binaries with built-in OOM protection. | `safe_lief_parse` |

#### Data Integrity and Hashing Logic

SMDA relies on canonical representation and hashing to verify consistency across analysis runs and benchmark regressions, bridging Natural Language Space to Code Entity Space.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Report["Report Data Structure"]
        FilterLogic["Metadata Filtering"]
        Hashing["Identity Hashing"]
    end

    subgraph "Code_Entity_Space"
        RD["smda.dataModel.SmdaReport.toDict()"]
        HashFunc["smda.utility.common.computeReportDictIdentityHash()"]
        JSONDump["json.dumps(..., sort_keys=True)"]
        SHA["hashlib.sha256"]
    end

    Report --> RD --> FilterLogic --> HashFunc
    FilterLogic -.->|excludes timestamps| JSONDump
    HashFunc --> JSONDump --> SHA --> Hashing
```
Sources: [src/smda/utility/BatchProcessor.py:116-117]()

For detailed documentation on string extraction, queue data structures (`BracketQueue` and `PriorityQueue`), statistics collection (`DisassemblyStatistics`), disassembler reuse, and LIEF parsing guards, see [Utility Modules](#9.2).

Sources: [src/smda/utility/BatchProcessor.py:74-78](), [src/smda/utility/BatchProcessor.py:116-117]()

---

