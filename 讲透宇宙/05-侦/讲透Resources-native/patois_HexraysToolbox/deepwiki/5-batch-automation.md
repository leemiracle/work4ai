<!-- source: DeepWiki mcp.deepwiki.com · repo patois/HexraysToolbox · page 5 Batch Automation · fetched 2026-11-16 -->

# Batch Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automation/batch.py](automation/batch.py)

</details>



The purpose of this page is to provide a high-level overview of headless mass-analysis capabilities provided by `automation/batch.py`. The batch automation framework allows users to run Hex-Rays AST queries across entire directories of binaries using multiple concurrent IDA Pro instances without requiring manual GUI interaction.

This page is a parent page. For technical details, refer to the following child pages:
- [Orchestrator Mode](#5.1) — Covers CLI argument parsing, multi-threaded orchestration (`process_files`), subprocess invocation (`ida_instance`), signal handling (`sig_handler`), and logging configuration.
- [In-IDA Analysis Mode](#5.2) — Covers the headless IDAPython execution flow (`ida_context_main`), Hex-Rays initialization, `auto_wait`, query execution (`run_query_01`/`run_query_02`), and database closing (`qexit`).

---

## 1. Batch Architecture Overview

The `automation/batch.py` script serves a dual purpose: when executed by a standard Python interpreter outside of IDA, it acts as an **Orchestrator** managing a worker pool of headless IDA processes [automation/batch.py:26-152](). When executed *inside* IDA via the `-S` command-line switch, it acts as an **In-IDA Analysis Script** that loads the target file, initializes Hex-Rays, executes custom AST pattern matching queries, and outputs results [automation/batch.py:156-187]().

```mermaid
graph TD
    User["User CLI"] -->|Runs batch.py| Orchestrator["Orchestrator Mode"]
    sub51["Orchestrator Mode"] -->|Spawns Threads| Worker["ida_instance Thread"]
    Worker -->|Executes CLI Command| IDA["Headless IDA Pro Process"]
    IDA -->|Loads Script via -S| InIDA["In-IDA Analysis Mode"]
    InIDA -->|Initializes & Queries| AST["Hex-Rays AST (hxtb)"]
    
    style User fill:none,stroke:#000,stroke-width:2px
    style Orchestrator fill:none,stroke:#000,stroke-width:2px
    style Worker fill:none,stroke:#000,stroke-width:2px
    style IDA fill:none,stroke:#000,stroke-width:2px
    style InIDA fill:none,stroke:#000,stroke-width:2px
    style AST fill:none,stroke:#000,stroke-width:2px
```

Sources: [automation/batch.py:26-187]()

---

## 2. Orchestrator Mode Summary

The orchestrator component coordinates multi-threaded batch jobs. It accepts input directories, output directories, and concurrency thresholds via standard command-line arguments [automation/batch.py:112-132](). It recursively discovers files, manages an active worker pool using `threading.Thread` subclasses, and monitors execution health [automation/batch.py:32-75]().

It also implements robust signal handling to gracefully catch `SIGINT` (Ctrl+C), tracking user interruption requests and waiting for active IDA subprocesses to finish safely [automation/batch.py:11-24]().

For details, see [Orchestrator Mode](#5.1).

Sources: [automation/batch.py:11-152]()

---

## 3. In-IDA Analysis Mode Summary

When an `ida_instance` subprocess launches IDA in headless mode (`-A`), it passes the script path back to itself via the `-S` flag [automation/batch.py:54-58](). This causes the second half of `automation/batch.py` to execute within the context of the loaded database [automation/batch.py:156-187]().

In this mode, the script waits for auto-analysis to complete, invokes query helpers such as `run_query_02()` or xref scanners like `get_callers_to()`, logs matches to standard output or log files, and terminates the session [automation/batch.py:160-187]().

For details, see [In-IDA Analysis Mode](#5.2).

Sources: [automation/batch.py:156-187]()

---

