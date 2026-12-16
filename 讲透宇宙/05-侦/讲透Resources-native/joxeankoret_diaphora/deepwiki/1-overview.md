<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/diaphora · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [diaphora.py](diaphora.py)
- [diaphora_plugin.py](diaphora_plugin.py)
- [extras/diaphora_local.py](extras/diaphora_local.py)
- [ida-plugin.json](ida-plugin.json)

</details>



Diaphora (διαφορά, Greek for 'difference') is a sophisticated binary diffing tool designed to identify similarities and differences between binary files. It operates primarily as an IDA Pro plugin but can also be used standalone for comparing previously exported databases. This page provides a high-level overview of Diaphora's architecture, core components, and workflow.

For installation instructions, see [Installation Guide](#1.3).

## Purpose and Capabilities

Diaphora enables reverse engineers, security researchers, and malware analysts to:

- Compare two versions of the same binary to identify changes (e.g., for patch analysis).
- Discover patched vulnerabilities in security updates.
- Transfer symbols, comments, and other metadata between similar binaries.
- Identify structurally similar code across different binaries using microcode and pseudo-code.
- Analyze malware variants and families.
- Port types, structures, enums, and definitions between IDA databases.

The tool employs a comprehensive multi-stage diffing process with numerous heuristics, ranging from exact matching to speculative similarity measurement, all organized by reliability.

Sources: [diaphora.py:3-19](), [README.md:14-44]()

## System Architecture

Diaphora employs a modular architecture with a clear separation between the core diffing engine and its disassembler integration.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Core Diffing Engine"
        CBinDiff["CBinDiff class (diaphora.py)"]
        Heuristics["HEURISTICS list (diaphora_heuristics.py)"]
        Config["diaphora_config.py"]
        DB["SQLite Database"]
        ML["ml/basic_engine.py"]
    end

    subgraph "IDA Pro Integration"
        CIDABinDiff["CIDABinDiff class (diaphora_ida.py)"] 
        Plugin["diaphora_plugin.py"]
        LocalDiff["extras/diaphora_local.py"]
    end

    subgraph "Utilities"
        FuzzyHash["CKoretFuzzyHashing (jkutils/kfuzzy.py)"]
        Threading["threads_apply() (jkutils/threads.py)"]
        Factor["jkutils/factor.py"]
    end

    CIDABinDiff -->|"inherits from"| CBinDiff
    Plugin -->|"registers actions"| CIDABinDiff
    CBinDiff -->|"uses"| Heuristics
    CBinDiff -->|"configured by"| Config
    CBinDiff -->|"queries"| DB
    CBinDiff -->|"optionally uses"| ML
    CBinDiff -->|"uses"| FuzzyHash
    CBinDiff -->|"parallelizes with"| Threading
    CBinDiff -->|"calculates ratios with"| Factor
    LocalDiff -->|"provides helper UI"| CIDABinDiff
```

The `CBinDiff` class in `diaphora.py` serves as the core diffing engine [diaphora.py:352-353](), while platform-specific functionality is implemented through extension classes like `CIDABinDiff` in `diaphora_ida.py`.

Sources: [diaphora.py:38-96](), [diaphora_plugin.py:28-29](), [diaphora_plugin.py:40-41]()

## Binary Diffing Workflow

Diaphora follows a systematic workflow, beginning with database export and ending with results presentation.

```mermaid
flowchart TD
    Start([Start]) --> Export["Export Binary Information"]
    Export --> DB1["Primary SQLite DB (current IDB)"]
    Export --> DB2["Secondary SQLite DB (other binary)"]
    DB1 --> Attach["CBinDiff.attach_database()"]
    DB2 --> Attach
    
    Attach --> DiffProcess["Standard Diffing Process"]
    
    subgraph DiffProcess ["Standard Diffing Process"]
        direction TB
        BestMatches["find_equal_matches()"] --> PartialMatches["find_partial_matches()"]
        PartialMatches --> UnreliableMatches["find_unreliable_matches()"]
        UnreliableMatches --> Unmatched["find_unmatched()"]
    end
    
    DiffProcess --> Results["Organize results in Match Categories"]
    Results --> Display["CChooser UI (diaphora.py)"]
    
    Display --> UserActions{User Actions}
    UserActions --> |"View Diffs"| CHtmlViewer["CHtmlViewer (extras/diaphora_local.py)"]
    UserActions --> |"Import Metadata"| CIDABinDiff["CIDABinDiff.import_definitions()"]
```

For details on the pipeline, see [Architecture Overview](#1.2).

Sources: [diaphora.py:213-216](), [diaphora.py:476-477](), [diaphora.py:2370-2515](), [diaphora_plugin.py:44-55]()

## Core Components

### Core Diffing Engine
The heart of Diaphora is the `CBinDiff` class. It manages databases, executes SQL queries for heuristic matching, calculates similarity ratios using tools like `SequenceMatcher` [diaphora.py:42-49](), and organizes the results.

### Heuristic-Based Matching System
Diaphora applies different algorithms depending on the desired reliability level, categorized as:
- **Best Matches**: Highest confidence (e.g., exact bytes or name matches).
- **Partial Matches**: Medium confidence (e.g., structural similarity, CFG matches).
- **Unreliable Matches**: Speculative matches (e.g., similar call signatures).

Heuristics are defined in the `HEURISTICS` registry [diaphora.py:57-66](). For details, see [Features and Capabilities](#1.1).

### Machine Learning Integration
Diaphora can use machine learning to enhance accuracy. It utilizes a trained model (`diaphora-amalgamation-model.pkl`) and feature extraction via `get_model_comparison_data` [diaphora.py:53-54]().

## IDA Pro Integration

Diaphora integrates with IDA Pro via `diaphora_plugin.py`, which registers menu items and actions [diaphora_plugin.py:44-55](). It provides:
- **Custom Choosers**: `CChooser` for displaying results with color-coded ratios [diaphora.py:213-231]().
- **Diff Viewers**: Side-by-side assembly and pseudocode diffing using `CHtmlDiff` [extras/diaphora_local.py:56-115]().
- **Metadata Porting**: Tools to import structures, enums, and function definitions [diaphora_plugin.py:52]().

## Configuration System

Diaphora is highly configurable through `diaphora_config.py`. Key settings include performance thresholds, SQL backend tuning, and heuristic flags (e.g., `HEUR_FLAG_SLOW`, `HEUR_FLAG_UNRELIABLE`) [diaphora.py:57-63]().

## Summary

Diaphora is a powerful binary diffing tool that combines graph theory, assembly analysis, and machine learning to identify similarities between binaries. Its modular architecture allows it to function both as an interactive IDA plugin and an automated backend for batch diffing.

- For installation, see [Installation Guide](#1.3).
- For architecture details, see [Architecture Overview](#1.2).
- For feature lists, see [Features and Capabilities](#1.1).

Sources: [README.md:14-44](), [diaphora.py:100-101]()

---

