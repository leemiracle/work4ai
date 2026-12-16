<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page DeepSpeed and FSDP Integration · fetched 2026-11-19 -->

# DeepSpeed and FSDP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Instruction/Command-line-parameters.md](docs/source/Instruction/Command-line-parameters.md)
- [docs/source_en/Instruction/Command-line-parameters.md](docs/source_en/Instruction/Command-line-parameters.md)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json](examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json)
- [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh](examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh)
- [swift/callbacks/activation_cpu_offload.py](swift/callbacks/activation_cpu_offload.py)
- [swift/model/fsdp.py](swift/model/fsdp.py)
- [swift/model/npu_patch/fsdp.py](swift/model/npu_patch/fsdp.py)
- [swift/trainers/arguments.py](swift/trainers/arguments.py)
- [swift/trainers/mixin.py](swift/trainers/mixin.py)
- [swift/utils/transformers_utils.py](swift/utils/transformers_utils.py)
- [tests/models/test_qwen4_exp_fsdp.py](tests/models/test_qwen4_exp_fsdp.py)

</details>



This page covers how DeepSpeed ZeRO and PyTorch FSDP / FSDP2 are integrated into the ms-swift standard (non-Megatron) training stack (`swift sft`, `swift pt`, `swift rlhf`). It focuses on configuration, ms-swift-specific parameters, and behavior specific to these backends when combined with PEFT adapters, custom state-dict hooks (`swift/model/fsdp.py`), and activation CPU offloading (`swift/callbacks/activation_cpu_offload.py`).

For the broader context of distributed training options (DDP, device_map, Ray), see [4](). For sequence parallelism, see [4.4.2](). For Megatron-based large-scale parallelism, see [4.5]().

---

## Overview

ms-swift delegates distributed training to the HuggingFace `Trainer` and `Accelerator`, which interface with DeepSpeed and PyTorch FSDP. ms-swift enhances these paths with:
- Shorthand config aliases (`zero2`, `zero3`) for built-in DeepSpeed JSON configs.
- ZeRO-3 parameter consolidation fixes for PEFT/LoRA models during checkpointing [swift/trainers/mixin.py:518-546]().
- Custom FSDP2 state-dict patching for DTensors and ordinary buffer synchronization [swift/model/fsdp.py:8-41]().
- An activation CPU offload callback registered automatically when configured [swift/callbacks/activation_cpu_offload.py:77-111]().
- Hardware-specific FSDP / FSDP2 patches for Ascend NPU environments [swift/model/npu_patch/fsdp.py:14-69]().

