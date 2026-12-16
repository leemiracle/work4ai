<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 2 Extraction Pipeline · fetched 2026-11-16 -->

# Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/pe_context_extractor.py](deep_extract/pe_context_extractor.py)

</details>



The Extraction Pipeline is the core orchestration layer responsible for processing a Portable Executable (PE) binary within IDA Pro. Driven primarily by `deep_extract/pe_context_extractor.py`, the pipeline coordinates metadata collection, import and global resolution, function iteration, advanced code analysis modules, and persistence into SQLite databases alongside AI-ready C++ and assembly artifacts.

This is a parent page providing a high-level overview of the pipeline architecture. For deep technical details, refer to the following phase-specific child pages:
- Pipeline Orchestration and Function Extraction: see [Pipeline Orchestration and Function Extraction](#2.1)
- PE Metadata and Imports/Globals: see [PE Metadata and Imports/Globals](#2.2)
- Code Analysis Modules: see [Code Analysis Modules](#2.3)

---

## Architecture and Pipeline Flow

The execution workflow begins when IDA Pro loads a binary and invokes the entry point in `deep_extract/pe_context_extractor.py`. Configuration parameters are encapsulated via `AnalysisConfig` (`deep_extract/config.py`), while timing and progress are tracked using `PipelineTimer` and `ProgressTracker` (`deep_extract/pe_context_extractor.py:78-181`).

```mermaid
graph TD
    sub:Entry["Entry & Initialization"]
    sub:Meta["Metadata & Imports"]
    sub:Func["Function Extraction"]
    sub:Gen["Artifact Generation"]

    EntryNode["pe_context_extractor.py"] --> ConfigNode["AnalysisConfig"]
    ConfigNode --> MetaExtract["PE Metadata & Globals Extraction"]
    MetaExtract --> FuncExtract["extract_all_functions()"]
    FuncExtract --> Analyzers["Code Analysis Modules"]
    Analyzers --> Persistence["SQLite DB & File Outputs"]

    sub:Entry ==> EntryNode
    sub:Meta ==> MetaExtract
    sub:Func ==> FuncExtract
    sub:Gen ==> Persistence

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: High-level data flow and execution stages within the PE context extraction pipeline.*

Sources: `deep_extract/pe_context_extractor.py:1-181`, `deep_extract/config.py`

---

## Pipeline Phase Decomposition

The analysis pipeline processes binaries in structured sequential phases. Each phase targets a distinct domain of the binary, ranging from headers and security features down to interprocedural control flow and function-level metrics.

```mermaid
graph TD
    sub:Phases["Pipeline Phases"]
    
    Phase1["Phase 1: PE Metadata & Environment (#2.2)"] --> Phase2["Phase 2: Imports, IAT & Globals (#2.2)"]
    Phase2 --> Phase3["Phase 3: Function Orchestration & Batching (#2.1)"]
    Phase3 --> Phase4["Phase 4: Code Analysis & Heuristics (#2.3)"]
    Phase4 --> Phase5["Phase 5: SQLite Storage & Code Generation"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Sequential dependency graph mapping pipeline phases to child page references.*

Sources: `deep_extract/pe_context_extractor.py`

---

## Summary of Pipeline Sub-Topics

### Pipeline Orchestration and Function Extraction
The pipeline manages adaptive batching, asynchronous progress reporting, decompilation timeout guards, and robust error handling across all identified functions in the binary. For complete details on `run_analysis_pipeline`, `extract_all_functions`, batching algorithms, and failure handling, see [Pipeline Orchestration and Function Extraction](#2.1).

Sources: `deep_extract/pe_context_extractor.py`

### PE Metadata and Imports/Globals
Initial binary inspection captures PE headers, Rich headers, TLS callbacks, version info, and security mitigations. Simultaneously, Import Address Table (IAT) entries, API-set mappings, and global variable references are resolved. For full implementation details, see [PE Metadata and Imports/Globals](#2.2).

Sources: `deep_extract/pe_context_extractor.py`, `deep_extract/imports_globals_helpers.py`

### Code Analysis Modules
Per-function analyzers examine control flow, cross-references, thunks, dangerous API invocations, loop structures, stack frames, vtables, and string literals. For detailed breakdowns of each analyzer submodule, see [Code Analysis Modules](#2.3).

Sources: `deep_extract/pe_context_extractor.py`, `deep_extract/extractor_core.py`

---

