<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 5 Validation System · fetched 2026-12-09 -->

# Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [train.py](train.py)
- [utils/metrics.py](utils/metrics.py)
- [valid.py](valid.py)

</details>



## Overview

The Validation System evaluates trained source separation models by measuring performance on validation datasets. The system is implemented primarily in [valid.py](valid.py) and integrates tightly with the training loop to enable metric-based model selection and learning rate scheduling. The validation system supports three execution modes: single-device, multi-GPU via multiprocessing, and distributed data parallel (DDP).

**Key Functions:**
- `valid()`: Single-device validation entry point
- `valid_multi_gpu()`: Multi-GPU validation dispatcher
- `process_audio_files()`: Core audio processing and metric computation
- `get_mixture_paths()`: Validation dataset discovery
- `compute_metric_avg()`: Metric aggregation and logging

Sources: [valid.py:1-868]()

## Integration with Training

The validation system is called at the end of each training epoch to compute metrics for model selection and learning rate scheduling. The training loop in [train.py](train.py) calls either `valid_multi_gpu()` or `valid()` depending on available hardware.

**Validation During Training Flow:**

```mermaid
flowchart TD
    TrainEpoch["train_one_epoch()"] --> CompMetrics["compute_epoch_metrics()"]
    CompMetrics --> CheckMultiGPU{{"len(device_ids) > 1?"}}
    CheckMultiGPU -->|Yes| ValidMulti["valid_multi_gpu()"]
    CheckMultiGPU -->|No| ValidSingle["valid()"]
    ValidMulti --> MetricsAvg["metrics_avg dict"]
    ValidSingle --> MetricsAvg
    MetricsAvg --> CheckBest{{"metric_avg > best_metric?"}}
    CheckBest -->|Yes| SaveBest["save_weights()"]
    CheckBest -->|No| CheckSaveEvery{{"save_weights_every_epoch?"}}
    SaveBest --> UpdateScheduler["scheduler.step()"]
    CheckSaveEvery -->|Yes| SaveEvery["save_weights()"]
    CheckSaveEvery -->|No| UpdateScheduler
    SaveEvery --> UpdateScheduler
```

Sources: [train.py:171-269](), [train.py:430-476]()

The `compute_epoch_metrics()` function in [train.py:171-269]() coordinates validation execution and checkpoint saving based on the returned `metrics_avg` dictionary. The metric specified by `args.metric_for_scheduler` (default: `sdr`) determines whether the current model is the best seen so far.

Sources: [train.py:207-241]()

## Core Validation Functions

### valid() - Single-Device Validation

The `valid()` function is the single-device entry point for validation. It orchestrates dataset discovery, audio processing, and metric computation.

**Function Signature:**

```python
def valid(
    model: torch.nn.Module,
    args,
    config: ConfigDict,
    device: torch.device,
    verbose: bool = False
) -> Tuple[dict, dict]
```

**Workflow:**

```mermaid
flowchart TD
    Start["valid()"] --> Eval["model.eval().to(device)"]
    Eval --> GetPaths["get_mixture_paths()"]
    GetPaths --> ProcessFiles["process_audio_files()"]
    ProcessFiles --> ComputeAvg["compute_metric_avg()"]
    ComputeAvg --> Return["Return (metrics_avg, all_metrics)"]
```

Sources: [valid.py:472-520]()

The function returns two dictionaries:
- `metrics_avg`: `{metric_name: float}` - average score per metric
- `all_metrics`: `{metric_name: {instrument: [values]}}` - per-track scores

Sources: [valid.py:498-519]()

### valid_multi_gpu() - Multi-Device Validation Dispatcher

The `valid_multi_gpu()` function provides a unified API for multi-GPU validation, automatically detecting execution mode based on whether `torch.distributed` is initialized.

**Function Signature:**

```python
def valid_multi_gpu(
    model: torch.nn.Module,
    args,
    config: ConfigDict,
    device_ids: Optional[List[int]] = None,
    verbose: bool = False
) -> Tuple[Dict[str, float], Dict]
```

**Execution Mode Selection:**

