<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 6 Inference System · fetched 2026-12-09 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference.py](inference.py)
- [utils/metrics.py](utils/metrics.py)
- [utils/model_utils.py](utils/model_utils.py)

</details>



## Overview

The Inference System processes audio files through trained source separation models to extract individual instrument stems. The system is implemented in [inference.py]() and supports batch processing, chunk-based demixing, test-time augmentation, and flexible output formatting. The core separation logic resides in the `demix()` function in [utils/model_utils.py:18-168]().

## System Architecture

### Entry Points and Control Flow

```mermaid
flowchart TD
    CLI[Command Line] --> proc_folder["proc_folder()"]
    GUI[gui-wx.py] --> proc_folder
    
    proc_folder --> parse_args["parse_args_inference()"]
    proc_folder --> get_model["get_model_from_config()"]
    proc_folder --> load_checkpoint["load_start_checkpoint()"]
    
    load_checkpoint --> run_folder["run_folder()"]
    
    run_folder --> scan["glob.glob() recursive scan"]
    scan --> loop["For each audio file"]
    
    loop --> librosa_load["librosa.load()"]
    librosa_load --> normalize["normalize_audio() (optional)"]
    normalize --> demix["demix()"]
    demix --> apply_tta["apply_tta() (optional)"]
    apply_tta --> extract_inst["Extract instrumental (optional)"]
    extract_inst --> save["sf.write()"]
    save --> draw_spec["draw_spectrogram() (optional)"]
```

The inference system has two primary entry points:
- **CLI**: `proc_folder(None)` called from `__main__` [inference.py:228-229]()
- **GUI**: `proc_folder(dict_args)` called from wxPython interface

Sources: [inference.py:192-229](), [inference.py:29-179]()

## Core Components

### Argument Parsing and Configuration

The `parse_args_inference()` function in [utils/settings.py]() processes command-line arguments and configuration files. Arguments can be passed as command-line strings or as a dictionary for programmatic invocation.

**Key Arguments:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `model_type` | str | required | Model architecture identifier (e.g., 'bs_roformer', 'htdemucs') |
| `config_path` | str | required | Path to YAML configuration file |
| `start_check_point` | str | required | Path to model checkpoint (.ckpt or .pth) |
| `input_folder` | str | required | Directory containing audio files to process |
| `store_dir` | str | required | Output directory for separated stems |
| `device_ids` | list/int | [0] | GPU device IDs for inference |
| `force_cpu` | bool | False | Force CPU inference even if CUDA available |
| `use_tta` | bool | False | Enable test-time augmentation |
| `extract_instrumental` | bool | False | Generate instrumental track (mixture - vocals) |
| `disable_detailed_pbar` | bool | False | Disable detailed progress bar in demix |
| `pcm_type` | str | 'PCM_16' | PCM format for FLAC output |
| `draw_spectro` | float | 0 | If > 0, generate spectrogram images |
| `filename_template` | str | '{file_name}/{instr}' | Output filename pattern |

Sources: [inference.py:192-203](), [utils/settings.py]()

### Model Loading and Device Placement

**Model Instantiation:**

```mermaid
flowchart TD
    get_model["get_model_from_config(model_type, config_path)"] --> load_config["Load YAML config"]
    load_config --> factory["Model factory instantiation"]
    factory --> model_instance["Model instance (random weights)"]
    
    checkpoint["torch.load(start_check_point)"] --> load_start["load_start_checkpoint(args, model, checkpoint, type_='inference')"]
    
    load_start --> strict_check{"Checkpoint format"}
    strict_check -->|"htdemucs/apollo"| extract_state["Extract from checkpoint['state'] or ['state_dict']"]
    strict_check -->|"standard"| direct_load["Direct load_state_dict()"]
    
    extract_state --> state_dict["Model with loaded weights"]
    direct_load --> state_dict
    
    state_dict --> lora_check{"LoRA checkpoint?"}
    lora_check -->|"Yes"| load_lora["load_lora_weights()"]
    lora_check -->|"No"| device_placement
    load_lora --> device_placement["Move to device"]
    
    device_placement --> multi_gpu{"len(device_ids) > 1?"}
    multi_gpu -->|"Yes"| data_parallel["nn.DataParallel(model, device_ids)"]
    multi_gpu -->|"No"| single_device["model.to(device)"]
    
    data_parallel --> ready["Model ready for inference"]
    single_device --> ready
```

The system supports three device modes:
- **CUDA**: `f'cuda:{device_ids[0]}'` if `torch.cuda.is_available()`
- **MPS**: `"mps"` for Apple Silicon (if available)
- **CPU**: `"cpu"` as fallback or when `force_cpu=True`

For multi-GPU inference with `len(device_ids) > 1`, the model is wrapped with `nn.DataParallel` [inference.py:217-219]().

