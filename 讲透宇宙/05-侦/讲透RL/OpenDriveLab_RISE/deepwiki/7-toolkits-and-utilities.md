<!-- source: DeepWiki mcp.deepwiki.com · repo OpenDriveLab/RISE · page 7 Toolkits and Utilities · fetched 2026-11-13 -->

# Toolkits and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py](policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py)
- [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py](policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py)
- [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py](policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py)

</details>



This section provides an overview of the supporting toolsets within the RISE framework. These utilities bridge the gap between different model formats, optimize resource allocation across distributed clusters, and manage the complex weight transformations required for large-scale RL training.

## Checkpoint Conversion Pipeline

The RISE framework utilizes a multi-stage checkpoint conversion system to ensure compatibility between standard HuggingFace (HF) models and the highly optimized Megatron-LM (MG) formats used during online training. At the core of this pipeline is an intermediate representation referred to as the `middle_file`.

*   **HF to Middle File**: Converts standard transformers into a format using Megatron-style naming and fused weights (e.g., fused QKV, fused GLU gates) [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-19]().
*   **MG to Middle File**: De-shards Megatron checkpoints from specific Tensor Parallel (TP) and Pipeline Parallel (PP) configurations into the unified `middle_file` format [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-19]().
*   **Middle File to MG/HF**: Allows for re-sharding weights into new distributed topologies or exporting trained models back to the HuggingFace ecosystem [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:15-19]().

For details, see [Checkpoint Conversion Pipeline](#7.1).

### Checkpoint Data Flow
The following diagram illustrates how the `middle_file` acts as a hub for weight transformations.

**Diagram: Checkpoint Format Transformation Hub**
```mermaid
graph LR
    subgraph "External Space"
        HF["HuggingFace Checkpoint"]
    end

    subgraph "Intermediate Space"
        MF["middle_file (.safetensors)"]
    end

    subgraph "Distributed Training Space"
        MG["Megatron-LM Checkpoint"]
        TP["Tensor Parallel Shards"]
        PP["Pipeline Parallel Shards"]
    end

    HF -- "convert_hf_to_middle_file" --> MF
    MG -- "convert_mg_to_middle_file" --> MF
    MF -- "convert_middle_file_to_mg" --> MG
    MF -- "convert_middle_file_to_hf" --> HF
    
    MG --> TP
    MG --> PP
```
Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:15-30](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_mg_to_middle_file.py:15-35](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:15-34]()

## Auto-Placement and Resource Scheduling

To maximize GPU utilization, RISE includes an auto-placement toolkit that determines the optimal allocation of hardware resources among Actor, Rollout, and Inference components. The `ResourcePlanner` evaluates the available GPU pool and generates valid `AllocationStates` based on model parallelism constraints [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:129-155]().

The scheduler manages these resources through:
*   **Space-Division Multiplexing**: Allocating distinct GPU sets to different workers.
*   **Dynamic DP Scaling**: Determining valid Data Parallel (DP) sizes based on batch size and group size constraints to ensure mathematical correctness during RL updates [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:26-50]().

For details, see [Auto-Placement and Resource Scheduling](#7.2).

### Resource Allocation Logic
This diagram maps the resource planning classes to their functional roles in GPU management.

**Diagram: Resource Allocation Entity Mapping**
```mermaid
graph TD
    subgraph "Logic Layer"
        RP["ResourcePlanner"]
        AS["AllocationStates"]
    end

    subgraph "Physical Mapping"
        CPS["ComponentParallelState"]
    end

    RP -- "generates" --> AS
    AS -- "contains" --> CPS
    
    CPS -- "manages" --> TP_SIZE["tensor_model_parallel_size"]
    CPS -- "manages" --> PP_SIZE["pipeline_model_parallel_size"]
    CPS -- "calculates" --> DP_SIZE["data_parallel_size"]
```
Sources: [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:21-30](), [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:99-110](), [policy_and_value/policy_online/toolkits/auto_placement/resource_allocator.py:129-140]()

## Weight Resharding and Distributed Utilities

Beyond format conversion, RISE provides runtime utilities for weight resharding and distributed data management. The `MegatronCoreWeightReshard` system allows the framework to dynamically adjust the parallelism of a model—for instance, moving from a high-parallelism training configuration (Actor) to a lower-latency inference configuration (Rollout).

Key utilities include:
*   **Parallelism Handling**: Logic for splitting and merging tensors across TP, PP, and Expert Parallel (EP) ranks [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:119-149]().
*   **Precision Management**: Utilities for FP8 precision handling and conversion during the resharding process [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_hf.py:96-106]().
*   **Heterogeneous Scheduling**: Support for complex pipeline schedules like `1f1b`, `vpp`, and `dualpipev` during weight distribution [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:55-107]().

For details, see [Weight Resharding and Distributed Utilities](#7.3).

### Utility Summary Table

| Utility Category | Primary Classes/Files | Purpose |
| :--- | :--- | :--- |
| **Ckpt Conversion** | `STLoaderLazy`, `CKPTSaver` | Lazy loading and structured saving of large checkpoints. |
| **Tensor Ops** | `SplitQKV`, `MergeGlu`, `SplitTpTpe` | Mathematical transformations for model fusion/defusion. |
| **Scheduling** | `ComponentManager`, `DynamicSchedulerState` | Tracking GPU availability and component health. |
| **Precision** | `fp8_utils.py` | Managing scaling factors and casts for FP8 training. |

Sources: [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_middle_file_to_mg.py:32-34](), [policy_and_value/policy_online/toolkits/ckpt_convertor/convert_hf_to_middle_file.py:28-30](), [policy_and_value/policy_online/rlinf/scheduler/dynamic_scheduler/utils.py:102-125]()

---