```mermaid
flowchart TD
    ValidMultiGPU["valid_multi_gpu()"] --> CheckDDP{{"dist.is_initialized()?"}}
    CheckDDP -->|True| DDPMode["DDP Mode:<br/>block_bounds() partitioning<br/>dist.all_gather()"]
    CheckDDP -->|False| CheckDevices{{"len(device_ids) > 1?"}}
    CheckDevices -->|True| MPMode["Multiprocessing Mode:<br/>run_parallel_validation()<br/>Queue-based workers"]
    CheckDevices -->|False| SingleMode["Single-Device Mode:<br/>process_audio_files()"]
    DDPMode --> GatherRank0{{"rank == 0?"}}
    GatherRank0 -->|Yes| ReturnMetrics["Return (metrics_avg, all_metrics)"]
    GatherRank0 -->|No| ReturnNone["Return (None, None)"]
    MPMode --> Aggregate["Aggregate from return_dict"]
    SingleMode --> Aggregate
    Aggregate --> ReturnMetrics
```

Sources: [valid.py:695-832]()

## Execution Modes

### Mode 1: DDP (Distributed Data Parallel)

When `torch.distributed.is_initialized()` returns `True`, validation runs in DDP mode. This mode is used during distributed training to validate on all GPUs simultaneously.

**Data Partitioning with block_bounds():**

The `block_bounds()` function splits the validation dataset into equal contiguous blocks for each rank:

```python
def block_bounds(num_tracks: int, world_size: int, rank: int) -> Tuple[int, int]:
    """Returns (start, end) indices for this rank's data block."""
    if num_tracks % world_size != 0:
        raise ValueError(f"n ({num_tracks}) must be divisible by world_size ({world_size})")
    chunk = num_tracks // world_size
    start = rank * chunk
    end = start + chunk
    return start, end
```

Sources: [valid.py:654-692]()

**DDP Validation Workflow:**

```mermaid
flowchart TD
    GetPaths["all_mixtures_path = get_mixture_paths()"] --> Pad["Pad to world_size multiple"]
    Pad --> Partition["start, end = block_bounds()"]
    Partition --> PerRank["per_rank_data = paths[start:end]"]
    PerRank --> LocalProcess["process_audio_files(per_rank_data)"]
    LocalProcess --> LocalMetrics["local_metrics (dict per rank)"]
    LocalMetrics --> Tensorize["Convert to tensors"]
    Tensorize --> AllGather["dist.all_gather(gathered_list, local_tensor)"]
    AllGather --> Concat["cat_vals = torch.cat(gathered_list)"]
    Concat --> Rank0Check{{"rank == 0?"}}
    Rank0Check -->|Yes| ComputeAvg["compute_metric_avg()"]
    Rank0Check -->|No| ReturnNone["Return (None, None)"]
```

Sources: [valid.py:746-813]()

### Mode 2: Multiprocessing (Multiple GPUs, Non-DDP)

When DDP is not initialized but `len(device_ids) > 1`, validation uses Python multiprocessing with queue-based task distribution.

**Queue-Based Worker Pattern:**

```mermaid
flowchart TD
    Start["run_parallel_validation()"] --> CreateQueue["queue = torch.multiprocessing.Queue()"]
    CreateQueue --> SpawnWorkers["Spawn validate_in_subprocess() for each device"]
    SpawnWorkers --> Populate["queue.put((i, path)) for each mixture"]
    Populate --> Sentinel["queue.put((None, None)) × num_workers"]
    
    subgraph Worker["validate_in_subprocess(proc_id, queue, ...)"]
        Dequeue["current_step, path = queue.get()"] --> CheckSentinel{{"path is None?"}}
        CheckSentinel -->|Yes| Exit["break"]
        CheckSentinel -->|No| ProcessOne["process_audio_files([path])"]
        ProcessOne --> UpdateShared["return_dict[proc_id] += metrics"]
        UpdateShared --> Dequeue
    end
    
    Sentinel -.-> Worker
    Exit --> Join["p.join() for all processes"]
    Join --> MergeResults["Merge return_dict by proc_id"]
```

Sources: [valid.py:590-651](), [valid.py:522-588]()

### Mode 3: Single-Device

When only one device is available, `process_audio_files()` is called directly without parallelization.

Sources: [valid.py:816-831]()

## Dataset Discovery

### get_mixture_paths()

The `get_mixture_paths()` function recursively discovers validation mixture files from one or more root directories.

**Discovery Pattern:**