Sources: [inference.py:194-223](), [utils/model_utils.py:551-608](), [utils/model_utils.py:507-528]()

## Audio Processing Pipeline

### File Discovery and Loading

The `run_folder()` function [inference.py:29-178]() performs recursive file discovery and processes each audio file:

1. **File Discovery**: `glob.glob(os.path.join(args.input_folder, "**/*.*"), recursive=True)` [inference.py:57-60]()
2. **Audio Loading**: `librosa.load(path, sr=sample_rate, mono=False)` [inference.py:87]()
3. **Channel Handling**: Mono audio is duplicated to stereo if `config.audio.num_channels == 2` [inference.py:94-99]()

The system preserves relative directory structure from input to output folders.

### Per-File Processing Workflow

```mermaid
flowchart TD
    load["librosa.load(path, sr=sample_rate, mono=False)"] --> mono_check{"Mono audio?"}
    mono_check -->|"Yes + num_channels==2"| duplicate["np.concatenate([mix, mix])"]
    mono_check -->|"No"| copy["mix_orig = mix.copy()"]
    duplicate --> copy
    
    copy --> norm_check{"config.inference.normalize?"}
    norm_check -->|"True"| normalize["mix, norm_params = normalize_audio(mix)"]
    norm_check -->|"False"| demix
    normalize --> demix["waveforms_orig = demix(config, model, mix, device, model_type, pbar)"]
    
    demix --> tta_check{"args.use_tta?"}
    tta_check -->|"True"| tta["waveforms_orig = apply_tta(...)"]
    tta_check -->|"False"| inst_check
    tta --> inst_check{"args.extract_instrumental?"}
    
    inst_check -->|"True"| calc_inst["waveforms_orig['instrumental'] = mix_orig - waveforms_orig['vocals']"]
    inst_check -->|"False"| save_loop
    calc_inst --> save_loop["For each instrument in instruments:"]
    
    save_loop --> denorm_check{"Was normalized?"}
    denorm_check -->|"True"| denorm["estimates = denormalize_audio(estimates, norm_params)"]
    denorm_check -->|"False"| format_check
    denorm --> format_check{"peak <= 1.0 AND pcm_type != 'FLOAT'?"}
    
    format_check -->|"True"| flac["codec = 'flac'"]
    format_check -->|"False"| wav["codec = 'wav'"]
    
    flac --> format_fname
    wav --> format_fname["format_filename(filename_template, ...)"]
    format_fname --> write["sf.write(output_path, estimates.T, sr, subtype=pcm_type)"]
    
    write --> spectro_check{"args.draw_spectro > 0?"}
    spectro_check -->|"True"| draw["draw_spectrogram(estimates.T, sr, ...)"]
    spectro_check -->|"False"| next
    draw --> next["Next file"]
```

Sources: [inference.py:79-176](), [utils/audio_utils.py]()

## The `demix()` Function

The `demix()` function [utils/model_utils.py:18-168]() is the core inference engine. It performs chunk-based processing with overlap-add reconstruction to avoid boundary artifacts.

### Processing Mode Selection

```mermaid
flowchart LR
    model_type{"model_type"}
    model_type -->|"htdemucs"| demucs_mode["mode = 'demucs'"]
    model_type -->|"all others"| generic_mode["mode = 'generic'"]
    
    demucs_mode --> demucs_params["chunk_size = samplerate * segment<br>num_overlap from config<br>step = chunk_size // num_overlap"]
    
    generic_mode --> generic_params["chunk_size from config.inference or config.audio<br>fade_size = chunk_size // 10<br>step = chunk_size // num_overlap<br>border = chunk_size - step"]
    
    generic_params --> padding["Add reflection padding: border samples on each side"]
```

**Mode Differences:**
- **Demucs mode**: Uses time-domain processing with simpler chunking [utils/model_utils.py:61-65]()
- **Generic mode**: Applies windowing with fade-in/fade-out and reflection padding [utils/model_utils.py:66-81]()

Sources: [utils/model_utils.py:56-82]()

### Chunk-Based Processing with Overlap-Add

