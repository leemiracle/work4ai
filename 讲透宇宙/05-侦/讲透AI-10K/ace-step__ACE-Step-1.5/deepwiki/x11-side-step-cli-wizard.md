<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · extra page Side-Step CLI & Wizard · fetched 2026-11-19 -->

# 6.6.1. Side-Step CLI & Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [acestep/training_v2/__init__.py](acestep/training_v2/__init__.py)
- [acestep/training_v2/cli/__init__.py](acestep/training_v2/cli/__init__.py)
- [acestep/training_v2/cli/args.py](acestep/training_v2/cli/args.py)
- [acestep/training_v2/cli/common.py](acestep/training_v2/cli/common.py)
- [acestep/training_v2/cli/config_builder.py](acestep/training_v2/cli/config_builder.py)
- [acestep/training_v2/cli/train_fixed.py](acestep/training_v2/cli/train_fixed.py)
- [acestep/training_v2/cli/train_fixed_standalone_test.py](acestep/training_v2/cli/train_fixed_standalone_test.py)
- [acestep/training_v2/cli/train_vanilla.py](acestep/training_v2/cli/train_vanilla.py)
- [acestep/training_v2/cli/validation.py](acestep/training_v2/cli/validation.py)
- [acestep/training_v2/configs.py](acestep/training_v2/configs.py)
- [acestep/training_v2/estimate.py](acestep/training_v2/estimate.py)
- [acestep/training_v2/gpu_utils.py](acestep/training_v2/gpu_utils.py)
- [acestep/training_v2/make_test_fixtures.py](acestep/training_v2/make_test_fixtures.py)
- [acestep/training_v2/model_discovery.py](acestep/training_v2/model_discovery.py)
- [acestep/training_v2/model_loader.py](acestep/training_v2/model_loader.py)
- [acestep/training_v2/optim.py](acestep/training_v2/optim.py)
- [acestep/training_v2/preprocess.py](acestep/training_v2/preprocess.py)
- [acestep/training_v2/tensorboard_utils.py](acestep/training_v2/tensorboard_utils.py)
- [acestep/training_v2/trainer_vanilla.py](acestep/training_v2/trainer_vanilla.py)
- [acestep/training_v2/ui/flows.py](acestep/training_v2/ui/flows.py)
- [acestep/training_v2/ui/flows_estimate.py](acestep/training_v2/ui/flows_estimate.py)
- [acestep/training_v2/ui/wizard.py](acestep/training_v2/ui/wizard.py)
- [docs/en/Large_Scale_SFT_Training_Guide.md](docs/en/Large_Scale_SFT_Training_Guide.md)
- [train.py](train.py)

</details>



The Side-Step training system (located in `acestep/training_v2/` [acestep/training_v2/:1-1]()) provides a command-line interface (CLI) and an interactive wizard for fine-tuning ACE-Step models using LoRA/LoKR adapters. This page details the `train.py` CLI entry point, its subcommands, the interactive wizard, and a reference for all training parameters.

## CLI Entry Point: `train.py`

The primary entry point for the Side-Step training system is the `train.py` script [train.py:1-23](). It supports two main modes of operation:

1.  **Direct CLI Mode**: When invoked with a subcommand (e.g., `python train.py fixed ...`), it executes the specified subcommand and exits [train.py:121-125]().
2.  **Interactive Wizard Mode**: When invoked without any arguments (e.g., `python train.py`), it launches an interactive wizard session loop, allowing users to preprocess data, train models, and manage presets without restarting the script [train.py:127-139]().

The `train.py` script also handles logging setup, directing output to both the console and a `sidestep.log` file [train.py:35-55](). It includes a `_cleanup_gpu()` function to release GPU memory between operations, which is crucial for managing resources in the interactive session loop [train.py:68-76]().

### CLI Structure and Dispatch

The `_dispatch()` function [train.py:80-110]() is responsible for routing parsed command-line arguments to the appropriate subcommand runner. It first checks for a `--preprocess` flag [train.py:87-88]() (used in the wizard flow), then validates paths using `validate_paths()` [train.py:93-94](), and finally calls the specific runner function based on the `subcommand` argument.

