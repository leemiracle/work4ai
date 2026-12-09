<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 8 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/ops/mapper/video_split_by_duration_mapper.py](data_juicer/ops/mapper/video_split_by_duration_mapper.py)
- [data_juicer/ops/mapper/video_split_by_key_frame_mapper.py](data_juicer/ops/mapper/video_split_by_key_frame_mapper.py)
- [data_juicer/ops/mapper/video_split_by_scene_mapper.py](data_juicer/ops/mapper/video_split_by_scene_mapper.py)
- [data_juicer/tools/DJ_mcp_granular_ops.py](data_juicer/tools/DJ_mcp_granular_ops.py)
- [data_juicer/tools/DJ_mcp_recipe_flow.py](data_juicer/tools/DJ_mcp_recipe_flow.py)
- [data_juicer/tools/mcp_server.py](data_juicer/tools/mcp_server.py)
- [data_juicer/tools/mcp_tool.py](data_juicer/tools/mcp_tool.py)
- [data_juicer/tools/op_search.py](data_juicer/tools/op_search.py)
- [data_juicer/utils/video_utils.py](data_juicer/utils/video_utils.py)
- [docs/DJ_service.md](docs/DJ_service.md)
- [docs/DJ_service_ZH.md](docs/DJ_service_ZH.md)
- [tests/ops/mapper/test_video_split_by_duration_mapper.py](tests/ops/mapper/test_video_split_by_duration_mapper.py)
- [tests/ops/mapper/test_video_split_by_key_frame_mapper.py](tests/ops/mapper/test_video_split_by_key_frame_mapper.py)
- [tests/tools/test_DJ_mcp_recipe_flow.py](tests/tools/test_DJ_mcp_recipe_flow.py)
- [tests/tools/test_mcp_server.py](tests/tools/test_mcp_server.py)
- [tests/tools/test_mcp_tool.py](tests/tools/test_mcp_tool.py)
- [tests/utils/test_video_utils.py](tests/utils/test_video_utils.py)

</details>



## Purpose and Scope

This document covers specialized features and advanced use cases in Data-Juicer that extend beyond standard data processing workflows. These capabilities include multimodal video processing, resumable pipelines, observability tools, and experimental frameworks. The major advanced topics are:

1.  **Video Processing Operators** — Multimodal video handling with multiple backends and splitting strategies ([Video Processing Operators](#8.1)).
2.  **Checkpointing, Resume, and Job Management** — Save and resume processing pipelines with recovery mechanisms and deterministic partitioning ([Checkpointing, Resume, and Job Management](#8.2)).
3.  **Tracing and Monitoring** — Track sample-level transformations and resource utilization ([Tracing and Monitoring](#8.3)).
4.  **Sandbox Laboratory** — Data-model co-development experimentation framework ([Sandbox Laboratory and Evaluation Tools](#8.4)).
5.  **Prompt-to-Prompt Pipeline** — Text-to-image generation using Stable Diffusion XL ([Prompt-to-Prompt Pipeline](#8.5)).
6.  **MCP Server and API Service** — Model Context Protocol integration and REST API for remote operator execution ([MCP Server and API Service](#8.6)).
7.  **Agent Quality Analysis** — Specialized pipeline for analyzing LLM agent interaction traces ([Agent Quality Analysis](#8.7)).
8.  **Human Annotation Operators** — Framework for human preference annotation and tooling ([Human Annotation Operators](#8.8)).

For basic pipeline configuration, see [Configuration System](#3.3). For operator development, see [Developing Custom Operators](#4.4). For distributed execution, see [Distributed Processing with Ray](#7).

---

## Overview Architecture

The advanced topics integrate with the core processing pipeline through specialized operators, configuration parameters, and runtime components. The following diagram shows the high-level organization:

**Advanced Topics System Architecture**

```mermaid
graph TB
    subgraph "Video Processing System"
        VideoReaders["VideoReader Backends<br/>AVReader, FFmpegReader, DecordReader"]
        VideoSplitters["Video Split Operators<br/>by_key_frame, by_scene, by_duration"]
        VideoUtils["video_utils.py<br/>create_video_reader()"]
    end
    
    subgraph "Checkpoint System"
        CkptConfig["use_checkpoint=True"]
        CkptMgr["CheckpointManager<br/>[ckpt_utils.py]"]
        CkptMethods["load_ckpt()<br/>save_ckpt()<br/>check_ckpt()"]
    end
    
    subgraph "Tracing System"
        TraceConfig["open_tracer=True<br/>op_list_to_trace<br/>trace_num"]
        TraceWrappers["wrap_mapper_with_tracer()<br/>wrap_filter_with_tracer()"]
        TraceOutput["Sample comparisons<br/>before/after states"]
    end
    
    subgraph "Service & Integration"
        MCPServer["DJ_mcp_recipe_flow.py<br/>Model Context Protocol"]
        ApiService["service.py<br/>FastAPI Service"]
        AgentOps["agent_dialog_normalize_mapper<br/>agent_bad_case_signal_mapper"]
        HumanOps["annotation_mapper<br/>human_preference_mapper"]
    end
    
    subgraph "Core Execution"
        Config["init_configs()"]
        Executor["Executor.run()"]
        Dataset["NestedDataset"]
    end
    
    VideoUtils --> VideoReaders
    VideoReaders --> VideoSplitters
    VideoSplitters --> Dataset
    
    CkptConfig --> CkptMgr
    CkptMgr --> CkptMethods
    CkptMethods --> Dataset
    
    TraceConfig --> TraceWrappers
    TraceWrappers --> TraceOutput
    
    MCPServer --> Executor
    ApiService --> Config
    AgentOps --> Dataset
    HumanOps --> Dataset
    
    Config --> CkptConfig
    Config --> TraceConfig
    
    Dataset --> Executor
```

**Sources:** [data_juicer/config/config.py:409-488](), [data_juicer/utils/ckpt_utils.py:7-145](), [data_juicer/utils/video_utils.py:67-157](), [data_juicer/ops/base_op.py:100-230](), [data_juicer/tools/DJ_mcp_recipe_flow.py:21-94]()

---

## Video Processing Operators

Data-Juicer provides comprehensive video processing capabilities through a unified `VideoReader` abstraction and specialized splitting operators. For details, see [Video Processing Operators](#8.1).

### VideoReader Backend Architecture

The `VideoReader` abstract base class defines a common interface for video processing across multiple backends including `AVReader`, `FFmpegReader`, and `DecordReader` [data_juicer/utils/video_utils.py:71-75](). The `create_video_reader` utility function [data_juicer/utils/video_utils.py:1090-1100]() dynamically selects the appropriate backend based on configuration.

**Backend Comparison Table:**

| Backend | Library | Pros | Best For |
|---------|---------|------|----------|
| `AVReader` | PyAV | Fast, precise seeking, Python-native | General-purpose processing |
| `FFmpegReader` | FFmpeg CLI | Universal compatibility | System integration |
| `DecordReader` | Decord | GPU acceleration | Deep learning preprocessing |

### Video Splitting Strategies

Data-Juicer offers several operators to split videos based on different criteria:
- `VideoSplitByKeyFrameMapper`: Splits videos at keyframe boundaries [data_juicer/ops/mapper/video_split_by_key_frame_mapper.py:29-39]().
- `VideoSplitBySceneMapper`: Splits videos based on detected scene changes using algorithms like `ContentDetector`, `ThresholdDetector`, or `AdaptiveDetector` [data_juicer/ops/mapper/video_split_by_scene_mapper.py:33-40]().
- `VideoSplitByDurationMapper`: Splits videos into fixed-duration segments, with options for overlap and minimum last segment duration [data_juicer/ops/mapper/video_split_by_duration_mapper.py:30-45]().

These operators can save split videos as paths or bytes, and can either replace the original sample or keep it alongside the new segments [data_juicer/ops/mapper/video_split_by_key_frame_mapper.py:50-51]().

**Sources:** [data_juicer/utils/video_utils.py:159-340](), [data_juicer/utils/video_utils.py:342-537](), [data_juicer/utils/video_utils.py:539-718](), [data_juicer/ops/mapper/video_split_by_key_frame_mapper.py:29-39](), [data_juicer/ops/mapper/video_split_by_scene_mapper.py:33-40](), [data_juicer/ops/mapper/video_split_by_duration_mapper.py:30-45](), [data_juicer/ops/mapper/video_split_by_key_frame_mapper.py:50-51](), [data_juicer/utils/video_utils.py:1090-1100]()

---

## Checkpointing, Resume, and Job Management

The checkpointing system enables resumable processing pipelines by saving dataset state after each operator. The `CheckpointManager` class implements this functionality [data_juicer/utils/ckpt_utils.py:7-145]().

**Job Management Features:**
- **Isolation**: Work directory isolation via `job_id`.
- **Fault Tolerance**: `PartitionedRayExecutor` provides deterministic partitioning for reliable recovery [README.md:126-132]().
- **Snapshots**: Utility for taking processing snapshots to audit pipeline state.

For details, see [Checkpointing, Resume, and Job Management](#8.2).

---

## Tracing and Monitoring

The tracing system wraps operator `process` methods to capture before/after states at the sample level [data_juicer/ops/base_op.py:100-230]().

**Observability Components:**
- **Tracer**: Monitors sample-level changes and generates comparison reports [data_juicer/config/config.py:430-468]().
- **Monitor**: Tracks resource utilization (CPU, GPU, Memory) per operator.
- **Adapter**: Implements adaptive batch sizing to optimize performance based on system load.

For details, see [Tracing and Monitoring](#8.3).

**Sources:** [data_juicer/ops/base_op.py:100-172](), [data_juicer/ops/base_op.py:174-230]()

---

## Sandbox Laboratory

The Sandbox Laboratory provides a framework for data-model co-development through iterative refinement pipelines. It connects data processing with model training and evaluation using a hook-based architecture. For details, see [Sandbox Laboratory and Evaluation Tools](#8.4).

**Sources:** [data_juicer/config/config.py:148-149]()

---

## Prompt-to-Prompt Pipeline

The `Prompt2Prompt` pipeline supports advanced text-to-image generation workflows, specifically utilizing Stable Diffusion XL to process and refine image datasets based on prompt modifications. For details, see [Prompt-to-Prompt Pipeline](#8.5).

---

## MCP Server and API Service

Data-Juicer can be deployed as a service to integrate with LLM workflows and external systems.

### Model Context Protocol (MCP) Server
The MCP server exposes Data-Juicer operators as tools for LLMs. It supports two modes:
- **Recipe-Flow**: High-level tools for searching OPs and running full recipes [data_juicer/tools/DJ_mcp_recipe_flow.py:97-151](). This mode provides tools like `search_ops`, `get_global_config_schema`, `get_dataset_load_strategies`, `run_data_recipe`, and `analyze_dataset` [data_juicer/tools/DJ_mcp_recipe_flow.py:100-151]().
- **Granular-Operators**: Exposes individual operators as discrete tools [data_juicer/tools/DJ_mcp_granular_ops.py:41-121](). The available operators can be controlled via the `DJ_OPS_LIST_PATH` environment variable [data_juicer/tools/DJ_mcp_granular_ops.py:134-139]().

### REST API Service
The `service.py` module provides a FastAPI-based interface for remote operator execution, supporting both function calls (GET) and class-based operator instantiation (POST) [docs/DJ_service.md:13-30](). Parameters can be passed as query parameters, with special handling for lists, dictionaries (using `json.dumps` and `<json_dumps>` prefix), and the `cfg` and `dataset` parameters [docs/DJ_service.md:20-26]().

For details, see [MCP Server and API Service](#8.6).

**Sources:** [data_juicer/tools/DJ_mcp_recipe_flow.py:1-160](), [data_juicer/tools/DJ_mcp_granular_ops.py:1-160](), [docs/DJ_service.md:1-100](), [data_juicer/tools/DJ_mcp_recipe_flow.py:100-151](), [data_juicer/tools/DJ_mcp_granular_ops.py:134-139](), [docs/DJ_service.md:20-26]()

---

## Agent Quality Analysis

This specialized pipeline is designed for analyzing LLM agent interaction logs. It utilizes specialized operators to normalize dialogs, detect bad cases, and generate insights.

**Specialized Agent Operators:**
- `agent_dialog_normalize_mapper`: Standardizes agent interaction formats.
- `agent_bad_case_signal_mapper`: Identifies failures in agent traces [README.md:112-113]().
- `agent_insight_llm_mapper`: Uses LLMs to generate qualitative insights from agent logs.

For details, see [Agent Quality Analysis](#8.7).

**Sources:** [README.md:109-114](), [README_ZH.md:107-114]()

---

## Human Annotation Operators

Data-Juicer provides a framework for integrating human annotation into data processing pipelines. This includes an annotation mapper framework, similar to Label Studio, for human preference annotation, and `humanops` tooling. These operators facilitate the collection and integration of human feedback to improve dataset quality.

For details, see [Human Annotation Operators](#8.8).

---

## Advanced Feature Interactions

**Feature Compatibility and System Names**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Process my video dataset and<br/>show me what changed'"]
    end

    subgraph "Code Entity Space"
        Config["init_configs()<br/>[config.py]"]
        Tracer["Tracer.trace_mapper()<br/>[tracer.py]"]
        VideoOp["VideoSplitByKeyFrameMapper<br/>[video_split_by_key_frame_mapper.py]"]
        Ckpt["CheckpointManager.save_ckpt()<br/>[ckpt_utils.py]"]
    end

    UserReq --> Config
    Config --> Tracer
    Config --> VideoOp
    VideoOp --> Tracer
    Tracer --> Ckpt
```

**Sources:** [data_juicer/config/config.py:409-522](), [data_juicer/ops/base_op.py:100-230](), [data_juicer/utils/ckpt_utils.py:7-145]()

---

