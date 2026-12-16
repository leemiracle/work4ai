<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Megatron Parallelism Strategies · fetched 2026-11-19 -->

# Megatron Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_fsdp_checkpoint.py](swift/megatron/utils/megatron_fsdp_checkpoint.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/model/npu_patch/megatron_checkpoint.py](swift/model/npu_patch/megatron_checkpoint.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)

</details>



This page documents the parallelism dimensions, memory optimization mechanisms, distributed backends, and checkpoint management strategies integrated within the Megatron-SWIFT framework. It covers Tensor Parallelism (TP), Pipeline Parallelism (PP), Sequence Parallelism (SP), Context Parallelism (CP), Data Parallelism (DP), Expert Parallelism (EP), Expert Tensor Parallelism (ETP), Virtual Pipeline Parallelism (VPP), distributed optimizer (ZeRO-1), Megatron-FSDP, and asynchronous checkpointing workflows.

Sources: [swift/megatron/trainers/base.py:1-46](), [swift/megatron/utils/megatron_lm_utils.py:1-47]()

---

## Overview of Parallelism Dimensions

Megatron-SWIFT leverages `megatron-core` and `mcore-bridge` to orchestrate multi-dimensional parallelism [requirements/megatron.txt:1-2](). These dimensions can be combined to distribute massive language and multimodal models across multiple nodes and GPUs.

Title: ParallelismDimensionsAndMemoryOptimizations
```mermaid
graph TD
    subgraph "ParallelismDimensions"
        TP["TensorParallel_TP<br/>tensor_model_parallel_size"]
        PP["PipelineParallel_PP<br/>pipeline_model_parallel_size"]
        CP["ContextParallel_CP<br/>context_parallel_size"]
        DP["DataParallel_DP<br/>world_size_div_TP_PP_CP"]
        EP["ExpertParallel_EP<br/>expert_model_parallel_size"]
        ETP["ExpertTensorParallel_ETP<br/>expert_tensor_parallel_size"]
    end

    subgraph "MemoryOptimizations"
        SP["SequenceParallel_SP<br/>sequence_parallel:bool"]
        ZeRO1["DistributedOptimizer_ZeRO1<br/>use_distributed_optimizer:bool"]
        VPP["VirtualPipeline_VPP<br/>virtual_pipeline_model_parallel_size"]
        PAO["PrecisionAwareOptimizer<br/>use_precision_aware_optimizer:bool"]
    end

    TP --- SP
    PP --- VPP
    DP --- ZeRO1
    EP --- ETP
    ZeRO1 --- PAO
    
    DataIn["InputData"] --> DP
    ModelWeights["ModelWeights"] --> TP
    ModelWeights --> PP
    ModelWeights --> EP
    LongSeq["LongSequences"] --> CP
```

**Global Batch Size and World Size Calculation:**
The global batch size is calculated as:
`global_batch_size = micro_batch_size * data_parallel_size * gradient_accumulation_steps` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:20]().
Here, the Data Parallelism size is derived from the total GPU count and model parallelism dimensions:
`Data Parallelism size (DP) = Total number of GPUs / (TP × PP × CP)` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:21]().

Sources: [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:17-21](), [swift/megatron/utils/megatron_lm_utils.py:66-92]()

---

## Parallelism Implementation Details

### 1. Tensor Parallelism (TP) & Sequence Parallelism (SP)
Tensor Parallelism shards individual weight matrices (such as attention projections and MLP layers) across multiple GPUs within a tensor-parallel group. Sequence Parallelism extends TP by sharding activation tensors along the sequence dimension during non-tensor-parallel regions (e.g., LayerNorm and dropout) to reduce peak memory.

- **Initialization**: Communicators are initialized via `initialize_tp_communicators` when TP overlap is enabled [swift/megatron/trainers/base.py:75-76]().
- **Padding-Free Integration**: SP operates natively alongside `padding_free` sharding, ensuring efficient sequence packing without redundant padding tokens [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:78-80]().

