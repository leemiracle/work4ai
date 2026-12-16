<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 15 Model Saving and Checkpointing · fetched 2026-11-19 -->

# Model Saving and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testing/generate_weight_mappings.py](testing/generate_weight_mappings.py)
- [toolkit/keymaps/stable_diffusion_refiner.json](toolkit/keymaps/stable_diffusion_refiner.json)
- [toolkit/keymaps/stable_diffusion_refiner_ldm_base.safetensors](toolkit/keymaps/stable_diffusion_refiner_ldm_base.safetensors)
- [toolkit/keymaps/stable_diffusion_refiner_unmatched.json](toolkit/keymaps/stable_diffusion_refiner_unmatched.json)
- [toolkit/orig_configs/sd_xl_refiner.yaml](toolkit/orig_configs/sd_xl_refiner.yaml)
- [toolkit/saving.py](toolkit/saving.py)

</details>



This page describes how the AI Toolkit saves trained weights, adapters, and embeddings during and after training. It covers the save lifecycle, file formats, filename conventions, checkpoint rotation, state dict conversion, and metadata embedding.

For details on the configuration fields that control saving behavior, see [Save Configuration](#15.1). For the state dict format details and keymap structure, see [State Dict and Weight Formats](#15.2). For metadata and training resumption, see [Metadata and Reproducibility](#15.3).

---

## Overview

The save system is coordinated by `BaseSDTrainProcess.save()` in [jobs/process/BaseSDTrainProcess.py:494-702](). It is called periodically during the training loop at intervals defined by `save_every` [toolkit/config_modules.py:25](). The method handles all training modes — LoRA, embedding, adapter, decorator, and full fine-tuning — using a single branching code path. After each save, old checkpoints are pruned by `clean_up_saves()`.

**Saving is always performed only on the main accelerator process** (`self.accelerator.is_main_process`), which prevents duplicate writes in multi-GPU setups [jobs/process/BaseSDTrainProcess.py:495-496]().

Sources: [jobs/process/BaseSDTrainProcess.py:494-702](), [toolkit/config_modules.py:25]()

---

## Configuration

Saving is controlled by `SaveConfig` defined in [toolkit/config_modules.py:23-34]().

| Field | Type | Default | Description |
|---|---|---|---|
| `save_every` | `int` | `1000` | Steps between each checkpoint save |
| `dtype` | `str` | `"float16"` | Weight dtype used on disk (`float16`, `bfloat16`, `float32`) |
| `max_step_saves_to_keep` | `int` | `5` | Maximum number of step checkpoints to retain |
| `save_format` | `SaveFormat` | `"safetensors"` | File format: `"safetensors"` or `"diffusers"` |
| `push_to_hub` | `bool` | `False` | Whether to push checkpoints to Hugging Face Hub |
| `hf_repo_id` | `str` | `None` | Hub repository ID for push |
| `hf_private` | `bool` | `False` | Whether the Hub repository is private |

`SaveFormat` is defined as `Literal['safetensors', 'diffusers']` at [toolkit/config_modules.py:15]().

Sources: [toolkit/config_modules.py:15-34]()

---

## Save Lifecycle

**Save trigger flow: `BaseSDTrainProcess.save()`**

```mermaid
flowchart TD
    A["BaseSDTrainProcess.save(step)"] --> B{"accelerator.is_main_process?"}
    B -- "No" --> Z["return"]
    B -- "Yes" --> C["flush() GPU cache"]
    C --> D{"ema is not None?"}
    D -- "Yes" --> E["ema.eval() — swap in EMA weights"]
    D -- "No" --> F["update_training_metadata()"]
    E --> F
    F --> G["get_meta_for_safetensors(save_meta)"]
    G --> H{"is_fine_tuning or merge_network_on_save?"}
    H -- "No (adapter/LoRA/embedding)" --> I["Save network / embedding / adapter / decorator"]
    H -- "Yes (full model)" --> J{"merge_network_on_save?"}
    J -- "Yes" --> K["network.merge_in() then network.reset_weights()"]
    J --> L["StableDiffusion.save()"]
    K --> L
    I --> M["Save optimizer.pt"]
    L --> M
    M --> N["clean_up_saves()"]
    N --> O["post_save_hook(file_path)"]
    O --> P{"ema is not None?"}
    P -- "Yes" --> Q["ema.train() — restore training weights"]
    P -- "No" --> R["flush()"]
    Q --> R
```

Sources: [jobs/process/BaseSDTrainProcess.py:494-702](), [toolkit/basic.py:70]()

---

## What Gets Saved by Training Mode

The save method branches based on whether training is fine-tuning (full model) or parameter-efficient (LoRA, adapter, embedding). The diagram below maps training mode to the specific functions called.

**Training mode to save code path:**

```mermaid
flowchart LR
    subgraph "LoRA / Adapter / Embedding Mode"
        N1["LoRASpecialNetwork"] --> S1["LoRASpecialNetwork.save_weights()"]
        N2["Embedding"] --> S2["Embedding.save()"]
        N3["Decorator"] --> S3["safetensors.torch.save_file()"]
        N4["T2IAdapter"] --> S4["save_t2i_from_diffusers()"]
        N5["ControlNetModel"] --> S5["adapter.save_pretrained()"]
        N6["IPAdapter"] --> S6["save_ip_adapter_from_diffusers()"]
    end
    subgraph "Full Fine-tuning Mode"
        F1["save_format = safetensors"] --> F2["StableDiffusion.save()"]
        F3["save_format = diffusers"] --> F4["StableDiffusion.save()"]
        F5["train_refiner"] --> F6["StableDiffusion.save_refiner()"]
    end
    subgraph "Always"
        A1["torch.optim.Optimizer"] --> A2["torch.save(optimizer.state_dict(), 'optimizer.pt')"]
    end
```

Sources: [jobs/process/BaseSDTrainProcess.py:525-696](), [toolkit/saving.py:139-156](), [toolkit/stable_diffusion_model.py:1005-1030](), [toolkit/stable_diffusion_model.py:150-153]()

---

## Filename Conventions

All checkpoints are written to `self.save_root`, which is a per-job output directory. Step numbers are zero-padded to 9 digits. The naming rules differ by artifact:

| Artifact | Filename Pattern | Notes |
|---|---|---|
| LoRA network (solo) | `{job_name}_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:534]() |
| LoRA + embedding combo | `{job_name}_LoRA_{step:09d}.safetensors` | Embedding also embedded in this file |
| Embedding (separate) | `{trigger}_{step:09d}.safetensors` or `.pt` | [jobs/process/BaseSDTrainProcess.py:560-562]() |
| Decorator | `{job_name}_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:568]() |
| T2I adapter | `{job_name}_t2i_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:581]() |
| IP adapter | `{job_name}_ip_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:598]() |
| ControlNet adapter | `{job_name}_cn_{step:09d}/` | Saved as directory [jobs/process/BaseSDTrainProcess.py:612]() |
| Full model (safetensors) | `{job_name}_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:649]() |
| Full model (diffusers) | `{job_name}_{step:09d}/` | Saved as directory [jobs/process/BaseSDTrainProcess.py:666]() |
| Refiner | `{job_name}_refiner_{step:09d}.safetensors` | [jobs/process/BaseSDTrainProcess.py:673]() |
| Optimizer | `optimizer.pt` | Always overwritten each save [jobs/process/BaseSDTrainProcess.py:684]() |

Sources: [jobs/process/BaseSDTrainProcess.py:504-695]()

---

## Checkpoint Rotation

`clean_up_saves()` [jobs/process/BaseSDTrainProcess.py:407-482]() runs after every save. It:

1. Scans `save_root` for files/directories matching `{job_name}_*`.
2. Separately tracks `.safetensors` files, `.pt` files, directories, embedding files (`{trigger}_*`), and critic files (`CRITIC_{job_name}_*`).
3. Sorts each group by filesystem creation time and removes all but the `max_step_saves_to_keep` most recent [jobs/process/BaseSDTrainProcess.py:461-464]().
4. Removes any companion `.yaml` sidecar files with matching base names [jobs/process/BaseSDTrainProcess.py:479-481]().

Sources: [jobs/process/BaseSDTrainProcess.py:407-482]()

---

## State Dict Conversion (LDM ↔ Diffusers)

For SD1/SD2/SDXL fine-tuning, the toolkit internally uses diffusers-format state dicts but can save in the original LDM (CompVis) format using key-mapping files.

**Conversion pipeline:**

```mermaid
flowchart TD
    A["StableDiffusion.state_dict()"] --> B["get_ldm_state_dict_from_diffusers()"]
    B --> C["Select JSON from toolkit/keymaps/"]
    C --> D["convert_state_dict_to_ldm_with_mapping()"]
    D --> E["Load base .safetensors for fixed LDM keys"]
    E --> F["Apply ldm_diffusers_operator_map (cat/slice)"]
    F --> G["Apply ldm_diffusers_keymap (renames)"]
    G --> H["Apply ldm_diffusers_shape_map (reshapes)"]
    H --> I["safetensors.torch.save_file()"]
