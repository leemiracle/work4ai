<!-- source: DeepWiki mcp.deepwiki.com · repo Lightricks/LTX-2 · extra page Checkpoint Management · fetched 2026-11-19 -->

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/ltx-trainer/docs/configuration-reference.md](packages/ltx-trainer/docs/configuration-reference.md)
- [packages/ltx-trainer/src/ltx_trainer/config.py](packages/ltx-trainer/src/ltx_trainer/config.py)
- [packages/ltx-trainer/src/ltx_trainer/quantization.py](packages/ltx-trainer/src/ltx_trainer/quantization.py)
- [packages/ltx-trainer/src/ltx_trainer/trainer.py](packages/ltx-trainer/src/ltx_trainer/trainer.py)

</details>



This page documents the checkpoint management system in the LTX-2 trainer, covering how model weights are saved, loaded, and cleaned up during training. It also details the training state persistence mechanism, which includes optimizer states, RNG states, and configuration validation for reliable resuming.

## Purpose and Scope

The checkpoint management system handles:
- Periodic saving of model weights during training.
- Loading pretrained or partially trained weights to resume training.
- Automatic cleanup of old checkpoints to manage disk space.
- Format conversion for compatibility with inference pipelines and ComfyUI.
- DDP/FSDP-compatible state dictionary extraction.
- **Training State Persistence**: Saving and restoring optimizer states, learning rate scheduler states, and RNG states to ensure bit-perfect reproducibility when resuming.
- **ConfigFingerprint Validation**: Ensuring that resumed training runs use compatible hyperparameters (optimizer type, LoRA rank, etc.).

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:478-914](), [packages/ltx-trainer/src/ltx_trainer/training_state.py:23-53]()

## Checkpoint Saving Process

### When Checkpoints Are Saved

Checkpoints are saved at two points during training:

1. **Periodic Checkpoints**: Saved at regular intervals during training, controlled by `checkpoints.interval` configuration [packages/ltx-trainer/src/ltx_trainer/trainer.py:202-209]().
2. **Final Checkpoint**: Always saved at the end of training [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-282]().

The saving logic is integrated into the main training loop:

**Checkpoint Trigger Logic**
```mermaid
graph TB
    TrainLoop["LtxvTrainer.train()"]
    CheckInterval{"Is checkpoint<br/>interval step?"}
    SavePeriodic["_save_checkpoint()<br/>Periodic save"]
    TrainComplete["Training Complete"]
    SaveFinal["_save_checkpoint()<br/>Final save"]
    
    TrainLoop --> CheckInterval
    CheckInterval -->|"Yes<br/>(step % interval == 0)"| SavePeriodic
    CheckInterval -->|No| TrainLoop
    SavePeriodic --> TrainLoop
    TrainLoop --> TrainComplete
    TrainComplete --> SaveFinal
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:202-209](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:281-282]()

### File Naming and Organization

Checkpoints are saved with a structured naming convention:

| Training Mode | Filename Pattern | Example |
|--------------|------------------|---------|
| LoRA | `lora_weights_step_{step:05d}.safetensors` | `lora_weights_step_00500.safetensors` |
| Full | `model_weights_step_{step:05d}.safetensors` | `model_weights_step_01000.safetensors` |
| Training State | `training_state_step_{step:05d}.pt` | `training_state_step_00500.pt` |

All checkpoints are saved in the `checkpoints/` subdirectory of the configured output directory [packages/ltx-trainer/src/ltx_trainer/trainer.py:856-859]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:856-859](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:930-932]()

### Checkpoint Saving Flow

The trainer handles two distinct saving paths: weight saving for inference/resuming and state saving for full optimizer recovery.

**Data Flow: Saving State**
```mermaid
graph TB
    Start["LtxvTrainer._save_checkpoint()"]
    
    subgraph WeightsSave ["Weight Saving (Safetensors)"]
        GetStateDDP["accelerator.get_state_dict(transformer)"]
        ExtractLoRA["get_peft_model_state_dict()"]
        AddPrefix["Add 'diffusion_model.' prefix"]
        SaveFile["safetensors.torch.save_file()"]
    end
    
    subgraph StateSave ["Training State Saving (PyTorch)"]
        CaptureRNG["RngStates (CPU/CUDA)"]
        GetOptim["optimizer.state_dict()"]
        GetSched["lr_scheduler.state_dict()"]
        CreateState["TrainingState.to_save_dict()"]
        SavePT["torch.save()"]
    end
    
    Start --> WeightsSave
    Start --> StateSave
    WeightsSave --> TrackPath["Append to _checkpoint_paths"]
    StateSave --> TrackState["Append to _training_state_paths"]
    TrackPath --> Cleanup["_cleanup_checkpoints()"]
    TrackState --> Cleanup