```mermaid
flowchart TD
    Start["get_mixture_paths(args, verbose, config, extension)"] --> ParsePaths["valid_paths = args.valid_path"]
    ParsePaths --> Iterate["For each root in valid_paths"]
    Iterate --> Rglob["Path(root).rglob('mixture.wav')<br/>+ .rglob('mixture.flac')<br/>+ .rglob(f'mixture.{extension}')"]
    Rglob --> Extend["all_mixtures_path.extend(part)"]
    Extend --> Sort["sorted(all_mixtures_path)"]
    Sort --> Return["Return List[str]"]
```

Sources: [valid.py:29-111]()

The function searches for files named `mixture.wav`, `mixture.flac`, or `mixture.{extension}` in all subdirectories of the specified validation paths. This supports the standard dataset organization where each song has its own directory containing `mixture.ext`, `vocals.ext`, `drums.ext`, etc.

Sources: [valid.py:74-89]()

## Audio Processing Pipeline

### process_audio_files()

The `process_audio_files()` function is the core processing loop that separates sources and computes metrics for a list of mixture files.

**Function Signature:**

```python
def process_audio_files(
    mixture_paths: List[str],
    model: torch.nn.Module,
    args: Any,
    config: ConfigDict,
    device: torch.device,
    verbose: bool = False,
    is_tqdm: bool = True
) -> Dict[str, Dict[str, Union[Dict[str, float], List[float]]]]
```

**Per-File Processing:**

```mermaid
flowchart TD
    Init["Initialize all_metrics structure"] --> Loop["For path in mixture_paths"]
    Loop --> Load["mix, sr = read_audio_transposed(path)"]
    Load --> CheckSR{{"sr != config.audio.sample_rate?"}}
    CheckSR -->|Yes| Resample["librosa.resample()"]
    CheckSR -->|No| CheckNorm{{"config.inference.normalize?"}}
    Resample --> CheckNorm
    CheckNorm -->|Yes| Normalize["mix, norm_params = normalize_audio(mix)"]
    CheckNorm -->|No| Demix["waveforms_orig = demix(config, model, mix, device)"]
    Normalize --> Demix
    Demix --> CheckTTA{{"use_tta?"}}
    CheckTTA -->|Yes| ApplyTTA["waveforms_orig = apply_tta(...)"]
    CheckTTA -->|No| InstrLoop["For instr in instruments"]
    ApplyTTA --> InstrLoop
    InstrLoop --> LoadGT["track, sr1 = read_audio_transposed(folder/instr.ext)"]
    LoadGT --> BackResample["Resample estimates to original sr"]
    BackResample --> Denorm{{"norm_params?"}}
    Denorm -->|Yes| DenormEstimates["denormalize_audio(estimates)"]
    Denorm -->|No| SaveCheck{{"store_dir?"}}
    DenormEstimates --> SaveCheck
    SaveCheck -->|Yes| SaveFiles["sf.write() FLAC/WAV based on peak"]
    SaveCheck -->|No| GetMetrics["track_metrics = get_metrics(...)"]
    SaveFiles --> GetMetrics
    GetMetrics --> UpdateMetrics["update_metrics_and_pbar()"]
    UpdateMetrics --> NextInstr{{"More instruments?"}}
    NextInstr -->|Yes| InstrLoop
    NextInstr -->|No| NextFile{{"More files?"}}
    NextFile -->|Yes| Loop
    NextFile -->|No| ReturnMetrics["Return all_metrics"]
```

Sources: [valid.py:183-382]()

**Key Processing Steps:**

1. **Resampling**: If input sample rate differs from `config.audio.sample_rate`, the mixture is resampled using `librosa.resample()` with `res_type='kaiser_best'`
2. **Normalization**: When `config.inference.normalize` is True, audio is normalized via `normalize_audio()` and parameters are stored for later denormalization
3. **Source Separation**: The `demix()` function from [utils/model_utils.py](utils/model_utils.py) performs chunk-based separation
4. **Test-Time Augmentation**: Optional TTA via `apply_tta()` averages results from channel-reversed and polarity-inverted versions
5. **Metric Computation**: Ground truth is loaded and compared with estimates using `get_metrics()` from [utils/metrics.py](utils/metrics.py)
6. **Output Saving**: When `store_dir` is set, separated stems are saved as FLAC (PCM_16) if peak ≤ 1.0, else WAV (FLOAT)

Sources: [valid.py:271-343]()

## Metrics Collection and Aggregation

### update_metrics_and_pbar()

This function updates the metrics accumulator and optionally displays progress via tqdm. It handles both DDP and non-DDP storage formats.

