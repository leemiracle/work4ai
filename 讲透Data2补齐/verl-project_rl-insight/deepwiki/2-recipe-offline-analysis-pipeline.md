<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/rl-insight · page 2 Recipe: Offline Analysis Pipeline · fetched 2026-11-22 -->

# Recipe: Offline Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipe/__init__.py](recipe/__init__.py)
- [recipe/config/config.py](recipe/config/config.py)
- [recipe/config/config_loader.py](recipe/config/config_loader.py)
- [recipe/config/memory.yaml](recipe/config/memory.yaml)
- [recipe/pipeline/offline_insight_pipeline.py](recipe/pipeline/offline_insight_pipeline.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the offline analysis pipeline located in `recipe/`. The pipeline is responsible for ingesting raw profiler outputs—such as Torch Profiler traces, NVIDIA NVTX streams, Ascend MSTX logs, GMM expert-routing tensors, and Ascend memory CSVs—and transforming them into rich HTML and PNG visualizations [recipe/pipeline/offline_insight_pipeline.py:22-57](). 

The architecture decouples configuration loading via OmegaConf from data verification, parsing, and visualization stages [recipe/config/config_loader.py:121-165](). Deep technical details regarding the pipeline execution, configuration dataclasses, and data schemas are deferred to child pages [recipe/pipeline/offline_insight_pipeline.py:22-57]().

Sources: [recipe/pipeline/offline_insight_pipeline.py:22-57](), [recipe/config/config_loader.py:121-165]()

---

## High-Level Data Flow

The core orchestration logic resides in `OfflineInsightPipeline` (`recipe/pipeline/offline_insight_pipeline.py`), which executes a strict three-stage lifecycle:

1. **Input Validation & Parsing:** `DataChecker` validates the raw input directory against the parser's expected input specification, followed by `parser.run()` which processes the raw files into structured intermediate records [recipe/pipeline/offline_insight_pipeline.py:51-53]().
2. **Intermediate Data Validation:** A second `DataChecker` pass verifies that the parser's output conforms to the schema expected by the visualizer [recipe/pipeline/offline_insight_pipeline.py:55]().
3. **Visualization:** The visualizer consumes the validated records and renders the final HTML or PNG artifact into the output directory [recipe/pipeline/offline_insight_pipeline.py:57]().

### Diagram: OfflineInsightPipeline Stage Flow

```mermaid
graph TD
    subgraph "PipelineExecution [recipe/pipeline/offline_insight_pipeline.py]"
        OIP_init["OfflineInsightPipeline.__init__"]
        OIP_run["OfflineInsightPipeline.run"]
        OIP_run --> DC_input["DataChecker.run input path"]
        DC_input --> parser_run["parser.run(config.input.path)"]
        parser_run --> DC_output["DataChecker.run visualizer.input_type"]
        DC_output --> visualizer_run["visualizer.run(output_data)"]
    end

    subgraph "ParserSubsystem [recipe/parser/]"
        get_parser_cls["get_cluster_parser_cls"]
        BaseParser["BaseClusterParser"]
        get_parser_cls -.-> BaseParser
    end

    subgraph "VisualizerSubsystem [recipe/visualizer/]"
        get_visualizer_cls["get_cluster_visualizer_cls"]
        BaseVisualizer["BaseVisualizer"]
        get_visualizer_cls -.-> BaseVisualizer
    end

    subgraph "DataValidation [recipe/data/]"
        DataChecker_Class["DataChecker"]
    end

    OIP_init --> get_parser_cls
    OIP_init --> get_visualizer_cls
    DC_input -.-> DataChecker_Class
    DC_output -.-> DataChecker_Class
```

Sources: [recipe/pipeline/offline_insight_pipeline.py:17-57]()

---

## Core Components

The pipeline architecture relies on three primary pluggable subsystems managed through registry patterns:

1. **Parser Subsystem (`recipe/parser/`):** Converts cluster profiling artifacts into normalized tabular representations (`DataMap`, `EventRow`, etc.). Selected dynamically via `get_cluster_parser_cls` [recipe/pipeline/offline_insight_pipeline.py:31-34]().
2. **Data Validation Layer (`recipe/data/`):** Enforces data contracts and schema validity across parser inputs and visualizer payloads using `DataChecker` and rule evaluation classes [recipe/pipeline/offline_insight_pipeline.py:17]().
3. **Visualizer Subsystem (`recipe/visualizer/`):** Translates parsed intermediate data into interactive HTML dashboards or static publication-grade PNG charts using Plotly or Matplotlib [recipe/pipeline/offline_insight_pipeline.py:32-38]().

Sources: [recipe/pipeline/offline_insight_pipeline.py:17-57](), [recipe/config/config.py:44-78]()

---

## Parser Selection Precedence

During initialization, `OfflineInsightPipeline` inspects the configuration hierarchies in a specific order to resolve the appropriate parser and visualizer classes [recipe/pipeline/offline_insight_pipeline.py:26-44](). The first non-null configuration section determines the active execution profile.

| Order | Config Section Checked | Parser Lookup Key | Visualizer Lookup Key |
|---|---|---|---|
| 1 | `config.timeline.parser.type` | `get_cluster_parser_cls` | `config.timeline.visualizer.type` |
| 2 | `config.memory.parser.type` | `get_cluster_parser_cls` | `config.memory.visualizer.type` |
| 3 | `config.heatmap.parser.type` | `get_cluster_parser_cls` | `config.heatmap.visualizer.type` |
| else | none configured | raises `ValueError` | n/a |

Sources: [recipe/pipeline/offline_insight_pipeline.py:26-44]()

---

## Configuration and Preset System

The pipeline is entirely parameterized using OmegaConf structured configurations defined in `recipe/config/config.py` and loaded via `ConfigLoader` (`recipe/config/config_loader.py`) [recipe/config/config_loader.py:121-165](). The system merges default dataclasses (`AppConfig`), preset YAML configurations (`timeline`, `heatmap`, `memory`), user configuration files, and command-line overrides sequentially [recipe/config/config_loader.py:125-145]().

### Diagram: Config Loading Order

```mermaid
graph LR
    subgraph "ConfigDefinitions [recipe/config/config.py]"
        AppConfig_struct["OmegaConf.structured(AppConfig)"]
    end

    subgraph "PresetConfigs [recipe/config/]"
        Timeline_yaml["timeline.yaml"]
        Heatmap_yaml["heatmap.yaml"]
        Memory_yaml["memory.yaml"]
    end

    subgraph "ConfigLoader [recipe/config/config_loader.py]"
        Merge_preset["ConfigLoader._merge_preset"]
        Merge_yaml["ConfigLoader._merge_yaml"]
        Merge_cli["OmegaConf.from_cli + OmegaConf.merge"]
        Resolve["OmegaConf.resolve"]
    end

    AppConfig_struct --> Merge_preset
    Timeline_yaml --> Merge_preset
    Heatmap_yaml --> Merge_preset
    Memory_yaml --> Merge_preset
    Merge_preset --> Merge_yaml
    Merge_yaml --> Merge_cli
    Merge_cli --> Resolve
    Resolve --> OIP["OfflineInsightPipeline(config)"]
```

Sources: [recipe/config/config_loader.py:121-165](), [recipe/config/config.py:113-129](), [recipe/config/memory.yaml:12-18]()

### Key Configuration Parameters

| Key | Type | Default | Defined in |
|---|---|---|---|
| `input.path` | `str` (required) | `MISSING` | [recipe/config/config.py:21-26]() |
| `input.rank_list` | `str` | `"all"` | [recipe/config/config.py:21-26]() |
| `output.path` | `str` | `"output"` | [recipe/config/config.py:29-33]() |
| `timeline.visualizer.type` | `str` | `"html"` | [recipe/config/config.py:43-49]() |
| `heatmap.visualizer.type` | `str` | `"gmm_heatmap"` | [recipe/config/config.py:71-78]() |
| `memory.visualizer.type` | `str` | `"memory_html"` | [recipe/config/config.py:98-102]() |
| `pipeline.type` | `str` | `"OfflineInsightPipeline"` | [recipe/config/config.py:113-117]() |

Sources: [recipe/config/config.py:21-117]()

---

## Child Pages

- **[OfflineInsightPipeline and Configuration](#2.1)**: Deep dive into `recipe/pipeline/offline_insight_pipeline.py`, command-line entry points in `recipe/main.py`, config data classes, and preset YAML implementations.
- **[Data Schemas, Type System, and Validation](#2.2)**: Detailed documentation of structured data types in `recipe/utils/schema.py` and validation rules in `recipe/data/`.

Sources: [recipe/pipeline/offline_insight_pipeline.py:22-57](), [recipe/config/config_loader.py:121-165]()

---