```mermaid
graph TD
    A[train.py execution] --> B{Arguments provided?};
    B -- No arguments --> C[Interactive Wizard Mode];
    B -- Subcommand/Args --> D[Direct CLI Mode];

    C --> E[run_wizard_session()];
    E -- Yields argparse.Namespace --> F[Loop: _dispatch(args)];
    F -- Success --> G[Cleanup GPU];
    F -- Failure --> H[Log Error];
    G --> E;
    H --> E;

    D --> I[build_root_parser()];
    I --> J[parser.parse_args()];
    J --> K[_dispatch(args)];
    K -- Success --> L[Exit 0];
    K -- Failure --> M[Exit 1];

    subgraph _dispatch(args)
        N{args.preprocess?};
        N -- Yes --> O[_run_preprocess(args)];
        N -- No --> P{validate_paths(args)};
        P -- No --> Q[Return 1];
        P -- Yes --> R{args.subcommand};
        R -- "vanilla" --> S[run_vanilla(args)];
        R -- "fixed" --> T[run_fixed(args)];
        R -- "estimate" --> U[_run_estimate(args)];
        R -- Unknown --> V[Return 1];
    end
```
Sources: [train.py:1-23](), [train.py:35-55](), [train.py:68-76](), [train.py:80-110](), [train.py:121-125](), [train.py:127-139]()

## Interactive Wizard

The interactive wizard is launched when `train.py` is executed without any command-line arguments [train.py:127-139](). It provides a user-friendly, menu-driven interface for various training-related tasks. The wizard operates in a session loop, allowing users to perform multiple actions sequentially without restarting the script [acestep/training_v2/ui/wizard.py:44-97]().

The `run_wizard_session()` function [acestep/training_v2/ui/wizard.py:44-97]() manages this loop. It first displays a banner [acestep/training_v2/ui/wizard.py:53](), then ensures first-time setup is complete [acestep/training_v2/ui/wizard.py:56](), and then enters a loop presenting the main menu. Each user selection results in an `argparse.Namespace` object being yielded, which is then dispatched by `train.py`'s `_dispatch()` function [train.py:131-133]().

A key feature of the wizard is its ability to chain operations. For example, after preprocessing audio files, the wizard offers to directly proceed to training using the newly generated tensors [acestep/training_v2/ui/wizard.py:76-97]().

### Main Menu Options

The `_main_menu()` function [acestep/training_v2/ui/wizard.py:101-151]() presents the following options:

*   **Train a LoRA (PEFT)**: Initiates the LoRA training flow.
*   **Train a LoKR (LyCORIS)**: Initiates the LoKR training flow.
*   **Preprocess audio into tensors**: Starts the audio preprocessing pipeline.
*   **Manage presets**: Allows users to save, load, and delete training configurations.
*   **Settings**: Provides access to global settings like checkpoint paths and default modes.
*   **Experimental**: Access to beta features.
*   **Exit**: Terminates the wizard.

When selecting a training option (LoRA or LoKR), the wizard further prompts the user to choose between "Corrected (recommended)" or "Vanilla (original behavior)" training modes via `_training_mode_submenu()` [acestep/training_v2/ui/wizard.py:145-148]().

```mermaid
graph TD
    A[run_wizard_session()] --> B[show_banner()];
    B --> C[_ensure_first_run_done()];
    C --> D{Loop: _main_menu()};
    D -- "Exit" --> E[End Session];
    D -- "Manage presets" --> F[manage_presets_menu()];
    F --> D;
    D -- "Settings" --> G[_run_settings_editor()];
    G --> D;
    D -- "Experimental" --> H[experimental_menu()];
    H -- Result --> I[Yield argparse.Namespace];
    H -- "Back" --> D;
    D -- "Preprocess" --> J[wizard_preprocess()];
    J --> K[Yield argparse.Namespace];
    K --> L{is_preprocess and tensor_output?};
    L -- Yes --> M[Ask "Train on these tensors now?"];
    M -- Yes --> N[Choose adapter type (LoRA/LoKR)];
    N --> O[Choose training mode (fixed/vanilla)];
    O --> P[wizard_train()];
    P --> Q[Yield argparse.Namespace];
    Q --> D;
    N -- "Back" --> D;
    M -- No --> D;
    D -- "Train LoRA/LoKR" --> O;
    O --> P;
    P --> Q;
    Q --> D;
```
Sources: [train.py:127-139](), [train.py:131-133](), [acestep/training_v2/ui/wizard.py:44-97](), [acestep/training_v2/ui/wizard.py:53](), [acestep/training_v2/ui/wizard.py:56](), [acestep/training_v2/ui/wizard.py:76-97](), [acestep/training_v2/ui/wizard.py:101-151](), [acestep/training_v2/ui/wizard.py:145-148]()