**Storage Format:**

| Mode | Data Structure |
|------|----------------|
| Non-DDP | `all_metrics[metric][instr]` → `List[float]` |
| DDP | `all_metrics[metric][instr]` → `Dict[path, float]` |

```python
# Non-DDP: append to list
all_metrics[metric_name][instr].append(metric_value)

# DDP: store by path key
all_metrics[metric_name][instr][path] = metric_value
```

Sources: [valid.py:114-181](), [valid.py:164-173]()

### compute_metric_avg()

The `compute_metric_avg()` function computes per-instrument averages and an overall average across all instruments.

**Computation:**

```mermaid
flowchart TD
    Start["compute_metric_avg()"] --> InitSum["metric_sum = {}"]
    InitSum --> InstrLoop["For instr in instruments"]
    InstrLoop --> MetricLoop["For metric_name in all_metrics"]
    MetricLoop --> GetValues["values_obj = all_metrics[metric][instr]"]
    GetValues --> CheckType{{"isinstance(values_obj, dict)?"}}
    CheckType -->|Yes| ExtractDict["vals = list(values_obj.values())"]
    CheckType -->|No| ExtractList["vals = list(values_obj)"]
    ExtractDict --> ComputeStats["mean_val = arr.mean()<br/>std_val = arr.std()"]
    ExtractList --> ComputeStats
    ComputeStats --> LogInstr["Log 'Instr {instr} {metric}: {mean} (Std: {std})'"]
    LogInstr --> AccumSum["metric_sum[metric] += mean_val"]
    AccumSum --> NextMetric{{"More metrics?"}}
    NextMetric -->|Yes| MetricLoop
    NextMetric -->|No| NextInstr{{"More instruments?"}}
    NextInstr -->|Yes| InstrLoop
    NextInstr -->|No| CalcAvg["metric_avg[m] = metric_sum[m] / len(instruments)"]
    CalcAvg --> LogAvg["Log 'Metric avg {metric}: {avg}'"]
    LogAvg --> WriteFile{{"store_dir?"}}
    WriteFile -->|Yes| WriteResults["write_results_in_file(store_dir, logs)"]
    WriteFile -->|No| Return["Return metric_avg"]
    WriteResults --> Return
```

Sources: [valid.py:385-469]()

**Note:** The averaging method sums per-instrument means and divides by the number of instruments, which differs from computing the mean of all individual track scores.

Sources: [valid.py:428-462]()

## Metrics System

### Supported Metrics

The validation system supports nine evaluation metrics implemented in [utils/metrics.py](utils/metrics.py):

| Metric | Function | Description | Range |
|--------|----------|-------------|-------|
| `sdr` | `sdr()` | Signal-to-Distortion Ratio | dB (unbounded) |
| `k_sdr` | `k_sdr()` | Bounded SDR using log scaling with K=10 | 0-100 |
| `si_sdr` | `si_sdr()` | Scale-Invariant SDR | dB (unbounded) |
| `l1_freq` | `L1Freq_metric()` | L1 loss on STFT magnitude | 0-100 (inverted) |
| `log_wmse` | `LogWMSE_metric()` | Logarithmic Weighted MSE | Metric value |
| `aura_stft` | `AuraSTFT_metric()` | Auraloss STFT loss | 0-100 (inverted) |
| `aura_mrstft` | `AuraMRSTFT_metric()` | Multi-resolution STFT loss | 0-100 (inverted) |
| `bleedless` | `bleed_full()` | Measures spectral bleed | 0-100 |
| `fullness` | `bleed_full()` | Measures spectral fullness | 0-100 |

Sources: [utils/metrics.py:1-430]()

### get_metrics()

The `get_metrics()` function computes requested metrics by comparing estimated sources with ground truth references.

**Function Signature:**

```python
def get_metrics(
    metrics: List[str],
    reference: np.ndarray,  # Shape: (channels, samples)
    estimate: np.ndarray,   # Shape: (channels, samples)
    mix: np.ndarray,        # Shape: (channels, samples)
    device: str = 'cpu',
    k: float = 10
) -> Dict[str, float]
```

Sources: [utils/metrics.py:359-429]()

**Metric Computation Flow:**

