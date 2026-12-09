<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 11 Configuration System · fetched 2026-12-09 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [train_ddp.py](train_ddp.py)
- [utils/settings.py](utils/settings.py)

</details>



The configuration system provides a unified framework for controlling all aspects of the Music Source Separation Training codebase through YAML files and command-line arguments. It handles model selection, training hyperparameters, data pipeline settings, augmentation policies, and inference options across single-GPU, distributed, and Accelerate-based training modes.

For detailed information about specific configuration sections and their parameters, see [Configuration File Structure](#11.1). For model-specific configuration details, see [Model-Specific Configurations](#11.2).

## Configuration Architecture

The configuration system operates on a multi-layer architecture that merges settings from multiple sources and distributes them to different system components.

```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        YAML["YAML Files<br/>configs/*.yaml"]
        CLI["Command-Line Arguments<br/>sys.argv"]
        Defaults["In-Code Defaults<br/>parser.add_argument defaults"]
    end
    
    subgraph Parsers["Argument Parsers"]
        ParseTrain["parse_args_train()<br/>utils/settings.py:18-120"]
        ParseValid["parse_args_valid()<br/>utils/settings.py:123-174"]
        ParseInfer["parse_args_inference()<br/>utils/settings.py:177-229"]
    end
    
    subgraph ConfigLoader["Configuration Loader"]
        LoadConfig["load_config()<br/>utils/settings.py:242-271"]
        OmegaConf["OmegaConf<br/>For HTDemucs"]
        ConfigDict["ConfigDict<br/>For other models"]
    end
    
    subgraph ModelFactory["Model Factory"]
        GetModel["get_model_from_config()<br/>utils/settings.py:274-375"]
        ModelInst["Model Instantiation<br/>16+ architectures"]
    end
    
    subgraph SystemComponents["System Components"]
        DataPipe["Data Pipeline<br/>MSSDataset + DataLoader"]
        Optimizer["Optimizer & Scheduler<br/>get_optimizer, get_scheduler"]
        Loss["Loss Functions<br/>choice_loss"]
        Metrics["Metrics<br/>get_metrics"]
        WandB["Experiment Tracking<br/>wandb_init"]
    end
    
    YAML --> ParseTrain
    YAML --> ParseValid
    YAML --> ParseInfer
    CLI --> ParseTrain
    CLI --> ParseValid
    CLI --> ParseInfer
    Defaults --> ParseTrain
    Defaults --> ParseValid
    Defaults --> ParseInfer
    
    ParseTrain --> LoadConfig
    ParseValid --> LoadConfig
    ParseInfer --> LoadConfig
    
    LoadConfig --> OmegaConf
    LoadConfig --> ConfigDict
    OmegaConf --> GetModel
    ConfigDict --> GetModel
    
    GetModel --> ModelInst
    
    ParseTrain --> DataPipe
    ParseTrain --> Optimizer
    ParseTrain --> Loss
    ParseTrain --> Metrics
    ParseTrain --> WandB
    ParseInfer --> DataPipe
    ParseValid --> Metrics
```

**Sources:** [utils/settings.py:18-229](), [utils/settings.py:242-375]()

## Configuration Flow and Priority

The system merges configuration from three sources with decreasing priority: command-line arguments override YAML config values, which override in-code defaults.

```mermaid
graph LR
    subgraph Priority["Configuration Priority (Highest to Lowest)"]
        CLI["1. CLI Arguments<br/>--model_type mel_band_roformer<br/>--batch_size 8"]
        YAML["2. YAML Config<br/>training.batch_size: 4<br/>model.dim: 384"]
        Default["3. Code Defaults<br/>parser default values"]
    end
    
    CLI --> Merge["Merge Process<br/>args_dict.update()"]
    YAML --> Merge
    Default --> Merge
    
    Merge --> Final["argparse.Namespace<br/>Final configuration"]
    
    Final --> TrainScript["train.py"]
    Final --> ValidScript["valid.py"]
    Final --> InferScript["inference.py"]
    Final --> DDPScript["train_ddp.py"]
    Final --> AccelScript["train_accelerate.py"]
```

**Sources:** [utils/settings.py:105-111](), [utils/settings.py:166-172](), [utils/settings.py:220-226]()

## Training Configuration Parser

The `parse_args_train()` function constructs the argument parser for all training-related configuration. It accepts either command-line arguments or a dictionary override.

### Key Training Arguments

| Argument Group | Key Parameters | Purpose |
|---|---|---|
| **Model Selection** | `--model_type`, `--config_path` | Specify architecture and config file |
| **Checkpoint Management** | `--start_check_point`, `--load_optimizer`, `--load_scheduler`, `--load_epoch` | Control checkpoint loading behavior |
| **Data Paths** | `--data_path`, `--valid_path`, `--dataset_type` | Dataset locations and organization type (1-7) |
| **Resources** | `--device_ids`, `--num_workers`, `--pin_memory` | GPU selection and data loading config |
| **Loss Configuration** | `--loss`, `--masked_loss_coef`, `--l1_loss_coef`, `--multistft_loss_coef` | Loss functions and their weights |
| **Metrics** | `--metrics`, `--metric_for_scheduler` | Evaluation metrics and scheduler metric |
| **Experiment Tracking** | `--wandb_key`, `--wandb_offline` | Weights & Biases integration |
| **LoRA Training** | `--train_lora_peft`, `--train_lora_loralib`, `--lora_checkpoint_peft` | LoRA fine-tuning options |

**Function Signature:**
```python
def parse_args_train(dict_args: Union[argparse.Namespace, Dict, None]) -> argparse.Namespace
```

**Special Behavior:**

1. **Automatic Loss Selection:** For Roformer and Conformer models, the parser automatically sets internal loss functions unless `--use_standard_loss` is specified [utils/settings.py:116-119]().

2. **Metric Validation:** Ensures `metric_for_scheduler` is included in the metrics list [utils/settings.py:113-114]().

3. **Dictionary Override:** When `dict_args` is provided, it creates an empty parser namespace and updates it with the dictionary, allowing programmatic configuration [utils/settings.py:105-111]().

**Sources:** [utils/settings.py:18-120](), [README.md:55]()

## Validation Configuration Parser

The `parse_args_valid()` function handles validation-specific configuration, focusing on model selection, data paths, output options, and metrics.

### Key Validation Arguments

| Parameter | Default | Description |
|---|---|---|
| `--model_type` | `'mdx23c'` | Model architecture identifier |
| `--config_path` | Required | Path to YAML config file |
| `--start_check_point` | `''` | Model checkpoint path |
| `--valid_path` | Required | Validation dataset path(s) |
| `--store_dir` | `''` | Directory to save separated audio |
| `--draw_spectro` | `0` | Seconds of spectrogram to generate (0 disables) |
| `--device_ids` | `[0]` | GPU device list |
| `--extension` | `'wav'` | Audio file extension for validation |
| `--use_tta` | `False` | Enable test-time augmentation |
| `--metrics` | `['sdr']` | List of evaluation metrics |

The validation parser supports the same LoRA checkpoint parameters as training for evaluating LoRA-tuned models.

**Sources:** [utils/settings.py:123-174]()

## Inference Configuration Parser

The `parse_args_inference()` function provides configuration for production inference tasks, including input/output handling and format options.

### Key Inference Arguments

| Parameter | Default | Description |
|---|---|---|
| `--input_folder` | Required | Directory containing mixtures to process |
| `--store_dir` | `''` | Output directory for separated stems |
| `--extract_instrumental` | `False` | Compute instrumental as mixture - vocals |
| `--flac_file` | `False` | Output FLAC instead of WAV |
| `--pcm_type` | `'FLOAT'` | PCM encoding: `PCM_16`, `PCM_24`, or `FLOAT` |
| `--filename_template` | `'{file_name}/{instr}'` | Output path template with placeholders |
| `--force_cpu` | `False` | Force CPU inference even with GPU available |
| `--disable_detailed_pbar` | `False` | Disable detailed progress bars |

**PCM Type Validation:** The parser validates PCM subtypes against available codecs using `soundfile` and falls back to defaults if necessary [utils/settings.py:232-239]().

**Template Variables:** The `filename_template` supports placeholders: `{file_name}`, `{instr}`, `{dir_name}`, `{model_type}`, `{start_time}` for flexible output organization.

**Sources:** [utils/settings.py:177-229](), [README.md:74]()

## Configuration Loading

The `load_config()` function reads YAML configuration files and returns either an `OmegaConf` object (for HTDemucs) or a `ConfigDict` (for all other models).

```mermaid
graph TB
    ConfigPath["config_path<br/>File path to YAML"]
    ModelType["model_type<br/>Architecture identifier"]
    
    ConfigPath --> LoadFunc["load_config()<br/>utils/settings.py:242-271"]
    ModelType --> LoadFunc
    
    LoadFunc --> TypeCheck{"model_type == 'htdemucs'?"}
    
    TypeCheck -->|Yes| OmegaLoad["OmegaConf.load()<br/>Returns OmegaConf"]
    TypeCheck -->|No| YAMLLoad["yaml.load()<br/>Returns ConfigDict"]
    
    OmegaLoad --> ConfigObj["config<br/>Configuration object"]
    YAMLLoad --> ConfigObj
    
    ConfigObj --> GetModel["get_model_from_config()<br/>Model instantiation"]
```

**Error Handling:** The function raises `FileNotFoundError` if the config path is invalid and `ValueError` for parsing errors [utils/settings.py:268-271]().

**Sources:** [utils/settings.py:242-271]()

## Model Factory Integration

The `get_model_from_config()` function bridges configuration to model instantiation, supporting 16+ architectures through a unified interface.

### Model Type Resolution

The function first loads the configuration, then checks if `config.training.model_type` overrides the provided `model_type` parameter [utils/settings.py:298-299](). This allows configurations to specify their own model type.

### Model Instantiation by Type

| Model Type | Module Path | Class/Function | Config Format |
|---|---|---|---|
| `mdx23c` | `models.mdx23c_tfc_tdf_v3` | `TFC_TDF_net` | ConfigDict |
| `htdemucs` | `models.demucs4ht` | `get_model` | OmegaConf |
| `mel_band_roformer` | `models.bs_roformer` | `MelBandRoformer` | `**dict(config.model)` |
| `bs_roformer` | `models.bs_roformer` | `BSRoformer` | `**dict(config.model)` |
| `bs_conformer` | `models.bs_roformer` | `BSConformer` | `**dict(config.model)` |
| `mel_band_conformer` | `models.bs_roformer` | `MelBandConformer` | `**dict(config.model)` |
| `bs_mamba2` | `models.bs_mamba2_code.bs_mamba2` | `BSMamba2Model` | `**dict(config.model)` |
| `scnet` | `models.scnet` | `SCNet` | `**dict(config.model)` |
| `bandit` | `models.bandit.core.model` | `MultiMaskMultiSourceBandSplitRNNSimple` | `**config.model` |
| `apollo` | `models.look2hear.models` | `BaseModel.apollo` | `**config.model` |

The function returns a tuple of `(model, config)` for subsequent use in training/inference pipelines [utils/settings.py:375]().

**Sources:** [utils/settings.py:274-375](), [README.md:10-26]()

## Configuration Sections

YAML configuration files are organized into five primary sections that control different system aspects:

```mermaid
graph TB
    YAMLFile["YAML Config File<br/>configs/*.yaml"]
    
    YAMLFile --> Audio["audio:<br/>chunk_size, sample_rate<br/>n_fft, hop_length<br/>num_channels, min_mean_abs"]
    YAMLFile --> Model["model:<br/>Architecture-specific params<br/>dim, depth, heads, etc."]
    YAMLFile --> Training["training:<br/>batch_size, lr, optimizer<br/>num_epochs, patience<br/>instruments, grad_clip"]
    YAMLFile --> Augment["augmentations:<br/>enable, loudness, mixup<br/>channel operations<br/>instrument-specific"]
    YAMLFile --> Inference["inference:<br/>batch_size, num_overlap<br/>dim_t, normalize"]
    
    Audio --> DataPipe["Data Pipeline<br/>MSSDataset"]
    Model --> ModelInst["Model Instance"]
    Training --> TrainLoop["Training Loop"]
    Training --> OptSched["Optimizer & Scheduler"]
    Augment --> AugPipe["Augmentation Pipeline"]
    Inference --> InferPipe["Inference Pipeline"]
```

**Sources:** [configs/config_vocals_scnet.yaml:1-80](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

### Audio Section

Controls STFT parameters, chunk sizing, and audio processing:

- `chunk_size`: Training chunk length in samples (e.g., 352800 = 8 seconds at 44.1kHz)
- `sample_rate`: Target sample rate for all audio (typically 44100)
- `n_fft`, `hop_length`, `win_length`: STFT window parameters
- `num_channels`: Stereo (2) or mono (1) processing
- `min_mean_abs`: Minimum loudness threshold for chunk filtering

### Model Section

Architecture-specific hyperparameters vary by model type. Common parameters include:

- `dim`: Model dimension/width
- `depth`: Number of transformer/processing layers
- `num_stems`: Number of output stems to separate
- `stereo`: Enable stereo processing
- Model-specific: `heads`, `attn_dropout`, `ff_dropout`, `flash_attn`, etc.

For detailed model-specific configurations, see [Model-Specific Configurations](#11.2).

### Training Section

Controls the training loop, optimization, and experiment management:

| Parameter | Type | Description |
|---|---|---|
| `batch_size` | int | Batch size per GPU |
| `gradient_accumulation_steps` | int | Steps to accumulate before optimizer update |
| `lr` | float | Learning rate (e.g., 1.0e-05) |
| `optimizer` | str | Optimizer type: `adam`, `adamw`, `radam`, `prodigy`, etc. |
| `num_epochs` | int | Maximum training epochs (typically 1000) |
| `patience` | int | Epochs without improvement before LR reduction |
| `reduce_factor` | float | LR reduction factor (e.g., 0.95) |
| `instruments` | list[str] | List of target instruments |
| `ema_momentum` | float | EMA weight averaging momentum (0.999) |
| `use_amp` | bool | Enable automatic mixed precision |
| `other_fix` | bool | Verify "other" stem is instrumental |

**Sources:** [configs/config_vocals_scnet.yaml:42-61](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:45-73]()

### Augmentations Section

Configures data augmentation policies with hierarchical structure:

```yaml
augmentations:
  enable: true
  loudness: true
  loudness_min: 0.5
  loudness_max: 1.5
  mixup: true
  mixup_probs: !!python/tuple [0.2, 0.02]
  mixup_loudness_min: 0.5
  mixup_loudness_max: 1.5
  all:
    channel_shuffle: 0.5
    random_inverse: 0.1
    random_polarity: 0.5
```

The `all` subsection applies to all instruments with specified probabilities. For instrument-specific augmentations, see [Data Augmentation](#7.2).

**Sources:** [configs/config_musdb18_mel_band_roformer_all_stems.yaml:76-92]()

### Inference Section

Controls inference behavior for chunk-based processing:

- `batch_size`: Number of chunks to process simultaneously
- `dim_t`: Time dimension for chunk processing (typically 256)
- `num_overlap`: Number of overlapping chunks (2-4) for smoother reconstruction
- `normalize`: Enable/disable audio normalization before inference

**Sources:** [configs/config_vocals_scnet.yaml:75-79](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:94-97]()

## Environment Initialization

The configuration system includes environment setup functions that ensure reproducibility and proper runtime configuration.

### Single-GPU Environment

The `initialize_environment()` function sets up the environment for single-GPU training:

```mermaid
graph LR
    InitEnv["initialize_environment()<br/>utils/settings.py:475-497"]
    
    InitEnv --> Seed["manual_seed()<br/>Set random seeds<br/>Python, NumPy, PyTorch"]
    InitEnv --> CUDNN["CUDNN Config<br/>deterministic=False<br/>benchmark=True"]
    InitEnv --> MP["Multiprocessing<br/>set_start_method('spawn')"]
    InitEnv --> Dir["Create Directory<br/>os.makedirs(results_path)"]
```

**Sources:** [utils/settings.py:475-497]()

### Distributed Environment

The `initialize_environment_ddp()` function configures multi-GPU distributed training:

1. **Seed Randomization:** Adds time component to seed to ensure different processes have unique seeds [utils/settings.py:518]()
2. **DDP Setup:** Calls `setup_ddp()` to initialize process group [utils/settings.py:519]()
3. **Multiprocessing:** Forces spawn method with `force=True` to prevent context errors [utils/settings.py:523]()

The `setup_ddp()` function configures the distributed process group:

- Sets `MASTER_ADDR='localhost'` and `MASTER_PORT` from seed [utils/settings.py:612-613]()
- Attempts NCCL backend first (GPU-optimized), falls back to Gloo [utils/settings.py:616-620]()
- Sets CUDA device to match process rank [utils/settings.py:622]()

**Sources:** [utils/settings.py:500-529](), [utils/settings.py:595-623]()

## Scheduler Configuration

The `get_scheduler()` function instantiates learning rate schedulers based on configuration:

```mermaid
graph TB
    GetSched["get_scheduler()<br/>utils/settings.py:378-401"]
    
    GetSched --> Check{"config.training.scheduler<br/>value?"}
    
    Check -->|"'linear_scheduler'"| Linear["Linear with Warmup<br/>transformers.get_linear_schedule_with_warmup<br/>num_warmup_steps, num_training_steps"]
    Check -->|"'ReduceLROnPlateau'"| Plateau["ReduceLROnPlateau<br/>torch.optim.lr_scheduler<br/>patience, factor"]
    Check -->|Other| Error["ValueError<br/>Unknown scheduler"]
    
    Linear --> Return["Return scheduler<br/>with .name attribute"]
    Plateau --> Return
```

**Default Behavior:** If not specified in config, defaults to `ReduceLROnPlateau` [utils/settings.py:379]().

**Sources:** [utils/settings.py:378-401]()

## Weights & Biases Integration

The configuration system integrates experiment tracking through the `wandb_init()` function.

### Initialization Modes

| Mode | Trigger | Behavior |
|---|---|---|
| **Online** | Valid `wandb_key` provided | Authenticates and syncs to cloud |
| **Offline** | `--wandb_offline` flag | Logs locally without network |
| **Disabled** | Empty or missing `wandb_key` | No logging performed |

### Run Naming

The `gen_wandb_name()` function generates descriptive run names:

```python
"{model_type}_[{instrument1}-{instrument2}-...]_{YYYY-MM-DD}"
```

Example: `mel_band_roformer_[vocals-bass-drums-other]_2024-01-15`

**Logged Configuration:** The system logs the entire config dict, parsed args, device IDs, and effective batch size for full experiment reproducibility [utils/settings.py:576](), [utils/settings.py:585]().

**Sources:** [utils/settings.py:531-550](), [utils/settings.py:553-586]()

## Configuration Examples

### Training Configuration Example

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model.ckpt \
    --results_path results/ \
    --data_path datasets/dataset1 datasets/dataset2 \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0 \
    --loss l1_loss multistft_loss \
    --l1_loss_coef 1.0 \
    --multistft_loss_coef 0.001
```

This command:
- Loads model architecture from YAML config
- Initializes weights from checkpoint
- Trains on multiple datasets
- Validates on MUSDB18HQ test set
- Uses multi-loss composition

**Sources:** [README.md:43-53]()

### Distributed Training Configuration

```bash
python train_ddp.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --results_path results/ \
    --data_path datasets/train \
    --device_ids 0 1 2 3
```

The DDP script automatically detects GPU count via `torch.cuda.device_count()` and spawns one process per GPU [train_ddp.py:31]().

**Sources:** [train_ddp.py:14-40](), [README.md:90]()

### Inference Configuration Example

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/ \
    --use_tta \
    --flac_file \
    --pcm_type PCM_24
```

This produces high-quality FLAC output with test-time augmentation enabled.

**Sources:** [README.md:65-72]()

---

