<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 7 Evaluation and Metrics · fetched 2026-11-25 -->

# Evaluation and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/acoustics/rvb.py](audio_zen/acoustics/rvb.py)
- [audio_zen/metrics.py](audio_zen/metrics.py)
- [tools/calculate_metrics.py](tools/calculate_metrics.py)
- [tools/delete_slience.py](tools/delete_slience.py)
- [tools/find_wavs.py](tools/find_wavs.py)

</details>



This page documents the evaluation infrastructure for assessing speech enhancement model performance. The FullSubNet system provides objective quality metrics for quantitative comparison between models and tracking training progress. Evaluation occurs at two stages: during training validation (see [Training System](#4)) and post-inference batch evaluation (see [Inference System](#5)).

For information about loss functions used during training optimization, see section 7.3 below. For general training monitoring and visualization, see [Monitoring and Logging](#4.6).

---

## Available Metrics

The system implements four standard objective metrics for evaluating speech enhancement quality. All metrics are implemented in [audio_zen/metrics.py]() and registered in the `REGISTERED_METRICS` dictionary for dynamic dispatch.

### Metric Types and Characteristics

| Metric | Full Name | Range | Sample Rate | Purpose | Implementation |
|--------|-----------|-------|-------------|---------|----------------|
| **SI-SDR** | Scale-Invariant Signal-to-Distortion Ratio | Higher is better (dB) | Any | Overall signal quality, scale-invariant | [audio_zen/metrics.py:6-31]() |
| **STOI** | Short-Time Objective Intelligibility | 0.0 to 1.0 | 16 kHz | Speech intelligibility prediction | [audio_zen/metrics.py:34-35]() |
| **WB-PESQ** | Wideband Perceptual Evaluation of Speech Quality | -0.5 to 4.5 | 16 kHz | Perceptual quality (wideband) | [audio_zen/metrics.py:38-39]() |
| **NB-PESQ** | Narrowband Perceptual Evaluation of Speech Quality | -0.5 to 4.5 | 8 kHz | Perceptual quality (narrowband) | [audio_zen/metrics.py:42-43]() |

### Scale-Invariant Signal-to-Distortion Ratio (SI-SDR)

SI-SDR measures the ratio between target signal energy and distortion energy, with scale invariance achieved through optimal projection scaling:

```python
# Key computation in audio_zen/metrics.py:19-31
reference_energy = np.sum(reference**2, axis=-1, keepdims=True)
optimal_scaling = np.sum(reference * estimation, axis=-1, keepdims=True) / reference_energy
projection = optimal_scaling * reference
noise = estimation - projection
ratio = np.sum(projection**2, axis=-1) / np.sum(noise**2, axis=-1)
return 10 * np.log10(ratio)
```

The scale invariance property makes SI-SDR particularly suitable for evaluating enhancement systems that may apply gain normalization. Higher values indicate better separation quality.

### Short-Time Objective Intelligibility (STOI)

STOI predicts speech intelligibility by comparing temporal envelopes in third-octave bands between clean reference and enhanced speech. The implementation uses the `pystoi` library [audio_zen/metrics.py:34-35]() with `extended=False` for the standard STOI variant (not extended STOI).

Values range from 0.0 (unintelligible) to 1.0 (perfect intelligibility). Typical enhanced speech achieves STOI > 0.8.

### Perceptual Evaluation of Speech Quality (PESQ)

PESQ implements ITU-T standards P.862 (narrowband) and P.862.2 (wideband) for predicting perceived speech quality. The system provides both variants:
- **WB-PESQ**: For 16 kHz audio, mode `"wb"` [audio_zen/metrics.py:38-39]()
- **NB-PESQ**: For 8 kHz audio, mode `"nb"` [audio_zen/metrics.py:42-43]()

PESQ scores range from -0.5 to 4.5, with typical enhanced speech scoring 2.5-4.0.

### Metric Registration System

```mermaid
graph TB
    subgraph "Metric Implementation"
        SI_SDR["SI_SDR function<br/>[metrics.py:6-31]"]
        STOI["STOI function<br/>[metrics.py:34-35]"]
        WB_PESQ["WB_PESQ function<br/>[metrics.py:38-39]"]
        NB_PESQ["NB_PESQ function<br/>[metrics.py:42-43]"]
    end
    
    subgraph "Registration"
        RegDict["REGISTERED_METRICS<br/>[metrics.py:47-52]<br/>━━━━━━━━━━━━━━━<br/>'SI_SDR': SI_SDR<br/>'STOI': STOI<br/>'WB_PESQ': WB_PESQ<br/>'NB_PESQ': NB_PESQ"]
    end
    
    subgraph "Usage Points"
        CalcMetrics["calculate_metrics.py<br/>Command-line batch evaluation"]
        Trainer["BaseTrainer validation<br/>Training-time metrics"]
        CustomMetric["User-defined metrics<br/>Extension point"]
    end
    
    SI_SDR --> RegDict
    STOI --> RegDict
    WB_PESQ --> RegDict
    NB_PESQ --> RegDict
    
    RegDict --> CalcMetrics
    RegDict --> Trainer
    
    CustomMetric -.->|"Register via<br/>REGISTERED_METRICS"| RegDict
```

**Diagram: Metric Registration and Usage Architecture**

The `REGISTERED_METRICS` dictionary [audio_zen/metrics.py:47-52]() provides the central registry for all available metrics. This design enables:
1. Dynamic metric selection via string names
2. Easy extension with custom metrics
3. Consistent interface across training and evaluation

**Sources:** [audio_zen/metrics.py:1-53]()

---

## Computing Metrics with calculate_metrics.py

The `calculate_metrics.py` script [tools/calculate_metrics.py]() provides batch metric computation for evaluating inference outputs against reference clean speech.

### Command-Line Interface

```bash
python tools/calculate_metrics.py \
    -R <reference_dir_or_scp> \
    -E <estimated_dir_or_scp> \
    -M SI_SDR,STOI,WB_PESQ,NB_PESQ \
    --sr 16000 \
    -D <export_directory> \
    -S <specific_dataset>
```

#### Required Arguments

| Argument | Flag | Description | Example |
|----------|------|-------------|---------|
| Reference | `-R`, `--reference` | Directory or SCP file containing clean reference audio | `/data/clean/` |
| Estimated | `-E`, `--estimated` | Directory or SCP file containing enhanced audio | `./outputs/enhanced/` |
| Metrics | `-M`, `--metric_types` | Comma-separated list of metrics to compute | `SI_SDR,STOI,WB_PESQ` |

#### Optional Arguments

| Argument | Flag | Default | Description |
|----------|------|---------|-------------|
| Sample Rate | `--sr` | 16000 | Sample rate for audio loading |
| Export Directory | `-D`, `--export_dir` | (none) | Directory to export per-file results as Excel files |
| Specific Dataset | `-S`, `--specific_dataset` | (none) | Dataset-specific alignment mode (`dns_1`, `dns_2`) |

### Processing Workflow

```mermaid
graph TB
    subgraph "Input Discovery"
        RefInput["Reference Path<br/>Directory or SCP file"]
        EstInput["Enhanced Path<br/>Directory or SCP file"]
        
        RefInput --> CheckRef{"Is directory?"}
        EstInput --> CheckEst{"Is directory?"}
        
        CheckRef -->|Yes| FindRef["librosa.util.find_files<br/>Discover WAV files"]
        CheckRef -->|No| LoadRef["load_wav_paths_from_scp<br/>Read file list"]
        
        CheckEst -->|Yes| FindEst["librosa.util.find_files<br/>Discover WAV files"]
        CheckEst -->|No| LoadEst["load_wav_paths_from_scp<br/>Read file list"]
        
        FindRef --> RefList["reference_wav_paths"]
        LoadRef --> RefList
        FindEst --> EstList["estimated_wav_paths"]
        LoadEst --> EstList
    end
    
    subgraph "Alignment"
        RefList --> Align{"Specific<br/>dataset?"}
        EstList --> Align
        
        Align -->|No| DefaultAlign["check_two_aligned_list<br/>Assert basename match<br/>[calculate_metrics.py:119-124]"]
        Align -->|Yes| CustomAlign["Dataset-specific alignment<br/>dns_1, dns_2, maxhub_noisy<br/>[calculate_metrics.py:83-113]"]
        
        DefaultAlign --> AlignedLists["Aligned file lists"]
        CustomAlign --> AlignedLists
    end
    
    subgraph "Parallel Computation"
        AlignedLists --> MetricFunc["Select metric function<br/>from REGISTERED_METRICS<br/>[calculate_metrics.py:128-130]"]
        
        MetricFunc --> ParallelJobs["Parallel execution<br/>joblib.Parallel n_jobs=40<br/>[calculate_metrics.py:151-154]"]
        
        ParallelJobs --> LoadWav["For each pair:<br/>librosa.load reference<br/>librosa.load estimated<br/>[calculate_metrics.py:133-136]"]
        
        LoadWav --> CheckLen["Check length match<br/>Warn if different<br/>[calculate_metrics.py:143-147]"]
        
        CheckLen --> Compute["Apply metric function<br/>metric_function(ref, est)<br/>[calculate_metrics.py:149]"]
        
        Compute --> Results["List of tuples<br/>(basename, metric_value)"]
    end
    
    subgraph "Output"
        Results --> Mean["Compute mean<br/>Print to console<br/>[calculate_metrics.py:180-181]"]
        
        Results --> Export{"Export<br/>enabled?"}
        Export -->|Yes| Excel["Export to Excel<br/>tablib.Dataset<br/>One file per metric<br/>[calculate_metrics.py:185-196]"]
        Export -->|No| Done["Complete"]
        Excel --> Done
        Mean --> Done
    end
```

**Diagram: calculate_metrics.py Processing Pipeline**

### Input File Discovery

The script accepts both directory paths and SCP (script) files as input:

**Directory Mode:** Uses `librosa.util.find_files()` [tools/calculate_metrics.py:68-75]() to recursively discover all `.wav` files in the directory tree.

**SCP Mode:** Reads newline-separated file paths from a text file [tools/calculate_metrics.py:20-30](). SCP files enable processing non-contiguous file collections.

### Dataset Alignment

By default, the script assumes one-to-one correspondence between reference and estimated files, verified by comparing basenames [tools/calculate_metrics.py:119-124]():

```python
def check_two_aligned_list(a, b):
    assert len(a) == len(b), f"The length of two lists are not equal"
    for z, (i, j) in enumerate(zip(a, b), start=1):
        assert get_basename(i) == get_basename(j), f"Different names in {z}"
```

For datasets with non-matching naming conventions, the `--specific_dataset` flag enables custom alignment logic:

| Dataset Flag | Alignment Strategy | Code Reference |
|-------------|-------------------|----------------|
| `dns_1` | Match by suffix: `clean_<noise>_<id>` pattern | [tools/calculate_metrics.py:83-91]() |
| `dns_2` | Match by file ID: `synthetic_clean_fileid_<id>` | [tools/calculate_metrics.py:92-100]() |
| `maxhub_noisy` | Multi-channel reference selection | [tools/calculate_metrics.py:101-111]() |

### Parallel Metric Computation

The core computation uses `joblib.Parallel` with 40 workers [tools/calculate_metrics.py:151-154]() for efficient parallel processing:

```python
metrics_result_store = Parallel(n_jobs=40)(
    delayed(calculate_metric)(ref, est)
    for ref, est in tqdm(zip(reference_wav_paths, estimated_wav_paths))
)
```

Each worker:
1. Loads reference and enhanced audio using `librosa.load()` [tools/calculate_metrics.py:133-136]()
2. Handles multi-channel audio by selecting the first channel [tools/calculate_metrics.py:135-136]()
3. Warns about length mismatches but proceeds with truncated evaluation [tools/calculate_metrics.py:143-147]()
4. Applies the selected metric function [tools/calculate_metrics.py:149]()
5. Returns a tuple of `(basename, metric_value)` [tools/calculate_metrics.py:149]()

### Result Export

**Console Output:** Prints the mean metric value across all files [tools/calculate_metrics.py:180-181]().

**Excel Export:** When `--export_dir` is specified, creates one Excel file per metric containing:
- Column 1: Speech file basename
- Column 2: Metric value for that file

The export uses the `tablib` library [tools/calculate_metrics.py:185-196]() to generate `.xlsx` format.

### Usage Examples

**Example 1: Basic evaluation with multiple metrics**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/dns/clean_test/ \
    -E ./checkpoints/experiment_001/enhanced/ \
    -M SI_SDR,STOI,WB_PESQ,NB_PESQ \
    --sr 16000
```

**Example 2: Export detailed results**
```bash
python tools/calculate_metrics.py \
    -R reference.scp \
    -E enhanced.scp \
    -M SI_SDR,STOI \
    -D ./results/metrics/ \
    --sr 16000
```

**Example 3: DNS dataset with custom alignment**
```bash
python tools/calculate_metrics.py \
    -R ~/datasets/dns_challenge/test_set/synthetic/clean/ \
    -E ./outputs/dns_enhanced/ \
    -M WB_PESQ,STOI \
    -S dns_2
```

**Sources:** [tools/calculate_metrics.py:1-237]()

---

## Loss Functions for Training

During training, the system uses loss functions to optimize model parameters. These differ from evaluation metrics in that they must be differentiable and efficiently computable on batches.

### Mean Squared Error (MSE) Loss

The primary loss function for FullSubNet variants computes MSE between the predicted complex ratio mask (cRM) and the target complex ideal ratio mask (cIRM):

```python
# Typical usage in trainer classes
loss = F.mse_loss(predicted_crm, target_cirm, reduction='mean')
```

The masks have shape `[batch, 2, frequency, time]` where the channel dimension contains real and imaginary components. MSE loss operates element-wise across all dimensions.

**Rationale:** Direct optimization of the complex ratio mask enables the model to learn both magnitude and phase corrections simultaneously. This approach has been shown to provide better perceptual quality than magnitude-only masking.

### Scale-Invariant Signal-to-Noise Ratio (SI-SNR) Loss

Some training recipes may use SI-SNR as a loss function (similar to SI-SDR but applied in the time domain during training). The implementation would compute:

```python
def si_snr_loss(estimated, reference):
    # Project estimated onto reference
    reference_energy = torch.sum(reference ** 2, dim=-1, keepdim=True)
    optimal_scaling = torch.sum(reference * estimated, dim=-1, keepdim=True) / reference_energy
    projection = optimal_scaling * reference
    noise = estimated - projection
    
    # Compute SI-SNR in dB
    si_snr = 10 * torch.log10(torch.sum(projection ** 2, dim=-1) / torch.sum(noise ** 2, dim=-1))
    
    # Return negative for minimization
    return -si_snr.mean()
```

This loss directly optimizes the time-domain signal quality rather than the mask quality.

### Loss Function Selection

The choice of loss function depends on the training recipe and optimization target:

| Loss Function | Optimization Domain | Advantages | Used In |
|--------------|-------------------|-----------|---------|
| **MSE on cRM/cIRM** | Complex spectral | Joint magnitude/phase optimization, stable gradients | FullSubNet, Fast FullSubNet |
| **SI-SNR** | Time domain | Direct time-domain quality optimization | Experimental variants |
| **Hybrid losses** | Combined | Balance spectral and time-domain objectives | Advanced research recipes |

**Sources:** Training system documentation, typical PyTorch loss implementations

---

## Validation Metrics During Training

During training, the `BaseTrainer` class performs periodic validation to track model performance on held-out data. This validation uses the same metrics as batch evaluation but operates within the training loop.

### Validation Workflow

```mermaid
graph LR
    subgraph "Training Loop"
        TrainEpoch["Train Epoch<br/>Update parameters"]
        CheckInterval{"Validation<br/>interval?"}
        
        TrainEpoch --> CheckInterval
        CheckInterval -->|No| TrainEpoch
    end
    
    subgraph "Validation Phase"
        CheckInterval -->|Yes| ValDataset["Load validation<br/>dataset batch"]
        ValDataset --> ValSTFT["STFT transform<br/>Extract features"]
        ValSTFT --> ValModel["model.eval<br/>Forward pass<br/>No gradients"]
        ValModel --> ValISTFT["Apply mask<br/>ISTFT reconstruction"]
        ValISTFT --> ValAudio["Enhanced audio<br/>waveform"]
    end
    
    subgraph "Metric Computation"
        ValAudio --> SelectMetrics["Select metrics from<br/>visualization config<br/>e.g., ['SI_SDR', 'STOI']"]
        
        SelectMetrics --> ComputeMetrics["For each metric:<br/>Load from REGISTERED_METRICS<br/>Compute metric_fn(ref, est)"]
        
        ComputeMetrics --> AggMetrics["Aggregate across<br/>validation samples<br/>Compute mean"]
    end
    
    subgraph "Logging and Checkpointing"
        AggMetrics --> TBLog["TensorBoard logging<br/>Scalar metrics<br/>Audio samples<br/>Spectrograms"]
        
        AggMetrics --> CheckBest{"Best metric<br/>improved?"}
        CheckBest -->|Yes| SaveBest["Save best_model.tar<br/>Update best_metric"]
        CheckBest -->|No| Continue["Continue training"]
        SaveBest --> Continue
        TBLog --> Continue
    end
    
    Continue --> TrainEpoch
```

**Diagram: Validation Metrics in Training Loop**

### Metric Configuration

The training configuration TOML file specifies which metrics to compute during validation:

```toml
[trainer.visualization]
n_samples = 10  # Number of samples to visualize
metrics = ["SI_SDR", "STOI"]  # Metrics to compute and log
```

The trainer dynamically loads these metrics from `REGISTERED_METRICS` and computes them on validation samples.

### Validation Frequency

The `validation_interval` parameter controls how often validation runs:

```toml
[trainer.validation]
interval = 1  # Validate every N epochs
save_max_metric_score = true  # Track best-performing checkpoint
```

Frequent validation (every epoch) provides detailed training curves but increases computational cost. Sparse validation (every 5-10 epochs) reduces overhead for large validation sets.

### Best Model Selection

The trainer tracks the best validation metric score and automatically saves the corresponding checkpoint as `best_model.tar`. This enables early stopping and ensures the final deployed model achieves optimal validation performance.

**Sources:** Training system documentation, BaseTrainer implementation patterns

---

## Interpreting Metric Scores

Understanding metric scores requires context about typical ranges and what constitutes good performance for speech enhancement tasks.

### Typical Score Ranges

Based on published FullSubNet results and DNS Challenge benchmarks:

| Metric | Noisy Input | Good Enhancement | Excellent Enhancement | Near-Perfect |
|--------|-------------|------------------|----------------------|--------------|
| **SI-SDR** | -5 to 5 dB | 10-15 dB | 15-20 dB | > 20 dB |
| **STOI** | 0.6-0.7 | 0.8-0.85 | 0.85-0.92 | > 0.92 |
| **WB-PESQ** | 1.5-2.0 | 2.5-3.0 | 3.0-3.5 | > 3.5 |
| **NB-PESQ** | 1.8-2.2 | 2.8-3.2 | 3.2-3.8 | > 3.8 |

These ranges assume 16 kHz audio with moderate noise conditions (-5 to 20 dB SNR).

### Metric Sensitivities

Different metrics emphasize different aspects of speech quality:

**SI-SDR:**
- Highly sensitive to residual noise and distortion
- Correlates well with overall signal fidelity
- Less sensitive to perceptual factors like naturalness
- Can be dominated by low-frequency errors

**STOI:**
- Optimized for predicting intelligibility, not quality
- Robust to mild distortion if intelligibility preserved
- May not correlate with listener preference for quality
- Plateaus at high quality (limited discrimination above 0.9)

**PESQ:**
- Models human perceptual quality judgments
- Sensitive to artifacts, distortion, and residual noise
- Wideband variant (WB-PESQ) more discriminative than narrowband
- Can be overly harsh on processing artifacts

### Reverberant vs. Non-Reverberant Speech

Model performance typically differs significantly between reverberant and non-reverberant test conditions:

| Condition | SI-SDR Gain | STOI Gain | Typical PESQ | Notes |
|-----------|-------------|-----------|--------------|-------|
| **Non-reverberant** | 12-18 dB | +0.15-0.25 | 3.0-3.5 | Easier enhancement, higher scores |
| **Reverberant** | 8-14 dB | +0.10-0.18 | 2.5-3.0 | Reverberation persists, lower scores |

FullSubNet's subband modeling helps maintain performance on reverberant speech better than fullband-only baselines.

### Comparing Model Variants

When comparing FullSubNet variants, expect:

**FullSubNet (original):**
- Best overall quality metrics
- SI-SDR: 15-18 dB, STOI: 0.88-0.92, PESQ: 3.0-3.3

**Fast FullSubNet:**
- Slightly lower quality (1-2 dB SI-SDR loss)
- Significant inference speedup (2-3×)
- Good quality-speed tradeoff for real-time applications

**Improved FullSubNet:**
- Similar quality to original
- Better computational efficiency
- Supports higher sample rates (24/48 kHz)

**Fullband Baseline:**
- Lower quality, especially on reverberant speech
- SI-SDR: 12-15 dB (3-5 dB lower than FullSubNet)
- Demonstrates value of subband modeling

### Statistical Significance

When comparing models, consider statistical significance:

1. **Per-file variation:** Individual files may vary by ±2-5 dB SI-SDR
2. **Test set size:** Use at least 100 samples for reliable comparisons
3. **Confidence intervals:** Report mean ± standard deviation
4. **Paired tests:** Use paired t-tests when comparing on same test set

A difference of 0.5 dB SI-SDR, 0.01 STOI, or 0.1 PESQ may not be statistically significant without large test sets.

### Metric Limitations

No single metric perfectly captures speech enhancement quality:

- **SI-SDR:** Can be fooled by over-attenuation (too aggressive noise suppression)
- **STOI:** Doesn't predict quality, only intelligibility
- **PESQ:** May not correlate with listener preference for familiar speakers
- **All metrics:** Fail to capture aspects like naturalness, listener fatigue, and long-term quality

For critical applications, supplement objective metrics with subjective listening tests.

**Sources:** Published FullSubNet paper results, DNS Challenge benchmarks, general speech enhancement research

---

## Extending the Metrics System

The metrics system supports custom metric implementations through the registration mechanism.

### Adding a Custom Metric

To add a new metric:

1. **Implement the metric function** in `audio_zen/metrics.py`:

```python
def MY_METRIC(reference, estimation, sr=16000):
    """
    Custom metric implementation.
    
    Args:
        reference: Clean reference audio (numpy array)
        estimation: Enhanced audio (numpy array)
        sr: Sample rate
        
    Returns:
        Scalar metric value
    """
    # Your metric computation
    metric_value = compute_my_metric(reference, estimation, sr)
    return metric_value
```

2. **Register the metric** in `REGISTERED_METRICS`:

```python
REGISTERED_METRICS = {
    "SI_SDR": SI_SDR,
    "STOI": STOI,
    "WB_PESQ": WB_PESQ,
    "NB_PESQ": NB_PESQ,
    "MY_METRIC": MY_METRIC,  # Add your metric
}
```

3. **Use in evaluation**:

```bash
python tools/calculate_metrics.py \
    -R reference_dir \
    -E estimated_dir \
    -M SI_SDR,STOI,MY_METRIC \
    --sr 16000
```

The metric will automatically be available for:
- Batch evaluation via `calculate_metrics.py`
- Training-time validation (add to config's `trainer.visualization.metrics`)
- Any other code that accesses `REGISTERED_METRICS`

### Requirements for Custom Metrics

Custom metric functions must:
- Accept `reference`, `estimation`, and `sr` arguments
- Return a scalar numeric value
- Handle numpy arrays of shape `[T]` (time-domain audio)
- Be stateless (no side effects)
- Execute efficiently for real-time validation during training

**Sources:** [audio_zen/metrics.py:1-53](), extension point documentation

---