```

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:850-903](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:916-957](), [packages/ltx-trainer/src/ltx_trainer/training_state.py:33-41]()

## Training State Persistence

To resume training effectively, the trainer saves a `TrainingState` object using `torch.save` [packages/ltx-trainer/src/ltx_trainer/trainer.py:954](). Unlike model weights (saved in `.safetensors`), the training state is saved in `.pt` format because it contains complex nested dictionaries like optimizer states.

### TrainingState Class
The `TrainingState` class (defined in `ltx_trainer/training_state.py`) encapsulates all metadata required for a bit-perfect resume:
- `global_step`: The current training step [packages/ltx-trainer/src/ltx_trainer/training_state.py:26]().
- `config_fingerprint`: A `ConfigFingerprint` object to validate compatibility [packages/ltx-trainer/src/ltx_trainer/training_state.py:27]().
- `rng_states`: CPU and CUDA random states [packages/ltx-trainer/src/ltx_trainer/training_state.py:28]().
- `optimizer_state_dict`: The full state of the optimizer [packages/ltx-trainer/src/ltx_trainer/training_state.py:30]().
- `lr_scheduler_state_dict`: The current learning rate scheduler progress [packages/ltx-trainer/src/ltx_trainer/training_state.py:29]().

### ConfigFingerprint Validation
Before resuming, the trainer compares the current configuration with the saved `ConfigFingerprint` [packages/ltx-trainer/src/ltx_trainer/trainer.py:532-540](). If there is a mismatch in critical parameters (e.g., changing from LoRA to Full training or changing the optimizer type), the trainer logs a warning and may refuse to restore the optimizer state to prevent instability [packages/ltx-trainer/src/ltx_trainer/trainer.py:541-547]().

| Field | Description |
|-------|-------------|
| `optimizer_type` | Name of the optimizer class (e.g., AdamW) [packages/ltx-trainer/src/ltx_trainer/training_state.py:10]() |
| `scheduler_type` | Type of LR scheduler used [packages/ltx-trainer/src/ltx_trainer/training_state.py:11]() |
| `training_mode` | "lora" or "full" [packages/ltx-trainer/src/ltx_trainer/training_state.py:12]() |
| `lora_rank` | The rank of LoRA adapters (if applicable) [packages/ltx-trainer/src/ltx_trainer/training_state.py:13]() |

Sources: [packages/ltx-trainer/src/ltx_trainer/training_state.py:9-13](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:522-547]()

## Checkpoint Loading and Resuming

### Loading Logic
The trainer supports resuming from a specific checkpoint file or the latest checkpoint in a directory.

1. **Weight Loading**: Model weights are loaded via `load_file` and applied to the transformer [packages/ltx-trainer/src/ltx_trainer/trainer.py:495-514]().
2. **State Restoration**: If a corresponding `.pt` state file is found, `_restore_training_state` is called [packages/ltx-trainer/src/ltx_trainer/trainer.py:146]().
3. **Optimizer/Scheduler Sync**: The optimizer and scheduler states are loaded using `load_state_dict` [packages/ltx-trainer/src/ltx_trainer/trainer.py:518-521]().
4. **RNG Restoration**: Random number generator states are restored to ensure the data shuffle and noise sampling continue exactly where they left off [packages/ltx-trainer/src/ltx_trainer/trainer.py:517]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:516-547](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:138-149]()

## Checkpoint Cleanup

### Retention Policy
The cleanup mechanism manages disk space by retaining only the most recent N checkpoints. It applies separately to weight files and training state files.

| Configuration | Behavior |
|--------------|----------|
| `keep_last_n = 0` | No cleanup (keep all checkpoints) |
| `keep_last_n > 0` | Keep only last N checkpoints and N state files |

### Cleanup Process
When `_cleanup_checkpoints` is invoked [packages/ltx-trainer/src/ltx_trainer/trainer.py:900](), it identifies old paths in `_checkpoint_paths` and `_training_state_paths` that exceed the `keep_last_n` limit and deletes them from the filesystem using `path.unlink()` [packages/ltx-trainer/src/ltx_trainer/trainer.py:909]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:900-914]()

## ComfyUI Compatibility

Checkpoints saved by the trainer are designed for direct use in ComfyUI. 

**Key Transformation**: During saving, the trainer prepends `diffusion_model.` to all transformer keys [packages/ltx-trainer/src/ltx_trainer/trainer.py:882](). This matches the expected naming convention for ComfyUI's UNet/Transformer loader. When the trainer loads these checkpoints back for resuming, it strips this prefix [packages/ltx-trainer/src/ltx_trainer/trainer.py:508]().

Sources: [packages/ltx-trainer/src/ltx_trainer/trainer.py:882-883](), [packages/ltx-trainer/src/ltx_trainer/trainer.py:508]()

---

