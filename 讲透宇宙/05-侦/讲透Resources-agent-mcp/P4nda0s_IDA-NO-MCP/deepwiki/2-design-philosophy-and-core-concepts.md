<!-- source: DeepWiki mcp.deepwiki.com · repo P4nda0s/IDA-NO-MCP · page 2 Design Philosophy and Core Concepts · fetched 2026-11-16 -->

# Design Philosophy and Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/config.rs](src/config.rs)

</details>



## Purpose and Scope

This document explains the fundamental design philosophy behind IDA NO MCP, the problems it addresses, and the core concepts that guide its implementation. It covers:

- The central tenet: "Text, Source Code, Shell are LLM native languages"
- Problems with traditional IDA MCP (Model Context Protocol) approaches
- Design goals: Simple, Fast, Intelligent, Low Cost
- The file-based export strategy and its advantages
- The "Dual-Track" architecture (Python Plugin vs. Rust Binary)
- Export modes (Auto, Legacy, Consolidated) and handling large binaries

For implementation details of the export script, see [Python Plugin Reference (INP.py)](#4). For performance and memory details, see [Performance and Memory Architecture](#2.2).

---

## The Core Philosophy: LLM Native Languages

IDA NO MCP is built on a fundamental insight about how modern AI systems work:

**Text, Source Code, and Shell are LLM native languages.**

Large Language Models are fundamentally text-processing systems trained on massive corpora of human-readable text. These formats require no translation, no protocol wrapping, and no custom serialization. An LLM can directly process, understand, and reason about them with maximum efficiency.

```mermaid
graph TB
    subgraph "LLM_Native_Space"
        NaturalLang["Natural Language<br/>Documentation, articles, books"]
        SourceCode["Source Code<br/>C, Python, JavaScript, etc."]
        ShellScripts["Shell Scripts<br/>Bash, PowerShell, command lines"]
        StructuredText["Structured Text<br/>JSON, XML, YAML, CSV"]
    end
    
    subgraph "Traditional_IDA_MCP_Approach"
        CustomProto["Custom MCP Protocol"]
        JSONWrapping["JSON-RPC Wrapping"]
        ServerClient["Client-Server Architecture"]
        APILayer["API Translation Layer"]
    end
    
    subgraph "IDA_NO_MCP_Approach"
        CCode["Decompiled C Files"]
        PlainText["Plain Text Tables"]
        HexDump["Hexdump Format"]
        FileSystem["Standard File System"]
    end
    
    NaturalLang -->|"Direct Processing"| CCode
    SourceCode -->|"Direct Processing"| CCode
    ShellScripts -->|"Direct Processing"| PlainText
    StructuredText -->|"Direct Processing"| HexDump
    
    CustomProto -->|"Requires Translation"| APILayer
    JSONWrapping -->|"Adds Overhead"| APILayer
    ServerClient -->|"Introduces Latency"| APILayer
```

**Diagram: LLM Native Languages vs Custom Protocols**

This philosophy leads to a critical strategic decision: **export data in formats that LLMs already understand perfectly**, rather than building elaborate integration layers that add complexity without adding value.

**Sources:** [README.md:13-17](), [README_EN.md:11-15]()

---

## Problems with Traditional IDA MCP Integration

Traditional Model Context Protocol (MCP) approaches to IDA-AI integration suffer from four fundamental problems:

1.  **Complex Protocols**: Require custom servers, JSON-RPC wrapping, and state management.
2.  **Verbose Interaction**: Multiple round-trips and pagination for simple queries slow down the process.
3.  **Laggy Performance**: IDA's single-threaded nature means real-time API queries introduce significant latency.
4.  **Configuration Overhead**: Port management, firewall rules, and version compatibility create friction.

IDA NO MCP eliminates these by using a **Zero-Configuration, Zero-Protocol** approach. By pre-exporting data, AI IDEs (like Cursor or Claude Code) can index the entire codebase locally, enabling instant search and cross-referencing without hitting the IDA API.

**Sources:** [README.md:5-11](), [README_EN.md:5-9]()

---

## Dual-Track Architecture: Python vs. Rust

IDA NO MCP is a **dual-track** project. The two implementations are complementary, not replacements for one another.

| Implementation | Format | Primary Use Case | Constraint |
| :--- | :--- | :--- | :--- |
| **Python Plugin** (`INP.py`) | IDA Plugin (`.py`) | Small/Medium files, GUI interaction (`Ctrl-Shift-E`) | Can hang IDA on 100MB+ binaries |
| **Rust Binary** (`inp`) | Standalone CLI | **Large files**, batch processing, CI/CD | Runs outside IDA process |

### The "Large Binary" Problem
Large binaries (e.g., Unity frameworks, Go binaries) cause two main issues:
1.  **Memory Explosion**: Traditional exports that store function indices in memory can consume 140GB+ RAM on millions of functions.
2.  **Analysis Deadlock**: IDA's auto-analysis can take 15+ minutes on large files. The Rust binary provides a `--skip-analysis` flag to bypass this.

**Sources:** [README.md:21-30](), [src/config.rs:101-104]()

---

## Export Modes: Legacy vs. Consolidated

To solve the "Token Explosion" and "Memory Explosion" problems, the system introduces three export modes defined in `ExportMode` [src/config.rs:11-19]().

### 1. Legacy Mode
*   **Behavior**: Each function is exported as an individual `.c` or `.asm` file.
*   **Index**: Generates a `function_index.txt` with full caller/callee addresses.
*   **Best for**: Small to medium binaries where per-function granularity is preferred.

### 2. Consolidated Mode
*   **Behavior**: All decompiled code is appended to a single `decompiled.c` file using stream-writing to maintain O(1) memory.
*   **Call Graph**: Uses a sampled BFS approach from entry points to avoid CPU-heavy full graph traversal.
*   **Optimizations**: Skips `memory/` hexdumps and filters short strings to save tokens.

### 3. Auto Mode (Default)
Automatically switches from `Legacy` to `Consolidated` when the function count exceeds the `LARGE_BINARY_FUNC_THRESHOLD` (default: 20,000) [src/config.rs:55-56]().

For a deep dive into these modes, see [Export Modes: Legacy vs Consolidated](#2.1).

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        DF["DiscoveredFunc [src/func_discover.rs]"]
        EM["ExportMode [src/config.rs]"]
        THR["LARGE_BINARY_FUNC_THRESHOLD"]
    end

    subgraph "Logic_Flow"
        Count["Count Functions"]
        Check{"Count > Threshold?"}
        Legacy["Legacy Mode: Multi-file"]
        Consolidated["Consolidated Mode: Single-file"]
    end

    DF --> Count
    Count --> Check
    THR --> Check
    Check -- No --> Legacy
    Check -- Yes --> Consolidated
    EM --> Check
```

**Diagram: Mode Selection Logic**

**Sources:** [README.md:158-166](), [src/config.rs:11-42]()

---

## Performance and Memory Goals

The system is designed for high-throughput reverse engineering. The Rust implementation demonstrates significant performance gains over the Python version:

*   **Throughput**: 133–159 functions per second.
*   **Memory Management**: Uses a producer-consumer threading model and aggressive cache clearing to prevent IDA's internal decompiler cache from exhausting system RAM.
*   **Streaming I/O**: Both implementations prioritize `append` operations and `BufWriter` strategies to keep memory usage constant regardless of binary size.

For details on the threading model and cache strategies, see [Performance and Memory Architecture](#2.2).

**Sources:** [README.md:46-55](), [src/config.rs:78-84]()

---

## System Design Principles

### Zero Configuration
The Python script `INP.py` is self-contained. It requires no `pip install` or external environment variables. It interacts directly with `ida_hexrays`, `ida_funcs`, and `ida_nalt` [README.md:125-135]().

### Intelligent Context
The system generates an `AGENTS.md` file in every export directory. This serves as an "AI Navigation Guide," telling models like Claude or GPT exactly how the directory is structured and where to find symbols, helping them "self-onboard" to the reversed project [README.md:189]().

### Fast Discovery
Functions are classified into `FuncKind` (Decompile, SkipLib, etc.) early in the pipeline [src/func_discover.rs]. The system uses a `MAX_FUNC_SIZE_FOR_DECOMPILE` (16KB) and `MAX_FUNC_INSN_COUNT` (3000) to bail out of expensive decompilation for pathological functions, falling back to disassembly instead [src/config.rs:58-63]().

**Sources:** [README.md:10-11](), [src/config.rs:53-74]()

---

