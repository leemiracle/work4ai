<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/apple-continuity-tools · page 2 Process Reconnaissance Tool (process_recon) · fetched 2026-11-16 -->

# Process Reconnaissance Tool (process_recon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [process_recon/README.md](process_recon/README.md)
- [process_recon/process_recon.py](process_recon/process_recon.py)

</details>



The `process_recon` subsystem provides automated reconnaissance of macOS unified logs by scanning for user-defined keywords. When reverse-engineering undocumented or proprietary Apple Continuity protocols (such as AirDrop, Handoff, or Universal Clipboard), researchers often face a vast ecosystem of system daemons and processes. `process_recon` bridges the gap between natural language feature names and the underlying system binaries, categories, and subsystems handling those features [process_recon/README.md:1-5].

For detailed information on how to run and configure the tool, see [process_recon.py — CLI Interface and Usage](#2.1). For a deep dive into the underlying data pipeline, predicate construction, and log parsing mechanics, see [process_recon.py — Internal Architecture](#2.2).

## Subsystem Role and Architecture Overview

At a high level, `process_recon` acts as a wrapper around the native macOS `log` command-line utility. It constructs case-insensitive search predicates from user-provided keywords, spawns a background stream of unified log entries, parses the incoming JSON stream, and aggregates occurrences across three distinct dimensions: process image paths (`processes`), logging categories (`categories`), and logging subsystems (`subsystems`) [process_recon/process_recon.py:8-26, process_recon/process_recon.py:41-65].

The following diagram bridges the natural language concepts used during reverse engineering to the actual code entities and functions implemented in `process_recon.py`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserKeywords('airdrop','handoff')"]
        NL2["TargetServiceInteraction(Finder,SharingPane)"]
        NL3["DiscoverySummary(Processes,Categories,Subsystems)"]
    end

    subgraph "CodeEntitySpace"
        CE1["construct_predicate(keywords) [process_recon/process_recon.py:28-38]"]
        CE2["gather_logs(keywords,verbose) [process_recon/process_recon.py:41-65]"]
        CE3["process_log_entry(obj,verbose) [process_recon/process_recon.py:13-26]"]
        CE4["GlobalDictionaries(processes,subsystems,categories) [process_recon/process_recon.py:8-10]"]
        CE5["print_summary() [process_recon/process_recon.py:83-93]"]
    end

    NL1 --> CE1
    CE1 --> CE2
    NL2 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5
    CE5 --> NL3
```
*Sources: [process_recon/README.md:1-54](), [process_recon/process_recon.py:1-100]()*

## Data Flow and Aggregation Pipeline

To illustrate how raw log streams are transformed into actionable reconnaissance insights, the pipeline manages state via global dictionaries that accumulate frequencies during execution. When the user terminates the capture session via keyboard interrupt, the tool computes a frequency-sorted breakdown of all interacting binaries and subsystems [process_recon/process_recon.py:8-26, process_recon/process_recon.py:55-93].

The following diagram details the data flow between system subprocesses and the internal data structures:

```mermaid
graph LR
    subgraph "SystemSpace"
        OS["macOSUnifiedLoggingSystem"]
    end

    subgraph "CodeEntitySpace"
        CMD["subprocess.Popen(log_command) [process_recon/process_recon.py:53-53]"]
        PIPE["stdout.PIPE [process_recon/process_recon.py:53-53]"]
        JSON["json.load(f) [process_recon/process_recon.py:63-63]"]
        PARSER["process_log_entry() [process_recon/process_recon.py:13-26]"]
        DICT["processes,subsystems,categories [process_recon/process_recon.py:8-10]"]
    end

    OS -->|StreamJSON| CMD
    CMD --> PIPE
    PIPE --> JSON
    JSON --> PARSER
    PARSER --> DICT
```
*Sources: [process_recon/process_recon.py:8-65]()*

## Subsystem Documentation Index

- **CLI Interface and Usage**: See [process_recon.py — CLI Interface and Usage](#2.1) for command-line arguments, execution workflows, and sample discovery output.
- **Internal Architecture**: See [process_recon.py — Internal Architecture](#2.2) for predicate generation rules, subprocess management, and frequency sorting algorithms.

Sources: [process_recon/README.md:1-54](), [process_recon/process_recon.py:1-100]()

---

