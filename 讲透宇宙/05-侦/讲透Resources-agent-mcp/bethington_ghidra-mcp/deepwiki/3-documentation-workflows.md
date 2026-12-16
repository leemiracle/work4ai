<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 3 Documentation Workflows · fetched 2026-11-16 -->

# Documentation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fun-doc/README.md](fun-doc/README.md)
- [fun-doc/conformance_api.py](fun-doc/conformance_api.py)
- [fun-doc/fun_doc.py](fun-doc/fun_doc.py)
- [fun-doc/storage/__init__.py](fun-doc/storage/__init__.py)
- [fun-doc/templates/pipeline.html](fun-doc/templates/pipeline.html)
- [fun-doc/web.py](fun-doc/web.py)
- [ghidra_scripts/BSimBulkQuery.java](ghidra_scripts/BSimBulkQuery.java)
- [ghidra_scripts/BSimIngestProgram.java](ghidra_scripts/BSimIngestProgram.java)
- [ghidra_scripts/BSimQueryAndPropagate.java](ghidra_scripts/BSimQueryAndPropagate.java)
- [ghidra_scripts/BSimTestConnection.java](ghidra_scripts/BSimTestConnection.java)
- [tests/performance/test_conformance_in_scope.py](tests/performance/test_conformance_in_scope.py)
- [tests/performance/test_worker_exit_reason.py](tests/performance/test_worker_exit_reason.py)

</details>



## Purpose and Scope

Documentation Workflows define the systematic approach for analyzing and documenting binary functions in Ghidra using AI-assisted reverse engineering. This page provides an overview of the workflow system architecture, evolution, and execution modes. For detailed step-by-step procedures, see [Function Documentation Process](#3.1). For naming standards and validation rules, see [Naming Conventions and Quality Gates](#3.2). For scoring algorithms and progress tracking, see [Completeness Scoring System](#3.3). For parallel execution details, see [Parallel Processing System](#3.4).

The workflow system transforms undocumented binary functions (with default names like `FUN_6fab0`) into fully documented functions with descriptive names, typed parameters, Hungarian notation variables, comprehensive plate comments, and inline documentation. The system integrates Claude AI through the MCP bridge to apply domain-specific reverse engineering knowledge while maintaining consistency through validation and scoring mechanisms.

**Sources:** [docs/prompts/README.md:9-11](), [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:1-11]()

---

## Workflow Evolution

The documentation workflow has evolved through six major versions, transitioning from simple sequential tasks to complex, parallelized subagent orchestration and modular step-based engines:

```mermaid
timeline
    title Function Documentation Workflow Evolution
    section V1-V2
        2023-Q4 : Basic sequential workflow
               : Mandatory type audit introduced
               : Hungarian notation system defined
    section V3-V4
        2024-Q2 : Prose-based AI optimization
               : Memory model documentation added
               : 60% token reduction via Compact variant
    section V5 Current
        2024-Q4 : V5 Batch Workflow with subagents
               : Critical Ordering: Type -> Rename -> Comment
               : Mandatory storage type audit (undefined4)
               : Thunk/Forwarding stub handling
    section V6 Modular
        2025-Q1 : fun-doc modular engine (fun_doc.py)
               : SQL-backed state persistence (state.db)
               : Web-based Command Center (web.py)
               : Call-graph prioritized auto-doc
```

**Workflow V1/V2 (Structured)**: Established basic naming conventions and the plate comment format. Introduced mandatory undefined type audits requiring examination of both decompiled and disassembly views.

**Workflow V3/V4 (Optimized)**: Reorganized into prose for improved AI comprehension and added memory model documentation. Introduced the Compact variant to reduce token costs while preserving core requirements.

**Workflow V5 (Current Batch)**: The standard for high-concurrency documentation using a coordinator-subagent pattern. It enforces strict ordering constraints: all type and prototype changes must be committed before comments are applied to prevent Ghidra from wiping documentation. It also introduces specialized handling for thunks (forwarding stubs) and "phantom" variables. [docs/prompts/README.md:15-22]()

**Workflow V6 (Modular Engine)**: Implemented in `fun-doc/fun_doc.py`, this version uses a modular step-based approach and supports multiple AI providers (Claude, Codex, Gemini). It replaces legacy `state.json` with a robust SQL backend (`state.db`) supporting SQLite and Postgres. [fun-doc/fun_doc.py:1-68](), [fun-doc/storage/__init__.py:1-29]()

**Sources:** [docs/prompts/README.md:13-22](), [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:5-12](), [fun-doc/fun_doc.py:1-68](), [fun-doc/storage/__init__.py:1-29]()

---

## Workflow Components

### Prompt Files and Modules

The workflow is defined by markdown prompt files and modular step definitions that guide the AI's logic and tool usage:

| File / Module | Purpose | Key Requirement |
|------|---------|-----------------|
| `FUNCTION_DOC_WORKFLOW_V5.md` | Core Documentation Logic | Type audit before renaming [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:7]() |
| `DATA_TYPE_INVESTIGATION_WORKFLOW.md` | Structure Discovery | Cross-reference analysis of all usage [docs/prompts/DATA_TYPE_INVESTIGATION_WORKFLOW.md:7-9]() |
| `PLATE_COMMENT_FORMAT_GUIDE.md` | Structured Headers | Plain text only (no borders) [docs/prompts/PLATE_COMMENT_FORMAT_GUIDE.md:53-58]() |
| `fun-doc/fun_doc.py` | Modular Engine | ROI-ranked work queue (fixable points × xref impact) [fun-doc/fun_doc.py:4-7]() |

**Sources:** [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:7](), [docs/prompts/DATA_TYPE_INVESTIGATION_WORKFLOW.md:7-9](), [fun-doc/fun_doc.py:4-7]()

### Processing Infrastructure

The system bridges high-level natural language reasoning with Ghidra's code entity space through a multi-tier script architecture.

```mermaid
graph TB
    subgraph "Natural Language Reasoning (LLM Space)"
        V5["FUNCTION_DOC_WORKFLOW_V5.md<br/>Worker Logic"]
        DT["DATA_TYPE_INVESTIGATION_WORKFLOW.md<br/>Structure Analysis"]
    end
    
    subgraph "Execution & Coordination (Python/Shell Space)"
        FunDoc["fun_doc.py<br/>Modular Doc Engine"]
        WebDash["web.py<br/>Command Center Dashboard"]
        WorkerMgr["WorkerManager<br/>Thread/Stall Management"]
        Bridge["bridge_mcp_ghidra.py<br/>MCP Tool Provider"]
    end
    
    subgraph "Ghidra Entity Space (Java/API)"
        Plugin["GhidraMCPPlugin.java<br/>REST Endpoint Host"]
        FS["com.xebyte.core.FunctionService<br/>rename_function_by_address"]
        AS["com.xebyte.core.AnalysisService<br/>analyze_function_complete"]
        DTS["com.xebyte.core.DataTypeService<br/>apply_data_type"]
    end
    
    WebDash -->|Manages| WorkerMgr
    WorkerMgr -->|Spawns| FunDoc
    FunDoc -->|Calls Tools| Bridge
    V5 -->|Informs| FunDoc
    Bridge -->|HTTP POST| Plugin
    Plugin -->|Invokes| FS
    Plugin -->|Invokes| AS
    Plugin -->|Invokes| DTS
```

**Sources:** [fun-doc/fun_doc.py:1-68](), [fun-doc/web.py:130-155](), [fun-doc/storage/repository.py:1-20]()

---

## Execution Modes

### Single Function Workflow (V5)

This mode targets a single function at the cursor or a specific address. It follows a strict sequence:
1. **Initialize & Classify**: Parallel call to `get_current_selection` and `analyze_for_documentation`. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:27-29]()
2. **Signature Definition**: Set function name (PascalCase) and prototype. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:45-51]()
3. **Type Audit**: Resolve `undefined` storage types via `get_function_variables`. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:57-60]()
4. **Variable Renaming**: Batch rename locals using Hungarian notation. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:63-65]()
5. **Documentation**: Apply plate and inline comments via `batch_set_comments`. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:8-10]()
6. **Verification**: Final score check with `analyze_function_completeness`. [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:11]()

