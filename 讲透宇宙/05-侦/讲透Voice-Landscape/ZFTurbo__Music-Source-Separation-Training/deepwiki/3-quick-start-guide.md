<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 3 Quick Start Guide · fetched 2026-12-09 -->

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [inference.py](inference.py)
- [train.py](train.py)
- [utils/metrics.py](utils/metrics.py)
- [valid.py](valid.py)

</details>



This page provides step-by-step instructions for running your first training, validation, and inference tasks using the Music Source Separation Training system. It covers minimal working examples with commonly-used configurations to help you get started quickly.

**Scope**: This guide focuses on basic usage patterns for the three main workflows. For detailed configuration options, see [Configuration System](#11). For advanced training features like LoRA or distributed training, see [Advanced Training Features](#13) and [Distributed Training](#12). For detailed model architecture information, see [Model Architectures](#8).

---

## Prerequisites Check

Before starting, verify your installation meets these requirements:

| Component | Requirement | Verification Command |
|-----------|-------------|---------------------|
| Python | 3.8+ | `python --version` |
| PyTorch | 2.0.1+ with CUDA | `python -c "import torch; print(torch.__version__)"` |
| CUDA | Compatible with PyTorch | `nvidia-smi` |
| Repository | Cloned locally | `ls train.py inference.py valid.py` |

**Minimum Dataset Structure**: At least one audio dataset organized according to one of the 7 supported types. See [Dataset Types](#7.1) for details.

---

## Quick Start: Training

### Minimal Training Command

The simplest training command requires four arguments:

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --data_path /path/to/training/dataset \
    --valid_path /path/to/validation/dataset
```

**Command-to-Code Mapping**

```mermaid
graph LR
    CMD["python train.py"]
    Args["Command Arguments<br/>--model_type<br/>--config_path<br/>--data_path<br/>--valid_path"]
    Main["train.py:479<br/>if __name__ == '__main__'"]
    TrainModel["train_model()<br/>train.py:272-476"]
    ParseArgs["parse_args_train()<br/>utils/settings.py"]
    InitEnv["initialize_environment()<br/>train.py:298"]
    GetModel["get_model_from_config()<br/>train.py:299"]
    PrepData["prepare_data()<br/>train.py:312<br/>utils/dataset.py"]
    EpochLoop["Epoch Loop<br/>train.py:430"]
    TrainEpoch["train_one_epoch()<br/>train.py:42-169"]
    Valid["valid()<br/>valid.py:472-519"]
    
    CMD --> Main
    Args --> Main
    Main --> TrainModel
    TrainModel --> ParseArgs
    ParseArgs --> InitEnv
    InitEnv --> GetModel
    GetModel --> PrepData
    PrepData --> EpochLoop
    EpochLoop --> TrainEpoch
    EpochLoop --> Valid
    TrainEpoch --> EpochLoop
```

Sources: [train.py:272-480](), [utils/settings.py]()

### Understanding Training Arguments

| Argument | Purpose | Example Value | Required |
|----------|---------|---------------|----------|
| `--model_type` | Architecture selection | `mel_band_roformer`, `htdemucs`, `bs_roformer` | Yes |
| `--config_path` | Model configuration file | `configs/config_mel_band_roformer_vocals.yaml` | Yes |
| `--data_path` | Training dataset location(s) | `datasets/train` or multiple paths | Yes |
| `--valid_path` | Validation dataset location | `datasets/valid` | Yes |
| `--results_path` | Checkpoint save directory | `results/` | No (default: `results/`) |
| `--device_ids` | GPU device IDs | `0` or `0 1 2 3` | No (default: `0`) |
| `--num_workers` | DataLoader worker processes | `4` | No (default: `0`) |
| `--start_check_point` | Resume from checkpoint | `results/model.ckpt` | No |

Sources: [train.py:44-53](), [utils/settings.py]()

### Extended Training Example

```bash
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/pretrained_model.ckpt \
    --results_path results/my_experiment/ \
    --data_path datasets/dataset1 datasets/dataset2 \
    --valid_path datasets/musdb18hq/test \
    --num_workers 4 \
    --device_ids 0 \
    --pin_memory
```

Sources: [README.md:44-53]()

### Training Execution Flow

```mermaid
flowchart TD
    Start["Training Start"]
    Parse["parse_args_train()<br/>Parse CLI arguments"]
    InitEnv["initialize_environment()<br/>Set random seed<br/>Create results directory"]
    LoadConfig["get_model_from_config()<br/>Load YAML config<br/>Instantiate model"]
    LoadCkpt{"start_check_point<br/>provided?"}
    LoadWeights["load_start_checkpoint()<br/>train.py:316<br/>Load weights tolerantly"]
    PrepData["prepare_data()<br/>Create MSSDataset<br/>Create DataLoader"]
    SetupOpt["get_optimizer()<br/>get_scheduler()<br/>Setup training components"]
    WandbInit["wandb_init()<br/>Initialize experiment tracking"]
    EpochLoop["for epoch in range(num_epochs)<br/>train.py:430"]
    TrainEpoch["train_one_epoch()<br/>Batch iteration<br/>Forward/backward passes"]
    ValidRun["valid() or valid_multi_gpu()<br/>Compute metrics on validation set"]
    CheckBest{"Best metric<br/>improved?"}
    SaveBest["save_weights()<br/>Save best checkpoint"]
    SaveLast["save_last_weights()<br/>Save last checkpoint"]
    MoreEpochs{"More epochs?"}
    End["Training Complete"]
    
    Start --> Parse
    Parse --> InitEnv
    InitEnv --> LoadConfig
    LoadConfig --> LoadCkpt
    LoadCkpt -->|Yes| LoadWeights
    LoadCkpt -->|No| PrepData
    LoadWeights --> PrepData
    PrepData --> SetupOpt
    SetupOpt --> WandbInit
    WandbInit --> EpochLoop
    EpochLoop --> TrainEpoch
    TrainEpoch --> ValidRun
    ValidRun --> CheckBest
    CheckBest -->|Yes| SaveBest
    CheckBest -->|No| SaveLast
    SaveBest --> MoreEpochs
    SaveLast --> MoreEpochs
    MoreEpochs -->|Yes| EpochLoop
    MoreEpochs -->|No| End
```

Sources: [train.py:272-476]()

### What Happens During Training

When you execute the training command, the following sequence occurs:

1. **Argument Parsing** [train.py:293](): `parse_args_train()` processes command-line arguments and validates them
2. **Environment Setup** [train.py:298](): `initialize_environment()` sets random seeds for reproducibility
3. **Model Loading** [train.py:299](): `get_model_from_config()` instantiates the model architecture based on `model_type` and config
4. **Checkpoint Loading** [train.py:314-316](): If `start_check_point` is provided, `load_start_checkpoint()` loads pretrained weights with tolerant matching
5. **Data Pipeline** [train.py:312](): `prepare_data()` creates `MSSDataset` and `DataLoader` with configured augmentations
6. **Training Loop** [train.py:430-476](): For each epoch:
   - `train_one_epoch()` [train.py:42-169]() performs forward/backward passes on training batches
   - `valid()` or `valid_multi_gpu()` [train.py:202-204]() computes metrics on validation set
   - `save_weights()` [train.py:229-240]() saves checkpoint if best metric improved
   - Learning rate scheduler adjusts based on validation performance

**Console Output Example**:
```
Train epoch: 0 Learning rate: 0.0001
100%|████████████| 500/500 [05:23<00:00,  1.55it/s, loss=0.0234, avg_loss=0.0245]
Training loss: 0.0245
Metric sdr_vocals: 7.8934
Store weights: results/model_mel_band_roformer_ep_0_sdr_7.8934.ckpt
```

Sources: [train.py:42-169](), [train.py:430-476]()

### Configuration File Structure

Training behavior is controlled by the YAML configuration file. Here's a minimal example:

```yaml
audio:
  chunk_size: 352800      # Audio chunk size in samples
  sample_rate: 44100      # Sample rate in Hz
  num_channels: 2         # Stereo

model:
  dim: 384                # Model dimension
  depth: 6                # Number of transformer layers
  num_stems: 1            # Number of output stems

training:
  batch_size: 4           # Batch size per GPU
  gradient_accumulation_steps: 1
  instruments:            # Target instruments
    - vocals
  lr: 0.00001            # Learning rate
  num_epochs: 1000       # Maximum epochs
  patience: 2            # LR scheduler patience
  reduce_factor: 0.95    # LR reduction factor
  optimizer: adam        # Optimizer type

augmentations:
  enable: true           # Enable augmentations
  loudness: true         # Loudness variation
  mixup: true            # Stem mixing

inference:
  batch_size: 4          # Inference batch size
  num_overlap: 2         # Overlap factor for chunks
```

Sources: [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]()

---

## Quick Start: Validation

### Minimal Validation Command

Validation evaluates a trained model on a test dataset:

```bash
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --valid_path datasets/musdb18hq/test \
    --device_ids 0
```

**Validation Command-to-Code Mapping**

```mermaid
graph TD
    CMD["python valid.py"]
    Main["valid.py:867<br/>if __name__ == '__main__'"]
    CheckVal["check_validation()<br/>valid.py:834-863"]
    ParseArgs["parse_args_valid()<br/>utils/settings.py"]
    LoadModel["get_model_from_config()<br/>Load model architecture"]
    LoadCkpt["load_start_checkpoint()<br/>valid.py:846<br/>Load weights"]
    MultiGPU{"Multiple<br/>GPUs?"}
    ValidMulti["valid_multi_gpu()<br/>valid.py:695-831"]
    ValidSingle["valid()<br/>valid.py:472-519"]
    GetPaths["get_mixture_paths()<br/>valid.py:29-111<br/>Scan for mixture files"]
    ProcessFiles["process_audio_files()<br/>valid.py:183-382<br/>Demix and compute metrics"]
    ComputeAvg["compute_metric_avg()<br/>valid.py:385-469<br/>Aggregate results"]
    
    CMD --> Main
    Main --> CheckVal
    CheckVal --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> LoadCkpt
    LoadCkpt --> MultiGPU
    MultiGPU -->|Yes| ValidMulti
    MultiGPU -->|No| ValidSingle
    ValidMulti --> GetPaths
    ValidSingle --> GetPaths
    GetPaths --> ProcessFiles
    ProcessFiles --> ComputeAvg
```

Sources: [valid.py:472-519](), [valid.py:695-831](), [valid.py:834-867]()

### Validation Arguments

| Argument | Purpose | Example | Required |
|----------|---------|---------|----------|
| `--model_type` | Model architecture | `mel_band_roformer` | Yes |
| `--config_path` | Configuration file | `configs/config.yaml` | Yes |
| `--start_check_point` | Model checkpoint path | `results/model.ckpt` | Yes |
| `--valid_path` | Validation dataset path(s) | `datasets/test` | Yes |
| `--device_ids` | GPU device IDs | `0 1 2 3` | No (default: `0`) |
| `--store_dir` | Save separated outputs | `validation_outputs/` | No (optional) |
| `--extension` | Audio file extension | `wav`, `flac` | No (default: `wav`) |
| `--use_tta` | Enable test-time augmentation | flag | No |

Sources: [valid.py:834-867](), [utils/settings.py]()

### Understanding Validation Output

**Console Output Example**:
```
Total mixtures: 50
Overlap: 2 Batch size: 4
Instr vocals sdr        : 8.7823 (Std: 1.2341)
Instr vocals si_sdr     : 8.4512 (Std: 1.1892)
Instr vocals l1_freq    : 94.3421 (Std: 2.1023)
Metric avg sdr          : 8.7823
Metric avg si_sdr       : 8.4512
Metric avg l1_freq      : 94.3421
Elapsed time: 342.56 sec
```

**Validation Dataset Structure**: The validation system expects directories containing `mixture.wav` (or `.flac`) files along with corresponding instrument stems:

```
validation_dataset/
├── song1/
│   ├── mixture.wav
│   ├── vocals.wav
│   └── other.wav
├── song2/
│   ├── mixture.wav
│   ├── vocals.wav
│   └── other.wav
...
```

Sources: [valid.py:29-111](), [valid.py:385-469]()

### Available Metrics

The system supports 9+ evaluation metrics, configured via the `--metrics` argument:

| Metric | Key | Description | Range |
|--------|-----|-------------|-------|
| Signal-to-Distortion Ratio | `sdr` | Energy ratio of reference to error | -∞ to +∞ dB |
| Scale-Invariant SDR | `si_sdr` | Scale-invariant version of SDR | -∞ to +∞ dB |
| Bounded SDR | `k_sdr` | Logarithmically bounded SDR | 0 to 100 |
| L1 Frequency | `l1_freq` | L1 loss in STFT domain | 0 to 100 |
| Log-WMSE | `log_wmse` | Weighted mean squared error | Float |
| AuraSTFT | `aura_stft` | STFT loss metric | 0 to 100 |
| AuraMRSTFT | `aura_mrstft` | Multi-resolution STFT loss | 0 to 100 |
| Bleedless | `bleedless` | Measures stem isolation | 0 to 100 |
| Fullness | `fullness` | Measures stem completeness | 0 to 100 |

**Default Metrics**: `sdr`, `si_sdr`, `l1_freq`

Sources: [utils/metrics.py:8-430]()

### Multi-GPU Validation

For faster validation with multiple GPUs:

```bash
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config.yaml \
    --start_check_point results/model.ckpt \
    --valid_path datasets/test \
    --device_ids 0 1 2 3
```

The `valid_multi_gpu()` function [valid.py:695-831]() automatically distributes tracks across available GPUs using multiprocessing with queue-based work distribution.

Sources: [valid.py:695-831]()

---

## Quick Start: Inference

### Minimal Inference Command

Inference performs source separation on new audio files:

```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --input_folder input/songs/ \
    --store_dir output/separated/
```

**Inference Command-to-Code Mapping**

```mermaid
graph TD
    CMD["python inference.py"]
    Main["inference.py:229<br/>if __name__ == '__main__'"]
    ProcFolder["proc_folder()<br/>inference.py:192-226"]
    ParseArgs["parse_args_inference()<br/>utils/settings.py"]
    LoadModel["get_model_from_config()<br/>inference.py:208"]
    LoadCkpt["load_start_checkpoint()<br/>inference.py:213"]
    ToDevice["model.to(device)<br/>inference.py:221"]
    RunFolder["run_folder()<br/>inference.py:29-179"]
    ScanFiles["glob.glob()<br/>inference.py:57-60<br/>Find audio files"]
    ForEach["for path in mixture_paths"]
    LoadAudio["librosa.load()<br/>inference.py:87<br/>Load audio file"]
    Normalize{"normalize<br/>enabled?"}
    NormalizeAudio["normalize_audio()<br/>inference.py:106"]
    Demix["demix()<br/>utils/model_utils.py<br/>Chunk-based separation"]
    TTA{"use_tta?"}
    ApplyTTA["apply_tta()<br/>inference.py:120-127"]
    Denormalize["denormalize_audio()<br/>inference.py:142"]
    SaveOutput["sf.write()<br/>inference.py:170<br/>Save separated stems"]
    
    CMD --> Main
    Main --> ProcFolder
    ProcFolder --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> LoadCkpt
    LoadCkpt --> ToDevice
    ToDevice --> RunFolder
    RunFolder --> ScanFiles
    ScanFiles --> ForEach
    ForEach --> LoadAudio
    LoadAudio --> Normalize
    Normalize -->|Yes| NormalizeAudio
    Normalize -->|No| Demix
    NormalizeAudio --> Demix
    Demix --> TTA
    TTA -->|Yes| ApplyTTA
    TTA -->|No| Denormalize
    ApplyTTA --> Denormalize
    Denormalize --> SaveOutput
    SaveOutput --> ForEach
```

Sources: [inference.py:29-230](), [utils/model_utils.py]()

### Inference Arguments

| Argument | Purpose | Example | Required |
|----------|---------|---------|----------|
| `--model_type` | Model architecture | `mel_band_roformer` | Yes |
| `--config_path` | Configuration file | `configs/config.yaml` | Yes |
| `--start_check_point` | Trained model path | `results/model.ckpt` | Yes |
| `--input_folder` | Input audio directory | `input/songs/` | Yes |
| `--store_dir` | Output directory | `output/separated/` | Yes |
| `--device_ids` | GPU device IDs | `0 1` | No (default: `0`) |
| `--force_cpu` | Force CPU inference | flag | No |
| `--use_tta` | Enable test-time augmentation | flag | No |
| `--extract_instrumental` | Extract instrumental track | flag | No |
| `--pcm_type` | Audio format | `FLOAT`, `PCM_16`, `PCM_24` | No (default: `FLOAT`) |

Sources: [inference.py:192-226](), [utils/settings.py]()

### Extended Inference Example

```bash
python inference.py \
    --model_type mdx23c \
    --config_path configs/config_mdx23c_musdb18.yaml \
    --start_check_point results/last_mdx23c.ckpt \
    --input_folder input/wavs/ \
    --store_dir separation_results/ \
    --use_tta \
    --extract_instrumental \
    --device_ids 0
```

Sources: [README.md:66-72]()

### Output Format and File Naming

The inference system automatically selects output format based on audio peak amplitude:

| Condition | Format | Codec | Subtype | Reason |
|-----------|--------|-------|---------|--------|
| Peak ≤ 1.0 and not FLOAT | FLAC | `flac` | `PCM_16` | Lossless compression |
| Peak > 1.0 or FLOAT | WAV | `wav` | `FLOAT` | No clipping |

**Default File Structure**:
```
output/separated/
├── song1_vocals.flac
├── song1_other.flac
├── song2_vocals.flac
└── song2_other.flac
```

**Custom Filename Template**: Use `--filename_template` to control output structure:

```bash
python inference.py \
    ... \
    --filename_template "{file_name}/{instr}"
```

Creates:
```
output/separated/
├── song1/
│   ├── vocals.flac
│   └── other.flac
└── song2/
    ├── vocals.flac
    └── other.flac
```

Available template variables: `{instr}`, `{file_name}`, `{dir_name}`, `{model_type}`, `{model}`, `{start_time}`

Sources: [inference.py:144-170](), [inference.py:180-190]()

### Chunk-Based Processing

The `demix()` function performs chunk-based processing for memory efficiency:

```mermaid
flowchart LR
    Input["Input Audio<br/>Full Length"]
    Chunk["Split into Chunks<br/>chunk_size from config"]
    Pad["Reflection Padding<br/>For smooth boundaries"]
    Batch["Batch Processing<br/>inference.batch_size"]
    Forward["Model Forward Pass<br/>STFT → Process → iSTFT"]
    Overlap["Overlap-Add<br/>num_overlap: 2-4<br/>Window for smoothness"]
    Output["Output Separated Stems"]
    
    Input --> Chunk
    Chunk --> Pad
    Pad --> Batch
    Batch --> Forward
    Forward --> Overlap
    Overlap --> Output
```

**Configuration Parameters**:
- `inference.batch_size`: Number of chunks processed simultaneously
- `inference.num_overlap`: Overlap factor (2-4, higher = smoother but slower)
- `audio.chunk_size`: Chunk size in samples

Sources: [utils/model_utils.py]()

### Test-Time Augmentation (TTA)

Enable TTA with `--use_tta` flag to improve separation quality by averaging results from augmented inputs:

```mermaid
graph TD
    Original["Original Audio"]
    ChanRev["Channel Reversed<br/>Swap L/R channels"]
    Polarity["Polarity Inverted<br/>Multiply by -1"]
    
    Demix1["demix(original)"]
    Demix2["demix(channel_reversed)"]
    Demix3["demix(polarity_inverted)"]
    
    Avg["Average Results<br/>(result1 + result2 + result3) / 3"]
    Final["Final Output"]
    
    Original --> Demix1
    Original --> ChanRev
    Original --> Polarity
    ChanRev --> Demix2
    Polarity --> Demix3
    
    Demix1 --> Avg
    Demix2 --> Avg
    Demix3 --> Avg
    Avg --> Final
```

**Trade-off**: TTA increases processing time by ~3x but typically improves SDR by 0.1-0.3 dB.

Sources: [inference.py:119-127](), [utils/model_utils.py]()

---

## Common Workflows

### Workflow 1: Training from Scratch

```bash
# 1. Prepare your dataset in one of the supported formats
# 2. Select a configuration file
# 3. Start training
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --data_path /data/training \
    --valid_path /data/validation \
    --results_path results/experiment1/ \
    --device_ids 0
```

Sources: [train.py:479]()

### Workflow 2: Fine-tuning from Pretrained Model

```bash
# Download pretrained model from model zoo (see page #8.6)
# Resume training with pretrained weights
python train.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point pretrained/model_vocals_mel_roformer.ckpt \
    --data_path /data/training \
    --valid_path /data/validation \
    --results_path results/finetuned/
```

Sources: [train.py:314-316](), [README.md:80-81]()

### Workflow 3: Evaluate Trained Model

```bash
# 1. Train or download a model
# 2. Run validation
python valid.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --valid_path /data/test_set \
    --store_dir validation_outputs/ \
    --device_ids 0
```

Sources: [valid.py:834-867]()

### Workflow 4: Separate New Songs

```bash
# 1. Collect songs in input folder
# 2. Run inference
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer_vocals.yaml \
    --start_check_point results/model_best.ckpt \
    --input_folder ~/Music/to_separate/ \
    --store_dir ~/Music/separated/ \
    --use_tta
```

Sources: [inference.py:192-229]()

---

## Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `CUDA out of memory` | Batch size too large | Reduce `training.batch_size` in config or increase `gradient_accumulation_steps` |
| `No validation data found` | Incorrect dataset structure | Verify dataset has `mixture.wav` files. See [Dataset Types](#7.1) |
| `Model weights don't match` | Config mismatch | Ensure config matches checkpoint's architecture |
| `Slow training` | Insufficient workers | Increase `--num_workers` (4-8 recommended) |
| `NaN loss` | Learning rate too high | Reduce `training.lr` in config |
| `Cannot read track` | Unsupported format | Convert to WAV or FLAC |
| `ImportError` | Missing dependencies | Run `pip install -r requirements.txt` |

Sources: [train.py:1-480](), [inference.py:1-230]()

---

## Next Steps

After completing the quick start examples:

- **Configure Training**: Learn about all configuration options in [Configuration System](#11)
- **Dataset Preparation**: Understand the 7 dataset types in [Dataset Types](#7.1)
- **Model Selection**: Explore 16+ architectures in [Model Architectures](#8)
- **Advanced Training**: Use LoRA, EMA, and distributed training in [Advanced Training Features](#13)
- **Model Zoo**: Download pretrained models from [Pretrained Models](#8.6)
- **GUI Interface**: Use the graphical interface described in [Graphical User Interface](#14.2)

Sources: [README.md:1-127]()

---

