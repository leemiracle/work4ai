<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 3 Recipe: Parser Subsystem · fetched 2026-11-22 -->

# Recipe: Parser Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe/data/data_specification.md](docs/recipe/data/data_specification.md)
- [docs/recipe/developer_guides/baseclusterparser_interface.md](docs/recipe/developer_guides/baseclusterparser_interface.md)
- [docs/recipe/developer_guides/extending_guide.md](docs/recipe/developer_guides/extending_guide.md)
- [docs/recipe/developer_guides/rule_extending_guide.md](docs/recipe/developer_guides/rule_extending_guide.md)
- [docs/recipe/overview/architecture.md](docs/recipe/overview/architecture.md)
- [docs/recipe/utils/mstx_preprocessing.md](docs/recipe/utils/mstx_preprocessing.md)
- [recipe/parser/memory_parser.py](recipe/parser/memory_parser.py)

</details>



## Purpose and Scope

The Parser Subsystem is the parsing stage of the **RL-Insight** offline analysis pipeline. It covers parsers for Torch Profiler, NVIDIA NVTX, Ascend MSTX, GMM expert-load data, and Ascend memory data. Parser outputs provide structured data for downstream analysis and visualization. [docs/recipe/overview/architecture.md:14-31]()

This parent page outlines the parser registry, the shared `BaseClusterParser` model, and the roles of the five concrete parsers. For implementation details, follow the linked child pages.

Sources: [docs/recipe/overview/architecture.md:14-31]()

## Parser Architecture and Data Flow

Parsers connect profiler-specific input files to the pipeline’s shared data model. `BaseClusterParser` supplies the common execution structure; concrete parsers identify rank- and role-specific inputs and interpret each profiler’s data format. The shared contract describes collecting `DataMap` entries, parsing rank-level events, and reducing results. [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22]()

**Parser Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Raw profiler files"]
        B["Rank-specific profiler data"]
        C["Normalized parser output"]
    end

    subgraph "CodeEntitySpace"
        A1["input_data"] -->|"allocate_prof_data()"| B1["DataMap list"]
        B1 -->|"mapper_func()"| C1["parse_analysis_data()"]
        C1 -->|"returns"| D1["EventRow / GmmRow / MemoryEventRow"]
        D1 -->|"reducer_func()"| E1["DataFrame / events_summary"]
    end

    A -.-> A1
    B -.-> B1
    C -.-> E1
```

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [docs/recipe/developer_guides/baseclusterparser_interface.md:31-48](), [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:32-38]()

**Registry and Parser Implementations**

The parser registry decouples a parser’s name from its implementation class. The five concrete parsers cover different input formats while fitting into the shared parser subsystem. [docs/recipe/overview/architecture.md:23-31](), [recipe/parser/memory_parser.py:27-38]()

```mermaid
graph TD
    subgraph "Registry"
        REG["CLUSTER_PARSER_REGISTRY"]
        DEC["register_cluster_parser"]
        GET["get_cluster_parser_cls()"]
    end

    subgraph "Parser classes"
        BASE["BaseClusterParser"]
        MSTX["MstxClusterParser"]
        TORCH["TorchClusterParser"]
        NVTX["NvtxClusterParser"]
        GMM["GmmParser"]
        MEM["MemoryClusterParser"]
    end

    DEC --> REG
    GET --> REG
    MSTX -->|"extends"| BASE
    TORCH -->|"extends"| BASE
    NVTX -->|"extends"| BASE
    GMM -->|"extends"| BASE
    MEM -->|"extends"| BASE
    MSTX -->|"mstx"| DEC
    TORCH -->|"torch"| DEC
    NVTX -->|"nvtx"| DEC
    GMM -->|"gmm"| DEC
    MEM -->|"memory"| DEC