**Sources:** [docs/prompts/FUNCTION_DOC_WORKFLOW_V5.md:5-11]()

### Data Type Investigation

A specialized workflow for identifying complex data structures by analyzing parameter usage across the entire binary. It uses `search_functions_by_name` and `get_function_variables` to map field offsets and infer structure layouts. [docs/prompts/DATA_TYPE_INVESTIGATION_WORKFLOW.md:34-48]()

**Sources:** [docs/prompts/DATA_TYPE_INVESTIGATION_WORKFLOW.md:34-48]()

### Parallel Batch Processing (fun-doc)

The `fun-doc` system uses a `WorkerManager` coordinator to manage concurrent documentation worker threads (up to 12).

```mermaid
graph LR
    Dash["Web Dashboard<br/>web.py"] --> WM["WorkerManager"]
    WM --> W1["Worker 1 (Document)"]
    WM --> W2["Worker 2 (Globals)"]
    WM --> W3["Worker 3 (Prove)"]
    
    W1 -->|Read/Write| SQL["SQL State (state.db)"]
    W1 -->|Tool Calls| Ghidra["Ghidra MCP Server"]
    
    SQL -->|ROI Metrics| Dash
```

**Target Selection**: Functions are selected based on ROI (fixable points × xref impact). Workers can operate in different lanes: `Document`, `Globals`, `Prove`, or `Triage`. [fun-doc/fun_doc.py:4-7](), [fun-doc/web.py:130-155]()

**Sources:** [fun-doc/fun_doc.py:1-68](), [fun-doc/web.py:130-155]()

---

## Integration and Tooling

### Batch Performance Optimization
The workflow leverages high-performance batch endpoints to reduce API overhead. Instead of individual calls, the AI is prompted to use:
- `batch_rename_variables`
- `batch_set_comments`
- `batch_set_variable_types`

### BSim Integration
The system includes scripts for cross-binary documentation propagation using Ghidra's BSim:
- `BSimIngestProgram.java`: Generates signatures and ingests a binary into BSim. [ghidra_scripts/BSimIngestProgram.java:1-12]()
- `BSimBulkQuery.java`: Queries undocumented functions against the BSim database to find matches in other binaries. [ghidra_scripts/BSimBulkQuery.java:1-9]()

**Sources:** [ghidra_scripts/BSimIngestProgram.java:1-12](), [ghidra_scripts/BSimBulkQuery.java:1-9]()

---

