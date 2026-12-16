<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 4 Analysis Pipeline · fetched 2026-11-16 -->

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/ghidra.py](retrokit/ghidra.py)
- [retrokit/pipeline.py](retrokit/pipeline.py)

</details>



## Purpose and Scope

The analysis pipeline is the core orchestration engine of `retrokit`, responsible for driving headless Ghidra (`analyzeHeadless`) to analyze 32-bit DOS LE/LX and Win32 PE binaries [retrokit/pipeline.py:1-8](). It coordinates import procedures, custom compiler specifications, library matching, function discovery, prototype recovery, and final export steps [retrokit/pipeline.py:1-164]().

This is a parent page providing a high-level architectural overview. Detailed mechanics are delegated to the child pages:
- Ghidra Scripts Reference ([Ghidra Scripts Reference](#4.1))
- Calling Conventions and Prototype Recovery ([Calling Conventions and Prototype Recovery](#4.2))
- Export Artifacts and Re-export Loop ([Export Artifacts and Re-export Loop](#4.3))

---

## LE vs PE Pipeline Architecture

The pipeline bifurcates based on the target binary format:
- **LE/LX (Watcom-based DOS extenders)**: Uses a custom Linear Executable loader and Watcom compiler specifications (`watcom` or `watcomreg`). Functions are discovered from fixup targets, followed by extensive fix-up passes, parameter counting, prototype recovery, and export [retrokit/pipeline.py:3-4]().
- **Win32 PE (MSVC era)**: Uses Ghidra's built-in PE loader and standard auto-analysis. Functions are subsequently discovered at pointer-table targets and via code-scanning after padding (using `tools/find_entries.py`) until no new functions emerge [retrokit/pipeline.py:5-7]().

```mermaid
graph TD
    sub5["Workspace Config"] --> pipe["retrokit/pipeline.py:run()"]
    pipe -->|"Format: LE/LX"| le["LE Pipeline\nLinear Executable Loader + Watcom CSpecs"]
    pipe -->|"Format: PE"| pe["PE Pipeline\nStandard PE Loader + MSVC RTTI / Rich Headers"]
    le --> phases["Analysis Phases\nSignatures -> Entries -> Prototypes -> Export"]
    pe --> phases
    phases --> artifacts["Decomp Artifacts\nfunctions.csv, calls.txt, _decompiled.c"]

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `retrokit/pipeline.py:1-26`, `retrokit/ghidra.py:8-15`

---

## Analysis Phases and Logging

Headless execution runs sequentially through structured phases, logging progress and errors via `retrokit/ghidra.py` [retrokit/ghidra.py:116-122](). The orchestration inspects logs using specific summary regular expressions to track execution success [retrokit/pipeline.py:23-25]().

| Phase | Description | Key Scripts / Modules |
| :--- | :--- | :--- |
| **Import & Setup** | Clears locks, configures project paths, and imports the binary with appropriate loader and compiler specs. | `retrokit/workspace.py`, `retrokit/ghidra.py` |
| **Library Identification** | Scans for known library signatures and injects known library prototypes. | `retrokit/sigs.py`, `retrokit/pipeline.py:library_names` |
| **Function Discovery** | Creates functions at entry points, fixups, or pointer tables. | `CreateFunctionsAtEntries.java`, `retrokit/pipeline.py:_entries_args` |
| **Prototype & Convention** | Applies stack conventions and recovers function prototypes using headers. | `ApplyStackConvention.java`, `RecoverPrototypes.java` |
| **Export** | Dumps CSV summaries, call graphs, strings, fixups, imports, and consolidated C code. | `retrokit/pipeline.py`, `ExportDecomp.java` |

**Sources:** `retrokit/pipeline.py:23-77`, `retrokit/ghidra.py:107-130`

---

## Child Pages

For granular technical details, refer to the following child sections:

- **[4.1] Ghidra Scripts Reference**: Comprehensive guide to Java scripts located in `ghidra_scripts/`, covering function discovery, string marking, prototype recovery, name application, and dumpers.
- **[4.2] Calling Conventions and Prototype Recovery**: Deep dive into `ApplyStackConvention`, `RecoverPrototypes`, Watcom cspecs, calling convention detection, and prototype injection from `knowledge/*.h`.
- **[4.3] Export Artifacts and Re-export Loop**: Detailed breakdown of `decomp/` outputs (`functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `imports.txt`, `_decompiled.c`), name proposals (`names_*.csv`), and the re-export workflow.

---