## Subcommands

The `train.py` CLI supports three main subcommands: `fixed`, `vanilla`, and `estimate`. These are defined in `acestep/training_v2/cli/args.py` [acestep/training_v2/cli/args.py:99-151]() and handled by the `_dispatch()` function in `train.py` [train.py:96-105]().

### `fixed` Subcommand

The `fixed` subcommand initiates the corrected training process. This mode addresses issues present in the original training implementation, specifically regarding continuous timestep sampling and CFG dropout.

*   **Purpose**: Corrected training with continuous timesteps and CFG dropout [acestep/training_v2/cli/args.py:110-111]().
*   **Implementation**: Uses `FixedLoRATrainer` [acestep/training_v2/cli/train_fixed.py:35]() which implements:
    *   Continuous logit-normal timestep sampling via `sample_timesteps()`.
    *   CFG dropout (`cfg_ratio=0.15`) using `model.null_condition_emb`.
    *   `r = t` (`use_meanflow=False`).
    *   Reads `timestep_mu`, `timestep_sigma`, `data_proportion` from the model's `config.json` [acestep/training_v2/cli/train_fixed.py:1-12]().
*   **Entry Point**: `run_fixed()` in `acestep/training_v2/cli/train_fixed.py` [acestep/training_v2/cli/train_fixed.py:49-132]().
*   **Standalone Usage**: Can be invoked directly as `python -m acestep.training_v2.cli.train_fixed` [acestep/training_v2/cli/train_fixed.py:19-20]().

### `vanilla` Subcommand

The `vanilla` subcommand provides backward compatibility by reproducing the original (bugged) training behavior. This is useful for comparing results or continuing training from older checkpoints.

*   **Purpose**: Reproduce existing (bugged) training for backward compatibility [acestep/training_v2/cli/args.py:104-105]().
*   **Implementation**: Uses `VanillaTrainer` [acestep/training_v2/trainer_vanilla.py:82-83]() which wraps the original `LoRATrainer` [acestep/training_v2/trainer_vanilla.py:21]() and provides a shim for compatibility [acestep/training_v2/trainer_vanilla.py:60-79]().
*   **Entry Point**: `run_vanilla()` in `acestep/training_v2/cli/train_vanilla.py`.

### `estimate` Subcommand

The `estimate` subcommand performs a gradient sensitivity analysis without actually performing any training. This can be used to understand how different parameters affect the model's gradients.

*   **Purpose**: Gradient sensitivity analysis (no training) [acestep/training_v2/cli/args.py:120-121]().
*   **Implementation**: Loads the model and dataset, then performs forward passes to calculate and analyze gradients.
*   **Entry Point**: `_run_estimate()` in `train.py` [train.py:205-207]().

## Preprocessing (`--preprocess`)

Both the CLI and the wizard support a preprocessing step to convert raw audio files into `.pt` tensor files suitable for training. This is a two-pass pipeline designed to minimize peak VRAM usage [acestep/training_v2/preprocess.py:1-7]().

The `_run_preprocess()` function [train.py:148-203]() handles the preprocessing logic. It takes `audio_dir` (for scanning audio files) or `dataset_json` (for rich metadata) as input, along with an `output_dir` for the generated tensors [train.py:151-153]().

**Preprocessing Passes**:
1.  **Pass 1 (Light ~3 GB)**: Loads VAE and Text Encoder to generate intermediate `.tmp.pt` files [acestep/training_v2/preprocess.py:119-131]().
2.  **Pass 2 (Heavy ~6 GB)**: Loads the DiT encoder to process the intermediate files into final `.pt` tensors [acestep/training_v2/preprocess.py:134-143]().

The `preprocess_audio_files()` function in `acestep/training_v2/preprocess.py` [acestep/training_v2/preprocess.py:46-88]() orchestrates this process, including audio file discovery, metadata loading, and VAE/text encoding.