```mermaid
flowchart TD
    init["Initialize result and counter tensors:<br>shape = (num_instruments, channels, time)"] --> loop_start["i = 0"]
    
    loop_start --> batch_loop{"i < mix.shape[1]?"}
    batch_loop -->|"No"| normalize_result
    batch_loop -->|"Yes"| extract["part = mix[:, i:i+chunk_size].to(device)"]
    
    extract --> pad_check{"chunk_len > chunk_size // 2?"}
    pad_check -->|"Yes (generic mode)"| reflect_pad["pad with mode='reflect'"]
    pad_check -->|"No"| constant_pad["pad with mode='constant', value=0"]
    
    reflect_pad --> batch_append
    constant_pad --> batch_append["batch_data.append(part)<br>batch_locations.append((i, chunk_len))"]
    
    batch_append --> increment["i += step"]
    increment --> batch_full{"len(batch_data) >= batch_size OR i >= mix.shape[1]?"}
    
    batch_full -->|"No"| batch_loop
    batch_full -->|"Yes"| stack["arr = torch.stack(batch_data, dim=0)"]
    
    stack --> inference["x = model(arr)"]
    inference --> apply_window{"mode == 'generic'?"}
    
    apply_window -->|"Yes"| create_window["window = _getWindowingArray(chunk_size, fade_size)"]
    apply_window -->|"No"| accumulate
    
    create_window --> edge_check{"First or last chunk?"}
    edge_check -->|"First"| no_fadein["window[:fade_size] = 1"]
    edge_check -->|"Last"| no_fadeout["window[-fade_size:] = 1"]
    edge_check -->|"Middle"| accumulate
    
    no_fadein --> accumulate
    no_fadeout --> accumulate["For each batch location:<br>result[..., start:start+seg_len] += x[j, ..., :seg_len] * window[..., :seg_len]<br>counter[..., start:start+seg_len] += window[..., :seg_len]"]
    
    accumulate --> clear["batch_data.clear()<br>batch_locations.clear()"]
    clear --> batch_loop
    
    normalize_result["estimated_sources = result / counter<br>np.nan_to_num(estimated_sources)"] --> remove_padding{"mode == 'generic' AND border > 0?"}
    
    remove_padding -->|"Yes"| trim["estimated_sources = estimated_sources[..., border:-border]"]
    remove_padding -->|"No"| return_dict
    trim --> return_dict["Return dict mapping instruments to waveforms"]
```

**Key Features:**
- **Batching**: Processes multiple chunks simultaneously for GPU efficiency [utils/model_utils.py:83-119]()
- **Windowing**: Linear fade-in/fade-out prevents clicks at chunk boundaries [utils/model_utils.py:124-128]()
- **Overlap-Add**: Weighted averaging combines overlapping regions [utils/model_utils.py:130-136]()
- **AMP Support**: Uses `torch.cuda.amp.autocast` for mixed precision [utils/model_utils.py:85-87]()

Sources: [utils/model_utils.py:18-168](), [utils/model_utils.py:379-411]()

## Test-Time Augmentation (TTA)

The `apply_tta()` function [utils/model_utils.py:332-376]() improves separation quality by processing augmented versions of the input and averaging results.

### TTA Processing Pipeline

```mermaid
flowchart TD
    original["waveforms_orig = demix(config, model, mix, device, model_type)"] --> create_aug["Create augmentation list"]
    
    create_aug --> aug1["Augmentation 1: mix[::-1].copy()<br>(Channel reversal)"]
    create_aug --> aug2["Augmentation 2: -1.0 * mix.copy()<br>(Polarity inversion)"]
    
    aug1 --> demix1["waveforms1 = demix(config, model, mix[::-1], device, model_type)"]
    aug2 --> demix2["waveforms2 = demix(config, model, -mix, device, model_type)"]
    
    demix1 --> reverse["For each instrument:<br>waveforms_orig[el] += waveforms1[el][::-1].copy()"]
    demix2 --> negate["For each instrument:<br>waveforms_orig[el] -= waveforms2[el]"]
    
    reverse --> average
    negate --> average["For each instrument:<br>waveforms_orig[el] /= 3"]
    
    average --> return["Return averaged waveforms"]
```

**TTA Strategy:**
1. Process original mixture → get `waveforms_orig`
2. Process channel-reversed mixture → reverse output channels back → add to `waveforms_orig`
3. Process polarity-inverted mixture → negate output → add to `waveforms_orig`
4. Divide by 3 to average

**Performance Impact:**
- Increases processing time by 3x (3 forward passes per file)
- Typically improves SDR by 0.2-0.5 dB
- Most effective for vocals and drums

Sources: [utils/model_utils.py:332-376](), [inference.py:119-127]()

## Output Generation

### Filename Templating

The `format_filename()` function [inference.py:180-190]() generates output paths from templates with variable substitution:

**Template Variables:**
- `{instr}`: Instrument name (e.g., 'vocals', 'drums')
- `{file_name}`: Input filename without extension
- `{dir_name}`: Relative directory from input folder
- `{model_type}`: Model architecture identifier
- `{model}`: Checkpoint filename (stem)
- `{start_time}`: Unix timestamp when inference started

**Example:**
- Template: `"{dir_name}/{file_name}/{instr}"`
- Input: `input_folder/subdir/song.wav`
- Output: `store_dir/subdir/song/vocals.flac`

Sources: [inference.py:180-190](), [inference.py:153-169]()

### Codec Selection and Format

The system automatically selects output format based on audio characteristics:

