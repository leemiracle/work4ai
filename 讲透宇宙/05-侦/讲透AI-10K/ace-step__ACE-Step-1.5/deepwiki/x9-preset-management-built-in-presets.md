<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Preset Management & Built-in Presets · fetched 2026-11-19 -->

# Preset Management & Built-in Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/fixed_lora_module.py](acestep/training_v2/fixed_lora_module.py)
- [acestep/training_v2/fixed_lora_module_precision_test.py](acestep/training_v2/fixed_lora_module_precision_test.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_basic_loop.py](acestep/training_v2/trainer_basic_loop.py)
- [acestep/training_v2/trainer_fixed.py](acestep/training_v2/trainer_fixed.py)
- [acestep/training_v2/trainer_helpers.py](acestep/training_v2/trainer_helpers.py)
- [acestep/training_v2/trainer_helpers_test.py](acestep/training_v2/trainer_helpers_test.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)

</details>



This section details the preset management system for the ACE-Step 1.5 training pipeline, focusing on how training configurations can be saved, loaded, and reused efficiently. It describes the seven built-in presets, their intended use cases, storage locations, and guidelines for creating custom presets.

---

## Purpose and Scope

The preset system in ACE-Step 1.5 allows users to save training configuration profiles and load them as needed. This system simplifies configuring the training of LoRA adapters by providing predefined recommended setups and quick tunings based on available VRAM or training objectives. Presets are represented as JSON files containing fine-tuning parameters for the Side-Step training system (also referred to as training V2).

This page covers the following:

- How presets are implemented and managed programmatically.
- The seven built-in presets (recommended, high_quality, quick_test, and VRAM-specific presets).
- Where presets are stored in the repository.
- How to create and integrate custom presets.

---

## 1. Preset System Overview

The ACE-Step 1.5 training system (Side-Step) uses presets to encapsulate training parameters such as learning rate, batch size, epochs, optimizer settings, and more. These presets enable different training modes optimized for distinct hardware scenarios or quality requirements.

### How Presets are Used

- Presets are JSON configuration files loaded by the training CLI before starting training.
- They provide default values for the extensive list of CLI parameters, allowing simpler command lines.
- The training CLI supports loading and merging these presets with user overrides.

---

## 2. Built-in Presets

There are **seven built-in presets** available in the ACE-Step repository:

| Preset Name    | Description                                     |
|----------------|------------------------------------------------|
| `recommended`  | Balanced settings suitable for most users.      |
| `high_quality` | Settings that favor training quality over speed.|
| `quick_test`   | Minimal settings for a fast training test run. |
| `vram_4gb`     | Suitable for 4 GB VRAM GPU configurations.      |
| `vram_6gb`     | Suitable for 6 GB VRAM GPU configurations.      |
| `vram_8gb`     | Suitable for 8 GB VRAM GPU configurations.      |
| `vram_12gb`    | Suitable for 12 GB VRAM GPU configurations.     |

These presets provide practical starting points and help users select the appropriate training configuration based on their hardware VRAM and desired tradeoffs between speed and quality.

---

## 3. Preset Storage Location

Presets are stored as JSON files under the repository directory:

```
acestep/training_v2/cli/presets/
```

Typical preset file names:

- `recommended.json`
- `high_quality.json`
- `quick_test.json`
- `vram_4gb.json`
- `vram_6gb.json`
- `vram_8gb.json`
- `vram_12gb.json`

Each file contains a serialized dictionary of CLI-parameter keys and values representing training config options.

---

## 4. Implementation Details

### 4.1 Loading and Applying Presets

- The training CLI (via `train.py` or module entrypoints) accepts a `--preset` argument that denotes which built-in or custom preset to load.
- Preset JSON content is read and parsed into a Python `dict` containing parameter names and values.
- These parameter mappings are merged with any CLI arguments, allowing command-line overrides.

The integration is handled in the CLI argument parsing and config construction stages. The core function `build_configs()` (defined in `acestep/training_v2/cli/config_builder.py`) builds the final adapter and training configuration objects by reading preset parameters, resolving target modules, and applying overrides.

### 4.2 Config Construction Flow

```mermaid
flowchart TD
    CLI_Args["CLI Arguments / CLI Parser"]
    Preset_JSON["Preset JSON File"]
    Config_Builder["build_configs()"]
    Adapter_Config["AdapterConfig (LoRAConfigV2 or LoKRConfigV2)"]
    Training_Config["TrainingConfigV2"]

    CLI_Args --contains preset flag--> Preset_JSON
    CLI_Args --> Config_Builder
    Preset_JSON --> Config_Builder
    Config_Builder --> Adapter_Config
    Config_Builder --> Training_Config
```

- CLI arguments and preset JSON values enter the config builder.
- The builder resolves model configuration files, GPU detection, and target modules.
- Outputs are dataclass instances used downstream for fine-tuning orchestration.