```mermaid
graph TD
    A[Start Preprocessing] --> B{Input: audio_dir or dataset_json?};
    B -- audio_dir --> C[Discover audio files from directory];
    B -- dataset_json --> D[Discover audio files from JSON];
    C --> E[Load sample metadata];
    D --> E;
    E --> F[Pass 1: VAE + Text Encoder];
    F --> G[Generate intermediate .tmp.pt files];
    G --> H[Unload VAE + Text Encoder];
    H --> I[Pass 2: DiT Encoder];
    I --> J[Generate final .pt files];
    J --> K[Unload DiT Encoder];
    K --> L[Preprocessing Complete];
```
Sources: [acestep/training_v2/preprocess.py:1-7](), [acestep/training_v2/preprocess.py:46-88](), [acestep/training_v2/preprocess.py:119-131](), [acestep/training_v2/preprocess.py:134-143](), [train.py:148-203]()

## Settings Wizard Reference

The wizard's "Settings" menu option allows users to configure global parameters. This is handled by `_run_settings_editor()` [acestep/training_v2/ui/wizard.py:184-190](), which uses `run_settings_editor()` from `acestep/training_v2/ui/flows_setup.py` to present an interactive editor. Any changes are saved via `save_settings()` [acestep/training_v2/ui/wizard.py:188]().

The settings typically include:

*   **Checkpoint Directory**: Path to the root directory containing ACE-Step model checkpoints.
*   **Default Model Variant**: The default model (e.g., `turbo`, `base`, `sft`) to use for training.
*   **Default Device**: The default computing device (`auto`, `cuda`, `cpu`, `mps`, `xpu`).
*   **Default Precision**: The default floating-point precision (`auto`, `bf16`, `fp16`, `fp32`).
*   **Vanilla Mode**: A boolean flag to enable/disable the original (bugged) training behavior by default.

These settings are persisted and loaded on subsequent runs, providing a consistent user experience.

## Training Parameters Reference

The following tables detail the various parameters available for configuring training, categorized by their function. These parameters can be set via command-line arguments or interactively through the wizard.

### Common Training Arguments (`_add_common_training_args`)

These arguments are shared across both `vanilla` and `fixed` training subcommands [acestep/training_v2/cli/args.py:221-300]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--checkpoint-dir` | `str` | (required) | Path to checkpoints root directory. |
| `--model-variant` | `str` | `turbo` | Model variant or subfolder name (e.g., `turbo`, `base`, `sft`). |
| `--base-model` | `str` | `None` | Base model a fine-tune was trained from (e.g., `turbo`, `base`, `sft`). Used to condition timestep sampling. Auto-detected for official models. |
| `--dataset-dir` | `str` | (required) | Directory containing preprocessed `.pt` files. |
| `--output-dir` | `str` | `./lora_output` | Directory to save LoRA weights and logs. |
| `--log-dir` | `str` | `None` | Directory for TensorBoard logs (defaults to `output_dir/runs`). |
| `--resume-from` | `str` | `None` | Path to a LoRA checkpoint to resume training from. |
| `--rank` | `int` | `64` | LoRA rank (r). |
| `--alpha` | `int` | `128` | LoRA alpha. |
| `--dropout` | `float` | `0.0` | LoRA dropout. |
| `--bias` | `str` | `none` | LoRA bias type (`none`, `all`, `lora_only`). |
| `--target-modules` | `list[str]` | `all` | Comma-separated list of modules to target (e.g., `to_q,to_k`). `all` targets `to_q,to_k,to_v,to_out.0`. |
| `--attention-type` | `str` | `both` | Attention type to target (`self`, `cross`, `both`). |
| `--learning-rate` | `float` | `1e-4` | Learning rate. |
| `--batch-size` | `int` | `1` | Batch size per device. |
| `--gradient-accumulation` | `int` | `4` | Number of steps to accumulate gradients before updating. |
| `--epochs` | `int` | `100` | Number of training epochs. |
| `--warmup-steps` | `int` | `500` | Number of warmup steps for the scheduler. |
| `--weight-decay` | `float` | `0.01` | Weight decay. |
| `--max-grad-norm` | `float` | `1.0` | Max gradient norm for clipping. |
| `--seed` | `int` | `42` | Random seed. |
| `--save-every` | `int` | `10` | Save checkpoint every N epochs. |
| `--num-workers` | `int` | `4` | DataLoader workers (0 on Windows). |
| `--pin-memory` | `bool` | `True` | Pin CUDA memory for DataLoader. |
| `--prefetch-factor` | `int` | `2` | Number of batches to prefetch. |
| `--persistent-workers` | `bool` | `False` | Keep DataLoader workers alive between epochs. |
| `--log-every` | `int` | `10` | Log training metrics every N steps. |
| `--log-heavy-every` | `int` | `100` | Log heavy metrics (e.g., sample audio) every N steps. |
| `--sample-every-n-epochs` | `int` | `0` | Generate sample audio every N epochs (0 to disable). |

Sources: [acestep/training_v2/cli/args.py:221-300]()

### Device / Platform Arguments (`_add_device_args`)

These arguments control hardware and precision settings [acestep/training_v2/cli/args.py:190-218]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--device` | `str` | `auto` | Device: `auto`, `cuda`, `cuda:0`, `mps`, `xpu`, `cpu`. |
| `--precision` | `str` | `auto` | Precision: `auto`, `bf16`, `fp16`, `fp32`. |
| `--num-devices` | `int` | `1` | Number of GPUs for DDP training. |
| `--strategy` | `str` | `auto` | Distributed strategy: `auto` or `ddp`. |