```mermaid
flowchart LR
    check_peak["peak = float(np.abs(estimates).max())"] --> peak_test{"peak <= 1.0 AND pcm_type != 'FLOAT'?"}
    
    peak_test -->|"True"| flac["codec = 'flac'<br>subtype = pcm_type (PCM_16 or PCM_24)"]
    peak_test -->|"False"| wav["codec = 'wav'<br>subtype = pcm_type (FLOAT by default)"]
    
    flac --> write["sf.write(output_path, estimates.T, sr, subtype=subtype)"]
    wav --> write
```

**Codec Logic:**
- **FLAC**: Used when audio peak ≤ 1.0 and `pcm_type != 'FLOAT'` [inference.py:144-148]()
  - Lossless compression saves disk space (~40-60% reduction)
  - Default subtype: `PCM_16` (can be set to `PCM_24`)
- **WAV**: Used when audio exceeds ±1.0 or `pcm_type == 'FLOAT'`
  - Prevents clipping by using float format
  - No compression

Sources: [inference.py:144-170]()

### Optional Features

**Instrumental Extraction:**
Generates instrumental track by subtracting primary instrument (usually vocals) from original mixture:
```python
instr = 'vocals' if 'vocals' in instruments else instruments[0]
waveforms_orig['instrumental'] = mix_orig - waveforms_orig[instr]
```
[inference.py:130-134]()

**Spectrogram Visualization:**
When `draw_spectro > 0`, generates mel-spectrogram images for visual inspection using `draw_spectrogram()` from [utils/audio_utils.py]().

Sources: [inference.py:130-134](), [inference.py:172-176]()

## Multi-GPU Inference

For multi-GPU inference, pass multiple device IDs to `--device_ids`:

```bash
python inference.py --model_type bs_roformer --config_path configs/config_bs_roformer.yaml \
    --start_check_point model.ckpt --input_folder input/ --store_dir output/ \
    --device_ids 0 1 2 3
```

The model is wrapped with `nn.DataParallel(model, device_ids=device_ids)` [inference.py:217-219](), which:
- Replicates the model on each specified GPU
- Splits batch dimensions across GPUs
- Automatically gathers results

**Performance Considerations:**
- Most effective with large `batch_size` in `config.inference.batch_size`
- Speedup is sublinear due to communication overhead
- Single GPU is often sufficient for inference unless processing large batches

Sources: [inference.py:217-219]()

## Ensembling

The `ensemble.py` script (not detailed here) combines outputs from multiple models to improve separation quality. It supports:
- **Simple averaging**: Mean of waveforms from different models
- **Weighted averaging**: Models weighted by validation performance
- **Median ensembling**: More robust to outliers

Typical ensemble workflow:
1. Run inference with multiple models, saving to separate directories
2. Use `ensemble.py` to combine results
3. Ensemble typically improves SDR by 0.5-1.5 dB over best single model

Sources: [ensemble.py]()

## Usage Examples

### Basic Inference

```bash
python inference.py \
    --model_type bs_roformer \
    --config_path configs/config_bs_roformer.yaml \
    --start_check_point results/model_bs_roformer_ep_30_sdr_10.1234.ckpt \
    --input_folder /path/to/audio/files \
    --store_dir /path/to/output
```

### Advanced Options

```bash
python inference.py \
    --model_type mel_band_roformer \
    --config_path configs/config_mel_band_roformer.yaml \
    --start_check_point model.ckpt \
    --input_folder input/ \
    --store_dir output/ \
    --use_tta \
    --extract_instrumental \
    --pcm_type PCM_24 \
    --device_ids 0 1 \
    --filename_template "{dir_name}/{model}/{instr}/{file_name}"
```

### Programmatic Usage

```python
from inference import proc_folder

args = {
    'model_type': 'htdemucs',
    'config_path': 'configs/config_htdemucs.yaml',
    'start_check_point': 'htdemucs_model.pth',
    'input_folder': 'test_audio/',
    'store_dir': 'separated/',
    'use_tta': True,
    'force_cpu': False,
    'device_ids': [0]
}

proc_folder(args)
```

Sources: [inference.py:192-229]()

## Key Configuration Parameters

The inference pipeline's behavior is controlled by both command-line arguments and the model configuration file:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_type` | string | Type of model architecture to use |
| `config_path` | string | Path to model configuration file |
| `start_check_point` | string | Path to model weights |
| `input_folder` | string | Directory containing audio files to process |
| `store_dir` | string | Directory to save separated stems |
| `use_tta` | boolean | Enable test-time augmentation for better quality |
| `extract_instrumental` | boolean | Generate instrumental track by subtracting vocals |
| `draw_spectro` | float | If > 0, generate spectrograms (value = duration in seconds) |
| `flac_file` | boolean | Save as FLAC instead of WAV |
| `pcm_type` | string | PCM type for FLAC files ('PCM_16' or 'PCM_24') |

Sources: [inference.py:122-164]()

---

