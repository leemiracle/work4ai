<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 9 Evaluation and Metrics · fetched 2026-12-09 -->

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bins/calc_metrics.py](bins/calc_metrics.py)
- [egs/metrics/README.md](egs/metrics/README.md)
- [pretrained/README.md](pretrained/README.md)
- [pretrained/bert-base-uncased/README.md](pretrained/bert-base-uncased/README.md)
- [pretrained/facebook/bart-base/README.md](pretrained/facebook/bart-base/README.md)
- [pretrained/roberta-base/README.md](pretrained/roberta-base/README.md)

</details>



## Purpose and Scope

This document describes Amphion's comprehensive evaluation framework for assessing the quality of generated audio. The system provides objective metrics across five categories: F0 modeling, energy modeling, intelligibility, spectrogram distortion, and speaker similarity. The evaluation infrastructure supports both paired audio comparisons (reference vs. generated) and content-free similarity assessment.

For information about the training pipeline that produces models to be evaluated, see [Training](#7). For details on the inference pipeline that generates audio for evaluation, see [Inference](#8). For visualization of evaluation results in singing voice conversion contexts, see [SingVisio](#10.1).

## Evaluation System Architecture

The evaluation system is orchestrated by `bins/calc_metrics.py`, which provides a unified interface to 16 different objective metrics. The system operates on pairs of audio directories (reference and generated) and produces JSON-formatted results.

```mermaid
graph TB
    subgraph Input["Input Data"]
        RefDir["Reference Audio Directory<br/>ref_dir/*.wav"]
        GenDir["Generated Audio Directory<br/>deg_dir/*.wav"]
        Config["Configuration Parameters<br/>--metrics, --fs, --similarity_model"]
        LTRFile["Optional Transcription File<br/>ltr_path (for gt_content mode)"]
    end
    
    subgraph MainScript["bins/calc_metrics.py"]
        CalcMetric["calc_metric() Function<br/>Lines 64-165"]
        MetricRouter["Metric Router<br/>METRIC_FUNC Dictionary<br/>Lines 44-61"]
    end
    
    subgraph MetricModules["Metric Implementation Modules"]
        subgraph F0Metrics["F0 Metrics<br/>evaluation/metrics/f0/"]
            FPC["extract_fpc()<br/>F0 Pearson Coefficients"]
            F0RMSE["extract_f0rmse()<br/>F0 Root Mean Square Error"]
            PeriodicityRMSE["extract_f0_periodicity_rmse()<br/>F0 Periodicity RMSE"]
            VUVF1["extract_f1_v_uv()<br/>Voiced/Unvoiced F1 Score"]
        end
        
        subgraph EnergyMetrics["Energy Metrics<br/>evaluation/metrics/energy/"]
            EnergyRMSE["extract_energy_rmse()<br/>Energy Root Mean Square Error"]
            EnergyPC["extract_energy_pearson_coeffcients()<br/>Energy Pearson Coefficients"]
        end
        
        subgraph IntellMetrics["Intelligibility Metrics<br/>evaluation/metrics/intelligibility/"]
            WER["extract_wer()<br/>Word Error Rate"]
            CER["extract_cer()<br/>Character Error Rate"]
        end
        
        subgraph SpecMetrics["Spectrogram Metrics<br/>evaluation/metrics/spectrogram/"]
            MCD["extract_mcd()<br/>Mel Cepstral Distortion"]
            PESQ["extract_pesq()<br/>Perceptual Evaluation"]
            FAD["extract_fad()<br/>Frechet Audio Distance"]
            STOI["extract_stoi()<br/>Short Time Intelligibility"]
            MSTFT["extract_mstft()<br/>Multi-Resolution STFT"]
            SISDR["extract_si_sdr()<br/>Scale Invariant SDR"]
            SISNR["extract_si_snr()<br/>Scale Invariant SNR"]
        end
        
        subgraph SimilarityMetrics["Speaker Similarity<br/>evaluation/metrics/similarity/"]
            Similarity["extract_similarity()<br/>Speaker embedding comparison"]
        end
    end
    
    subgraph PretrainedModels["Pretrained Model Dependencies"]
        WhisperModel["Whisper Model<br/>medium.pt<br/>Used for WER/CER transcription"]
        RawNet3Model["RawNet3<br/>model.pt<br/>Speaker embedding extraction"]
        WavLMModel["WavLM<br/>wavlm-base-plus-sv<br/>Default speaker similarity"]
        BERTModels["BERT/RoBERTa/BART<br/>Required for FAD metric"]
    end
    
    subgraph Output["Output"]
        ResultJSON["result.json<br/>Per-metric scores<br/>JSON format"]
    end
    
    RefDir --> CalcMetric
    GenDir --> CalcMetric
    Config --> CalcMetric
    LTRFile -.-> CalcMetric
    
    CalcMetric --> MetricRouter
    
    MetricRouter --> FPC
    MetricRouter --> F0RMSE
    MetricRouter --> PeriodicityRMSE
    MetricRouter --> VUVF1
    MetricRouter --> EnergyRMSE
    MetricRouter --> EnergyPC
    MetricRouter --> WER
    MetricRouter --> CER
    MetricRouter --> MCD
    MetricRouter --> PESQ
    MetricRouter --> FAD
    MetricRouter --> STOI
    MetricRouter --> MSTFT
    MetricRouter --> SISDR
    MetricRouter --> SISNR
    MetricRouter --> Similarity
    
    WhisperModel --> WER
    WhisperModel --> CER
    RawNet3Model -.-> Similarity
    WavLMModel --> Similarity
    BERTModels --> FAD
    
    FPC --> ResultJSON
    F0RMSE --> ResultJSON
    PeriodicityRMSE --> ResultJSON
    VUVF1 --> ResultJSON
    EnergyRMSE --> ResultJSON
    EnergyPC --> ResultJSON
    WER --> ResultJSON
    CER --> ResultJSON
    MCD --> ResultJSON
    PESQ --> ResultJSON
    FAD --> ResultJSON
    STOI --> ResultJSON
    MSTFT --> ResultJSON
    SISDR --> ResultJSON
    SISNR --> ResultJSON
    Similarity --> ResultJSON
```

**Evaluation System Architecture**: This diagram illustrates how `calc_metrics.py` orchestrates the evaluation pipeline. The system accepts reference and generated audio directories, routes metric requests through the `METRIC_FUNC` dictionary, invokes appropriate metric implementations, and aggregates results into a JSON output file. Pretrained models (Whisper, RawNet3, WavLM, BERT family) support specific metrics that require deep learning-based analysis.

Sources: [bins/calc_metrics.py:1-269](), [egs/metrics/README.md:1-172]()

## Metric Categories

### F0 (Fundamental Frequency) Modeling Metrics

F0 metrics assess the accuracy of pitch modeling in generated audio. These metrics are critical for evaluating prosody quality in speech synthesis and voice conversion tasks.

| Metric Key | Full Name | Description | Implementation |
|------------|-----------|-------------|----------------|
| `fpc` | F0 Pearson Coefficients | Measures linear correlation between reference and generated F0 contours | `evaluation/metrics/f0/f0_pearson_coefficients.py` |
| `f0rmse` | F0 Root Mean Square Error | Quantifies absolute pitch deviation in Hertz | `evaluation/metrics/f0/f0_rmse.py` |
| `f0_periodicity_rmse` | F0 Periodicity RMSE | Evaluates periodicity accuracy in voiced regions | `evaluation/metrics/f0/f0_periodicity_rmse.py` |
| `v_uv_f1` | Voiced/Unvoiced F1 Score | Classification accuracy for voiced vs. unvoiced frames | `evaluation/metrics/f0/v_uv_f1.py` |

**Configuration Options**:
- `--f0_subtract_mean`: Whether to compute F0 metrics with mean value subtracted (default: `True`)
- `--align_method`: Method for aligning feature lengths between reference and generated audio (`dtw` or `cut`, default: `dtw`)

**V/UV F1 Special Handling**: The `v_uv_f1` metric accumulates true positives (TP), false positives (FP), and false negatives (FN) across all utterances before computing the final F1 score, as implemented in [bins/calc_metrics.py:108-121]().

Sources: [bins/calc_metrics.py:23-26](), [bins/calc_metrics.py:48-50](), [bins/calc_metrics.py:108-121](), [bins/calc_metrics.py:209-213](), [egs/metrics/README.md:7-11]()

### Energy Modeling Metrics

Energy metrics evaluate the amplitude envelope modeling accuracy, which is essential for capturing dynamics in synthesized speech.

| Metric Key | Full Name | Description | Implementation |
|------------|-----------|-------------|----------------|
| `energy_rmse` | Energy Root Mean Square Error | Measures RMS energy deviation | `evaluation/metrics/energy/energy_rmse.py` |
| `energy_pc` | Energy Pearson Coefficients | Correlation between reference and generated energy contours | `evaluation/metrics/energy/energy_pearson_coefficients.py` |

**Configuration Options**:
- `--db_scale`: Whether to compute energy metrics in dB scale (default: `True`)

Sources: [bins/calc_metrics.py:19-22](), [bins/calc_metrics.py:45-46](), [bins/calc_metrics.py:203-207](), [egs/metrics/README.md:12-14]()

### Intelligibility Metrics

Intelligibility metrics assess the understandability of synthesized speech by measuring transcription accuracy using Whisper ASR models.

| Metric Key | Full Name | Description | Base Model |
|------------|-----------|-------------|------------|
| `wer` | Word Error Rate | Word-level transcription error rate | Whisper (large) |
| `cer` | Character Error Rate | Character-level transcription error rate | Whisper (large) |

**Operating Modes**:

The intelligibility metrics support two evaluation modes, controlled by the `--intelligibility_mode` parameter:

1. **`gt_audio` mode** (default): Transcribes both reference and generated audio, comparing their transcriptions. This mode evaluates both acoustic quality and intelligibility.

2. **`gt_content` mode**: Compares generated audio transcription against ground truth text from a transcription file specified by `--ltr_path`. This mode isolates intelligibility assessment from reference audio quality.

**Transcription File Format** (for `gt_content` mode):
```
filename|transcription text
sample1.wav|Hello world
sample2.wav|This is a test
```

The system preprocesses transcriptions by removing spaces, punctuation (`.,'!-`), and converting to lowercase, as shown in [bins/calc_metrics.py:89-106]().

**Implementation Details**: The system loads the Whisper `large` model on each audio pair iteration [bins/calc_metrics.py:129-148](), which may be inefficient for large-scale evaluation.

Sources: [bins/calc_metrics.py:27-28](), [bins/calc_metrics.py:51-52](), [bins/calc_metrics.py:89-148](), [bins/calc_metrics.py:230-244](), [egs/metrics/README.md:15-18](), [egs/metrics/README.md:71-73]()

### Spectrogram Distortion Metrics

Spectrogram metrics quantify acoustic fidelity by measuring various forms of spectral distortion between reference and generated audio.

| Metric Key | Full Name | Description | Characteristics |
|------------|-----------|-------------|-----------------|
| `mcd` | Mel Cepstral Distortion | dB-scale cepstral distance | Frame-level, perceptually weighted |
| `pesq` | Perceptual Evaluation of Speech Quality | ITU-T P.862 standard | Perceptual quality, range [-0.5, 4.5] |
| `stoi` | Short Time Objective Intelligibility | Intelligibility prediction | Range [0, 1], speech-specific |
| `fad` | Frechet Audio Distance | Distribution distance in embedding space | Requires BERT/RoBERTa/BART models |
| `mstft` | Multi-Resolution STFT Distance | Multi-scale spectral loss | Multiple FFT window sizes |
| `si_sdr` | Scale Invariant Signal-to-Distortion Ratio | Scale-invariant distortion measure | Separation task oriented |
| `si_snr` | Scale Invariant Signal-to-Noise Ratio | Scale-invariant SNR | Separation task oriented |

**FAD Metric Special Requirements**: 

The FAD metric operates on audio distributions rather than paired samples, requiring HuggingFace transformer models for audio embedding extraction. When systems cannot access `huggingface.co`, offline model preparation is necessary:

1. Download models: `bert-base-uncased`, `roberta-base`, `facebook/bart-base`
2. Place in `pretrained/` directory following the structure in [pretrained/README.md:132-215]()
3. Update tokenizer paths in the `laion_clap` library as described in [egs/metrics/README.md:128-171]()

**Directory Structure for Offline FAD**:
```
Amphion/pretrained/
├── bert-base-uncased/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── vocab.txt
├── roberta-base/
│   ├── config.json
│   ├── pytorch_model.bin
│   └── vocab.json
└── facebook/
    └── bart-base/
        ├── config.json
        └── pytorch_model.bin
```

Sources: [bins/calc_metrics.py:30-42](), [bins/calc_metrics.py:54-60](), [egs/metrics/README.md:18-26](), [egs/metrics/README.md:128-171](), [pretrained/README.md:132-215]()

### Speaker Similarity Metrics

Speaker similarity metrics evaluate whether generated audio preserves the target speaker's identity by comparing speaker embeddings extracted from pretrained models.

**Supported Models**:

| Model | Implementation | Embedding Source | Key Parameter |
|-------|----------------|------------------|---------------|
| WavLM | `microsoft/wavlm-base-plus-sv` | Self-supervised speech representation | `--similarity_model wavlm` (default) |
| RawNet3 | `jungjee/RawNet3` | End-to-end speaker verification | `--similarity_model rawnet` |
| Resemblyzer | `resemble-ai/Resemblyzer` | Speaker encoder | `--similarity_model resemblyzer` |

**Operating Modes**:

The `--similarity_mode` parameter controls how speaker similarity is computed:

1. **`pairwith` mode** (default): Computes similarity for paired audio files (same filename in both directories). Use case: Evaluating voice conversion where content is preserved but speaker identity is changed.

2. **`overall` mode**: Computes average similarity across all possible pairs between reference and generated directories (content-free). Use case: Zero-shot TTS evaluation where content differs between reference and generated.

**Model Selection Rationale**:
- **WavLM**: Default choice, balanced performance, pre-trained on speech tasks
- **RawNet3**: Requires manual download from [pretrained/README.md:118-129](), specialized for speaker verification
- **Resemblyzer**: Lightweight alternative, good for real-time applications

**Offline WavLM Setup**: When `huggingface.co` is inaccessible, download the model from `microsoft/wavlm-base-plus-sv` and place files in `pretrained/wavlm/` following [pretrained/README.md:217-227]().

Sources: [bins/calc_metrics.py:29](), [bins/calc_metrics.py:53](), [bins/calc_metrics.py:216-228](), [egs/metrics/README.md:26-31](), [egs/metrics/README.md:103-125](), [pretrained/README.md:118-129](), [pretrained/README.md:217-227]()

## Metric Computation Flow

```mermaid
graph TB
    subgraph Initialization["Initialization Phase"]
        LoadArgs["Parse Arguments<br/>argparse.ArgumentParser<br/>Lines 168-251"]
        BuildMetricList["Build Metric List<br/>--metrics parameter<br/>Lines 184-188"]
        LoadPretrained["Load Pretrained Models<br/>Whisper: Lines 129-133<br/>Speaker models: similarity_model"]
    end
    
    subgraph PairedMetrics["Paired Audio Metrics<br/>Lines 78-159"]
        GlobFiles["Enumerate Generated Files<br/>glob(deg_dir + '/*.wav')<br/>Lines 81-87"]
        PairAudios["Match Reference Files<br/>ref_dir/{uid}.wav<br/>Lines 85-87"]
        LoadGTContent["Optional: Load GT Transcriptions<br/>For gt_content mode<br/>Lines 90-106"]
        
        subgraph PerPairLoop["For Each Audio Pair"]
            ExtractFeature["Extract Features<br/>F0, Energy, Mel<br/>Inside metric functions"]
            AlignFeatures["Align Feature Lengths<br/>DTW or Cut<br/>--align_method"]
            ComputeScore["Compute Metric Score<br/>METRIC_FUNC[metric]()<br/>Lines 138-154"]
            AccumulateTP["Special: Accumulate TP/FP/FN<br/>For v_uv_f1<br/>Lines 113-119"]
        end
        
        AggregateScores["Aggregate Scores<br/>np.mean(scores)<br/>Line 159"]
    end
    
    subgraph DistributionMetrics["Distribution Metrics<br/>Lines 74-76"]
        ComputeFAD["Compute FAD<br/>extract_fad(ref_dir, deg_dir)<br/>Operates on full directories"]
        ComputeSimilarityOverall["Compute Similarity (overall mode)<br/>extract_similarity(ref_dir, deg_dir)<br/>All pairs comparison"]
    end
    
    subgraph OutputPhase["Output Phase<br/>Lines 161-164"]
        BuildJSON["Build Result Dictionary<br/>defaultdict()<br/>Line 71"]
        DumpJSON["Write result.json<br/>json.dumps(result, indent=4)<br/>Lines 161-164"]
    end
    
    LoadArgs --> BuildMetricList
    BuildMetricList --> LoadPretrained
    LoadPretrained --> PairedMetrics
    LoadPretrained --> DistributionMetrics
    
    BuildMetricList -->|"Check if 'fad' or 'similarity'"| DistributionMetrics
    BuildMetricList -->|"Other metrics"| PairedMetrics
    
    PairedMetrics --> GlobFiles
    GlobFiles --> PairAudios
    PairAudios --> LoadGTContent
    LoadGTContent --> PerPairLoop
    
    PerPairLoop --> ExtractFeature
    ExtractFeature --> AlignFeatures
    AlignFeatures --> ComputeScore
    ComputeScore --> AccumulateTP
    AccumulateTP --> AggregateScores
    
    DistributionMetrics --> ComputeFAD
    DistributionMetrics --> ComputeSimilarityOverall
    
    AggregateScores --> BuildJSON
    ComputeFAD --> BuildJSON
    ComputeSimilarityOverall --> BuildJSON
    BuildJSON --> DumpJSON
```

**Metric Computation Flow**: This diagram maps the execution flow of `calc_metrics.py` to specific code locations. The system bifurcates into two paths: paired metrics iterate through matched audio files computing per-sample scores, while distribution metrics (FAD, overall similarity) operate on entire directories. Special handling for `v_uv_f1` accumulates TP/FP/FN globally before computing the final F1 score. Results are aggregated into a JSON dictionary and written to disk.

Sources: [bins/calc_metrics.py:64-269]()

## Usage and Configuration

### Basic Invocation

The evaluation script is invoked via `bins/calc_metrics.py` or the convenience wrapper `egs/metrics/run.sh`:

```bash
cd Amphion

# Direct Python invocation
python bins/calc_metrics.py \
    --ref_dir /path/to/reference/audios \
    --deg_dir /path/to/generated/audios \
    --dump_dir /path/to/output \
    --metrics fpc f0rmse mcd pesq similarity

# Via run.sh wrapper (recommended)
sh egs/metrics/run.sh \
    --reference_folder /path/to/reference/audios \
    --generated_folder /path/to/generated/audios \
    --dump_folder /path/to/output \
    --metrics "fpc f0rmse mcd pesq similarity"
```

### Directory Structure Requirements

The system expects matched audio pairs with identical filenames:

```
reference_folder/
├── sample1.wav
├── sample2.wav
└── sample3.wav

generated_folder/
├── sample1.wav
├── sample2.wav
└── sample3.wav
```

File pairing is based on the basename extracted from generated files [bins/calc_metrics.py:85-86]():
```python
uid = file.split("/")[-1].split(".wav")[0]
file_gt = ref_dir + "/{}.wav".format(uid)
```

Sources: [egs/metrics/README.md:44-56](), [bins/calc_metrics.py:81-87]()

### Configuration Parameters

**Core Parameters** (required):

| Parameter | Type | Description |
|-----------|------|-------------|
| `--ref_dir` / `--reference_folder` | str | Path to reference audio directory |
| `--deg_dir` / `--generated_folder` | str | Path to generated audio directory |
| `--dump_dir` / `--dump_folder` | str | Path to output directory for `result.json` |
| `--metrics` | str[] | Space-separated list of metric keys (e.g., `"fpc mcd pesq"`) |

**Optional Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--fs` | int | None | Sampling rate for all audio (resampling applied if specified) |
| `--align_method` | str | `dtw` | Feature alignment method: `dtw` or `cut` |
| `--db_scale` | bool | True | Compute energy metrics in dB scale |
| `--f0_subtract_mean` | bool | True | Subtract mean from F0 before computing metrics |

**Similarity Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--similarity_model` | str | `wavlm` | Model for speaker similarity: `wavlm`, `rawnet`, or `resemblyzer` |
| `--similarity_mode` | str | `pairwith` | Comparison mode: `pairwith` (paired) or `overall` (all combinations) |

**Intelligibility Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--intelligibility_mode` | str | `gt_audio` | Reference mode: `gt_audio` (transcribe reference) or `gt_content` (use ground truth text) |
| `--ltr_path` | str | None | Path to transcription file (required for `gt_content` mode) |
| `--language` | str | `english` | Language for WER/CER: `english` or `chinese` |

Sources: [bins/calc_metrics.py:168-251](), [bins/calc_metrics.py:254-268](), [egs/metrics/README.md:59-74]()

### Example Workflows

**Example 1: Comprehensive TTS Evaluation**

Evaluate synthesized speech with F0, energy, intelligibility, and similarity metrics:

```bash
sh egs/metrics/run.sh \
    --reference_folder data/reference \
    --generated_folder output/synthesized \
    --dump_folder results/tts_eval \
    --metrics "fpc f0rmse energy_rmse energy_pc wer cer mcd pesq similarity" \
    --similarity_mode pairwith \
    --intelligibility_mode gt_audio
```

**Example 2: Voice Conversion with Ground Truth Content**

Evaluate voice conversion where content is known but different from reference speaker:

```bash
sh egs/metrics/run.sh \
    --reference_folder data/target_speaker \
    --generated_folder output/converted \
    --dump_folder results/vc_eval \
    --metrics "similarity mcd pesq wer" \
    --similarity_mode overall \
    --intelligibility_mode gt_content \
    --ltr_path data/transcriptions.txt
```

**Example 3: Spectrogram-Only Quality Assessment**

Fast evaluation using only spectrogram-based metrics (no deep learning models):

```bash
sh egs/metrics/run.sh \
    --reference_folder data/reference \
    --generated_folder output/generated \
    --dump_folder results/spectral_eval \
    --metrics "mcd mstft pesq stoi si_sdr" \
    --fs 24000
```

Sources: [egs/metrics/README.md:76-125]()

## Pretrained Model Dependencies

### Required Models by Metric

The following table maps metrics to their required pretrained models:

| Metric(s) | Required Model(s) | Download Location | Storage Path |
|-----------|-------------------|-------------------|--------------|
| `wer`, `cer` | Whisper (medium) | [OpenAI Whisper](https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt) | `pretrained/whisper/medium.pt` |
| `similarity` (RawNet3) | RawNet3 | [HuggingFace](https://huggingface.co/jungjee/RawNet3) | `pretrained/rawnet3/model.pt` |
| `similarity` (WavLM) | WavLM-base-plus-sv | [HuggingFace](https://huggingface.co/microsoft/wavlm-base-plus-sv) | `pretrained/wavlm/` |
| `fad` | BERT-base-uncased<br/>RoBERTa-base<br/>BART-base | [HuggingFace BERT](https://huggingface.co/bert-base-uncased)<br/>[HuggingFace RoBERTa](https://huggingface.co/roberta-base)<br/>[HuggingFace BART](https://huggingface.co/facebook/bart-base) | `pretrained/bert-base-uncased/`<br/>`pretrained/roberta-base/`<br/>`pretrained/facebook/bart-base/` |

### Model Installation

**Whisper Setup**:

```bash
cd Amphion/pretrained
mkdir -p whisper
cd whisper
wget https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt
```

**RawNet3 Setup**:

```bash
cd Amphion/pretrained
mkdir -p rawnet3
cd rawnet3
# Download model.pt from https://huggingface.co/jungjee/RawNet3
```

**WavLM Setup**:

```bash
cd Amphion/pretrained
mkdir -p wavlm
cd wavlm
# Download config.json, preprocessor_config.json, pytorch_model.bin
# from https://huggingface.co/microsoft/wavlm-base-plus-sv
```

**FAD Models Setup** (for offline use):

Download all files for each model from HuggingFace and place in the corresponding directory structure. Then update the `laion_clap` library's tokenizer paths by creating and running the script described in [egs/metrics/README.md:132-171]().

Sources: [pretrained/README.md:97-130](), [pretrained/README.md:132-227](), [egs/metrics/README.md:38-40](), [egs/metrics/README.md:128-172]()

## Output Format

The evaluation system outputs a single JSON file named `result.json` in the specified dump directory. The file contains metric names as keys and their computed values as string-formatted numbers:

```json
{
    "fpc": "0.9234",
    "f0rmse": "12.45",
    "energy_rmse": "2.31",
    "mcd": "4.56",
    "pesq": "3.21",
    "similarity": "0.8765",
    "wer": "0.0523",
    "cer": "0.0189"
}
```

**Note on Value Types**: All metric values are stored as strings [bins/calc_metrics.py:159-164](), requiring parsing if numerical operations are needed downstream.

**Missing Values**: If a metric computation fails or returns `NaN` for a particular audio pair, that pair is excluded from the mean calculation [bins/calc_metrics.py:155-156](). No explicit indication of excluded samples is provided in the output.

Sources: [bins/calc_metrics.py:161-164](), [bins/calc_metrics.py:155-159]()

## Implementation Notes

### Performance Considerations

1. **Whisper Loading**: The system loads the Whisper model inside the loop for each audio pair [bins/calc_metrics.py:129-133](), which is inefficient for large-scale evaluation. Consider modifying the code to load the model once before the loop for better performance.

2. **GPU Utilization**: The script checks for CUDA availability and moves Whisper to GPU if available [bins/calc_metrics.py:131-133](), but this only applies to WER/CER metrics.

3. **FAD and Similarity**: These metrics operate on entire directories rather than individual pairs [bins/calc_metrics.py:74-76](), making them more efficient for large-scale evaluation but requiring all audio to fit in memory.

### Alignment Methods

The `--align_method` parameter controls how feature sequences of different lengths are handled:

- **`dtw` (default)**: Dynamic Time Warping aligns features by finding optimal temporal correspondence
- **`cut`**: Truncates features to the shorter sequence length

DTW is generally more robust for variable-duration audio but computationally more expensive.

Sources: [bins/calc_metrics.py:129-133](), [bins/calc_metrics.py:74-76](), [bins/calc_metrics.py:196-200]()

### Extensibility

To add a new metric to the evaluation framework:

1. Implement the metric function in the appropriate subdirectory under `evaluation/metrics/`
2. Add the function to the `METRIC_FUNC` dictionary in [bins/calc_metrics.py:44-61]()
3. Add any new command-line arguments to the parser in [bins/calc_metrics.py:168-251]()
4. Document the metric in [egs/metrics/README.md]()

The metric function signature should be:
```python
def extract_metric(audio_ref, audio_deg, kwargs=None):
    # Extract features and compute metric
    return score  # float or (tp, fp, fn) tuple for F1 metrics
```

For distribution-level metrics (like FAD), the signature should be:
```python
def extract_metric(ref_dir, deg_dir, kwargs=None):
    # Operate on entire directories
    return score  # float
```

Sources: [bins/calc_metrics.py:44-61](), [bins/calc_metrics.py:64-165]()

---