Sources: [swift/trainers/mixin.py:30-31](), [swift/model/fsdp.py:8-41](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

## DeepSpeed Integration

### Enabling DeepSpeed

DeepSpeed is activated through the `--deepspeed` flag in the command-line interface or configuration dataclasses. It accepts:
- Shorthands: `zero2` or `zero3`.
- File paths: A custom DeepSpeed JSON configuration file.

**Example execution command:**
```shell
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 \
NPROC_PER_NODE=8 \
swift rlhf \
    --rlhf_type grpo \
    --model Qwen/Qwen3.5-2B \
    --dataset 'modelscope/gsm8k' \
    --tuner_type full \
    --deepspeed zero2 \
    --num_generations 8
```

Sources: [docs/source_en/Instruction/Command-line-parameters.md:31-32](), [swift/trainers/arguments.py:70-71]()

---

### ZeRO-2 vs ZeRO-3 and Advanced Parameters

- **ZeRO Stage 2**: Shards optimizer states and gradients across data-parallel ranks while retaining full model parameters on each rank. This is standard for LoRA and QLoRA fine-tuning.
- **ZeRO Stage 3**: Shards model parameters in addition to optimizer states and gradients, gathering them dynamically during forward/backward passes.

**ms-swift-specific DeepSpeed parameters** defined in `TrainArgumentsMixin` [swift/trainers/arguments.py:19-118]():
- `ds3_gather_for_generation`: Controls whether model parameters are gathered for generation during evaluation under ZeRO-3 (default: `True`) [swift/trainers/arguments.py:72-73]().
- `deepspeed_autotp_size`: Configures DeepSpeed AutoTP size [swift/trainers/arguments.py:117]().
- `zero_hpz_partition_size`: Specifies the secondary partition size for ZeRO-HPZ [swift/trainers/arguments.py:118]().

```mermaid
graph TD
    subgraph "DeepSpeed ZeRO Configuration Space"
        Z2["ZeRO-2: Shards Gradients & Optimizer States"]
        Z3["ZeRO-3: Shards Parameters, Gradients & Optimizer States"]
        HPZ["zero_hpz_partition_size"]
        AUTOTP["deepspeed_autotp_size"]
        GEN["ds3_gather_for_generation"]
    end

    Z3 --> HPZ
    Z3 --> AUTOTP
    Z3 --> GEN

    subgraph "Code Entities"
        TM["TrainArgumentsMixin\n(swift/trainers/arguments.py)"]
        SM["SwiftMixin\n(swift/trainers/mixin.py)"]
    end

    TM --> Z2
    TM --> Z3
    SM --> GEN
```
Sources: [swift/trainers/arguments.py:70-73](), [swift/trainers/arguments.py:116-118]()

---

### ZeRO-3 and PEFT/LoRA Consolidation

When training PEFT/LoRA models with ZeRO-3, base model parameters are frozen while adapter parameters are trainable. HuggingFace's ZeRO-3 state-dict consolidation routine uses an `exclude_frozen_parameters` flag. `SwiftMixin` patches this behavior to ensure adapter weights and frozen parameters are correctly consolidated without duplication or omissions [swift/trainers/mixin.py:518-546]().

Sources: [swift/trainers/mixin.py:518-546]()

---

## FSDP and FSDP2 Integration

### Enabling FSDP / FSDP2

PyTorch Fully Sharded Data Parallel (FSDP) and FSDP2 are configured via `--fsdp` and `--fsdp_config`. Setting `"fsdp_version": 2` inside the FSDP configuration triggers PyTorch FSDP2 via Accelerate [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:1-16]().

**Example FSDP2 training script snippet:**
```bash
swift sft \
    --model "${MODEL}" \
    --tuner_type lora \
    --fsdp "full_shard auto_wrap" \
    --fsdp_config "./examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json"
```

Sources: [examples/ascend/train/qwen3_8/qwen3_8_flash_next_fsdp2.json:1-16](), [examples/ascend/train/qwen3_8/qwen3_8_flash_next_lora_fsdp2.sh:1-54]()

---

### FSDP2 State Dict Loading (`swift/model/fsdp.py`)

FSDP2 introduces `DTensor` sharded representations. When loading full state dicts checkpointed from non-FSDP runs, ms-swift patches `accelerate.utils.fsdp_utils.fsdp2_load_full_state_dict` in `swift/model/fsdp.py` [swift/model/fsdp.py:8-41]() to separate `DTensor` parameter handling from ordinary non-sharded buffers.

```mermaid
flowchart TD
    subgraph "Code Space: swift/model/fsdp.py"
        API["_patched_fsdp2_load_full_state_dict()\n(swift/model/fsdp.py:12)"]
        HOOK1["filter_buffers()\n(swift/model/fsdp.py:19)"]
        HOOK2["restore_buffers()\n(swift/model/fsdp.py:31)"]
        ORIG["_original_fsdp2_load_full_state_dict()\n(accelerate.utils.fsdp_utils)"]
    end

    API --> HOOK1
    HOOK1 -->|"Broadcast ordinary buffers"| ORIG
    ORIG --> HOOK2
    HOOK2 -->|"Restore buffer state dict"| API
```

1. `filter_buffers` intercepts ordinary non-DTensor buffers during state dict loading [swift/model/fsdp.py:19-29]().
2. Rank 0 broadcasts ordinary tensor weights across distributed ranks [swift/model/fsdp.py:23-27]().
3. `restore_buffers` reinstates buffers into the module state dict before FSDP2 finalizes loading [swift/model/fsdp.py:31-35]().

Sources: [swift/model/fsdp.py:8-41]()

---

### FSDP Activation CPU Offload Callback

When `"activation_cpu_offload": true` is specified in `--fsdp_config`, `TrainArgumentsMixin` [swift/trainers/arguments.py:19-118]() automatically appends the `activation_cpu_offload` callback [swift/callbacks/activation_cpu_offload.py:77-111](). This utilizes `CpuOffloadHookWithOffloadHandler` and `OffloadHandler` to push saved activation tensors to host memory during forward passes and pop them back during backward computations.

Sources: [swift/trainers/arguments.py:232-234](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

### NPU-Specific FSDP Patches

For Ascend NPU hardware, ms-swift provides `swift/model/npu_patch/fsdp.py` [swift/model/npu_patch/fsdp.py:1-92]() which wraps FSDP2 preparation to cast parameters to `torch.float32` early when needed [swift/model/npu_patch/fsdp.py:14-43](), preventing dtype mismatch errors in Accelerate's flattening logic on NPU devices.

Sources: [swift/model/npu_patch/fsdp.py:14-69]()

---

## Argument and Class Relationships

The following diagram maps the training argument dataclasses and training mixins governing DeepSpeed and FSDP integration to their underlying files and classes:

```mermaid
classDiagram
    class TrainArgumentsMixin {
        +bool use_liger_kernel
        +bool ds3_gather_for_generation
        +int deepspeed_autotp_size
        +int zero_hpz_partition_size
    }
    class SftArguments {
        +str fsdp
        +dict fsdp_config
        +str deepspeed
    }
    class SwiftMixin {
        +_fix_zero3_gather_all_parameters()
        +_save_checkpoint()
    }
    class FsdpPatch {
        +_patched_fsdp2_load_full_state_dict()
    }

    SftArguments --|> TrainArgumentsMixin : inherits
    SwiftMixin --> TrainArgumentsMixin : reads args
    FsdpPatch --> SwiftMixin : patches state dict
```

Sources: [swift/trainers/arguments.py:19-118](), [swift/trainers/mixin.py:70-150](), [swift/model/fsdp.py:12-41]()

---

## Summary of Distributed Training Backends

| Backend | Sharding Granularity | PEFT / LoRA Support | Activation Offload | Key Source Files |
|---|---|---|---|---|
| **DeepSpeed ZeRO-2** | Gradients & Optimizer States | Fully Supported | Supported via DeepSpeed config | [swift/trainers/arguments.py]() |
| **DeepSpeed ZeRO-3** | Parameters, Gradients, Optimizer States | Supported via `SwiftMixin` fix | Supported via DeepSpeed config | [swift/trainers/mixin.py:518-546]() |
| **FSDP / FSDP2** | Parameters, Gradients, Optimizer States | Supported | Supported via `activation_cpu_offload` callback | [swift/model/fsdp.py](), [swift/callbacks/activation_cpu_offload.py]() |

Sources: [swift/trainers/mixin.py:518-546](), [swift/model/fsdp.py:8-41](), [swift/callbacks/activation_cpu_offload.py:77-111]()

---

