<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)

</details>



## Purpose and Scope

This document describes the host-side runtime architecture of CAPEv2: the processes, classes, and data flows that form the orchestration layer. It explains how `Scheduler` [lib/cuckoo/core/scheduler.py:51-75](), `MachineryManager` [lib/cuckoo/common/abstracts.py:109-128](), `AnalysisManager` [lib/cuckoo/core/scheduler.py:23-23](), `ResultServer` [cuckoo.py:27](), and the post-analysis pipeline compose into a working analysis system.

This page intentionally stays at the overview level. For subsystem detail, refer to the child pages:
- [Task Orchestration and Scheduling](#3.1) — Document the `Scheduler` class [lib/cuckoo/core/scheduler.py:51-75](), `AnalysisManager` threads [lib/cuckoo/core/scheduler.py:23-23](), machinery allocation, and the main scheduling loop that drives task execution.
- [Plugin System and Extensibility](#3.2) — Explain the abstract base classes (`Processing`, `Signature`, `Reporting`, `Machinery`, `Auxiliary`) [lib/cuckoo/common/abstracts.py:84-200]() and how CAPEv2 dynamically loads and executes plugin modules.
- [Host-Guest Communication](#3.3) — Detail the communication mechanisms between host and guest, including pipe servers, result servers, and data exfiltration protocols.
- [Guest Analysis Framework](#3.4) — Document the `analyzer.py` orchestrator running inside guest VMs, including process management, DLL injection coordination, and artifact collection.
- [Database Architecture](#3.5) — Explain the hybrid database design using PostgreSQL for task metadata [lib/cuckoo/core/database.py:83-130]() and MongoDB/Elasticsearch for analysis results, including schema and query patterns.
- [Data Management and Cleanup](#3.6) — Document the cleanup system (`cleaners.py`), MongoDB file deduplication, storage lifecycle management, and disk space monitoring.
- [Linux Guest Analysis](#3.7) — Document the Linux analyzer (`analyzer/linux/analyzer.py`), Linux analysis packages and auxiliary modules, and host-side strace log processing.

Sources: [cuckoo.py:98-109](), [lib/cuckoo/core/scheduler.py:51-75]()

---

## System Processes

CAPEv2 runs as four distinct host processes. They share state through PostgreSQL and on-disk analysis directories (`storage/analyses/<task_id>/`).

| systemd Service | Entry Point | Primary Responsibilities |
|---|---|---|
| `cape.service` | `cuckoo.py` | Task scheduling, VM lifecycle, and result reception. |
| `cape-processor.service` | `utils/process.py` | Post-analysis processing, signatures, and reporting. |
| `cape-web.service` | `web/manage.py` | Django web UI and REST API. |
| `cape-rooter.service` | `utils/rooter.py` | Privileged network rule management (requires root). |

`cape.service` and `cape-processor.service` are decoupled at the process level. `cape.service` marks a task completed in PostgreSQL and writes artifacts to disk; `cape-processor.service` polls for those records independently.

Sources: [cuckoo.py:98-109](), [utils/process.py:101-182]()

---

## Host-Side Component Map

Title: "Host-Side Components Mapped to Code Entities"

```mermaid
graph TB
    subgraph cape_service["cape.service (cuckoo.py)"]
        CuckooMain["cuckoo.py cuckoo_main()"]
        InitDB["init_database() lib/cuckoo/core/database.py"]
        RS["ResultServer lib/cuckoo/core/resultserver.py"]
        Sched["Scheduler lib/cuckoo/core/scheduler.py"]
    end

    subgraph per_task["Per-task thread"]
        AM["AnalysisManager lib/cuckoo/core/scheduler.py"]
    end

    subgraph machinery["MachineryManager + plugin"]
        MM["MachineryManager lib/cuckoo/core/scheduler.py"]
        MachPlugin["Machinery subclass lib/cuckoo/common/abstracts.py"]
    end

    subgraph processor_service["cape-processor.service (utils/process.py)"]
        Proc["process() utils/process.py"]
        RunP["RunProcessing lib/cuckoo/core/plugins.py"]
        RunS["RunSignatures lib/cuckoo/core/plugins.py"]
        RunR["RunReporting lib/cuckoo/core/plugins.py"]
    end

    subgraph rooter_service["cape-rooter.service"]
        Rooter["rooter daemon lib/cuckoo/core/rooter.py"]
    end

    subgraph storage["Storage"]
        PG[("PostgreSQL lib/cuckoo/core/database.py")]
        Disk["Disk: storage/analyses/"]
        Mongo[("MongoDB dev_utils/mongodb.py")]
    end

    CuckooMain --> InitDB
    CuckooMain --> RS
    CuckooMain --> Sched
    Sched --> AM
    Sched --> MM
    AM --> MM
    MM --> MachPlugin
    RS --> Disk
    AM --> PG
    AM -.->|"Unix socket"| Rooter
    Proc --> RunP --> RunS --> RunR
    Proc --> PG
    RunP --> Disk
    RunR --> Mongo
```

Sources: [cuckoo.py:98-109](), [lib/cuckoo/core/scheduler.py:51-75](), [utils/process.py:101-182](), [lib/cuckoo/common/abstracts.py:109-125]()

---

## Task Orchestration and Scheduling

The scheduler loop polls the database for pending tasks, coordinates machinery allocation via `MachineryManager`, and spawns `AnalysisManager` [lib/cuckoo/core/scheduler.py:23-23]() threads to manage the complete lifecycle of each analysis task [lib/cuckoo/core/scheduler.py:51-142](). The `Scheduler` class [lib/cuckoo/core/scheduler.py:51-75]() manages the overall state of the analysis process, including handling task timeouts and ensuring sufficient disk space [lib/cuckoo/core/scheduler.py:91-153]().

For full technical details, see [Task Orchestration and Scheduling](#3.1).

Sources: [lib/cuckoo/core/scheduler.py:51-142]()

---

## Plugin System and Extensibility

CAPEv2 relies on a dynamic plugin architecture that discovers and registers modules for processing, signatures, reporting, machinery, and auxiliary tasks [lib/cuckoo/core/plugins.py:66-121](), using abstract base classes defined across core modules [lib/cuckoo/common/abstracts.py:84-200](). The `import_package` function [lib/cuckoo/core/plugins.py:66-104]() is responsible for loading all modules from a given package, while `load_plugins` [lib/cuckoo/core/plugins.py:106-121]() identifies and registers classes that inherit from the abstract base classes.

For full technical details, see [Plugin System and Extensibility](#3.2).

Sources: [lib/cuckoo/core/plugins.py:66-121](), [lib/cuckoo/common/abstracts.py:84-200]()

---

## Host-Guest Communication

Communication between the host sandbox and guest virtual machines is established via result servers, socket connections, and HTTP communication channels managed by the guest management layer [lib/cuckoo/common/abstracts.py:152-191](). The `ResultServer` [cuckoo.py:27]() is a key component in this communication, handling the reception of analysis results from the guest.

For full technical details, see [Host-Guest Communication](#3.3).

Sources: [lib/cuckoo/common/abstracts.py:152-191](), [cuckoo.py:27]()

---

## Guest Analysis Framework

Inside the guest VM, the `analyzer.py` orchestrator controls sample execution, process monitoring coordination, DLL injection, and artifact collection. This framework is crucial for capturing behavioral data during the analysis.

For full technical details, see [Guest Analysis Framework](#3.4).

Sources: [lib/cuckoo/core/scheduler.py:23-23]()

---

## Database Architecture

CAPEv2 utilizes a hybrid database approach combining PostgreSQL for task metadata, VM states, and multi-tenancy controls [lib/cuckoo/core/database.py:83-130]() with MongoDB or Elasticsearch for storing rich analysis results and behavioral logs. The `_Database` class [lib/cuckoo/core/database.py:83-130]() provides an interface for interacting with the PostgreSQL database, managing tasks, guests, machines, samples, and audits.

For full technical details, see [Database Architecture](#3.5).

Sources: [lib/cuckoo/core/database.py:83-130]()

---

## Data Management and Cleanup

Storage lifecycles, file deduplication, and cleanup routines (`cleaners.py`) maintain disk health and manage analysis artifacts over time. The `free_space_monitor` [lib/cuckoo/common/cleaners_utils.py:18]() function helps in monitoring available disk space to prevent issues during analysis.

For full technical details, see [Data Management and Cleanup](#3.6).

Sources: [lib/cuckoo/common/cleaners_utils.py:18]()

---

## Linux Guest Analysis

CAPEv2 supports Linux guest analysis via specialized components including the Linux analyzer (`analyzer/linux/analyzer.py`), auxiliary modules, and host-side `strace` log processing for process tree reconstruction. Configuration flags control the activation and mode of Linux analysis [lib/cuckoo/core/database.py:59-60]().

For full technical details, see [Linux Guest Analysis](#3.7).

Sources: [lib/cuckoo/core/database.py:59-60]()

---

## Post-Analysis Processing Pipeline

Title: "Processing Pipeline and Code Entities"

```mermaid
graph LR
    PG[("PostgreSQL\nTASK_COMPLETED")] --> poll["task poll loop\nutils/process.py"]
    poll --> process_fn["process()\nutils/process.py"]
    process_fn --> RunProcessing["RunProcessing\nlib/cuckoo/core/plugins.py"]

    RunProcessing --> CAPE_py["CAPE.py\nmodules/processing/CAPE.py"]
    RunProcessing --> behavior_py["behavior.py\nmodules/processing/behavior.py"]

    RunProcessing --> RunSignatures["RunSignatures\nlib/cuckoo/core/plugins.py"]
    RunSignatures --> sig_mods["modules/signatures/**/*.py"]
    RunSignatures --> RunReporting["RunReporting\nlib/cuckoo/core/plugins.py"]

    RunReporting --> MongoDB[("MongoDB\nanalysis collection")]
    RunReporting --> JSONdump["JSON report\nstorage/analyses/ID/reports/"]
```

Sources: [utils/process.py:101-191](), [lib/cuckoo/core/plugins.py:136-220]()

---