### 2. Pipeline Parallelism (PP) & Virtual Pipeline (VPP)
Pipeline Parallelism divides sequential model layers across a pipeline of GPUs. To reduce pipeline bubble overhead, Megatron-SWIFT supports Virtual Pipeline Parallelism (VPP) via `virtual_pipeline_model_parallel_size`, interleaving multiple layer chunks per physical device.

- **Data Slicing**: `get_batch_on_this_pp_rank` slices `labels` and `loss_scale` so that non-terminal pipeline stages receive `None` for supervision targets [swift/megatron/trainers/utils.py:20-34]().
- **Stage Validation**: The training loop relies on `mpu.is_pipeline_last_stage` (with `vp_stage` support) to govern loss computation and output gathering [swift/megatron/trainers/utils.py:28]().

### 3. Context Parallelism (CP)
Context Parallelism shards extremely long input sequences across a context-parallel process group, distributing attention computation memory overhead.

- **Batch Sharding**: `get_batch_on_this_cp_rank` extracts the sequence slice assigned to the current context parallel rank [swift/megatron/utils/convert_utils.py:17]().
- **Tensor Reconstruction**: `reconstruct_tensor_cp` gathers sharded outputs across CP ranks during operations requiring full sequence views, such as token logprobability calculations in RLHF [swift/megatron/trainers/rlhf_mixin.py:80-83]().

### 4. Expert Parallelism (EP) & Expert Tensor Parallelism (ETP)
For Mixture-of-Experts (MoE) architectures, EP distributes individual expert FFNs across an expert parallel group, while ETP shards individual expert weights further across tensor parallel ranks.

- **Process Group Setup**: Initialized through `mpu.initialize_model_parallel` with `expert_model_parallel_size` and `expert_tensor_parallel_size` [swift/megatron/utils/megatron_lm_utils.py:79-87]().
- **Auxiliary Metrics**: MoE load balancing metrics (e.g., `load_balancing_loss`) are tracked via `track_moe_metrics` during execution [swift/megatron/trainers/base.py:20]().

Sources: [swift/megatron/trainers/base.py:20](), [swift/megatron/trainers/base.py:75-76](), [swift/megatron/trainers/utils.py:20-34](), [swift/megatron/utils/megatron_lm_utils.py:79-87](), [swift/megatron/trainers/rlhf_mixin.py:80-83]()

---

## Distributed Optimizer and ZeRO-1 Optimization

Megatron-SWIFT integrates Megatron's distributed optimizer (analogous to ZeRO-1), sharding Adam/optimizer states across the Data Parallel (DP) group to eliminate redundancy.

- **Optimizer Construction**: `BaseMegatronTrainer` calls `get_megatron_optimizer` utilizing `OptimizerConfig` [swift/megatron/trainers/base.py:16]().
- **CPU Offloading**: Optimizer states can be offloaded to host memory using `--optimizer_cpu_offload` and `--optimizer_offload_fraction` [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:50-52]().
- **Precision-Aware Optimization**: Using `--use_precision_aware_optimizer`, optimizer states and master parameters can be stored in lower-precision formats (such as FP16 or FP8) via TransformerEngine integration [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:54-58]().

Sources: [swift/megatron/trainers/base.py:16-17](), [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:49-58]()

---

## Megatron-FSDP Integration

In addition to Megatron's native DistributedDataParallel (`DDP`), Megatron-SWIFT supports Megatron-FSDP (`megatron_FSDP`) [swift/megatron/trainers/base.py:13-14]().

- **Fully Sharded Data Parallel**: `megatron_FSDP` shards parameters, gradients, and optimizer states across data-parallel ranks within megatron's core architecture.
- **State Dict Generation**: When saving checkpoints with FSDP DTensors, `_generate_state_dict` wraps the state dictionary mapping through `fsdp_checkpoint` utilities [swift/megatron/utils/megatron_lm_utils.py:153-157](). Note that virtual pipeline parallelism with FSDP DTensor checkpointing enforces single-chunk constraints [swift/megatron/utils/megatron_lm_utils.py:154-157]().

Sources: [swift/megatron/trainers/base.py:13-14](), [swift/megatron/utils/megatron_lm_utils.py:22](), [swift/megatron/utils/megatron_lm_utils.py:153-157]()