```mermaid
flowchart TD
    GetMetrics["get_metrics(metrics, reference, estimate, mix)"] --> AlignLength["Trim all to min_length"]
    AlignLength --> CheckSDR{{"'sdr' or 'k_sdr' in metrics?"}}
    CheckSDR -->|Yes| ComputeSDR["sdr_val = sdr(references, estimates)<br/>k_sdr_val = k_sdr(sdr_val, k)"]
    CheckSDR -->|No| CheckSISDR{{"'si_sdr' in metrics?"}}
    ComputeSDR --> CheckSISDR
    CheckSISDR -->|Yes| ComputeSISDR["si_sdr(reference, estimate)"]
    CheckSISDR -->|No| CheckL1{{"'l1_freq' in metrics?"}}
    ComputeSISDR --> CheckL1
    CheckL1 -->|Yes| ComputeL1["L1Freq_metric(reference, estimate, device)"]
    CheckL1 -->|No| CheckLogWMSE{{"'log_wmse' in metrics?"}}
    ComputeL1 --> CheckLogWMSE
    CheckLogWMSE -->|Yes| ComputeLogWMSE["LogWMSE_metric(reference, estimate, mix, device)"]
    CheckLogWMSE -->|No| CheckAuraSTFT{{"'aura_stft' in metrics?"}}
    ComputeLogWMSE --> CheckAuraSTFT
    CheckAuraSTFT -->|Yes| ComputeAuraSTFT["AuraSTFT_metric(reference, estimate, device)"]
    CheckAuraSTFT -->|No| CheckBleed{{"'bleedless' or 'fullness' in metrics?"}}
    ComputeAuraSTFT --> CheckBleed
    CheckBleed -->|Yes| ComputeBleed["bleedless, fullness = bleed_full(...)"]
    CheckBleed -->|No| ReturnResult["Return result dict"]
    ComputeBleed --> ReturnResult
```

Sources: [utils/metrics.py:394-429]()

The `k` parameter (default 10) controls the bounded SDR calculation: `k_sdr = 100 * log(1 + sdr + k) / log(1 + 2k)`, which maps SDR values in [-k, k] to [0, 100].

Sources: [utils/metrics.py:37-40](), [valid.py:346-354]()

## Command-Line Usage

### Standalone Validation Script

The `check_validation()` function provides a command-line entry point for validating models outside of training.

**Basic Usage:**

```bash
python valid.py \
  --model_type bs_roformer \
  --config_path configs/config_bs_roformer.yaml \
  --start_check_point results/model_bs_roformer_ep_100_sdr_9.85.ckpt \
  --valid_path datasets/MUSDB18-HQ/test \
  --metrics sdr si_sdr \
  --device_ids 0
```

Sources: [valid.py:834-867]()

### Key Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--model_type` | str | Model architecture identifier |
| `--config_path` | str | Path to YAML configuration file |
| `--start_check_point` | str | Path to model checkpoint (.ckpt) |
| `--valid_path` | str or list | Validation dataset root(s) |
| `--metrics` | list | Metrics to compute (default: ['sdr']) |
| `--store_dir` | str | Optional output directory for stems |
| `--device_ids` | list | GPU device IDs for parallelization |
| `--use_tta` | flag | Enable test-time augmentation |
| `--extension` | str | Audio file extension (default: 'wav') |
| `--lora_checkpoint_peft` | str | Optional PEFT LoRA checkpoint path |

Sources: [utils/settings.py](utils/settings.py) (`parse_args_valid()`)

### Multi-GPU Execution

```bash
# Multi-GPU via multiprocessing (non-DDP)
python valid.py \
  --model_type mel_band_roformer \
  --config_path configs/config_mel_band_roformer.yaml \
  --start_check_point model.ckpt \
  --valid_path datasets/validation \
  --device_ids 0 1 2 3 \
  --metrics sdr si_sdr l1_freq
```

When `len(device_ids) > 1`, the system automatically uses multiprocessing mode with queue-based task distribution across GPUs.

Sources: [valid.py:818-831](), [valid.py:854-863]()

## Output and Logging

### Console Output

During validation, progress information is displayed differently based on execution mode:

**Single-device verbose mode:**
```
Total mixtures: 50
Overlap: 4 Batch size: 4
Song: /path/to/song Shape: (2, 441000)
Instr: vocals
Metric sdr         value: 9.8456
Metric si_sdr      value: 9.1234
Time for song: 3.42 sec
...
Instr vocals sdr: 9.8234 (Std: 0.4521)
Instr drums sdr: 8.9123 (Std: 0.3876)
Metric avg sdr       : 9.3679
Elapsed time: 172.34 sec
```