```

Sources: [recipe/parser/parser.py:28-28](), [recipe/parser/parser.py:219-219](), [recipe/parser/__init__.py:15-19](), [recipe/parser/__init__.py:22-25](), [recipe/parser/memory_parser.py:27-38]()

---

## Core Components and Child Pages

### 3.1. BaseClusterParser and Registry

`BaseClusterParser` provides the common parser workflow: allocate input data into `DataMap` entries, parse rank-specific profiler data, reduce the results, and expose the aggregated output. The registry and its registration and lookup functions let the pipeline select a parser by name. [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [recipe/parser/parser.py:219-219]()

For details, see [BaseClusterParser and Registry](#3.1).

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:9-22](), [recipe/parser/parser.py:219-219]()

### 3.2. MSTX Parser (Ascend NPU)

`MstxClusterParser` handles Ascend profiling data organized under `*_ascend_pt` directories. Its inputs include profiler metadata and `trace_view.json`; the expected layout places the trace under `ASCEND_PROFILER_OUTPUT`. [recipe/parser/mstx_parser.py:28-28](), [recipe/parser/mstx_parser.py:120-127](), [docs/recipe/data/data_specification.md:63-69]()

For details, see [MSTX Parser (Ascend NPU)](#3.2).

Sources: [recipe/parser/mstx_parser.py:28-28](), [recipe/parser/mstx_parser.py:120-127](), [docs/recipe/data/data_specification.md:63-69]()

### 3.3. Torch Profiler Parser

`TorchClusterParser` handles Torch Profiler data, commonly organized as `prof_*.json.gz` files within role directories. The input data specification identifies `distributedInfo` and `traceEvents` as important fields in the parsed JSON. [recipe/parser/torch_parser.py:28-50](), [docs/recipe/data/data_specification.md:15-23]()

For details, see [Torch Profiler Parser](#3.3).

Sources: [recipe/parser/torch_parser.py:28-50](), [docs/recipe/data/data_specification.md:15-23]()

### 3.4. MSTX Preprocessing Utility

The `mstx_preprocessing` utility prepares Ascend profiling data before parsing by invoking `torch_npu.profiler.profiler.analyse` to generate `trace_view.json`. It accepts a profiling-data root directory and skips data for which an `ASCEND_PROFILER_OUTPUT` directory already exists. [docs/recipe/utils/mstx_preprocessing.md:9-15](), [docs/recipe/utils/mstx_preprocessing.md:23-27](), [docs/recipe/utils/mstx_preprocessing.md:47-51]()

For details, see [MSTX Preprocessing Utility](#3.4).

Sources: [docs/recipe/utils/mstx_preprocessing.md:9-15](), [docs/recipe/utils/mstx_preprocessing.md:23-27](), [docs/recipe/utils/mstx_preprocessing.md:47-51]()

### 3.5. NVTX Parser (NVIDIA GPU)

`NvtxClusterParser` handles NVIDIA NVTX trace data stored in JSONL files. The input specification describes `worker_process_*.*.jsonl` files containing NVTX event records, rank metadata, and global timing information. [recipe/parser/nvtx_parser.py:28-60](), [docs/recipe/data/data_specification.md:115-137]()

For details, see [NVTX Parser (NVIDIA GPU)](#3.5).

Sources: [recipe/parser/nvtx_parser.py:28-60](), [docs/recipe/data/data_specification.md:115-137]()

### 3.6. GMM Parser (Expert Load)

`GmmParser` handles GMM expert-load dumps. Its expected input layout includes `step_{integer}`, a role directory, `rank{integer}`, and a `dump_tensor_data` directory containing `group_list.pt` files. [recipe/parser/gmm_parser.py:25-80](), [docs/recipe/data/data_specification.md:228-246]()

For details, see [GMM Parser (Expert Load)](#3.6).

Sources: [recipe/parser/gmm_parser.py:25-80](), [docs/recipe/data/data_specification.md:228-246]()

### 3.7. Memory Parser (Ascend NPU Memory Analysis)

`MemoryClusterParser` is registered as `memory` and parses Ascend memory profiling data. It combines `operator_memory.csv` records with `trace_view.json` data to add call-stack context where available, and uses streaming JSON iteration for large trace files. Its output includes memory-specific fields such as `size_kb`, timing, and cumulative memory metrics. [recipe/parser/memory_parser.py:27-38](), [recipe/parser/memory_parser.py:44-90](), [recipe/parser/memory_parser.py:92-116]()

For details, see [Memory Parser (Ascend NPU Memory Analysis)](#3.7).

Sources: [recipe/parser/memory_parser.py:27-38](), [recipe/parser/memory_parser.py:44-90](), [recipe/parser/memory_parser.py:92-116]()

---

## Data Normalization Summary

Parser outputs use data structures suited to the analysis they support: timeline events, GMM expert-load records, or memory events. The shared parser interface describes `EventRow` records for rank-level event data; `MemoryClusterParser` documents its memory-event output fields. [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:44-90]()

| Output shape | Analysis area | Example fields |
|---|---|---|
| `EventRow` | Timeline events | `name`, `role`, `start_time_ms`, `end_time_ms`, `rank_id` |
| `GmmRow` | GMM expert load | GMM-specific record fields |
| Memory event records | Memory analysis | `name`, `size_kb`, `call_stack`, `total_allocated_mb` |

Sources: [docs/recipe/developer_guides/baseclusterparser_interface.md:59-67](), [recipe/parser/memory_parser.py:44-90]()

---