### 4.3 Key Classes for Configurations

- `LoRAConfigV2` and `LoKRConfigV2`
  - Represent LoRA and LoKR adapter training parameters such as rank, alpha, dropout rates, decomposition flags, etc.
  - Constructed from preset or CLI parameters.

- `TrainingConfigV2`
  - Contains hyperparameters and runtime training options like learning rate, batch size, epochs, device info, scheduler type, CFG dropout ratio, etc.
  - Injects model-specific parameters from `config.json` such as timestep statistics.

These classes reside in `acestep/training_v2/configs.py` and are constructed in the CLI via `build_configs()` [acestep/training_v2/cli/config_builder.py:48-175]().

---

## 5. Built-in Preset Example

An example snippet (hypothetical) of `recommended.json` might look like:

```json
{
  "learning_rate": 0.0003,
  "batch_size": 16,
  "epochs": 10,
  "save_every": 1,
  "cfg_ratio": 0.15,
  "optimizer_type": "adamw",
  "scheduler_type": "cosine",
  "gradient_checkpointing": true,
  "offload_encoder": false,
  "num_workers": 4
}
```

This preset balances training speed and quality with default advanced features enabled.

---

## 6. Creating Custom Presets

Users may create their own preset JSON files by following these guidelines:

- Copy an existing preset as a template from `acestep/training_v2/cli/presets/`.
- Modify key/value pairs to match desired training parameters.
- Ensure parameter names match CLI argument names and the `TrainingConfigV2` and adapter config fields.
- Save the JSON file in a suitable directory.

### Loading Custom Presets

To use a custom preset, specify the full path to the JSON file as the `--preset` flag in the training CLI:

```bash
python train.py fixed --preset /path/to/custom_preset.json
```

This loads the preset, which can then be overridden by additional CLI flags.

### Merging Configuration Hierarchy

```mermaid
flowchart LR
    A[Built-in Preset] --> C[Preset Parameters Dict]
    B[Custom Preset File] --> C
    C --> D{Merge Parameters}
    E[Command-Line Arguments] --> D
    D --> F[Final Training Configuration Objects]

    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
```

- Built-in presets or custom presets generate the initial parameters.
- CLI flags (often user overrides) merge over them.
- Resulting config is passed to the trainer.

---

## 7. Code Illustration: Preset Loading in CLI

While no direct preset loading code snippet is shown, the function `build_configs()` incorporates the preset parameters. Presets reside as JSON dictionaries that the CLI parser reads and applies before validating and building final configs.

```python
# Pseudocode outline from build_configs()
def build_configs(args):
    # Read preset JSON if args.preset is set
    if args.preset:
        preset_params = load_json(args.preset)
        override_args_with_preset(preset_params)
    # Then read and resolve model config.json for timestep params
    # Detect GPU and device info
    # Resolve target modules for adapters
    # Build adapter config (LoRAConfigV2 or LoKRConfigV2)
    # Build TrainingConfigV2 with combined params
    return adapter_config, training_config
```

---

## 8. Summary Diagram: From Preset to Training Execution

```mermaid
graph TD
    subgraph Preset Management & Training Setup
        A[Preset JSON File (built-in or custom)]
        B[CLI Argument Parser]
        C[Config Builder: build_configs()]
        D[AdapterConfig (LoRAConfigV2 / LoKRConfigV2)]
        E[TrainingConfigV2]
        F[Load ACE-Step model checkpoint]
        G[Inject LoRA/LoKR adapters]
        H[Initialize FixedLoRATrainer]
        I[Run training loop (Fabric or basic)]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    D --> H
    E --> H
    F --> H
    H --> I
```

**Flow Description:**

- User selects or provides a preset file (`A`).
- CLI parser reads arguments and preset (`B`).
- `build_configs()` consumes CLI args and preset params to build config objects (`C`).
- Adapter and training configs are constructed (`D` and `E`).
- Model checkpoint is loaded (`F`).
- Adapters are injected into the model (`G`).
- Trainer is initialized with configs and model (`H`).
- Training is executed (`I`).

---

## Sources

- `acestep/training_v2/cli/args.py` (preset-related CLI argument groups and parsers) [acestep/training_v2/cli/args.py:9-77]()
- `acestep/training_v2/cli/config_builder.py` (config construction and preset merging) [acestep/training_v2/cli/config_builder.py:8-178]()
- `acestep/training_v2/cli/validation.py` (path and module validation supporting config loading) [acestep/training_v2/cli/validation.py:1-98]()
- `acestep/training_v2/trainer_fixed.py` (trainer orchestration, config usage) [acestep/training_v2/trainer_fixed.py:70-180]()
- `acestep/training_v2/fixed_lora_module.py` (adapter injection and training config fields) [acestep/training_v2/fixed_lora_module.py:134-359]()

---

# End of section 6.6.2: Preset Management & Built-in Presets

---