Sources: [valid.py:282-464]()

**Multi-GPU with progress bar:**
```
100%|████████| 50/50 [02:45<00:00,  3.31s/it, sdr_vocals=9.85, si_sdr_vocals=9.12]
```

Sources: [valid.py:562-584]()

### File Output

When `--store_dir` is specified, validation creates:

1. **Separated stems**: One file per instrument per mixture
   - Format: FLAC (PCM_16) if peak ≤ 1.0, else WAV (FLOAT)
   - Naming: `{basename}_{instrument}.{flac|wav}`

2. **results.txt**: Text log with all computed metrics
   - Per-instrument mean and standard deviation
   - Overall averages
   - Runtime statistics

Sources: [valid.py:330-343](), [valid.py:466-468]()

### Optional Spectrogram Visualization

When `--draw_spectro <duration>` is set, mel spectrograms are generated using `draw_2_mel_spectrogram()`:

```python
draw_2_mel_spectrogram(
    estimates.T,  # Predicted audio
    track.T,      # Ground truth
    sr,
    draw_spec,    # Duration in seconds
    base          # Output path prefix
)
```

This creates side-by-side mel spectrogram comparison images.

Sources: [valid.py:342-343]()

## LoRA Support

The validation system supports loading PEFT (Parameter-Efficient Fine-Tuning) LoRA checkpoints via the `--lora_checkpoint_peft` argument.

**LoRA Loading Flow:**

```mermaid
flowchart TD
    LoadModel["model, config = get_model_from_config()"] --> LoadCkpt["load_start_checkpoint(model, checkpoint)"]
    LoadCkpt --> CheckLoRA{{"lora_checkpoint_peft?"}}
    CheckLoRA -->|Yes| LoadPEFT["from peft import PeftModel<br/>model = PeftModel.from_pretrained()"]
    CheckLoRA -->|No| ValidateBase["Validate base model"]
    LoadPEFT --> Merge["model = model.merge_and_unload()"]
    Merge --> ValidateMerged["Validate merged model"]
```

Sources: [valid.py:847-850]()

**Example:**

```bash
python valid.py \
  --model_type bs_roformer \
  --config_path configs/config.yaml \
  --start_check_point base_model.ckpt \
  --lora_checkpoint_peft lora_weights/ \
  --valid_path datasets/test
```

The `merge_and_unload()` call merges LoRA adapters into the base model weights for efficient inference.

Sources: [valid.py:847-850]()

## Usage Examples

### Basic Validation

To validate a model with default settings:

```bash
python valid.py --model_type mdx23c \
  --config_path configs/config_mdx23c.yaml \
  --start_check_point weights/mdx23c_model.ckpt \
  --valid_path datasets/validation_data \
  --metrics sdr si_sdr
```

### Advanced Validation with Output Saving

To perform validation with multiple metrics and save the separated stems and spectrograms:

```bash
python valid.py --model_type bs_roformer \
  --config_path configs/config_bs_roformer.yaml \
  --start_check_point weights/bs_roformer_model.ckpt \
  --valid_path datasets/validation_data \
  --store_dir validation_results \
  --draw_spectro 5.0 \
  --metrics sdr si_sdr l1_freq neg_log_wmse aura_stft \
  --use_tta
```

### Multi-GPU Validation

To accelerate validation using multiple GPUs:

```bash
python valid.py --model_type htdemucs \
  --config_path configs/config_htdemucs.yaml \
  --start_check_point weights/htdemucs_model.ckpt \
  --valid_path datasets/validation_data \
  --device_ids 0 1 2 3 \
  --metrics sdr
```

### Validation with LoRA

To validate a model with LoRA weights:

```bash
python valid.py --model_type scnet \
  --config_path configs/config_scnet.yaml \
  --start_check_point weights/scnet_model.ckpt \
  --lora_checkpoint weights/lora_scnet.ckpt \
  --valid_path datasets/validation_data \
  --metrics sdr si_sdr
```

Sources: [docs/LoRA.md:78-87]()

## Conclusion

The Validation Pipeline is a comprehensive system for evaluating music source separation models. It offers flexibility in model architecture, metrics, and processing options, making it a powerful tool for assessing model performance. The pipeline's modular design and support for features like test-time augmentation and multi-GPU processing make it suitable for both research and production environments.

---