---

## Checkpoint Storage Formats and Async Checkpointing

Megatron-SWIFT utilizes distributed checkpointing (`megatron.core.dist_checkpointing`) for saving and restoring model weights, optimizer states, and RNG states.

- **Native Mcore Checkpoints**: Saved via `save_mcore_checkpoint` and loaded via `load_mcore_checkpoint`, supporting both full model weights and adapter weights (`mcore_model`, `mcore_adapter`) [swift/megatron/trainers/base.py:103-108](), [swift/megatron/utils/megatron_lm_utils.py:6]().
- **Asynchronous Checkpointing**: Background workers are initialized via `init_persistent_async_worker()` and finalized via `maybe_finalize_async_save()` to overlap checkpoint serialization I/O with training steps [swift/megatron/trainers/base.py:96-97](), [swift/megatron/utils/megatron_lm_utils.py:35]().
- **Fast Reader Acceleration**: `_patch_torch_FileSystemReader` patches PyTorch's `FileSystemReader.read_data` with a `ThreadPoolExecutor` (`MCORE_READER_MAX_WORKERS`) and a progress bar to accelerate distributed checkpoint loading [swift/megatron/init.py:36-83]().

Sources: [swift/megatron/trainers/base.py:96-110](), [swift/megatron/init.py:36-83](), [swift/megatron/utils/megatron_lm_utils.py:6](), [swift/megatron/utils/megatron_lm_utils.py:35]()

---

## Code-to-System Mapping

The following diagrams bridge high-level parallelism and checkpointing concepts to their underlying code entities in `ms-swift`.

Title: BaseMegatronTrainerInitializationAndParallelismSetup
```mermaid
sequenceDiagram
    participant Trainer as "BaseMegatronTrainer"
    participant Args as "MegatronSftArguments"
    participant MPU as "megatron.core.mpu"
    participant Utils as "swift.megatron.utils.megatron_lm_utils"
    participant Init as "swift.megatron.init"

    Trainer->>Args: "Inspect TP, PP, CP, EP, ETP"
    Trainer->>Utils: "initialize_megatron(args)"
    Utils->>MPU: "initialize_model_parallel(TP, PP, VPP, CP, EP, ETP)"
    Note over MPU: "Builds ProcessGroups across ranks"
    Trainer->>Trainer: "prepare_model()"
    Trainer->>Utils: "wrap_model(mcore_model)"
    Note over Utils: "Wraps in DDP or megatron_FSDP"
    Trainer->>Trainer: "get_optimizer_and_scheduler()"
    Note over Trainer: "Builds distributed optimizer via get_megatron_optimizer"
    Trainer->>Init: "_load_checkpoint()"
    Note over Init: "Restores via load_mcore_checkpoint & FileSystemReader"
```

Sources: [swift/megatron/trainers/base.py:52-79](), [swift/megatron/utils/megatron_lm_utils.py:66-92](), [swift/megatron/init.py:36-83]()

Title: CheckpointStorageAndAsyncWorkflow
```mermaid
graph TD
    subgraph "TrainingLoop"
        Step["TrainingStep"] --> SaveCheck["save_mcore_checkpoint"]
    end

    subgraph "CheckpointDispatch"
        SaveCheck --> SyncSave["SynchronousSave"]
        SaveCheck --> AsyncWorker["init_persistent_async_worker"]
    end

    subgraph "LoadingAndRecovery"
        LoadCheck["load_mcore_checkpoint"] --> PatchReader["_patch_torch_FileSystemReader"]
        PatchReader --> ThreadPool["ThreadPoolExecutor_MCORE_READER_MAX_WORKERS"]
        ThreadPool --> FSDPCheck["_generate_state_dict / fsdp_checkpoint"]
    end

    AsyncWorker --> FinalizeSave["maybe_finalize_async_save"]
```

Sources: [swift/megatron/trainers/base.py:96-110](), [swift/megatron/init.py:36-83](), [swift/megatron/utils/megatron_lm_utils.py:33-46](), [swift/megatron/utils/megatron_lm_utils.py:153-157]()

---