```

Sources: [toolkit/saving.py:22-155](), [toolkit/stable_diffusion_model.py:39]()

### Keymap Files

Located in `toolkit/keymaps/` [toolkit/paths.py:21](). Each file is a JSON with three sections [toolkit/saving.py:39-41]():

| Section | Purpose |
|---|---|
| `ldm_diffusers_keymap` | One-to-one key rename map: `ldm_key → diffusers_key` |
| `ldm_diffusers_shape_map` | Tensor reshape instructions |
| `ldm_diffusers_operator_map` | Multi-tensor operations: `cat` (concatenate) and `slice` (split) |

The `ldm_diffusers_operator_map` handles cases where a single LDM tensor is composed of multiple diffusers tensors (e.g., concatenation) or a subset of a diffusers tensor (e.g., slicing). For example, the `stable_diffusion_refiner.json` keymap defines mappings for the refiner model, including its text encoder components [toolkit/keymaps/stable_diffusion_refiner.json:1-59](). The `stable_diffusion_refiner_ldm_base.safetensors` file provides base weights for LDM keys not directly mapped from diffusers [toolkit/keymaps/stable_diffusion_refiner_ldm_base.safetensors:1-21](). The `stable_diffusion_refiner_unmatched.json` file lists keys that do not have a direct mapping [toolkit/keymaps/stable_diffusion_refiner_unmatched.json:1-27]().

The `testing/generate_weight_mappings.py` script is used to create these keymap files by comparing the state dictionaries of LDM and Diffusers models [testing/generate_weight_mappings.py:1-479]().

Sources: [toolkit/saving.py:39-41](), [toolkit/keymaps/stable_diffusion_refiner.json:1-59](), [toolkit/keymaps/stable_diffusion_refiner_ldm_base.safetensors:1-21](), [toolkit/keymaps/stable_diffusion_refiner_unmatched.json:1-27](), [testing/generate_weight_mappings.py:1-479]()

---

## Metadata Embedding

Before writing any checkpoint, `update_training_metadata()` [jobs/process/BaseSDTrainProcess.py:377-398]() populates the metadata dictionary with training state. This is then passed through `get_meta_for_safetensors()` which serializes it for embedding in the safetensors header [toolkit/metadata.py:27]().

### Metadata fields

| Key | Value | Purpose |
|---|---|---|
| `training_info.step` | `self.step_num` | Current training step |
| `training_info.epoch` | `self.epoch_num` | Current epoch |
| `ss_base_model_version` | Architecture ID | Base model identifier |
| `ss_tag_frequency` | Trigger word map | Trigger word, for Auto1111 compatibility |

Sources: [jobs/process/BaseSDTrainProcess.py:377-398](), [toolkit/metadata.py:27]()

---

## EMA Integration

If `ema_config.use_ema` is enabled, the `EMAModel` or `ExponentialMovingAverage` maintains shadow copy weights.

During save:
1. `self.ema.eval()` is called — this swaps live weights with smoothed EMA weights [jobs/process/BaseSDTrainProcess.py:498-501]().
2. Save operations run against these EMA weights.
3. `self.ema.train()` swaps the original training weights back [jobs/process/BaseSDTrainProcess.py:700-701]().

Sources: [jobs/process/BaseSDTrainProcess.py:498-501](), [jobs/process/BaseSDTrainProcess.py:700-701]()

---

## LoRA Merge on Save

When `merge_network_on_save = True`, LoRA weights are merged into the base model before writing:

1. `self.network.merge_in(merge_weight=1.0)` — adds LoRA deltas into base model weights [jobs/process/BaseSDTrainProcess.py:633]().
2. `self.network.reset_weights()` — zeros out LoRA weights [jobs/process/BaseSDTrainProcess.py:635]().
3. Full model is saved via `sd.save()` [jobs/process/BaseSDTrainProcess.py:649]().

Sources: [jobs/process/BaseSDTrainProcess.py:631-643]()

---

