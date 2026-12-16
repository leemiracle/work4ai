<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 9 Tools and Utilities · fetched 2026-11-25 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/calculate_metrics.py](tools/calculate_metrics.py)
- [tools/delete_slience.py](tools/delete_slience.py)
- [tools/find_wavs.py](tools/find_wavs.py)
- [tools/preprocessing_dataset.py](tools/preprocessing_dataset.py)

</details>



The FullSubNet system provides several command-line tools and utility scripts for dataset preparation, metric calculation, and audio file management. These tools complement the core training and inference pipelines by enabling dataset curation, batch evaluation of model outputs, and preprocessing operations.

This page documents standalone scripts located in the `tools/` directory. For training and inference entry points, see [Getting Started](#2). For metric implementations and loss functions, see [Evaluation and Metrics](#7).

---

## Overview of Tools

The tools directory contains four main utility scripts:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `preprocessing_dataset.py` | Dataset curation and filtering | Preparing clean speech datasets by filtering files based on duration, clipping, and activity thresholds |
| `calculate_metrics.py` | Batch metric computation | Evaluating enhanced audio against reference clean audio using objective quality metrics |
| `find_wavs.py` | WAV file discovery | Generating file lists from multiple directories for dataset configuration |
| `delete_slience.py` | Silence removal | Removing silent segments from audio recordings based on timestamp annotations |

These tools are designed to be run independently from the command line and do not require the training or inference infrastructure.

**Sources:** [tools/calculate_metrics.py:1-237](), [tools/preprocessing_dataset.py:1-105](), [tools/find_wavs.py:1-41](), [tools/delete_slience.py:1-70]()

---

## System Integration

```mermaid
graph TB
    subgraph "Dataset Preparation Phase"
        RawData["Raw Audio Files<br/>Multiple directories"]
        PreprocessTool["preprocessing_dataset.py<br/>━━━━━━━━━━━━━━━<br/>Filters:<br/>• Duration check<br/>• Clipping detection<br/>• Activity threshold"]
        RawData --> PreprocessTool
        PreprocessTool --> FilteredList["Filtered File List<br/>SCP text file"]
        
        FindWavs["find_wavs.py<br/>━━━━━━━━━━━━━━━<br/>Collects WAV paths<br/>from directories"]
        RawData --> FindWavs
        FindWavs --> PathList["Path List<br/>Text file"]
    end
    
    subgraph "Training Pipeline"
        FilteredList --> DatasetConfig["Dataset Configuration<br/>train.toml"]
        PathList --> DatasetConfig
        DatasetConfig --> Training["Training System"]
        Training --> Checkpoints["Model Checkpoints"]
    end
    
    subgraph "Inference Pipeline"
        Checkpoints --> Inference["Inference System"]
        NoisyAudio["Noisy Audio Files"] --> Inference
        Inference --> EnhancedAudio["Enhanced Audio<br/>Output directory"]
    end
    
    subgraph "Evaluation Phase"
        EnhancedAudio --> CalcMetrics["calculate_metrics.py<br/>━━━━━━━━━━━━━━━<br/>Metrics:<br/>• SI_SDR<br/>• STOI<br/>• WB_PESQ<br/>• NB_PESQ"]
        RefAudio["Reference Clean Audio"] --> CalcMetrics
        CalcMetrics --> MetricResults["Metric Results<br/>━━━━━━━━━━━━━━━<br/>• Console output<br/>• Excel export"]
    end
    
    style PreprocessTool fill:#e1f5ff
    style CalcMetrics fill:#e8f5e9
    style FindWavs fill:#fff4e1
```

**Diagram: Tools in the FullSubNet Workflow**

This diagram shows how utility tools integrate with the broader system. `preprocessing_dataset.py` and `find_wavs.py` prepare file lists during dataset preparation, which feed into training configuration. `calculate_metrics.py` operates after inference to evaluate model performance against reference audio.

**Sources:** [tools/preprocessing_dataset.py:1-105](), [tools/calculate_metrics.py:1-237](), [tools/find_wavs.py:1-41]()

---

## Dataset Preprocessing

The `preprocessing_dataset.py` script curates clean speech datasets by filtering audio files based on quality criteria. This tool is essential for preparing training data that meets minimum requirements for duration, dynamic range, and speech activity.

### Functionality

```mermaid
graph LR
    subgraph "Input"
        Candidates["Candidate Datasets<br/>candidate_datasets list"]
        Config["Configuration Parameters<br/>━━━━━━━━━━━━━━━<br/>• sr: 16000<br/>• wav_min_second: 3<br/>• activity_threshold: 0.6<br/>• total_hrs: 30.0"]
    end
    
    subgraph "Processing Pipeline"
        FindFiles["librosa.util.find_files<br/>Collect all WAV files"]
        Shuffle["random.shuffle<br/>Randomize order"]
        
        Candidates --> FindFiles
        FindFiles --> Shuffle
        
        Shuffle --> CheckLoop["For each WAV file"]
        
        CheckLoop --> LoadWav["load_wav<br/>Load audio at sr"]
        LoadWav --> Check1["is_clipped<br/>Check amplitude"]
        Check1 --> Check2["activity_detector<br/>Check speech activity"]
        Check2 --> Check3["Duration check<br/>≥ wav_min_second"]
        
        Check3 --> Decision{"Pass all<br/>checks?"}
        Decision -->|Yes| Accumulate["Accumulate duration<br/>Add to output list"]
        Decision -->|No| Reject["Reject file<br/>Log reason"]
        
        Accumulate --> TargetCheck{"Reached<br/>total_hrs?"}
        TargetCheck -->|No| CheckLoop
        TargetCheck -->|Yes| WriteFile["Write SCP file<br/>dist_file"]
    end
    
    subgraph "Output"
        WriteFile --> OutputSCP["Output SCP File<br/>User-relative paths"]
        Reject --> RejectLists["Rejection Lists<br/>━━━━━━━━━━━━━━━<br/>• is_clipped_wav_list<br/>• is_low_activity_list<br/>• is_too_short_list"]
    end
    
    Config --> CheckLoop
```

**Diagram: Dataset Preprocessing Pipeline**

The preprocessing pipeline loads candidate audio files, applies quality filters, and accumulates files until reaching a target duration threshold.

**Sources:** [tools/preprocessing_dataset.py:40-104]()

### Configuration Parameters

The script uses hardcoded configuration at the top of the file that should be modified before execution:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `candidate_datasets` | `list[str]` | Dataset paths | List of directories to search for audio files |
| `dataset_limit` | `int` or `None` | `None` | Maximum number of files to process (for testing) |
| `dataset_offset` | `int` | `0` | Number of files to skip from beginning |
| `dist_file` | `Path` | Configured path | Output SCP file path (user-relative format) |
| `sr` | `int` | `16000` | Target sample rate for loading audio |
| `wav_min_second` | `float` | `3.0` | Minimum duration in seconds |
| `activity_threshold` | `float` | `0.6` | Minimum speech activity ratio (0.0-1.0) |
| `total_hrs` | `float` | `30.0` | Target total hours of curated data |

**Sources:** [tools/preprocessing_dataset.py:13-30]()

### Quality Checks

Three quality checks are applied sequentially using functions from `audio_zen.acoustics.feature`:

1. **Duration Check** (`wav_duration < wav_min_second`): Filters out files shorter than the minimum duration threshold. This ensures training samples have sufficient temporal context.

2. **Clipping Detection** (`is_clipped(y)`): Identifies files with amplitude saturation. Clipped audio introduces distortion artifacts that degrade training quality.

3. **Activity Detection** (`activity_detector(y) < activity_threshold`): Measures the proportion of frames with speech activity. Files below the threshold contain too much silence or background noise.

Files failing any check are excluded from the output list but logged separately for inspection.

**Sources:** [tools/preprocessing_dataset.py:67-81](), [audio_zen/acoustics/feature.py]()

### Output Format

The script generates:

1. **SCP Text File** (`dist_file`): Contains user-relative paths (using `~` for home directory) of selected files, one per line. This format is compatible with dataset loading utilities.

2. **Console Summary**: Prints statistics including:
   - Total original files examined
   - Selected files and accumulated duration
   - Counts for each rejection category
   - Output file path

**Example output:**
```
======================================================================
Speech Preprocessing
	 Original files: 15234
	 Selected files: 30.142 hrs, 7823 files.
	 is_clipped_wav: 234
	 is_low_activity: 4521
	 is_too_short: 2656
	 dist file:
	 ~/Datasets/DNS-Challenge-ICASSP/datasets/german_3s_0.6_30hrs.txt
======================================================================
```

**Sources:** [tools/preprocessing_dataset.py:90-104]()

### Usage Example

Modify the configuration parameters at the top of the script, then execute:

```bash
python tools/preprocessing_dataset.py
```

The script processes files sequentially with a progress bar and stops when the target duration is reached.

**Sources:** [tools/preprocessing_dataset.py:1-105]()

---

## Metric Calculation Tools

The `calculate_metrics.py` script computes objective quality metrics for batch evaluation of enhanced audio files against reference clean audio. This is the primary tool for quantifying model performance after inference.

### Command-Line Interface

```mermaid
graph TB
    subgraph "Required Arguments"
        ArgR["-R / --reference<br/>Path to reference audio<br/>━━━━━━━━━━━━━━━<br/>Can be:<br/>• Directory<br/>• SCP file"]
        ArgE["-E / --estimated<br/>Path to enhanced audio<br/>━━━━━━━━━━━━━━━<br/>Can be:<br/>• Directory<br/>• SCP file"]
        ArgM["-M / --metric_types<br/>Comma-separated metrics<br/>━━━━━━━━━━━━━━━<br/>Examples:<br/>• SI_SDR<br/>• STOI<br/>• WB_PESQ<br/>• NB_PESQ"]
    end
    
    subgraph "Optional Arguments"
        ArgSR["--sr<br/>Sample rate<br/>Default: 16000"]
        ArgD["-D / --export_dir<br/>Export results to Excel<br/>Optional directory"]
        ArgS["-S / --specific_dataset<br/>Dataset-specific alignment<br/>━━━━━━━━━━━━━━━<br/>Options:<br/>• dns_1<br/>• dns_2<br/>• maxhub_noisy"]
        ArgLimit["--limit<br/>Limit number of samples<br/>Work in progress"]
        ArgOffset["--offset<br/>Skip N samples<br/>Work in progress"]
    end
    
    subgraph "Execution"
        ArgR --> PreProcess["pre_processing<br/>Find and align files"]
        ArgE --> PreProcess
        ArgS --> PreProcess
        
        PreProcess --> MetricFunc["compute_metric<br/>━━━━━━━━━━━━━━━<br/>Parallel computation<br/>n_jobs=40"]
        
        ArgM --> MetricFunc
        ArgSR --> MetricFunc
        
        MetricFunc --> Results["Print mean scores<br/>to console"]
        
        ArgD --> Export["Export to Excel<br/>Per-file scores"]
        MetricFunc --> Export
    end
```

**Diagram: calculate_metrics.py Execution Flow**

The script accepts paths to reference and enhanced audio, validates file alignment, computes metrics in parallel, and optionally exports detailed results.

**Sources:** [tools/calculate_metrics.py:158-197]()

### Argument Reference

| Argument | Required | Type | Description |
|----------|----------|------|-------------|
| `-R`, `--reference` | Yes | `str` | Directory or SCP file containing reference (clean) audio |
| `-E`, `--estimated` | Yes | `str` | Directory or SCP file containing enhanced audio |
| `-M`, `--metric_types` | Yes | `str` | Comma-separated metric names (e.g., `SI_SDR,STOI,WB_PESQ`) |
| `--sr` | No | `int` | Sample rate for loading audio (default: 16000) |
| `-D`, `--export_dir` | No | `str` | Directory for Excel export of per-file results |
| `-S`, `--specific_dataset` | No | `str` | Dataset type for custom alignment logic (`dns_1`, `dns_2`, `maxhub_noisy`) |
| `--limit` | No | `int` | Maximum number of samples to process (WIP) |
| `--offset` | No | `int` | Number of samples to skip (WIP) |

**Sources:** [tools/calculate_metrics.py:201-234]()

### File Alignment Strategies

The script supports two alignment strategies between reference and enhanced audio files:

#### Default Alignment

When `--specific_dataset` is not specified, the script performs strict one-to-one alignment:

1. Files are discovered using `librosa.util.find_files` (for directories) or loaded from SCP files
2. Lists are checked for equal length and matching basenames (via `check_two_aligned_list`)
3. Files must have identical basenames (without extensions) in the same order

This strategy requires enhanced files to be named identically to reference files.

**Sources:** [tools/calculate_metrics.py:63-80](), [tools/calculate_metrics.py:119-124]()

#### Dataset-Specific Alignment

For non-standard naming conventions, the `--specific_dataset` parameter enables custom matching logic:

**DNS-1 Format** (`--specific_dataset dns_1`):
- Enhanced file: `noisy_<suffix>.wav`
- Reference file: `clean_<suffix>.wav`
- Matches by extracting and comparing suffix patterns

**DNS-2 Format** (`--specific_dataset dns_2`):
- Enhanced file: `synthetic_<details>_fileid_N.wav`
- Reference file: `synthetic_clean_fileid_N.wav`
- Matches by extracting file ID number

**MaxHub Noisy Format** (`--specific_dataset maxhub_noisy`):
- Intended for multi-channel audio with reference channel selection
- Implementation incomplete in provided code

**Sources:** [tools/calculate_metrics.py:81-114]()

### Metric Computation

```mermaid
graph LR
    subgraph "Metric Function Loading"
        MetricsModule["audio_zen.metrics module<br/>Import all metric functions"]
        GetMembers["getmembers + isfunction<br/>Build metrics_dict"]
        MetricsModule --> GetMembers
        GetMembers --> Lookup["Lookup by metric_type<br/>e.g., 'SI_SDR'"]
    end
    
    subgraph "Parallel Processing"
        RefWav["Reference WAV<br/>librosa.load at sr"]
        EstWav["Enhanced WAV<br/>librosa.load at sr"]
        
        Lookup --> MetricFunc["metric_function<br/>(ref_wav, est_wav)"]
        RefWav --> MetricFunc
        EstWav --> MetricFunc
        
        MetricFunc --> Score["Metric Score<br/>float value"]
        
        Score --> Store["Store with basename"]
    end
    
    subgraph "Parallelization"
        Store --> Joblib["Parallel(n_jobs=40)<br/>delayed(calculate_metric)"]
        Joblib --> AllResults["metrics_result_store<br/>List of (basename, score)"]
    end
    
    subgraph "Output"
        AllResults --> Mean["np.mean<br/>Compute average"]
        Mean --> Console["Print to console"]
        AllResults --> Excel["tablib.Dataset<br/>Export to Excel"]
    end
```

**Diagram: Metric Computation Pipeline**

The computation pipeline loads metrics from the `audio_zen.metrics` module, processes files in parallel using joblib, and aggregates results for output.

**Sources:** [tools/calculate_metrics.py:127-156]()

### Parallel Processing

The script uses `joblib.Parallel` with `n_jobs=40` for concurrent metric computation:

- Each worker loads a reference/enhanced pair using `librosa.load`
- Multi-channel audio (if present) uses only the first channel
- Length mismatches trigger a warning but truncate to the shorter length
- Returns a tuple of `(basename, metric_value)`

This parallelization significantly reduces computation time for large evaluation sets.

**Sources:** [tools/calculate_metrics.py:132-155]()

### Output Formats

#### Console Output

Mean metric values are printed to stdout:
```
=== /path/to/enhanced === /path/to/reference ===
SI_SDR: 15.234
STOI: 0.921
WB_PESQ: 2.847
```

**Sources:** [tools/calculate_metrics.py:173-181]()

#### Excel Export

When `--export_dir` is specified, the script generates separate Excel files for each metric using the `tablib` library:

- Filename: `<metric_type>.xlsx` (e.g., `SI_SDR.xlsx`)
- Columns: "Speech" (basename), metric name (score)
- One row per audio file
- Located in the export directory

This format enables per-file inspection and statistical analysis in spreadsheet software.

**Sources:** [tools/calculate_metrics.py:184-196]()

### Usage Examples

**Basic metric computation:**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/clean_audio \
    -E ~/experiments/fullsubnet_output \
    -M SI_SDR,STOI,WB_PESQ
```

**With Excel export:**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/clean_audio \
    -E ~/experiments/fullsubnet_output \
    -M SI_SDR,STOI,WB_PESQ,NB_PESQ \
    -D ~/experiments/fullsubnet_results
```

**DNS-1 dataset alignment:**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/dns1/clean \
    -E ~/experiments/dns1_enhanced \
    -M SI_SDR,STOI \
    -S dns_1
```

**Custom sample rate:**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/clean_48k \
    -E ~/experiments/enhanced_48k \
    -M SI_SDR,STOI \
    --sr 48000
```

**Sources:** [tools/calculate_metrics.py:199-236]()

### Integration with Evaluation System

The metric functions used by `calculate_metrics.py` are imported from `audio_zen.metrics`:

- `SI_SDR`: Scale-Invariant Signal-to-Distortion Ratio
- `STOI`: Short-Time Objective Intelligibility
- `WB_PESQ`: Wideband Perceptual Evaluation of Speech Quality
- `NB_PESQ`: Narrowband PESQ
- `SSNR`: Segmental Signal-to-Noise Ratio
- `LSD`: Log-Spectral Distance
- `SRMR`: Speech-to-Reverberation Modulation Energy Ratio

The script dynamically discovers available metrics using Python introspection (`getmembers` + `isfunction`), enabling extensibility when new metrics are added to the module.

For detailed metric descriptions, see [Metrics Overview](#7.1).

**Sources:** [tools/calculate_metrics.py:8-16](), [tools/calculate_metrics.py:127-130]()

---

## Audio File Utilities

The FullSubNet system includes two utility scripts for audio file management: `find_wavs.py` for discovering and listing WAV files, and `delete_slience.py` for removing silent segments based on annotations.

### WAV File Discovery (find_wavs.py)

This script collects WAV file paths from multiple directories and generates a text file for dataset configuration.

#### Functionality

```mermaid
graph TD
    DirList["dir_list<br/>List of directories"]
    DistPath["dist_path<br/>Output text file path"]
    
    DirList --> Expand["Path.expanduser()<br/>Path.absolute()<br/>Resolve paths"]
    
    Expand --> FindFiles["librosa.util.find_files<br/>Collect sorted WAV paths"]
    
    FindFiles --> Concat["Concatenate all paths<br/>file_path_list"]
    
    Concat --> Filter["Optional filtering<br/>Transform paths"]
    
    Filter --> Format["Format with metadata<br/>spk1___N___utt1___90___0_300"]
    
    Format --> Write["Write to text file<br/>One line per file"]
    
    DistPath --> Write
    
    Write --> Output["Output Text File<br/>Sorted file list"]
```

**Diagram: find_wavs.py Workflow**

The script expands directory paths, discovers WAV files using librosa, optionally transforms paths, and writes a formatted text file.

**Sources:** [tools/find_wavs.py:1-41]()

#### Configuration

Modify these parameters at the top of the script:

```python
dir_list = [
    "~/Datasets/keyboard1_shrink/0/noisy",
    "~/Datasets/keyboard1_shrink/1/noisy",
    # ... additional directories
]
dist_path = Path("~/Datasets/hongh4_train.txt").expanduser().absolute()
```

The script processes each directory, uses `librosa.util.find_files` to discover WAV files (sorted), and concatenates results.

**Sources:** [tools/find_wavs.py:7-19]()

#### Output Format

Each line in the output file follows this format:
```
spk1___<index>___utt1___90___0_300	<absolute_file_path>
```

This format includes metadata fields (speaker, index, utterance, duration, offsets) followed by a tab-separated file path. The specific format appears designed for a particular dataset structure.

**Sources:** [tools/find_wavs.py:33-37]()

#### Usage

Modify configuration parameters and execute:
```bash
python tools/find_wavs.py
```

The script prints the total number of files found and writes the formatted list to the specified output path.

**Sources:** [tools/find_wavs.py:23-40]()

---

### Silence Removal (delete_slience.py)

This script removes silent segments from multi-channel noisy audio and single-channel clean audio based on timestamp annotations in text files.

#### Functionality Overview

The script processes audio files with corresponding timestamp annotations that mark speech and silence regions:

1. Reads multi-channel noisy WAV and single-channel clean WAV
2. Loads timestamp annotation file (`.txt`)
3. Extracts only non-silence segments based on timestamps
4. Concatenates valid segments
5. Writes processed audio to output directories

**Sources:** [tools/delete_slience.py:1-70]()

#### Configuration

Hardcoded paths at the top of the script:

```python
noisy_dir = Path("~/Datasets/simulation_array26cm_20210119_shuf100/noisy")
clean_dir = Path("~/Datasets/simulation_array26cm_20210119_shuf100/clean")
text_dir = Path("~/Datasets/simulation_array26cm_20210119_shuf100/txt")
dist_dir = Path("~/Datasets/simulation_array26cm_20210119_shuf100/dist_single")
```

**Sources:** [tools/delete_slience.py:10-26]()

#### Processing Pipeline

```mermaid
graph TD
    Input["Input Files<br/>━━━━━━━━━━━━━━━<br/>• Noisy WAV (multi-ch)<br/>• Clean WAV (mono)<br/>• Timestamp TXT"]
    
    FindFiles["librosa.util.find_files<br/>Discover noisy files"]
    
    Input --> FindFiles
    
    FindFiles --> FilterSingle["Filter for 'single_*'<br/>basename pattern"]
    
    FilterSingle --> LoadAudio["librosa.load<br/>━━━━━━━━━━━━━━━<br/>Load noisy (multichannel)<br/>Load clean (mono)<br/>sr=16000"]
    
    LoadAudio --> LoadTimestamps["Read timestamp file<br/>Parse lines:<br/>name start_time end_time"]
    
    LoadTimestamps --> ProcessSegments["For each timestamp line"]
    
    ProcessSegments --> CheckSilence{"name == 'sil'?"}
    
    CheckSilence -->|No| Extract["Extract segment<br/>noisy[:, start:end]<br/>clean[start:end]"]
    CheckSilence -->|Yes| Skip["Skip segment"]
    
    Extract --> Concatenate["np.concatenate<br/>Accumulate valid segments"]
    
    Concatenate --> CheckMore{"More<br/>segments?"}
    CheckMore -->|Yes| ProcessSegments
    CheckMore -->|No| Write["soundfile.write<br/>━━━━━━━━━━━━━━━<br/>Save to dist_dir/noisy<br/>Save to dist_dir/clean"]
    
    Write --> Output["Output Files<br/>━━━━━━━━━━━━━━━<br/>Valid audio only<br/>Silence removed"]
```

**Diagram: Silence Removal Pipeline**

The script iterates through noisy files, loads corresponding clean audio and timestamps, extracts non-silence segments, and writes concatenated results.

**Sources:** [tools/delete_slience.py:30-69]()

#### Timestamp File Format

Text files contain one line per segment:
```
speech 0 16000
sil 16000 24000
speech 24000 48000
```

Format: `<label> <start_sample> <end_sample>`
- `label`: "speech" or "sil" (silence)
- `start_sample`, `end_sample`: Sample indices (not time in seconds)

**Sources:** [tools/delete_slience.py:46-62]()

#### Output

Processed files are written to two subdirectories under `dist_dir`:
- `dist_dir/noisy/`: Multi-channel noisy audio with silence removed
- `dist_dir/clean/`: Single-channel clean audio with silence removed

Both files maintain the original basename and sample rate (16000 Hz).

**Sources:** [tools/delete_slience.py:24-69]()

#### Usage

Modify configuration paths and execute:
```bash
python tools/delete_slience.py
```

The script processes all files in `noisy_dir` that match the `single_*` pattern, with progress displayed via `tqdm`.

**Sources:** [tools/delete_slience.py:1-70]()

---

## Utility Function Reference

### Path Manipulation

**`load_wav_paths_from_scp(scp_path, to_abs=True)`**

Loads WAV file paths from an SCP (script) text file, one path per line.

- **Parameters:**
  - `scp_path` (str): Path to SCP file
  - `to_abs` (bool): Convert paths to absolute (default: True)
- **Returns:** `list[str]` of file paths
- **Location:** [tools/calculate_metrics.py:20-30]()

**`get_basename(path)`**

Extracts filename without extension.

- **Parameters:** `path` (str)
- **Returns:** `str` basename
- **Location:** [tools/calculate_metrics.py:59-60]()

**`offset_and_limit(data_list, offset, limit)`**

Applies offset and limit to a list for pagination.

- **Parameters:**
  - `data_list` (list): Input list
  - `offset` (int): Skip first N items
  - `limit` (int or None): Maximum items to return
- **Returns:** Sliced list
- **Location:** [tools/preprocessing_dataset.py:33-37]()

### Dataset Alignment

**`check_two_aligned_list(a, b)`**

Validates that two lists have equal length and matching basenames at each position. Raises `AssertionError` on mismatch.

- **Parameters:** `a`, `b` (list): Lists to compare
- **Location:** [tools/calculate_metrics.py:119-124]()

**`shrink_multi_channel_path(full_dataset_list, num_channels)`**

Reduces multi-channel file lists by removing channel suffixes (e.g., `_mic1.wav`, `_mic2.wav` → `.wav`).

- **Parameters:**
  - `full_dataset_list` (list): Full file list
  - `num_channels` (int): Number of channels per recording
- **Returns:** Shrunk list with channel count reduction factor
- **Location:** [tools/calculate_metrics.py:33-56]()

**`pre_processing(est, ref, specific_dataset=None)`**

Discovers and aligns estimated/reference file lists using directory scanning or SCP files.

- **Parameters:**
  - `est` (str): Path to enhanced audio directory or SCP
  - `ref` (str): Path to reference audio directory or SCP
  - `specific_dataset` (str or None): Dataset type for custom alignment
- **Returns:** Tuple of `(reference_wav_paths, estimated_wav_paths)`
- **Location:** [tools/calculate_metrics.py:63-116]()

---

## Summary

The FullSubNet tools directory provides essential utilities for dataset preparation and model evaluation:

- **preprocessing_dataset.py**: Curates clean speech datasets by filtering based on duration, clipping, and activity thresholds, outputting SCP file lists for training configuration
- **calculate_metrics.py**: Batch computes objective quality metrics (SI-SDR, STOI, PESQ, etc.) with parallel processing and Excel export capabilities
- **find_wavs.py**: Generates formatted file lists from multiple directories for dataset organization
- **delete_slience.py**: Removes silent segments from annotated multi-channel audio recordings

These tools complement the core training and inference systems by enabling end-to-end workflows from raw data to quantitative evaluation.

**Sources:** [tools/calculate_metrics.py:1-237](), [tools/preprocessing_dataset.py:1-105](), [tools/find_wavs.py:1-41](), [tools/delete_slience.py:1-70]()

---