Sources: [acestep/training_v2/cli/args.py:190-218]()

### LoKR Specific Arguments (`_add_lokr_args`)

These arguments are specific to LoKR (LyCORIS) adapter training [acestep/training_v2/cli/args.py:303-319]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--lokr-linear-dim` | `int` | `64` | LoKR linear dimension. |
| `--lokr-linear-alpha` | `int` | `128` | LoKR linear alpha. |
| `--lokr-factor` | `int` | `-1` | LoKR factor (-1 for auto). |
| `--lokr-decompose-both` | `bool` | `False` | Decompose both weight and bias. |
| `--lokr-use-tucker` | `bool` | `False` | Use Tucker decomposition. |
| `--lokr-use-scalar` | `bool` | `False` | Use scalar for LoKR. |
| `--lokr-weight-decompose` | `bool` | `False` | Decompose weights. |

Sources: [acestep/training_v2/cli/args.py:303-319]()

### Fixed Training Specific Arguments (`_add_fixed_args`)

These arguments are specific to the `fixed` (corrected) training subcommand [acestep/training_v2/cli/args.py:322-338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--cfg-ratio` | `float` | `0.15` | Classifier-free guidance dropout ratio. |
| `--optimizer-type` | `str` | `adamw` | Optimizer type (`adamw`, `lion`, `adafactor`). |
| `--scheduler-type` | `str` | `cosine` | Learning rate scheduler type (`cosine`, `linear`, `constant`). |
| `--gradient-checkpointing` | `bool` | `True` | Enable gradient checkpointing to save VRAM. |
| `--offload-encoder` | `bool` | `False` | Offload text encoder to CPU to save VRAM. |

Sources: [acestep/training_v2/cli/args.py:322-338]()

### Preprocessing Arguments (`_add_preprocess_args`)

These arguments are used when performing the preprocessing step [acestep/training_v2/cli/args.py:338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--preprocess` | `bool` | `False` | Run preprocessing instead of training. |
| `--audio-dir` | `str` | `None` | Directory containing raw audio files. |
| `--dataset-json` | `str` | `None` | Path to a dataset JSON file with metadata. |
| `--tensor-output` | `str` | `None` | Directory to save preprocessed `.pt` files. |
| `--max-duration` | `float` | `240.0` | Maximum audio duration in seconds. |

Sources: [acestep/training_v2/cli/args.py:338]()

### Estimation Arguments (`_add_estimation_args`)

These arguments are specific to the `estimate` subcommand [acestep/training_v2/cli/args.py:338]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--estimate-batches` | `int` | `10` | Number of batches to use for estimation. |
| `--top-k` | `int` | `10` | Display top K most sensitive modules. |
| `--threshold` | `float` | `0.001` | Minimum gradient magnitude to consider. |

Sources: [acestep/training_v2/cli/args.py:338]()

### General CLI Arguments

These are general arguments available across the main `train.py` script [acestep/training_v2/cli/args.py:50-61](), [acestep/training_v2/cli/args.py:87-96]().

| Argument | Type | Default | Description |
| :------- | :--- | :------ | :---------- |
| `--plain` | `bool` | `False` | Disable Rich output; use plain text. |
| `--yes`, `-y` | `bool` | `False` | Skip the confirmation prompt and start immediately. |

Sources: [acestep/training_v2/cli/args.py:50-61](), [acestep/training_v2/cli/args.py:87-96]()

---

