<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 6 Checkpointing System · fetched 2026-11-28 -->

# Checkpointing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



The Checkpointing System in torchtune manages the saving and loading of model weights, optimizer states, and training metadata. It provides a unified interface for working with multiple checkpoint formats (HuggingFace, Meta, TorchTune) and supports both synchronous and asynchronous checkpointing for distributed training scenarios.

**Scope**: This document covers checkpoint loading, saving, format conversion, and state management. For details on specific formats, see [Checkpoint Formats](#6.1). For details on state dict handling and resumption, see [State Management](#6.2).

## Core Design Principles

### State-Dict Invariance

torchtune is designed to be "state-dict invariant," meaning:
- **Loading**: Accepts checkpoints from multiple formats without requiring manual conversion.
- **Saving**: Produces checkpoints in the same format as the source checkpoint.

This enables seamless interoperability with the broader ecosystem. Fine-tuned models can be used directly with inference engines and other tools that support the original format.

Sources: [torchtune/training/checkpointing/_checkpointer.py:54-113](), [torchtune/training/checkpointing/_checkpointer.py:66-73]()

### Checkpoint Format Flow

```mermaid
graph TB
    subgraph "Input_Formats"
        HF["HuggingFace_Format<br/>*.safetensors<br/>model.safetensors.index.json"]
        META["Meta_Format<br/>consolidated.*.pth"]
        TUNE["TorchTune_Format<br/>*.bin"]
    end
    
    subgraph "Checkpointer_Entities"
        HF_CKPT["FullModelHFCheckpointer"]
        META_CKPT["FullModelMetaCheckpointer"]
        TUNE_CKPT["FullModelTorchTuneCheckpointer"]
        DIST_CKPT["DistributedCheckpointer"]
    end
    
    subgraph "Internal_Representation"
        TORCHTUNE["TorchTune_State_Dict<br/>{MODEL_KEY: {...}}"]
    end
    
    HF --> HF_CKPT
    META --> META_CKPT
    TUNE --> TUNE_CKPT
    
    HF_CKPT --> TORCHTUNE
    META_CKPT --> TORCHTUNE
    TUNE_CKPT --> TORCHTUNE
    DIST_CKPT --> TORCHTUNE
    
    TORCHTUNE --> HF_CKPT
    TORCHTUNE --> META_CKPT
    TORCHTUNE --> TUNE_CKPT
    TORCHTUNE --> DIST_CKPT
    
    HF_CKPT --> HF
    META_CKPT --> META
    TUNE_CKPT --> TUNE
```

**Diagram: Checkpoint Format Flow**

Each format differs in key naming conventions (e.g., `tok_embeddings.weight` vs `model.embed_tokens.weight`) and weight layout. Converters in `torchtune/models/` handle these transitions.

Sources: [torchtune/training/checkpointing/_checkpointer.py:30-31](), [torchtune/training/checkpointing/_checkpointer.py:66-73]()

## Checkpoint Types

### End-of-Training Checkpoints
Contain only model weights, formatted identically to the source checkpoint. These are used for inference or further training.

Sources: [torchtune/training/checkpointing/_checkpointer.py:75-87]()

### Mid-Training Checkpoints
Include additional state needed to resume training, saved separately to avoid mixing training metadata with model weights.

```yaml
# Model Checkpoint (e.g., model-00001-of-00001.bin)
{
    "key_1": weight_tensor,
    ...
}

# Recipe State (recipe_state.pt)
{
    "optimizer": {...},
    "epochs_run": int,
    "total_epochs": int,
    "max_steps_per_epoch": int,
    "seed": int,
    "dataloader": {...}
}
```

Sources: [torchtune/training/checkpointing/_checkpointer.py:90-112](), [torchtune/training/checkpointing/_utils.py:59-78]()

## Checkpointer Classes

All checkpointers implement the `_CheckpointerInterface` protocol, requiring `load_checkpoint` and `save_checkpoint` methods.

```mermaid
classDiagram
    class _CheckpointerInterface {
        <<Protocol>>
        +load_checkpoint(**kwargs) dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelHFCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelMetaCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelTorchTuneCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class DistributedCheckpointer {
        +load_checkpoint(state_dict, **kwargs) dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    _CheckpointerInterface <|.. FullModelHFCheckpointer
    _CheckpointerInterface <|.. FullModelMetaCheckpointer
    _CheckpointerInterface <|.. FullModelTorchTuneCheckpointer
    _CheckpointerInterface <|.. DistributedCheckpointer
```

**Diagram: Checkpointer Class Hierarchy**

### Primary Checkpointers
- **FullModelHFCheckpointer**: Handles HuggingFace format (`.safetensors` or `.bin`). Reads `model.safetensors.index.json` for sharded weight maps. [torchtune/training/checkpointing/_checkpointer.py:369-411]()
- **FullModelMetaCheckpointer**: Handles Meta's original format (`consolidated.*.pth`). Reads `params.json` for model configuration. [torchtune/training/checkpointing/_checkpointer.py:850-891]()
- **FullModelTorchTuneCheckpointer**: Handles torchtune's native format. No weight conversion required. [torchtune/training/checkpointing/_checkpointer.py:122-162]()
- **DistributedCheckpointer**: Uses PyTorch Distributed Checkpoint (DCP) for sharded and asynchronous saving across multiple ranks. [torchtune/training/checkpointing/_checkpointer.py:1257-1296]()

For details on configuration and weight conversion, see [Checkpoint Formats](#6.1).

## CheckpointClient

The `CheckpointClient` orchestrates checkpoint operations within recipes. It manages the lifecycle of both user-configured checkpointers and the `DistributedCheckpointer` for async operations.

```mermaid
graph LR
    subgraph "Recipe_Layer"
        RECIPE["Recipe_Script<br/>(e.g. full_finetune_distributed)"]
    end
    
    subgraph "CheckpointClient_Entity"
        CLIENT["CheckpointClient"]
        SAVE_ASYNC["_save_checkpoint_async()"]
        SAVE_SYNC["_save_checkpoint_sync()"]
    end
    
    subgraph "Checkpointer_Logic"
        USER_CKPTR["FullModelHFCheckpointer<br/>FullModelMetaCheckpointer<br/>FullModelTorchTuneCheckpointer"]
        DCP_CKPTR["DistributedCheckpointer"]
    end
    
    RECIPE --> CLIENT
    CLIENT --> SAVE_ASYNC
    CLIENT --> SAVE_SYNC
    
    SAVE_ASYNC --> DCP_CKPTR
    SAVE_SYNC --> USER_CKPTR
```

**Diagram: CheckpointClient Orchestration**

**Key Responsibilities**:
- **Async Management**: Routes saves to `DistributedCheckpointer` if `enable_async_checkpointing` is set. [torchtune/training/checkpointing/_checkpoint_client.py:130-154]()
- **Progress Tracking**: Uses `TrainingProgress` to capture `epochs_run`, `steps_run`, and `dataloader_state_dict`. [torchtune/training/checkpointing/_checkpoint_client.py:35-60]()
- **Resumption**: Automatically finds the most recent checkpoint in the output directory if `resume_from_checkpoint` is True. [torchtune/training/checkpointing/_checkpoint_client.py:447-465]()

Sources: [torchtune/training/checkpointing/_checkpoint_client.py:63-99](), [torchtune/training/checkpointing/_checkpoint_client.py:100-128]()

## State Management

### Key Components
State management involves coordinating several distinct data blobs:
- **Model State**: Always stored under the `model` key. [torchtune/training/checkpointing/_utils.py:62]()
- **Optimizer State**: Captured for mid-training resumes. [torchtune/training/checkpointing/_utils.py:63]()
- **Adapter State**: For PEFT/LoRA, adapter weights are extracted via `get_adapter_state_dict` and can be saved independently. [torchtune/modules/peft/_utils.py:115-133]()
- **Recipe State**: Metadata including random `seed`, `epochs_run`, and `total_epochs`. [torchtune/training/checkpointing/_utils.py:59-68]()

### LoRA Handling
During LoRA training, the system can save only adapter weights for efficiency (`save_adapter_weights_only: True`). When merging is required, `get_merged_lora_ckpt` combines LoRA A and B weights back into the base model parameters. [torchtune/modules/peft/_utils.py:193-200]()

For details on distributed gathering and pruning old checkpoints, see [State Management](#6.2).

## File Management Utilities

The system includes several utilities for managing checkpoint files on disk:
- **FormattedCheckpointFiles**: A helper for handling sharded filenames like `model-{}-of-{}.safetensors`. [torchtune/training/checkpointing/_utils.py:131-148]()
- **prune_surplus_checkpoints**: Automatically removes older epoch/step directories to stay within a configured limit. [torchtune/training/checkpointing/_utils.py:709-722]()
- **copy_files**: Ensures essential non-weight files (tokenizer, config, license) are propagated from the source directory to the output directory. [torchtune/training/checkpointing/_utils.py:360-375]()

Sources: [torchtune/training/checkpointing/_utils.py:177-189](), [torchtune/training/checkpointing/_utils.py:44-54]()

---

